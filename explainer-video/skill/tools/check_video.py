#!/usr/bin/env python3
"""完成動画の衛生検査＋媒体別ガイドオーバーレイ生成ツール（explainer-video 段5）。

面白さや音の好みの判定は行わず、書き出し故障（ストリーム欠落・解像度/FPS 不一致・
無音事故・クリッピング・想定外の黒画面/フリーズ）の検出と、目視確認用ガイド画の
生成に徹する。

サブコマンド:
  inspect   ffprobe / ffmpeg で映像仕様・ラウドネス・True Peak・無音・黒画面・フリーズを検査
  ink       ASS の字幕中央時刻で字幕帯の外へのはみ出しを検査
  safezone  代表フレームを抽出し、YouTube / ニコニコ / Shorts の目安ガイドを重ねた PNG を出力
            （合否は出さない。annex/comments に従い実機目視の補助専用）

終了コード:
  0: 正常終了（inspect でエラー 0 件、または safezone 生成完了）
  1: inspect で機械故障（エラー）を検出
  2: 引数エラー・入力読取り失敗・ffmpeg/ffprobe 実行失敗
"""
from __future__ import annotations

import argparse
from fractions import Fraction
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from typing import Any

from PIL import Image, ImageChops, ImageDraw, ImageFont
import yaml

from check_subtitles import ass_rgb, ass_styles, parse_ass

TOOL_VERSION = "1.0.0"

DEFAULT_FONT_CANDIDATES = (
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/Library/Fonts/Arial Unicode.ttf",
    "C:/Windows/Fonts/YuGothB.ttc",
    "C:/Windows/Fonts/meiryob.ttc",
)


def load_profile(path: str | Path | None) -> dict[str, Any]:
    if not path:
        return {}
    raw = Path(path).read_text(encoding="utf-8")
    data = yaml.safe_load(raw)
    if data is None:
        return {}
    if not isinstance(data, dict):
        raise ValueError(f"profile must be a YAML/JSON mapping: {path}")
    return data


def sum_konte_duration(konte_paths: list[str]) -> float:
    total = 0.0
    for kp in konte_paths:
        with open(kp, encoding="utf-8") as fh:
            for line in fh:
                s = line.strip()
                if not s.startswith("|"):
                    continue
                cells = [c.strip() for c in s.strip("|").split("|")]
                if cells and re.fullmatch(r"([A-Z]+-?\d+|\d+)", cells[0]) and len(cells) >= 9:
                    try:
                        total += float(cells[1])
                    except ValueError:
                        continue
    return round(total, 2)


def parse_fps(rate_str: str | None) -> float | None:
    if not rate_str or rate_str in ("0/0", "N/A"):
        return None
    try:
        return round(float(Fraction(rate_str)), 4)
    except (ValueError, ZeroDivisionError):
        return None


def parse_float_or_none(val: Any) -> float | None:
    if val is None:
        return None
    s = str(val).strip().lower()
    if s in ("", "nan", "n/a"):
        return None
    if s in ("-inf", "-infinity"):
        return float("-inf")
    if s in ("inf", "+inf", "infinity"):
        return float("inf")
    try:
        return float(s)
    except ValueError:
        return None


def run_ffprobe(video_path: Path) -> dict[str, Any]:
    if not shutil.which("ffprobe"):
        raise RuntimeError("ffprobe not found in PATH")
    proc = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_format",
            "-show_streams",
            "-of",
            "json",
            str(video_path),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"ffprobe failed: {proc.stderr.strip()}")
    return json.loads(proc.stdout)


def parse_silencedetect(stderr: str, total_duration: float) -> list[dict[str, float]]:
    intervals: list[dict[str, float]] = []
    current_start: float | None = None
    for line in stderr.splitlines():
        m_start = re.search(r"silence_start:\s*([-0-9.]+)", line)
        if m_start:
            current_start = max(0.0, float(m_start.group(1)))
            continue
        m_end = re.search(r"silence_end:\s*([-0-9.]+)\s*\|\s*silence_duration:\s*([-0-9.]+)", line)
        if m_end:
            end_t = float(m_end.group(1))
            dur = float(m_end.group(2))
            start_t = current_start if current_start is not None else max(0.0, end_t - dur)
            intervals.append({
                "start": round(start_t, 3),
                "end": round(end_t, 3),
                "duration": round(dur, 3),
            })
            current_start = None
    if current_start is not None and total_duration > current_start:
        intervals.append({
            "start": round(current_start, 3),
            "end": round(total_duration, 3),
            "duration": round(total_duration - current_start, 3),
        })
    return intervals


def parse_loudnorm_json(stderr: str) -> dict[str, Any]:
    matches = list(re.finditer(r"\{[^{}]*\"input_i\"[^{}]*\}", stderr, re.S))
    if not matches:
        return {}
    try:
        return json.loads(matches[-1].group(0))
    except json.JSONDecodeError:
        return {}


def parse_blackdetect(stderr: str) -> list[dict[str, float]]:
    out: list[dict[str, float]] = []
    for m in re.finditer(
        r"black_start:([0-9.]+)\s+black_end:([0-9.]+)\s+black_duration:([0-9.]+)",
        stderr,
    ):
        out.append({
            "start": round(float(m.group(1)), 3),
            "end": round(float(m.group(2)), 3),
            "duration": round(float(m.group(3)), 3),
        })
    return out


def parse_freezedetect(stderr: str, total_duration: float) -> list[dict[str, float]]:
    out: list[dict[str, float]] = []
    cur_start: float | None = None
    for line in stderr.splitlines():
        ms = re.search(r"freeze_start:\s*([0-9.]+)", line)
        if ms:
            cur_start = float(ms.group(1))
            continue
        md = re.search(r"freeze_duration:\s*([0-9.]+)", line)
        if md and cur_start is not None:
            dur = float(md.group(1))
            out.append({
                "start": round(cur_start, 3),
                "end": round(cur_start + dur, 3),
                "duration": round(dur, 3),
            })
            cur_start = None
    if cur_start is not None and total_duration > cur_start:
        out.append({
            "start": round(cur_start, 3),
            "end": round(total_duration, 3),
            "duration": round(total_duration - cur_start, 3),
        })
    return out


def analyze_audio(
    video_path: Path,
    total_duration: float,
    silence_noise_db: float,
    silence_min_sec: float,
) -> dict[str, Any]:
    if not shutil.which("ffmpeg"):
        raise RuntimeError("ffmpeg not found in PATH")
    af = (
        f"silencedetect=noise={silence_noise_db}dB:d={silence_min_sec},"
        "loudnorm=I=-14:TP=-1:LRA=11:print_format=json"
    )
    proc = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(video_path), "-vn", "-af", af, "-f", "null", "-"],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg audio analysis failed: {proc.stderr.strip()[:300]}")
    ln = parse_loudnorm_json(proc.stderr)
    silences = parse_silencedetect(proc.stderr, total_duration)
    return {
        "integrated_lufs": parse_float_or_none(ln.get("input_i")),
        "true_peak_dbtp": parse_float_or_none(ln.get("input_tp")),
        "lra_lu": parse_float_or_none(ln.get("input_lra")),
        "silences": silences,
    }


def analyze_video_faults(
    video_path: Path,
    total_duration: float,
    black_min_sec: float,
    freeze_min_sec: float,
) -> dict[str, Any]:
    if not shutil.which("ffmpeg"):
        raise RuntimeError("ffmpeg not found in PATH")
    vf = f"blackdetect=d={black_min_sec}:pix_th=0.10,freezedetect=n=-60dB:d={freeze_min_sec}"
    proc = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(video_path), "-an", "-vf", vf, "-f", "null", "-"],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg video analysis failed: {proc.stderr.strip()[:300]}")
    return {
        "black_segments": parse_blackdetect(proc.stderr),
        "freeze_segments": parse_freezedetect(proc.stderr, total_duration),
    }


def still_segments(path, duration, limit):
    """全フレームを保持せず、4 fps で変化した画素を数える。"""
    segments = []
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), "-an", "-vf",
           "fps=4,scale=160:90,format=gray", "-f", "rawvideo", "-"]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        previous = None
        start = 0.
        index = 0
        while True:
            buf = proc.stdout.read(160 * 90)
            if not buf:
                break
            frame = Image.frombytes("L", (160, 90), buf)
            if previous is not None:
                histogram = ImageChops.difference(frame, previous).histogram()
                if sum(histogram[26:]) >= 160 * 90 * .0002:
                    end = index / 4
                    if end - start > limit:
                        segments.append(dict(start=start, end=end, duration=end-start))
                    start = end
            previous = frame
            index += 1
        if proc.wait():
            raise RuntimeError("静止検査のデコードに失敗しました")
    if index and duration - start > limit:
        segments.append(dict(start=start, end=duration, duration=duration-start))
    return segments


def subtitle_band(style, cue, width, height, max_lines):
    left, right, margin = (float(cue["margins"].get(k) or style.get(k, 0))
                           for k in ("marginl", "marginr", "marginv"))
    depth = float(style.get("fontsize", height / 18)) * max_lines * 1.6
    align = int(style.get("alignment", 2))
    top = height - margin - depth if align <= 3 else (height - depth)/2 if align <= 6 else margin
    return left, max(0, top), width - right, min(height, top + depth)


def check_ink(video, ass, profile=None):
    """動画の文字色と同時刻の libass 描画領域の積を調べ、背景の同色を除外。"""
    import numpy as np

    raw = ass.read_text(encoding="utf-8-sig")
    cues = parse_ass(raw)
    rx, ry, styles = ass_styles(raw)
    profile = profile or {}
    sh = profile.get("subtitle_hygiene", {})
    band = profile.get("subtitle_band") or profile.get("video_hygiene", {}).get("subtitle_band")
    errors, frames = [], []
    with tempfile.TemporaryDirectory() as directory:
        tmp = Path(directory)
        header = "\n".join(line for line in raw.splitlines()
                           if not line.strip().lower().startswith("dialogue:"))
        for cue in cues:
            mid = (cue["start"] + cue["end"]) / 2
            style = styles.get(cue["style"], {})
            rect = band or subtitle_band(style, cue, rx, ry, sh.get("max_lines", 2))
            # 字幕が複数同時にある場合も検査対象だけを透過面に描画する。
            (tmp / "cue.ass").write_text(header + "\n" + cue["source"] + "\n", encoding="utf-8")
            cmd = ["ffmpeg", "-v", "error", "-ss", str(mid), "-i", str(video.resolve()),
                   "-filter_complex", f"[0:v]format=rgba,split[actual][copy];"
                   f"[copy]colorchannelmixer=aa=0,settb=AVTB,setpts={mid}/TB,ass=cue.ass:alpha=1,"
                   "alphaextract[mask]", "-map", "[actual]", "-frames:v", "1", "-y", "actual.png",
                   "-map", "[mask]", "-frames:v", "1", "mask.png"]
            proc = subprocess.run(cmd, cwd=tmp, capture_output=True, text=True)
            if proc.returncode or not (tmp / "actual.png").exists():
                raise RuntimeError(f"{mid}s: フレーム抽出失敗 {proc.stderr}")
            with Image.open(tmp / "actual.png") as im, Image.open(tmp / "mask.png") as mask:
                w, h = im.size
                rgb = np.asarray(im.convert("RGB"), dtype=np.int16)
                area = np.asarray(mask) > 0
            for name in ("actual.png", "mask.png"):
                (tmp / name).unlink()
            color = ass_rgb(style.get("primarycolour", "&HFFFFFF"))
            # 低解像度の細い字ではアンチエイリアスで原色の画素が残らない。
            tolerance = 96 if float(style.get("fontsize", 60)) * h / ry < 20 else 48
            ys, xs = np.nonzero(area & (np.max(np.abs(rgb - color), axis=2) <= tolerance))
            left, top, right, bottom = rect
            outside = ((xs < round(left*w/rx)) | (xs >= round(right*w/rx)) |
                       (ys < round(top*h/ry)) | (ys >= round(bottom*h/ry)))
            count = int(outside.sum())
            frames.append(dict(id=cue["id"], time=mid, ink=len(xs), outside=count, band=rect))
            if count:
                errors.append(f"{cue['id']} {mid:g}s: 字幕帯の外にインク {count}px")
            elif not len(xs):
                errors.append(f"{cue['id']} {mid:g}s: 字幕インク未検出")
    return dict(passed=not errors, errors=errors, frames=frames)


def inspect_video(
    video_path: Path,
    *,
    profile: dict[str, Any] | None = None,
    expected_width: int | None = None,
    expected_height: int | None = None,
    expected_fps: float | None = None,
    expected_duration: float | None = None,
    duration_tol: float = 2.0,
    require_audio: bool = True,
    target_lufs: float | None = None,
    lufs_tol: float | None = None,
    max_true_peak: float | None = None,
    warn_true_peak: float = -1.0,
    max_silence_sec: float | None = None,
    silence_noise_db: float = -50.0,
    min_tail_silence_sec: float | None = None,
    black_min_sec: float = 0.5,
    freeze_min_sec: float = 5.0,
    skip_video_scan: bool = False,
) -> dict[str, Any]:
    if not video_path.is_file():
        raise FileNotFoundError(f"video file not found: {video_path}")

    vh = (profile or {}).get("video_hygiene") or {}
    exp_w = expected_width if expected_width is not None else vh.get("expected_width")
    exp_h = expected_height if expected_height is not None else vh.get("expected_height")
    exp_fps = expected_fps if expected_fps is not None else vh.get("expected_fps")
    tgt_lufs = float(target_lufs if target_lufs is not None else vh.get("target_lufs", -14.0))
    tol_lufs = float(lufs_tol if lufs_tol is not None else vh.get("lufs_tol", 3.0))
    max_tp = float(max_true_peak if max_true_peak is not None else vh.get("max_true_peak_dbtp", 0.0))
    max_sil = float(max_silence_sec if max_silence_sec is not None else vh.get("max_silence_sec", 5.0))
    min_tail = float(min_tail_silence_sec if min_tail_silence_sec is not None else vh.get("min_tail_silence_sec", 0.0))

    probe = run_ffprobe(video_path)
    fmt = probe.get("format") or {}
    streams = probe.get("streams") or []
    vstream = next((s for s in streams if s.get("codec_type") == "video"), None)
    astream = next((s for s in streams if s.get("codec_type") == "audio"), None)

    duration = parse_float_or_none(fmt.get("duration"))
    if duration is None and vstream:
        duration = parse_float_or_none(vstream.get("duration"))
    duration = round(duration, 3) if duration is not None else 0.0

    errors: list[str] = []
    warnings: list[str] = []

    for label, stream in (("format", fmt), ("video", vstream), ("audio", astream)):
        start = parse_float_or_none((stream or {}).get("start_time"))
        if start:
            errors.append(f"V4: {label} start_time={start:g}s（0 以外）")
    vd = parse_float_or_none((vstream or {}).get("duration"))
    ad = parse_float_or_none((astream or {}).get("duration"))
    if vd is not None and ad is not None and abs(vd - ad) > .100001:
        errors.append(f"V5: 映像と音声の尺が不一致です（{vd:g}s / {ad:g}s）")

    video_meta: dict[str, Any] = {}
    if vstream is None:
        errors.append("V1: 映像ストリームが存在しません")
    else:
        w = int(vstream.get("width", 0))
        h = int(vstream.get("height", 0))
        fps = parse_fps(vstream.get("avg_frame_rate")) or parse_fps(vstream.get("r_frame_rate"))
        frames = parse_float_or_none(vstream.get("nb_frames"))
        if frames is not None and fps and abs(frames - (vd or duration) * fps) > .5:
            warnings.append(f"VW4: nb_frames={frames:g} と尺×fps={(vd or duration)*fps:g} が不一致です")
        video_meta = {
            "nb_frames": frames,
            "codec": vstream.get("codec_name"),
            "width": w,
            "height": h,
            "fps": fps,
            "pix_fmt": vstream.get("pix_fmt"),
        }
        if exp_w is not None and w != int(exp_w):
            errors.append(f"V2: 幅が不一致です（実測 {w}px / 期待 {exp_w}px）")
        if exp_h is not None and h != int(exp_h):
            errors.append(f"V2: 高さが不一致です（実測 {h}px / 期待 {exp_h}px）")
        if exp_fps is not None and (fps is None or abs(fps - float(exp_fps)) > 0.05):
            errors.append(f"V3: FPS が不一致です（実測 {fps} / 期待 {exp_fps}）")

    if expected_duration is not None and abs(duration - expected_duration) > duration_tol:
        warnings.append(
            f"VW1: 総尺が期待値から乖離しています（実測 {duration:.2f}秒 / 期待 {expected_duration:.2f}秒、許容 ±{duration_tol:.1f}秒）"
        )

    audio_meta: dict[str, Any] = {}
    audio_metrics: dict[str, Any] = {}
    if astream is None:
        if require_audio:
            errors.append("A1: 音声ストリームが存在しません")
    else:
        audio_meta = {
            "codec": astream.get("codec_name"),
            "sample_rate": int(astream.get("sample_rate", 0)) if astream.get("sample_rate") else None,
            "channels": astream.get("channels"),
        }
        sil_min = min(0.5, min_tail) if min_tail > 0.0 else 0.5
        audio_metrics = analyze_audio(video_path, duration, silence_noise_db, sil_min)
        lufs = audio_metrics["integrated_lufs"]
        tp = audio_metrics["true_peak_dbtp"]
        silences = audio_metrics["silences"]

        if lufs is None or lufs == float("-inf"):
            errors.append("A2: 音声トラックが完全無音です（integrated_lufs=-inf）")
        else:
            if abs(lufs - tgt_lufs) > tol_lufs:
                (errors if vh.get("lufs_strict") else warnings).append(
                    f"AW1: 統合ラウドネスが目安範囲外です（実測 {lufs:.2f} LUFS / 目安 {tgt_lufs:.1f} ± {tol_lufs:.1f} LUFS）"
                )
        if tp is not None and tp != float("-inf"):
            if tp > max_tp:
                errors.append(f"A3: True Peak が上限を超過（クリッピング疑い: {tp:.2f} dBTP > {max_tp:.2f} dBTP）")
            elif tp > warn_true_peak:
                warnings.append(f"AW2: True Peak のヘッドルームが不足気味です（{tp:.2f} dBTP > {warn_true_peak:.1f} dBTP）")

        for sil in silences:
            if sil["duration"] > max_sil:
                warnings.append(
                    f"AW3: 長期無音区間を検出しました（{sil['start']:.2f}s〜{sil['end']:.2f}s、{sil['duration']:.2f}秒 > {max_sil:.1f}秒）"
                )

        if min_tail > 0.0 and duration > 0.0:
            tail_dur = 0.0
            for sil in silences:
                if abs(sil["end"] - duration) <= 0.25:
                    tail_dur = max(tail_dur, sil["duration"])
            if tail_dur < min_tail:
                warnings.append(
                    f"AW4: 末尾の無音尾が不足しています（実測 {tail_dur:.2f}秒 < 目安 {min_tail:.2f}秒）"
                )

    video_faults: dict[str, Any] = {"black_segments": [], "freeze_segments": []}
    if vstream is not None and not skip_video_scan:
        video_faults = analyze_video_faults(video_path, duration, black_min_sec, freeze_min_sec)
        limit = float(vh.get("still_max_sec", 4.0))
        video_faults["still_segments"] = still_segments(video_path, vd or duration, limit)
        for seg in video_faults["still_segments"]:
            warnings.append(f"VW5: 静止区間 {seg['start']:.2f}〜{seg['end']:.2f}s（上限 {limit:g}秒）")
        for seg in video_faults["black_segments"]:
            warnings.append(
                f"VW2: 黒画面区間を検出しました（{seg['start']:.2f}s〜{seg['end']:.2f}s、{seg['duration']:.2f}秒）"
            )
        for seg in video_faults["freeze_segments"]:
            warnings.append(
                f"VW3: 映像フリーズ区間を検出しました（{seg['start']:.2f}s〜{seg['end']:.2f}s、{seg['duration']:.2f}秒）"
            )

    def _safe_num(x: Any) -> Any:
        if isinstance(x, float) and (x == float("-inf") or x == float("inf")):
            return str(x)
        return x

    if audio_metrics:
        audio_metrics = {
            **audio_metrics,
            "integrated_lufs": _safe_num(audio_metrics.get("integrated_lufs")),
            "true_peak_dbtp": _safe_num(audio_metrics.get("true_peak_dbtp")),
            "lra_lu": _safe_num(audio_metrics.get("lra_lu")),
        }

    return {
        "tool_version": TOOL_VERSION,
        "video_path": str(video_path),
        "passed": len(errors) == 0,
        "duration_sec": duration,
        "video": video_meta,
        "audio": audio_meta,
        "audio_metrics": audio_metrics,
        "video_faults": video_faults,
        "errors": errors,
        "warnings": warnings,
    }


def _load_font(size: int, font_path: str | None = None) -> Any:
    if font_path:
        return ImageFont.truetype(font_path, size)
    for cand in DEFAULT_FONT_CANDIDATES:
        if Path(cand).is_file():
            try:
                return ImageFont.truetype(cand, size)
            except OSError:
                continue
    return ImageFont.load_default()


def _draw_safezone_overlay(im: Image.Image, preset: str, timestamp: float, font_path: str | None = None) -> Image.Image:
    base = im.convert("RGBA")
    w, h = base.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    font = _load_font(max(14, h // 42), font_path=font_path)

    def band(box: tuple[int, int, int, int], fill: tuple[int, int, int, int], outline: tuple[int, int, int, int], label: str) -> None:
        d.rectangle(box, fill=fill, outline=outline, width=2)
        d.text((box[0] + 10, box[1] + 6), label, font=font, fill=(255, 255, 255, 240))

    if preset == "youtube":
        band((0, 0, w, int(h * 0.08)), (220, 60, 60, 70), (255, 100, 100, 200), "YouTube Top Title/Overlay (8%)")
        band((0, int(h * 0.88), w, h), (220, 60, 60, 85), (255, 100, 100, 220), "YouTube Player Controls / Seekbar (12%)")
        band((int(w * 0.82), int(h * 0.76), w, int(h * 0.88)), (240, 160, 40, 80), (255, 200, 80, 220), "Watermark / Badge")
    elif preset == "niconico":
        band((0, 0, w, int(h * 0.15)), (220, 80, 40, 75), (255, 140, 80, 220), "Niconico ue / Top Comment Band (15%)")
        band((0, int(h * 0.85), w, h), (220, 80, 40, 85), (255, 140, 80, 220), "Niconico shita / Controls Band (15%)")
        d.rectangle((int(w * 0.03), int(h * 0.16), int(w * 0.97), int(h * 0.84)), outline=(80, 220, 255, 200), width=2)
        d.text((int(w * 0.04), int(h * 0.17)), "Scrolling Danmaku Flow Zone (verify readability on device)", font=font, fill=(180, 240, 255, 230))
    elif preset == "shorts":
        band((0, 0, w, int(h * 0.12)), (220, 60, 60, 75), (255, 100, 100, 220), "Top UI (12%)")
        band((0, int(h * 0.76), w, h), (220, 60, 60, 85), (255, 100, 100, 220), "Bottom Caption / Channel UI (24%)")
        band((int(w * 0.82), int(h * 0.45), w, int(h * 0.76)), (240, 160, 40, 85), (255, 200, 80, 220), "Right Buttons")
    else:
        raise ValueError(f"unsupported safezone preset: {preset}")

    d.text(
        (10, int(h * 0.50)),
        f"REFERENCE GUIDE ONLY ({preset}, t={timestamp:.2f}s) - NOT A PASS/FAIL GATE",
        font=font,
        fill=(255, 255, 120, 230),
    )
    return Image.alpha_composite(base, overlay).convert("RGB")


def generate_safezone_overlays(
    video_path: Path,
    *,
    preset: str,
    out_dir: Path,
    timestamps: list[float] | None = None,
    samples: int = 4,
    font_path: str | None = None,
) -> dict[str, Any]:
    if not video_path.is_file():
        raise FileNotFoundError(f"video file not found: {video_path}")
    if not shutil.which("ffmpeg"):
        raise RuntimeError("ffmpeg not found in PATH")

    probe = run_ffprobe(video_path)
    duration = parse_float_or_none((probe.get("format") or {}).get("duration")) or 0.0
    if timestamps:
        pts = [max(0.0, min(t, max(0.0, duration - 0.05))) for t in timestamps]
    else:
        n = max(1, int(samples))
        if duration <= 0.2:
            pts = [0.0]
        else:
            pts = [round(duration * (i + 1) / (n + 1), 2) for i in range(n)]

    out_dir.mkdir(parents=True, exist_ok=True)
    generated: list[dict[str, Any]] = []
    with tempfile.TemporaryDirectory() as tmpdir:
        for idx, ts in enumerate(pts, 1):
            raw_frame = Path(tmpdir) / f"raw_{idx}.png"
            proc = subprocess.run(
                [
                    "ffmpeg",
                    "-hide_banner",
                    "-loglevel",
                    "error",
                    "-ss",
                    f"{ts:.3f}",
                    "-i",
                    str(video_path),
                    "-frames:v",
                    "1",
                    "-y",
                    str(raw_frame),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            if proc.returncode != 0 or not raw_frame.is_file():
                raise RuntimeError(f"failed to extract frame at t={ts}s: {proc.stderr.strip()}")
            with Image.open(raw_frame) as im:
                rendered = _draw_safezone_overlay(im, preset, ts, font_path=font_path)
                out_path = out_dir / f"safezone_{preset}_{idx:02d}_{ts:.2f}s.png"
                rendered.save(out_path)
                generated.append({"timestamp_sec": ts, "path": str(out_path), "size": list(rendered.size)})

    return {
        "tool_version": TOOL_VERSION,
        "video_path": str(video_path),
        "preset": preset,
        "verdict": None,
        "note": "Reference visual-aid only (no pass/fail; verify on target device per annex/comments).",
        "frames": generated,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="完成動画の衛生検査＋媒体別安全領域ガイド生成（explainer-video 段5）")
    sub = parser.add_subparsers(dest="command", required=True)

    ink = sub.add_parser("ink", help="ASS 字幕帯のインク検査")
    ink.add_argument("video", type=Path)
    ink.add_argument("--ass", type=Path, required=True)
    ink.add_argument("--profile")
    ink.add_argument("--json", action="store_true")

    p_in = sub.add_parser("inspect", help="映像仕様・ラウドネス・True Peak・無音・黒画面・フリーズを検査")
    p_in.add_argument("video", help="検査対象の動画ファイル（MP4 等）")
    p_in.add_argument("--profile", default=None, help="番組プロファイル（program_profile.yaml）")
    p_in.add_argument("--expected-width", type=int, default=None, help="期待する幅（px）")
    p_in.add_argument("--expected-height", type=int, default=None, help="期待する高さ（px）")
    p_in.add_argument("--expected-fps", type=float, default=None, help="期待する FPS")
    p_in.add_argument("--expected-duration", type=float, default=None, help="期待する総尺（秒）")
    p_in.add_argument("--konte", action="append", default=None, help="合計尺を比較する紙コンテ（複数指定可）")
    p_in.add_argument("--duration-tol", type=float, default=2.0, help="総尺の許容誤差（秒、既定: 2.0）")
    p_in.add_argument("--no-audio", action="store_true", help="音声なし動画を許容する")
    p_in.add_argument("--target-lufs", type=float, default=None, help="統合ラウドネスの目安（LUFS、既定: -14.0）")
    p_in.add_argument("--lufs-tol", type=float, default=None, help="ラウドネスの許容幅（LU、既定: 3.0）")
    p_in.add_argument("--max-true-peak", type=float, default=None, help="True Peak エラー上限（dBTP、既定: 0.0）")
    p_in.add_argument("--max-silence-sec", type=float, default=None, help="連続無音の警告上限（秒、既定: 5.0）")
    p_in.add_argument("--min-tail-silence-sec", type=float, default=None, help="末尾無音尾の目安（秒、既定: 0=検査しない）")
    p_in.add_argument("--black-min-sec", type=float, default=0.5, help="黒画面検出の最小継続時間（秒、既定: 0.5）")
    p_in.add_argument("--freeze-min-sec", type=float, default=5.0, help="フリーズ検出の最小継続時間（秒、既定: 5.0）")
    p_in.add_argument("--skip-video-scan", action="store_true", help="黒画面・フリーズのデコード走査を省略")
    p_in.add_argument("--json", action="store_true", help="結果を JSON で出力")

    p_sz = sub.add_parser("safezone", help="媒体別ガイドを重ねた目視確認用 PNG を生成（合否なし）")
    p_sz.add_argument("video", help="対象動画ファイル")
    p_sz.add_argument("--preset", choices=("youtube", "niconico", "shorts"), default="youtube", help="媒体プリセット")
    p_sz.add_argument("--out-dir", required=True, help="出力先ディレクトリ")
    p_sz.add_argument("--timestamps", default=None, help="抽出時刻のカンマ区切り（秒、例: 5,30,60）")
    p_sz.add_argument("--samples", type=int, default=4, help="均等抽出するフレーム数（既定: 4）")
    p_sz.add_argument("--font", default=None, help="ラベル用 TTF/TTC フォントのパス")
    p_sz.add_argument("--json", action="store_true", help="結果を JSON で出力")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "ink":
            res = check_ink(args.video, args.ass, load_profile(args.profile))
            if args.json:
                print(json.dumps(res, ensure_ascii=False, indent=2))
            else:
                print(f"字幕 {len(res['frames'])} 件、エラー {len(res['errors'])} 件")
                for error in res["errors"]:
                    print("ERROR:", error)
            return 0 if res["passed"] else 1
        if args.command == "inspect":
            profile = load_profile(args.profile)
            exp_dur = args.expected_duration
            if exp_dur is None and args.konte:
                exp_dur = sum_konte_duration(args.konte)
            res = inspect_video(
                Path(args.video),
                profile=profile,
                expected_width=args.expected_width,
                expected_height=args.expected_height,
                expected_fps=args.expected_fps,
                expected_duration=exp_dur,
                duration_tol=args.duration_tol,
                require_audio=not args.no_audio,
                target_lufs=args.target_lufs,
                lufs_tol=args.lufs_tol,
                max_true_peak=args.max_true_peak,
                max_silence_sec=args.max_silence_sec,
                min_tail_silence_sec=args.min_tail_silence_sec,
                black_min_sec=args.black_min_sec,
                freeze_min_sec=args.freeze_min_sec,
                skip_video_scan=args.skip_video_scan,
            )
            if args.json:
                print(json.dumps(res, ensure_ascii=False, indent=2))
            else:
                v = res["video"]
                am = res["audio_metrics"]
                print(
                    f"動画: {v.get('width', '?')}x{v.get('height', '?')} {v.get('fps', '?')}fps "
                    f"尺={res['duration_sec']:.2f}s / 音声: LUFS={am.get('integrated_lufs', '—')} "
                    f"TP={am.get('true_peak_dbtp', '—')} dBTP"
                )
                print(f"エラー: {len(res['errors'])} 件 / 警告: {len(res['warnings'])} 件")
                for e in res["errors"]:
                    print("  ERROR:", e)
                for w in res["warnings"]:
                    print("  WARN:", w)
            return 0 if res["passed"] else 1

        ts_list = None
        if args.timestamps:
            ts_list = [float(x.strip()) for x in args.timestamps.split(",") if x.strip()]
        res = generate_safezone_overlays(
            Path(args.video),
            preset=args.preset,
            out_dir=Path(args.out_dir),
            timestamps=ts_list,
            samples=args.samples,
            font_path=args.font,
        )
        if args.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            for f in res["frames"]:
                print("saved", f["path"], f"t={f['timestamp_sec']:.2f}s")
        return 0
    except (OSError, ValueError, KeyError, TypeError, RuntimeError, yaml.YAMLError) as exc:
        if getattr(args, "json", False):
            print(json.dumps({"passed": False, "fatal": str(exc)}, ensure_ascii=False, indent=2))
        else:
            print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
