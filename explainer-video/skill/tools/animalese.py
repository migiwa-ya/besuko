#!/usr/bin/env python3
"""決定的な 48 kHz mono 音声。--words-json は WAV 先頭基準の duration と chars。
各 i は句読点も数えた元の文字位置。発音しない文字は chars に含めない。
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys
import wave

import numpy as np
import yaml

from check_subtitles import load_profile

SAMPLE_RATE = 48000


def word_time(result, word):
    """最初の一致の時刻を返す。句読点をまたぐ検索では元の位置を照合する。"""
    chars = result["chars"]
    by_index = {r["i"]: r["ch"] for r in chars}
    for row in chars:
        if word and row["ch"] == word[0]:
            start = row["i"]
            if all(by_index.get(start + j) == ch for j, ch in enumerate(word)
                   if not ch.isspace() and ch not in "、。！？"):
                return row["t"]
    raise ValueError(f"語がありません: {word}")


def render(parts, gaps, max_duration=None, *, base=540, blip_len=0.062,
           interval=0.078, space_pause=0.05, comma_pause=0.09,
           period_pause=0.16, lead_in=0.15):
    """部品ごとに速度を変え、明示した間と先頭の余白を確保して発音を圧縮する。"""
    if min(base, blip_len, interval) <= 0 or min(lead_in, space_pause, comma_pause, period_pause, *gaps) < 0:
        raise ValueError("音声設定が範囲外です")
    events = []
    elapsed = 0.0
    fixed = lead_in
    index = 0
    for n, (text, rate) in enumerate(parts):
        if not rate > 0:
            raise ValueError("rate must be positive")
        if n:
            fixed += gaps[n-1]
        begin = len(events)
        for ch in text:
            if ch.isspace():
                elapsed += space_pause / rate
            elif ch == "、":
                elapsed += comma_pause / rate
            elif ch in "。！？":
                elapsed += period_pause / rate
            else:
                events.append((index, ch, fixed, elapsed))
                elapsed += interval / rate
            index += 1
        if len(events) > begin and n + 1 < len(parts):
            elapsed = max(elapsed, events[-1][3] + blip_len)
    if not events:
        return np.zeros(0, dtype="<i2"), {"duration": 0, "chars": []}
    natural = events[-1][3] + blip_len
    scale = 1 if max_duration is None else min(1, (max_duration - fixed) / natural)
    length = round(blip_len * scale * SAMPLE_RATE)
    if length < 2:
        raise ValueError("声の尺が不足しています")
    samples = np.zeros(round((fixed + natural * scale) * SAMPLE_RATE))
    x = np.arange(length)
    attack = min(round(.008 * SAMPLE_RATE), length // 2)
    env = np.where(x < attack, x / attack, np.exp(-5 * (x - attack) / (length - attack)))
    chars = []
    ending = {"？": 3, "。": -2}.get(parts[-1][0].strip()[-1:], 0)
    for i, ch, pause, t in events:
        start = round((pause + t * scale) * SAMPLE_RATE)
        chars.append({"i": i, "ch": ch, "t": start / SAMPLE_RATE})
        h = ord(ch) * 2654435761 % 2**32
        offset = h % 9 - 4 + (ending if i == events[-1][0] else 0)
        phase = 2 * math.pi * base * 2**(offset / 12) * x / SAMPLE_RATE
        peak = .55 * (.9 + .01 * ((h >> 8) % 11))
        tone = peak * env * (np.sin(phase) + .4 * np.sin(2 * phase))
        dest = samples[start:start + length]
        dest += tone[:len(dest)]
    pcm = np.clip(np.rint(samples * 32767), -32768, 32767).astype("<i2")
    return pcm, {"duration": len(pcm) / SAMPLE_RATE, "chars": chars}


def synth(text, out_path, max_duration=None, rate=1.0, **settings):
    pcm, result = render([(text, rate)], [], max_duration, **settings)
    with wave.open(str(out_path), "wb") as wav:
        wav.setparams((1, 2, SAMPLE_RATE, 0, "NONE", ""))
        wav.writeframes(pcm.tobytes())
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text")
    parser.add_argument("out")
    parser.add_argument("--max-duration", type=float)
    parser.add_argument("--rate", type=float, default=1.0)
    parser.add_argument("--profile")
    parser.add_argument("--words-json", type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        settings = load_profile(args.profile).get("voice", {}).get("animalese", {})
        result = synth(args.text, args.out, args.max_duration, args.rate, **settings)
        data = json.dumps(result, ensure_ascii=False, indent=2)
        if args.words_json:
            args.words_json.write_text(data + "\n", encoding="utf-8")
        print(data if args.json else result["duration"])
        return 0
    except (OSError, TypeError, ValueError, yaml.YAMLError) as exc:
        if args.json:
            print(json.dumps({"passed": False, "fatal": str(exc)}, ensure_ascii=False))
        else:
            print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
