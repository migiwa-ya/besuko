#!/usr/bin/env python3
"""アニマティック（動く紙芝居・Vコンテ）自動生成ツール（explainer-video 段5）。

紙コンテ（konte.md）の尺どおりに、仮画（または自動生成スレート）と仮音声（または
無音／カット境界クリック音）を並べて軽量ラフ MP4 を数秒で書き出す。
本制作の重いレンダリングや編集に入る前に、テンポ・間（0.3秒単位）・冒頭10秒の
立ち上がりを耳と目で体感確認するためのツール。

使い方:
  python3 make_animatic.py <konte.md...> --out animatic.mp4 \
    [--frames-dir frames/] [--audio-dir audio/] [--click] [--size 1280x720] [--fps 24] [--json]

終了コード:
  0: ラフ MP4 の生成完了
  2: 引数エラー・入力読取り失敗・ffmpeg 未検出または実行失敗
"""
from __future__ import annotations

import argparse
import array
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from typing import Any
import wave

from PIL import Image, ImageDraw, ImageFont

TOOL_VERSION = "1.0.0"

SAMPLE_RATE = 44100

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

VTYPE_COLORS: dict[str, tuple[int, int, int]] = {
    "実物": (38, 128, 92),
    "実物＋数値": (32, 118, 148),
    "入力画像": (60, 120, 165),
    "図解": (150, 102, 34),
    "記録画面": (110, 82, 145),
    "カード": (145, 68, 68),
    "タイトル": (88, 88, 120),
    "進行役のみ": (95, 110, 125),
}

RESAMPLE_LANCZOS = getattr(getattr(Image, "Resampling", Image), "LANCZOS")


def load_font(font_path: str | None, size: int) -> tuple[Any, str]:
    if font_path:
        return ImageFont.truetype(font_path, size), str(font_path)
    for cand in DEFAULT_FONT_CANDIDATES:
        if Path(cand).is_file():
            try:
                return ImageFont.truetype(cand, size), cand
            except OSError:
                continue
    return ImageFont.load_default(), "PIL:default"


def candidate_texts(serif: str) -> list[str]:
    parts = re.split(r"候補[123][:：]?", serif)
    texts: list[str] = []
    for p in parts[1:]:
        p = p.strip().strip("／").strip()
        quoted = re.findall(r"[「『](.*?)[」』]", p, re.S)
        texts.append("".join(quoted) if quoted else p)
    if not texts and serif.count("／") == 2:
        texts = [p.strip() for p in serif.split("／")]
    return texts


def first_candidate(serif: str) -> str:
    cands = candidate_texts(serif)
    return cands[0] if cands else serif


def parse_konte_files(paths: list[Path]) -> list[dict[str, Any]]:
    cuts: list[dict[str, Any]] = []
    t_cursor = 0.0
    for kp in paths:
        if not kp.is_file():
            raise FileNotFoundError(f"konte file not found: {kp}")
        with open(kp, encoding="utf-8") as fh:
            for raw_line in fh:
                line = raw_line.strip()
                if not line.startswith("|"):
                    continue
                cells = [c.strip() for c in line.strip("|").split("|")]
                if not cells or not re.fullmatch(r"([A-Z]+-?\d+|\d+)", cells[0]) or len(cells) < 9:
                    continue
                cid, dur_s, vtype, visual, serif, ma_s, ids, ptype, aim = cells[:9]
                try:
                    dur = float(dur_s)
                except ValueError as exc:
                    raise ValueError(f"{kp.name} cut {cid}: invalid duration {dur_s!r}") from exc
                if dur <= 0:
                    raise ValueError(f"{kp.name} cut {cid}: duration must be > 0 (got {dur})")
                try:
                    ma = float(ma_s)
                except ValueError:
                    ma = 0.0
                cuts.append({
                    "source": kp.name,
                    "id": cid,
                    "duration": dur,
                    "start": round(t_cursor, 3),
                    "end": round(t_cursor + dur, 3),
                    "vtype": vtype,
                    "visual": visual,
                    "serif": first_candidate(serif),
                    "pause": ma,
                    "ids": ids,
                    "ptype": ptype,
                    "aim": aim,
                })
                t_cursor += dur
    if not cuts:
        raise ValueError("no konte rows parsed from input files")
    return cuts


def load_manifest_map(frames_dir: Path | None) -> dict[str, Path]:
    mapping: dict[str, Path] = {}
    if not frames_dir:
        return mapping
    mpath = frames_dir / "manifest.json"
    if mpath.is_file():
        data = json.loads(mpath.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            for cid, states in data.items():
                if isinstance(states, list) and states and isinstance(states[0], dict) and states[0].get("image"):
                    cand = frames_dir / states[0]["image"]
                    if cand.is_file():
                        mapping[str(cid)] = cand
    return mapping


def resolve_frame_path(cid: str, frames_dir: Path | None, manifest_map: dict[str, Path]) -> Path | None:
    if not frames_dir:
        return None
    if cid in manifest_map:
        return manifest_map[cid]
    for stem in (cid, f"cut_{cid}", f"cut-{cid}"):
        for ext in (".png", ".jpg", ".jpeg", ".webp"):
            cand = frames_dir / f"{stem}{ext}"
            if cand.is_file():
                return cand
    return None


def resolve_audio_path(cid: str, audio_dir: Path | None) -> Path | None:
    if not audio_dir:
        return None
    for stem in (cid, f"cut_{cid}", f"cut-{cid}"):
        for ext in (".wav", ".mp3", ".m4a", ".ogg", ".flac"):
            cand = audio_dir / f"{stem}{ext}"
            if cand.is_file():
                return cand
    return None


def wrap_text(text: str, max_chars: int, max_lines: int) -> list[str]:
    cleaned = re.sub(r"\s+", " ", text or "").strip()
    if not cleaned:
        return []
    lines: list[str] = []
    cur = ""
    for ch in cleaned:
        cur += ch
        if len(cur) >= max_chars:
            lines.append(cur)
            cur = ""
            if len(lines) >= max_lines:
                break
    if cur and len(lines) < max_lines:
        lines.append(cur)
    elif cur and lines:
        lines[-1] = lines[-1][:-1] + "…"
    return lines


def render_cut_image(
    cut: dict[str, Any],
    size: tuple[int, int],
    frame_path: Path | None,
    font_path: str | None,
) -> Image.Image:
    w, h = size
    canvas = Image.new("RGB", (w, h), (22, 25, 32))
    draw = ImageDraw.Draw(canvas)

    top_h = max(44, int(h * 0.09))
    bot_h = max(84, int(h * 0.20))
    mid_top = top_h
    mid_h = max(1, h - top_h - bot_h)

    font_header, _ = load_font(font_path, max(16, int(h * 0.032)))
    font_body, _ = load_font(font_path, max(18, int(h * 0.038)))
    font_sub, _ = load_font(font_path, max(18, int(h * 0.036)))

    if frame_path is not None:
        with Image.open(frame_path) as raw:
            im = raw.convert("RGB")
            scale = min(w / im.width, mid_h / im.height)
            nw, nh = max(1, int(im.width * scale)), max(1, int(im.height * scale))
            resized = im.resize((nw, nh), RESAMPLE_LANCZOS)
            canvas.paste(resized, ((w - nw) // 2, mid_top + (mid_h - nh) // 2))
    else:
        # Clean visual slate with direction text
        pad = int(w * 0.06)
        draw.rectangle((pad, mid_top + 16, w - pad, mid_top + mid_h - 16), fill=(32, 37, 48), outline=(72, 82, 102), width=2)
        vis_lines = wrap_text(f"[仮スレート] {cut['visual']}", max_chars=28, max_lines=5)
        line_h = max(24, int(h * 0.055))
        start_y = mid_top + max(28, (mid_h - len(vis_lines) * line_h) // 2)
        for i, ln in enumerate(vis_lines):
            draw.text((pad + 24, start_y + i * line_h), ln, font=font_body, fill=(232, 238, 248))

    # Top header bar
    bar_rgb = VTYPE_COLORS.get(cut["vtype"], (70, 78, 96))
    draw.rectangle((0, 0, w, top_h), fill=bar_rgb)
    header_txt = (
        f"#{cut['id']}  [{cut['vtype']}]  {cut['duration']:.1f}s "
        f"({cut['start']:.1f}s-{cut['end']:.1f}s)  役目:{cut['aim']}"
    )
    draw.text((16, max(6, (top_h - int(h * 0.036)) // 2)), header_txt, font=font_header, fill=(255, 255, 255))

    # Pause badge
    if cut["pause"] > 0:
        badge_w = max(140, int(w * 0.16))
        badge_h = max(34, int(h * 0.06))
        bx0 = w - badge_w - 16
        by0 = top_h + 12
        draw.rectangle((bx0, by0, bx0 + badge_w, by0 + badge_h), fill=(215, 130, 30), outline=(255, 230, 170), width=2)
        draw.text((bx0 + 12, by0 + 6), f"間 {cut['pause']:.1f}s", font=font_header, fill=(20, 20, 20))

    # Bottom subtitle bar
    draw.rectangle((0, h - bot_h, w, h), fill=(12, 14, 18))
    draw.line((0, h - bot_h, w, h - bot_h), fill=(90, 98, 118), width=2)
    serif = cut["serif"]
    sub_display = "（無言）" if serif in ("—", "-", "") else serif
    sub_lines = wrap_text(sub_display, max_chars=32, max_lines=3)
    sub_lh = max(22, int(h * 0.048))
    sy0 = h - bot_h + max(10, (bot_h - len(sub_lines) * sub_lh) // 2)
    for i, ln in enumerate(sub_lines):
        draw.text((20, sy0 + i * sub_lh), ln, font=font_sub, fill=(255, 252, 235))

    return canvas


def decode_audio_pcm(audio_path: Path, target_samples: int) -> array.array:
    proc = subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(audio_path),
            "-ar",
            str(SAMPLE_RATE),
            "-ac",
            "1",
            "-f",
            "s16le",
            "-",
        ],
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"failed to decode audio {audio_path}: {proc.stderr.decode('utf-8', 'replace')}")
    samples = array.array("h")
    samples.frombytes(proc.stdout)
    if len(samples) > target_samples:
        del samples[target_samples:]
    elif len(samples) < target_samples:
        samples.extend([0] * (target_samples - len(samples)))
    return samples


def build_click_or_silence(target_samples: int, *, click: bool, freq_hz: float) -> array.array:
    buf = array.array("h", [0] * target_samples)
    if not click or target_samples <= 0:
        return buf
    beep_len = min(target_samples, int(SAMPLE_RATE * 0.035))
    amp = 7000.0
    for i in range(beep_len):
        env = 1.0 - (i / beep_len)
        buf[i] = int(amp * env * math.sin(2.0 * math.pi * freq_hz * i / SAMPLE_RATE))
    return buf


def build_animatic(
    konte_paths: list[Path],
    out_path: Path,
    *,
    frames_dir: Path | None = None,
    audio_dir: Path | None = None,
    size: tuple[int, int] = (1280, 720),
    fps: int = 24,
    click: bool = False,
    font_path: str | None = None,
) -> dict[str, Any]:
    if not shutil.which("ffmpeg"):
        raise RuntimeError("ffmpeg not found in PATH")
    if size[0] <= 0 or size[1] <= 0 or size[0] % 2 != 0 or size[1] % 2 != 0:
        raise ValueError("size must have positive even width and height (e.g. 1280x720)")
    if fps <= 0:
        raise ValueError("fps must be > 0")

    cuts = parse_konte_files(konte_paths)
    manifest_map = load_manifest_map(frames_dir)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    timeline: list[dict[str, Any]] = []
    total_duration = round(sum(c["duration"] for c in cuts), 3)

    with tempfile.TemporaryDirectory() as tmpdir:
        tdir = Path(tmpdir)
        concat_lines: list[str] = []
        wav_path = tdir / "animatic_audio.wav"
        all_pcm = array.array("h")

        last_png: Path | None = None
        for idx, cut in enumerate(cuts, 1):
            fpath = resolve_frame_path(cut["id"], frames_dir, manifest_map)
            apath = resolve_audio_path(cut["id"], audio_dir)

            img = render_cut_image(cut, size, fpath, font_path)
            png_path = tdir / f"cut_{idx:04d}.png"
            img.save(png_path)
            last_png = png_path
            escaped_png = png_path.as_posix().replace("'", r"'\''")
            concat_lines.append(f"file '{escaped_png}'")
            concat_lines.append(f"duration {cut['duration']:.3f}")

            target_samples = max(1, int(round(cut["duration"] * SAMPLE_RATE)))
            if apath is not None:
                seg_pcm = decode_audio_pcm(apath, target_samples)
            else:
                freq = 1046.5 if (cut["aim"].startswith("笑い") or cut["aim"].startswith("答え")) else 784.0
                seg_pcm = build_click_or_silence(target_samples, click=click, freq_hz=freq)
            all_pcm.extend(seg_pcm)

            timeline.append({
                "id": cut["id"],
                "start": cut["start"],
                "end": cut["end"],
                "duration": cut["duration"],
                "vtype": cut["vtype"],
                "aim": cut["aim"],
                "frame_source": str(fpath) if fpath else "slate",
                "audio_source": str(apath) if apath else ("click" if click else "silence"),
            })

        if last_png is not None:
            escaped_last = last_png.as_posix().replace("'", r"'\''")
            concat_lines.append(f"file '{escaped_last}'")

        list_path = tdir / "concat.txt"
        list_path.write_text("\n".join(concat_lines) + "\n", encoding="utf-8")

        with wave.open(str(wav_path), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(SAMPLE_RATE)
            wf.writeframes(all_pcm.tobytes())

        proc = subprocess.run(
            [
                "ffmpeg",
                "-hide_banner",
                "-loglevel",
                "error",
                "-y",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                str(list_path),
                "-i",
                str(wav_path),
                "-fps_mode",
                "cfr",
                "-r",
                str(fps),
                "-c:v",
                "mpeg4",
                "-q:v",
                "5",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                "-b:a",
                "128k",
                "-t",
                f"{total_duration:.3f}",
                str(out_path),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"ffmpeg animatic encode failed: {proc.stderr.strip()}")

    return {
        "tool_version": TOOL_VERSION,
        "output": str(out_path.resolve()),
        "cuts": len(cuts),
        "total_duration_sec": total_duration,
        "size": list(size),
        "fps": fps,
        "timeline": timeline,
    }


def parse_size(val: str) -> tuple[int, int]:
    m = re.fullmatch(r"(\d+)[xX](\d+)", val.strip())
    if not m:
        raise ValueError(f"invalid --size {val!r} (expected WxH, e.g. 1280x720)")
    return int(m.group(1)), int(m.group(2))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="段5 アニマティック（動く紙芝居 MP4）生成ツール")
    parser.add_argument("konte", nargs="+", help="紙コンテ Markdown ファイル（時系列順）")
    parser.add_argument("--out", required=True, help="出力 MP4 パス")
    parser.add_argument("--frames-dir", default=None, help="仮フレーム画像ディレクトリ（任意・manifest.json 対応）")
    parser.add_argument("--audio-dir", default=None, help="仮音声ディレクトリ（任意・<カットID>.wav 等）")
    parser.add_argument("--click", action="store_true", help="音声のないカット先頭にリズム確認用クリック音を入れる")
    parser.add_argument("--size", default="1280x720", help="出力解像度 WxH（既定: 1280x720）")
    parser.add_argument("--fps", type=int, default=24, help="出力 FPS（既定: 24）")
    parser.add_argument("--font", default=None, help="テキスト描画フォントパス（任意）")
    parser.add_argument("--json", action="store_true", help="結果を JSON で出力")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        size = parse_size(args.size)
        result = build_animatic(
            [Path(p) for p in args.konte],
            Path(args.out),
            frames_dir=Path(args.frames_dir) if args.frames_dir else None,
            audio_dir=Path(args.audio_dir) if args.audio_dir else None,
            size=size,
            fps=args.fps,
            click=args.click,
            font_path=args.font,
        )
    except (OSError, ValueError, RuntimeError, json.JSONDecodeError) as exc:
        if args.json:
            print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2))
        else:
            print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(
            f"saved {result['output']} ({result['cuts']} cuts, "
            f"{result['total_duration_sec']:.1f}s, {result['size'][0]}x{result['size'][1]}@{result['fps']}fps)"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
