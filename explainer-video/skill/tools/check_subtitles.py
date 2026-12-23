#!/usr/bin/env python3
"""字幕ファイル（SRT / ASS）の衛生検査ツール（explainer-video 段5）。

タイムスタンプ逆転・空字幕・重複・内部管理番号（F-/K-）混入・禁止語混入などの
機械故障をエラーとして検出し、表示時間・行数・文字量・読み速度（CPS）の異常を
警告として報告する。

使い方:
  python3 check_subtitles.py <subtitles.srt|ass> [--ng-list ng_list.md] [--profile program_profile.yaml] [--json]

終了コード:
  0: エラー 0 件
  1: エラーあり（タイムスタンプ故障・空字幕・重複・内部ID/禁止語混入）
  2: 引数エラー・入力読取り失敗・字幕形式の解釈不能
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys
import unicodedata
from typing import Any

import yaml

TOOL_VERSION = "1.0.0"

SRT_TIME_RE = re.compile(
    r"^\s*(\d{1,2}):(\d{2}):(\d{2})[,.](\d{3})\s*-->\s*(\d{1,2}):(\d{2}):(\d{2})[,.](\d{3})"
)
ASS_TIME_RE = re.compile(r"^\s*(\d+):(\d{2}):(\d{2})\.(\d{2,3})\s*$")
INTERNAL_ID_RE = re.compile(r"(?<![A-Za-z0-9])[FK]-\d+[a-z]?(?![A-Za-z0-9])")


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


def load_ng_list(path: str | Path | None) -> tuple[set[str], set[str]]:
    ng_chars: set[str] = set()
    ng_words: set[str] = set()
    if not path:
        return ng_chars, ng_words
    with open(path, encoding="utf-8") as fh:
        for raw_line in fh:
            line = raw_line.strip()
            if line.startswith("文字（エラー）"):
                for tok in re.split(r"[:：\s]+", line)[1:]:
                    ng_chars.update(tok)
            elif line.startswith("語（エラー）"):
                parts = re.split(r"[:：]", line, maxsplit=1)
                body = parts[1] if len(parts) > 1 else ""
                for tok in re.split(r"／", body):
                    tok = tok.strip()
                    if tok:
                        ng_words.add(tok)
    return ng_chars, ng_words


def _hms_to_sec(h: str, m: str, s: str, ms: str) -> float:
    frac = int(ms) / (1000.0 if len(ms) == 3 else 100.0)
    return int(h) * 3600 + int(m) * 60 + int(s) + frac


def parse_srt(raw: str) -> list[dict[str, Any]]:
    text = raw.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    blocks = re.split(r"\n{2,}", text.strip())
    cues: list[dict[str, Any]] = []
    for idx, block in enumerate(blocks, 1):
        lines = [ln for ln in block.split("\n") if ln.strip() != ""]
        if not lines:
            continue
        time_idx = None
        m = None
        for i, ln in enumerate(lines[:2]):
            m = SRT_TIME_RE.match(ln)
            if m:
                time_idx = i
                break
        if time_idx is None or m is None:
            raise ValueError(f"SRT block {idx}: missing or malformed timestamp line")
        cue_id = lines[0].strip() if time_idx == 1 else str(idx)
        start = _hms_to_sec(m.group(1), m.group(2), m.group(3), m.group(4))
        end = _hms_to_sec(m.group(5), m.group(6), m.group(7), m.group(8))
        raw_lines = lines[time_idx + 1 :]
        clean_lines = [re.sub(r"<[^>]+>", "", ln).strip() for ln in raw_lines]
        clean_lines = [ln for ln in clean_lines if ln]
        cues.append({
            "id": cue_id,
            "start": round(start, 3),
            "end": round(end, 3),
            "style": "default",
            "lines": clean_lines,
            "text": "\n".join(clean_lines),
        })
    if not cues:
        raise ValueError("no cues found in SRT file")
    return cues


def _parse_ass_time(val: str) -> float:
    m = ASS_TIME_RE.match(val)
    if not m:
        raise ValueError(f"invalid ASS timestamp: {val!r}")
    return _hms_to_sec(m.group(1), m.group(2), m.group(3), m.group(4))


def parse_ass(raw: str) -> list[dict[str, Any]]:
    text = raw.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    in_events = False
    fields: list[str] = []
    cues: list[dict[str, Any]] = []
    dlg_num = 0
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("[") and s.endswith("]"):
            in_events = s.lower() == "[events]"
            continue
        if not in_events or not s or s.startswith(";"):
            continue
        if s.lower().startswith("format:"):
            fields = [f.strip().lower() for f in s.split(":", 1)[1].split(",")]
            continue
        if s.lower().startswith("dialogue:"):
            if not fields:
                fields = ["layer", "start", "end", "style", "name", "marginl", "marginr", "marginv", "effect", "text"]
            body = s.split(":", 1)[1].lstrip()
            parts = body.split(",", len(fields) - 1)
            if len(parts) < len(fields):
                raise ValueError(f"malformed ASS Dialogue line: {s[:80]}")
            row = {fields[i]: parts[i].strip() for i in range(len(fields))}
            dlg_num += 1
            start = _parse_ass_time(row["start"])
            end = _parse_ass_time(row["end"])
            raw_text = re.sub(r"\{[^}]*\}", "", row.get("text", ""))
            raw_text = raw_text.replace("\\N", "\n").replace("\\n", "\n").replace("\\h", " ")
            clean_lines = [ln.strip() for ln in raw_text.split("\n") if ln.strip()]
            cues.append({
                "id": f"D{dlg_num}",
                "source": s,
                "margins": {k: int(row.get(k) or 0) for k in ("marginl", "marginr", "marginv")},
                "start": round(start, 3),
                "end": round(end, 3),
                "style": row.get("style", "Default") or "Default",
                "lines": clean_lines,
                "text": "\n".join(clean_lines),
            })
    if not cues:
        raise ValueError("no Dialogue entries found in ASS file")
    return cues


ASS_FIELDS = ("Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,"
              "BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,"
              "Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding")


def ass_styles(raw):
    def resolution(axis, default):
        m = re.search(rf"(?im)^\s*PlayRes{axis}:\s*(\d+)", raw)
        if m and int(m[1]) == 0:
            raise ValueError(f"PlayRes{axis} が 0 です")
        return int(m[1]) if m else default

    styles = {}
    active = False
    fields = ASS_FIELDS.lower().split(",")
    for line in raw.splitlines():
        line = line.strip()
        if line.startswith("["):
            active = line.lower() == "[v4+ styles]"
        if not active:
            continue
        key, _, data = line.partition(":")
        values = [v.strip() for v in data.split(",")]
        if key.lower() == "format":
            fields = [v.lower() for v in values]
        elif key.lower() == "style":
            row = dict(zip(fields, values))
            styles[row["name"]] = row
    return resolution("X", 1920), resolution("Y", 1080), styles


def ass_rgb(val):
    val = val.upper().rstrip("&")
    color = int(val[2:], 16) if val.startswith("&H") else int(val)
    return tuple((color >> shift) & 255 for shift in (0, 8, 16))


def luminance(rgb):
    def linear(c):
        c /= 255
        return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    return sum(k * linear(c) for k, c in zip((.2126, .7152, .0722), rgb))


def style_errors(styles, height, sh):
    errors = []
    for name, style in styles.items():
        size = float(style["fontsize"])
        box = int(style.get("borderstyle", 1)) == 3
        limit = sh.get("box_ratio_max", .12) if box else sh.get("outline_ratio_max", .06)
        if size * 1080 / height < sh.get("font_min", 40):
            errors.append(f"S6 {name}: Fontsize が小さすぎます（{size:g}px）")
        if float(style.get("outline", 0)) > size * limit:
            errors.append(f"S6 {name}: Outline/Fontsize が {limit} を超えています")
        fg = luminance(ass_rgb(style["primarycolour"]))
        bg = luminance(ass_rgb(style["outlinecolour"]))
        if abs(fg - bg) < sh.get("luminance_diff_min", .7):
            errors.append(f"S6 {name}: 文字と縁の輝度差が不足しています（{abs(fg-bg):.3f}）")
        if max(fg, bg) < sh.get("dark_max", .3):
            errors.append(f"S6 {name}: 文字と縁が両方暗色です")
    return errors


def line_width(text, size):
    return sum(size * (.5 if unicodedata.east_asian_width(ch) in ("Na", "H", "N") else 1)
               for ch in text)


def wrap_text(text, font_size, width, max_lines=2):
    limit = width * .95
    lines = []
    for line in text.replace(r"\N", "\n").splitlines():
        while line_width(line, font_size) > limit:
            used = split = 0
            for i, ch in enumerate(line):
                used += line_width(ch, font_size)
                if used > limit:
                    break
                if ch in "、。！？,!? ":
                    split = i + 1
            if not i:
                raise ValueError("字幕帯が1文字より狭いです")
            # 句読点分割で残りの行に収まらなくなる場合は幅いっぱい使う。
            if not split or line_width(line[split:], font_size) > limit * (max_lines - len(lines) - 1):
                split = i
            lines.append(line[:split])
            line = line[split:]
        lines.append(line)
    if len(lines) > max_lines:
        raise ValueError(f"字幕の行数超過: {len(lines)} > {max_lines}")
    return r"\N".join(lines)


def check_subtitles(
    path: Path,
    *,
    profile: dict[str, Any] | None = None,
    ng_list_path: str | Path | None = None,
    max_cps: float | None = None,
    min_duration_sec: float | None = None,
    max_duration_sec: float | None = None,
    max_lines: int | None = None,
    max_chars_per_line: int | None = None,
    strict_overlap: bool = False,
) -> dict[str, Any]:
    if not path.is_file():
        raise FileNotFoundError(f"subtitle file not found: {path}")
    raw = path.read_text(encoding="utf-8")
    ext = path.suffix.lower()
    if ext in (".ass", ".ssa"):
        fmt = "ass"
        cues = parse_ass(raw)
    elif ext == ".srt":
        fmt = "srt"
        cues = parse_srt(raw)
    else:
        raise ValueError(f"unsupported subtitle extension '{ext}' (use .srt or .ass)")

    sh = (profile or {}).get("subtitle_hygiene") or {}
    lim_cps = float(max_cps if max_cps is not None else sh.get("max_cps", 10.0))
    lim_min_dur = float(min_duration_sec if min_duration_sec is not None else sh.get("min_duration_sec", 0.5))
    lim_max_dur = float(max_duration_sec if max_duration_sec is not None else sh.get("max_duration_sec", 10.0))
    lim_lines = int(max_lines if max_lines is not None else sh.get("max_lines", 2))
    lim_line_chars = int(max_chars_per_line if max_chars_per_line is not None else sh.get("max_chars_per_line", 24))

    ng_chars, ng_words = load_ng_list(ng_list_path)

    errors: list[str] = []
    warnings: list[str] = []
    width, height, styles = ass_styles(raw) if fmt == "ass" else (1920, 1080, {})
    errors.extend(style_errors(styles, height, sh))
    peak_cps = 0.0

    for cue in cues:
        cid = cue["id"]
        dur = round(cue["end"] - cue["start"], 3)
        if dur <= 0:
            errors.append(f"S1 {cid}: 終了時刻が開始時刻以下です（{cue['start']:.3f}s -> {cue['end']:.3f}s）")
        visible = "".join(cue["lines"])
        if not visible:
            errors.append(f"S2 {cid}: 字幕テキストが空です")
            continue

        # Internal management ID leak (M24 equivalent)
        m_id = INTERNAL_ID_RE.search(cue["text"])
        if m_id:
            errors.append(f"S4 {cid}: 内部管理番号「{m_id.group(0)}」が字幕に混入しています")

        # NG chars / words (M5 equivalent)
        for ch in ng_chars:
            if ch in cue["text"]:
                errors.append(f"S5 {cid}: 禁止文字「{ch}」が字幕に含まれています")
        for w in ng_words:
            if w in cue["text"]:
                errors.append(f"S5 {cid}: 禁止語「{w}」が字幕に含まれています")

        if dur > 0:
            if dur < lim_min_dur:
                warnings.append(f"SW1 {cid}: 表示時間が短すぎます（{dur:.2f}秒 < {lim_min_dur:.2f}秒）")
            if dur > lim_max_dur:
                warnings.append(f"SW2 {cid}: 表示時間が長すぎます（{dur:.2f}秒 > {lim_max_dur:.2f}秒）")
            char_len = len(re.sub(r"\s+", "", visible))
            cps = char_len / dur
            if cps > peak_cps:
                peak_cps = cps
            if cps > lim_cps:
                warnings.append(f"SW3 {cid}: 読み速度が速すぎます（{cps:.1f} 字/秒 > {lim_cps:.1f} 字/秒、{char_len}字/{dur:.2f}秒）")

        if len(cue["lines"]) > lim_lines:
            warnings.append(f"SW4 {cid}: 行数が多すぎます（{len(cue['lines'])}行 > {lim_lines}行）")
        style = styles.get(cue["style"], {})
        size = float(style.get("fontsize", 1)) * float(style.get("scalex", 100)) / 100
        margins = cue.get("margins", {})
        available = width - sum(float(margins.get(k) or style.get(k, 0)) for k in ("marginl", "marginr"))
        limit = available if style and max_chars_per_line is None else lim_line_chars * size
        limit = .95 * min(limit, float(sh.get("max_width_px", limit)))
        for ln in cue["lines"]:
            if line_width(ln, size) > limit:
                warnings.append(f"SW4 {cid}: 1行の推定幅が上限を超えています（{ln[:16]}…）")
                break

    # Overlap check (S3)
    groups: dict[str, list[dict[str, Any]]] = {}
    for cue in cues:
        gkey = "*" if (fmt == "srt" or strict_overlap) else cue["style"]
        groups.setdefault(gkey, []).append(cue)

    for gkey, gcues in groups.items():
        ordered = sorted(gcues, key=lambda c: (c["start"], c["end"]))
        for i in range(1, len(ordered)):
            prev, curr = ordered[i - 1], ordered[i]
            if curr["start"] < prev["end"] - 1e-3:
                style_note = f" [style={gkey}]" if gkey != "*" else ""
                errors.append(
                    f"S3 {prev['id']}/{curr['id']}{style_note}: 字幕時刻が重複しています "
                    f"({prev['start']:.3f}〜{prev['end']:.3f}s と {curr['start']:.3f}〜{curr['end']:.3f}s)"
                )

            # S7：英数字の名前が、2つの字幕に割れている（続けて表示される場合だけ）
            tail, head = "".join(prev["lines"])[-1:], "".join(curr["lines"])[:1]
            if curr["start"] - prev["end"] < 0.1 and re.fullmatch(r"[A-Za-z0-9]{2}", tail + head):
                errors.append(f"S7 {prev['id']}/{curr['id']}: 英数字の語が2つの字幕に割れています（…{''.join(prev['lines'])[-8:]}｜{''.join(curr['lines'])[:8]}…）")

    return {
        "tool_version": TOOL_VERSION,
        "path": str(path),
        "format": fmt,
        "passed": len(errors) == 0,
        "cue_count": len(cues),
        "peak_cps": round(peak_cps, 2),
        "errors": errors,
        "warnings": warnings,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="字幕ファイル（SRT / ASS）の衛生検査（explainer-video 段5）")
    parser.add_argument("subtitle", help="検査対象の字幕ファイル（.srt または .ass）")
    parser.add_argument("--ng-list", default=None, help="禁止文字・禁止語ファイル（ng_list.md）")
    parser.add_argument("--profile", default=None, help="番組プロファイル（program_profile.yaml）")
    parser.add_argument("--max-cps", type=float, default=None, help="読み速度の警告上限（字/秒、既定: 10.0）")
    parser.add_argument("--min-duration", type=float, default=None, help="最小表示時間の警告下限（秒、既定: 0.5）")
    parser.add_argument("--max-duration", type=float, default=None, help="最大表示時間の警告上限（秒、既定: 10.0）")
    parser.add_argument("--max-lines", type=int, default=None, help="1字幕の最大行数（既定: 2）")
    parser.add_argument("--max-chars-per-line", type=int, default=None, help="1行の幅（全角換算）（既定: 24）")
    parser.add_argument("--strict-overlap", action="store_true", help="ASS でも別スタイル間の時刻重複をエラーにする")
    parser.add_argument("--json", action="store_true", help="結果を JSON で出力")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        profile = load_profile(args.profile)
        result = check_subtitles(
            Path(args.subtitle),
            profile=profile,
            ng_list_path=args.ng_list,
            max_cps=args.max_cps,
            min_duration_sec=args.min_duration,
            max_duration_sec=args.max_duration,
            max_lines=args.max_lines,
            max_chars_per_line=args.max_chars_per_line,
            strict_overlap=args.strict_overlap,
        )
    except (OSError, ValueError, KeyError, TypeError, yaml.YAMLError) as exc:
        if args.json:
            print(json.dumps({"passed": False, "fatal": str(exc)}, ensure_ascii=False, indent=2))
        else:
            print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"字幕({result['format']}): {result['cue_count']} 件、最大読み速度={result['peak_cps']:.1f} 字/秒")
        print(f"エラー: {len(result['errors'])} 件 / 警告: {len(result['warnings'])} 件")
        for e in result["errors"]:
            print("  ERROR:", e)
        for w in result["warnings"]:
            print("  WARN:", w)
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
