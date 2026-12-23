#!/usr/bin/env python3
"""段5 合成。assemble_program.py cuts.yaml --profile profile.yaml --out-dir build

total_duration: 3
cuts:
  - id: A
    start: 0
    duration: 3
    states: [a.png, b.png]
    switch: [{word: 最後}]
    voice: {parts: [最初、, {text: 最後, rate: 0.85}], gaps: [0.2]}
    sfx: [{file: click.wav, from: voice, offset: 0.1}]
    transition_out: {type: fade, duration: 0.3, reason: 終幕}

素材パスはカット表基準。start と total_duration は省略時に積算。
voice は文字列・配列でも可。subtitle: "" で字幕なし。文字カードは card: true。
switch とレポートの voice_start/end はカット先頭基準（秒）。
外部音声は wav_dir/<id>.wav、語同期は同名の .json（--words-json 形式）
または speech_timing.word_timestamps の ID → JSON パスを使う。
"""
from __future__ import annotations

import argparse
from functools import lru_cache
import io
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image
import yaml

import animalese
from animalese import SAMPLE_RATE as SR
from check_subtitles import ASS_FIELDS, load_profile, wrap_text
from check_video import parse_loudnorm_json


def ffmpeg_path():
    path = shutil.which("ffmpeg")
    if path:
        return path
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except (ImportError, RuntimeError) as exc:
        raise RuntimeError("ffmpeg がありません") from exc


def number(value):
    n = float(value)
    if not math.isfinite(n) or n < 0:
        raise ValueError(f"秒数が不正です: {value}")
    return n


def voice_parts(voice):
    if voice is None:
        return [], []
    if not isinstance(voice, dict):
        voice = {"parts": voice}
    raw = voice.get("parts", [])
    if isinstance(raw, str):
        raw = [raw]
    parts = []
    for part in raw:
        if isinstance(part, str):
            part = {"text": part}
        if not isinstance(part, dict) or not isinstance(part.get("text"), str):
            raise ValueError("voice.parts には文字列か text と rate を指定してください")
        parts.append((part["text"], float(part.get("rate", 1))))
    gaps = voice.get("gaps", voice.get("gap", 0))
    count = max(0, len(parts) - 1)
    if not isinstance(gaps, list):
        gaps = [gaps] * count
    if len(gaps) != count:
        raise ValueError("voice.gaps は部品数 − 1 件必要です")
    return parts, list(map(number, gaps))


def validate_cuts(data):
    cuts = data["cuts"] if isinstance(data, dict) else data
    if not isinstance(cuts, list) or not cuts:
        raise ValueError("cuts が空です")
    total = 0.
    ids = set()
    previous_text_transition = False
    plan = []
    for c in cuts:
        if not isinstance(c, dict):
            raise ValueError("cut はマッピングで指定してください")
        cid = str(c["id"])
        duration = number(c["duration"])
        if not duration or not cid or cid in ids:
            raise ValueError(f"{cid}: id または duration が不正です")
        ids.add(cid)
        if abs(number(c.get("start", total)) - total) > 1e-6:
            raise ValueError(f"{cid}: start が連続していません（期待 {total}）")
        states, switches = c["states"], c.get("switch", [])
        if not isinstance(states, list) or not isinstance(switches, list) or len(states) != len(switches) + 1:
            raise ValueError(f"{cid}: states と switch の数が合いません")
        parts, gaps = voice_parts(c.get("voice", []))
        text = "".join(p[0] for p in parts)
        for sw in switches:
            if isinstance(sw, dict) and (not sw.get("word") or sw["word"] not in text):
                raise ValueError(f"{cid}: switch の語がセリフにありません")
        sub = c.get("subtitle", text) or ""
        if not isinstance(sub, str):
            raise ValueError(f"{cid}: subtitle は文字列で指定してください")
        visual = c.get("visual") or {}
        bearing = bool(sub.strip() or c.get("card") or visual.get("type", "").endswith("card"))
        if previous_text_transition and bearing:
            raise ValueError(f"{cid}: 文字同士の境界は cut のみです")
        trans = c.get("transition_out", {"type": "cut"})
        if isinstance(trans, str):
            trans = {"type": trans}
        kind = trans["type"]
        if kind not in ("cut", "fade", "xfade"):
            raise ValueError(f"{cid}: transition_out が不正です")
        if kind != "cut":
            if not isinstance(trans.get("reason"), str) or not trans["reason"].strip():
                raise ValueError(f"{cid}: 遷移の reason が必要です")
            if not 0 < number(trans.get("duration", 0)) <= duration:
                raise ValueError(f"{cid}: 遷移の尺が不正です")
        previous_text_transition = bearing and kind != "cut"
        plan.append(dict(c, id=cid, start=total, duration=duration, parts=parts,
                         gaps=gaps, subtitle=sub, switch=switches, transition_out=trans))
        total += duration
    if kind == "xfade":
        raise ValueError("最後の xfade に次のカットがありません")
    if isinstance(data, dict) and abs(number(data.get("total_duration", total)) - total) > 1e-6:
        raise ValueError("total_duration と合計尺が一致しません")
    return plan, total


def ass_time(sec):
    h, remainder = divmod(round(sec * 100), 360000)
    m, cs = divmod(remainder, 6000)
    return f"{h}:{m:02}:{cs//100:02}.{cs%100:02}"


def subtitles(plan, w, h, profile):
    style = profile.get("subtitle_style", {})
    sh = profile.get("subtitle_hygiene", {})
    size = float(style.get("font_size", h * 60 / 1080))
    ml, mr = (int(style.get(k, w * .05)) for k in ("margin_l", "margin_r"))
    mv = int(style.get("margin_v", h * .08))
    font = style.get("font", "Noto Sans CJK JP")
    fg = style.get("primary", "&H00FFFFFF")
    bg = style.get("outline_color", "&H00000000")
    border = style.get("border_style", 1)
    edge = style.get("outline", size * .05)
    lines = [f"""[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: {ASS_FIELDS}
Style: Default,{font},{size},{fg},{fg},{bg},{bg},0,0,0,0,100,100,0,0,{border},{edge},0,2,{ml},{mr},{mv},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"""]
    for c in plan:
        if c["subtitle"]:
            text = c["subtitle"].replace("{", "｛").replace("}", "｝")
            width = min(w - ml - mr, sh.get("max_width_px", w))
            wrapped = wrap_text(text, size, width, sh.get("max_lines", 2))
            start, end = ass_time(c["start"]), ass_time(c["start"] + c["duration"])
            lines.append(f"Dialogue: 0,{start},{end},Default,,0,0,0,,{wrapped}")
    return "\n".join(lines) + "\n"


def run(cmd, **kwargs):
    proc = subprocess.run(cmd, capture_output=True, **kwargs)
    if proc.returncode:
        raise RuntimeError(proc.stderr.decode(errors="replace")[-1500:])
    return proc


def decode(ff, path):
    pcm = run([ff, "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR),
               "-f", "f32le", "-"]).stdout
    return np.frombuffer(pcm, dtype="<f4")


def cut_voice(ff, root, c, profile):
    voice = profile.get("voice", {})
    if voice.get("wav_dir"):
        wav = root / voice["wav_dir"] / (c["id"] + ".wav")
        if not c["parts"] and not wav.exists():
            return np.empty(0), {"chars": []}
        audio = decode(ff, wav)
        timing = profile.get("speech_timing", {})
        source = root / timing.get("word_timestamps", {}).get(c["id"], wav.with_suffix(".json"))
        meta = json.loads(source.read_text(encoding="utf-8")) if source.exists() else {"chars": []}
        if len(audio) > round(c["duration"] * SR):
            raise ValueError(f"{wav}: WAV がカットより長いです")
        return audio, meta
    pcm, result = animalese.render(c["parts"], c["gaps"], c["duration"], **voice.get("animalese", {}))
    return pcm / 32768., result


def rms_db(samples):
    rms = np.sqrt(np.mean(samples**2))
    return round(20 * math.log10(rms), 2) if rms else None


def mix_audio(ff, root, plan, total, profile):
    voice = np.zeros(round(total * SR), dtype="<f4")
    reports = []
    for c in plan:
        samples, meta = cut_voice(ff, root, c, profile)
        pos = round(c["start"] * SR)
        dest = voice[pos:pos + len(samples)]
        dest[:] = samples[:len(dest)]
        if any(isinstance(sw, dict) for sw in c["switch"]) and not meta["chars"]:
            raise ValueError(f"{c['id']}: 語同期には --words-json の時刻データが必要です")
        times = [animalese.word_time(meta, sw["word"]) if isinstance(sw, dict) else number(sw)
                 for sw in c["switch"]]
        bounds = [0, *times, c["duration"]]
        if any(not a < b for a, b in zip(bounds, bounds[1:])):
            raise ValueError(f"{c['id']}: switch はカット内の昇順にしてください")
        reports.append(dict(id=c["id"], start=c["start"], duration=c["duration"],
                            voice_start=meta["chars"][0]["t"] if meta["chars"] else (0 if len(samples) else None),
                            voice_end=len(samples)/SR if len(samples) else None,
                            switch=times, cps=round(len("".join(c["subtitle"].split()))/c["duration"], 2), sfx=[]))

    mix = voice.copy()
    for c, report in zip(plan, reports):
        effects = c.get("sfx") or []
        for effect in ([effects] if isinstance(effects, dict) else effects):
            if not isinstance(effect, dict):
                raise ValueError(f"{c['id']}: sfx は file, from, offset で指定してください")
            anchor = effect.get("from", "cut")
            if anchor not in ("cut", "voice") or (anchor == "voice" and report["voice_start"] is None):
                raise ValueError(f"{c['id']}: sfx.from が不正です")
            t = number(effect.get("offset", 0)) + (report["voice_start"] if anchor == "voice" else 0)
            pos = round((c["start"] + t) * SR)
            audio = decode(ff, root / effect["file"])[:max(0, len(mix) - pos)]
            if not len(audio) or t >= c["duration"]:
                raise ValueError(f"{c['id']}: 効果音が空または開始が範囲外です")
            span = slice(pos, pos + len(audio))
            mix[span] += audio
            report["sfx"].append(dict(file=effect["file"], start=t, duration=len(audio)/SR,
                                      sfx_dbfs=rms_db(audio), voice_dbfs=rms_db(voice[span])))
    return mix, reports


def encode_video(ff, tmp, root, plan, reports, w, h, fps):
    """静止画は同じ PNG を再送。遷移は送り側末尾で処理し、次の開始を動かさない。"""
    @lru_cache(maxsize=3)
    def picture(name):
        with Image.open(root / name) as src:
            return src.convert("RGB").resize((w, h), Image.Resampling.LANCZOS)

    def png(im):
        buf = io.BytesIO()
        im.save(buf, format="PNG", compress_level=1)
        return buf.getvalue()

    @lru_cache(maxsize=3)
    def still(name):
        return png(picture(name))

    cmd = [ff, "-v", "error", "-f", "image2pipe", "-framerate", str(fps), "-c:v", "png", "-i", "-"]
    if any(c["subtitle"] for c in plan):
        cmd += ["-vf", "ass=program.ass"]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "video.mp4"]
    with (tmp / "encode.log").open("w+") as log, subprocess.Popen(
            cmd, cwd=tmp, stdin=subprocess.PIPE, stderr=log) as proc:
        try:
            with proc.stdin:
                for i, (c, report) in enumerate(zip(plan, reports)):
                    trans = c["transition_out"]
                    end = round((c["start"] + c["duration"]) * fps)
                    count = 0
                    if trans["type"] != "cut":
                        count = max(1, round(float(trans["duration"]) * fps))
                        target = (picture(plan[i+1]["states"][0]) if trans["type"] == "xfade"
                                  else Image.new("RGB", (w, h)))
                    bounds = [round((c["start"] + t) * fps) for t in [0, *report["switch"]]] + [end]
                    for name, a, b in zip(c["states"], bounds, bounds[1:]):
                        if a == b:
                            raise ValueError(f"{c['id']}: 1フレーム未満の状態です")
                        for frame in range(a, b):
                            if frame < end - count:
                                proc.stdin.write(still(name))
                            else:
                                weight = (frame - end + count + 1) / count
                                proc.stdin.write(png(Image.blend(picture(name), target, weight)))
        except BrokenPipeError:
            pass
        if proc.wait():
            log.seek(0)
            raise RuntimeError(log.read()[-1500:])


def mux(ff, tmp, mix, vh):
    target = float(vh.get("target_lufs", -15))
    peak = float(vh.get("target_tp", -1.5))
    gain = 0.
    history = []
    for attempt in range(2):
        # オーバーサンプリングしてピークを抑え、AAC 変換後に再測定する。
        af = (f"volume={gain}dB,aresample=192000,alimiter=limit={10**((peak-.5)/20)}:"
              "attack=1:release=5:level=false:latency=true,aresample=48000")
        run([ff, "-v", "error", "-y", "-i", "video.mp4", "-f", "f32le", "-ar", str(SR),
             "-ac", "1", "-i", "-", "-af", af, "-c:v", "copy", "-c:a", "aac",
             "-b:a", "160k", "program.mp4"], cwd=tmp, input=mix.tobytes())
        proc = run([ff, "-hide_banner", "-i", "program.mp4", "-vn", "-af",
                    f"loudnorm=I={target}:TP={peak}:print_format=json", "-f", "null", "-"], cwd=tmp)
        values = parse_loudnorm_json(proc.stderr.decode(errors="replace"))
        if not values:
            raise RuntimeError("loudnorm の測定に失敗しました")
        level, tp = float(values["input_i"]), float(values["input_tp"])
        history.append(dict(gain_db=gain, integrated_lufs=level if math.isfinite(level) else None,
                            true_peak_dbtp=tp if math.isfinite(tp) else None))
        if not math.isfinite(level) or level >= float(vh.get("lufs_min", -18)):
            break
        gain = round(max(0, target - level), 2)
    return {**history[-1], "measurements": history}


def assemble(path, out, profile):
    ff = ffmpeg_path()
    path = Path(path).resolve()
    plan, total = validate_cuts(yaml.safe_load(path.read_text(encoding="utf-8")))
    vh = profile.get("video_hygiene", {})
    w, h = int(vh.get("expected_width", 1920)), int(vh.get("expected_height", 1080))
    fps = float(vh.get("expected_fps", 30))
    if not math.isfinite(fps) or min(w, h, fps) <= 0 or w % 2 or h % 2:
        raise ValueError("幅と高さは正の偶数、fps は正数が必要です")
    ass = subtitles(plan, w, h, profile)
    mix, reports = mix_audio(ff, path.parent, plan, total, profile)
    out = Path(out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out) as directory:
        tmp = Path(directory)
        (tmp / "program.ass").write_text(ass, encoding="utf-8")
        encode_video(ff, tmp, path.parent, plan, reports, w, h, fps)
        audio = mux(ff, tmp, mix, vh)
        report = dict(passed=True, duration=total, cuts=reports, audio=audio,
                      mp4=str(out / "program.mp4"), ass=str(out / "program.ass"))
        (tmp / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        for name in ("program.mp4", "program.ass", "report.json"):
            (tmp / name).replace(out / name)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cuts", type=Path)
    parser.add_argument("--profile")
    parser.add_argument("--out-dir", type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        report = assemble(args.cuts, args.out_dir or args.cuts.parent, load_profile(args.profile))
    except (OSError, ValueError, KeyError, TypeError, RuntimeError, yaml.YAMLError) as exc:
        code = 1 if isinstance(exc, ValueError) else 2
        if args.json:
            print(json.dumps({"passed": False, "errors": [str(exc)]}, ensure_ascii=False))
        else:
            print(f"ERROR: {exc}", file=sys.stderr)
        return code
    print(json.dumps(report, ensure_ascii=False, indent=2) if args.json else report["mp4"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
