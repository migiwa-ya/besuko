#!/usr/bin/env python3
"""段5の機械検証（重なり検査＋図解実効フォントサイズ検査）。

- verify_overlap: make_frames が記録した要素矩形（frames/elements.json）で、
  常駐進行役（既定キー host、旧キー besuko 互換）と章名テキスト等の交差を検出する。
- validate_diagram_text: gen_assets.py の ctext フォントサイズと、
  episode.json での表示倍率から、図解の実効フォントサイズを推定し、
  しきい値未満（既定 32px 未満）を警告する。

INTERFACE: frames/elements.json（カットID → 要素配列）
{"C1": [{"id":"a","category":"presenter","bbox":[0,0,80,100]},
        {"id":"b","category":"text","bbox":[60,40,160,90],
         "fg":"#ffffff","bg":"#000000","font_px":42}]}
bbox は出力 px の [左,上,右,下]（右・下は含まない）。fg/bg は #RRGGBB、
font_px は表示時の px。色と文字サイズは任意。旧形式の ID → 矩形も可。
見出しは category "heading"（bbox は帯の矩形、now に「今の話」）、吹き出しは
category "speech"（speaker に話者の要素の id）、話者の姿は category "speaker" で記録する。
見出しを出さないカットは episode.json の heading_exempt に ID を並べる。

使い方:
  python3 verify_frames.py <episode_dir> [--profile program_profile.yaml] [--host-key host] [--json]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys
from typing import Any

import yaml
from itertools import combinations
from PIL.ImageColor import getrgb

from check_subtitles import luminance

TOOL_VERSION = "2.2.0"

DEFAULT_DIAGRAM_CANVAS = (1680, 1050)
DEFAULT_DIAGRAM_BOX = (1132, 600)
DEFAULT_MIN_FONT_PX = 32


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


def overlap(a: Any, b: Any) -> bool:
    if not a or not b:
        return False
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])


def crosses_edge(text: Any, panel: Any) -> bool:
    """文字が画像・図の枠の線をまたぐ（重なるが、中に収まっていない）。"""
    if not overlap(text, panel):
        return False
    inside = text[0] >= panel[0] and text[1] >= panel[1] and text[2] <= panel[2] and text[3] <= panel[3]
    return not inside


def check_heading_and_speech(
    elements: dict[str, Any], prof: dict[str, Any], ep: dict[str, Any]
) -> tuple[list[str], list[str]]:
    """見出しが全カットの同じ位置にあるか、吹き出しに話者の姿が付いているか。"""
    errors: list[str] = []
    warnings: list[str] = []
    conf = prof.get("heading") or {}
    exempt = {str(x) for x in ep.get("heading_exempt") or []}
    min_font = conf.get("min_font_px", 40)
    base: tuple[str, list[int]] | None = None
    homes: dict[str, tuple[str, list[int]]] = {}
    missing: list[str] = []
    for cid, record in elements.items():
        if cid == "diagram_fonts":
            continue
        items = record if isinstance(record, list) else record.get("elements", [])
        heads = [i for i in items if i.get("category") == "heading"]
        if not heads and cid not in exempt:
            missing.append(cid)
        for h in heads:
            if h.get("font_px", min_font) < min_font:
                warnings.append(f"{cid}: 見出しの文字が {h['font_px']}px（{min_font}px 以上にする）")
            if base is None:
                base = (cid, h["bbox"])
            elif any(abs(a - b) > 2 for a, b in zip(base[1], h["bbox"])):
                errors.append(f"{cid}: 見出しの位置・大きさが {base[0]} と違います {h['bbox']} / {base[1]}")
        people = {i["id"]: i for i in items if i.get("category") == "speaker"}
        for sp in (i for i in items if i.get("category") == "speech"):
            if sp.get("speaker") not in people:
                errors.append(f"{cid}: 吹き出し {sp['id']} に、話者の姿がありません（speaker={sp.get('speaker')}）")
        for key, person in people.items():
            home = homes.setdefault(key, (cid, person["bbox"]))
            if any(abs(a - b) > 24 for a, b in zip(home[1][:2], person["bbox"][:2])):
                warnings.append(f"{cid}: 話者 {key} の位置が {home[0]} と違います")
    if missing and conf.get("required"):
        errors.append(f"見出しがないカット（{len(missing)} 件）: {', '.join(missing)}")
    elif missing:
        warnings.append(f"見出しの記録がないカットが {len(missing)} 件あります（common/screen.md。必須にするには heading.required）")
    return errors, warnings


def verify_frames(
    episode_dir: str | Path,
    *,
    profile: dict[str, Any] | None = None,
    host_key_override: str | None = None,
) -> dict[str, Any]:
    edir = Path(episode_dir).resolve()
    prof = profile or {}
    errors: list[str] = []
    warnings: list[str] = []
    info: list[str] = []

    host_key_pref = host_key_override or prof.get("host_rect_key")
    base_w, base_h = prof.get("diagram_canvas") or DEFAULT_DIAGRAM_CANVAS
    def_box_w, def_box_h = prof.get("diagram_default_box") or DEFAULT_DIAGRAM_BOX
    min_font_px = int(prof.get("min_diagram_font_px", DEFAULT_MIN_FONT_PX))
    extra_pairs = prof.get("overlap_pairs") or []

    # --- verify_overlap ---
    el_path = edir / "frames" / "elements.json"
    checked_cuts = 0
    if el_path.exists():
        elements = json.loads(el_path.read_text(encoding="utf-8"))
        banned = set()
        for left, right in prof.get("overlap_categories", []):
            for category in right.split("|"):
                banned.add(frozenset((left, category)))
        for cid, record in elements.items():
            if cid == "diagram_fonts":
                continue
            checked_cuts += 1
            items = record if isinstance(record, list) else record.get("elements", [])
            rects = {} if isinstance(record, list) else record.copy()
            for item in items:
                key = item["id"]
                rects[key] = item["bbox"]
                if "fg" in item and "bg" in item:
                    low, high = sorted(luminance(getrgb(item[k])) for k in ("fg", "bg"))
                    ratio = (high + .05) / (low + .05)
                    msg = f"{cid}/{key}: contrast={ratio:.2f}:1"
                    info.append(msg)
                    if ratio < prof.get("contrast_min", 4.5):
                        warnings.append(msg + " コントラスト不足")
                if "font_px" in item and item["font_px"] < prof.get("font_min", 32):
                    warnings.append(f"{cid}/{key}: font_px={item['font_px']} 最小値未満")
            for a, b in combinations(items, 2):
                pair = frozenset((a["category"], b["category"]))
                for txt, panel in ((a, b), (b, a)):
                    if (txt["category"] in ("text", "label") and panel["category"] in ("image", "diagram")
                            and pair not in banned and crosses_edge(txt["bbox"], panel["bbox"])):
                        errors.append(f"{cid}: 文字 {txt['id']} が {panel['id']} の枠の線をまたいでいます {txt['bbox']} / {panel['bbox']}")
                if pair in banned and overlap(a["bbox"], b["bbox"]):
                    errors.append(f"{cid}: {a['id']} ({a['category']}) と {b['id']} ({b['category']}) が重なっています")
            if host_key_pref:
                hkey = str(host_key_pref)
                hrect = rects.get(hkey)
            elif "host" in rects:
                hkey = "host"
                hrect = rects.get("host")
            else:
                hkey = "besuko"
                hrect = rects.get("besuko")

            if overlap(hrect, rects.get("chapter_text")):
                errors.append(
                    f"{cid}: 常駐進行役（{hkey}）と章名テキストが重なっています "
                    f"{hkey}={hrect} text={rects.get('chapter_text')}"
                )
            if overlap(rects.get("face"), rects.get("ticket")):
                errors.append(
                    f"{cid}: 顔の寄りが票と重なっています "
                    f"face={rects.get('face')} ticket={rects.get('ticket')}"
                )
            for pair in extra_pairs:
                if isinstance(pair, (list, tuple)) and len(pair) == 2:
                    k1, k2 = str(pair[0]), str(pair[1])
                    if overlap(rects.get(k1), rects.get(k2)):
                        errors.append(
                            f"{cid}: 要素 {k1} と {k2} が重なっています "
                            f"{k1}={rects.get(k1)} {k2}={rects.get(k2)}"
                        )
        info.append(f"[verify_overlap] {checked_cuts} cuts checked, errors={len(errors)}")
    else:
        warnings.append("elements.json がありません（verify_overlap を省略）")

    # --- validate_diagram_text ---
    ep_path = edir / "episode.json"
    if not ep_path.exists():
        raise FileNotFoundError(f"episode.json not found: {ep_path}")
    ep = json.loads(ep_path.read_text(encoding="utf-8"))
    if el_path.exists():
        more_errors, more_warnings = check_heading_and_speech(elements, prof, ep)
        errors += more_errors
        warnings += more_warnings
    used: dict[str, tuple[int, int]] = {}
    for c in ep.get("cuts", []):
        v = c.get("visual") or {}
        imgs = []
        if v.get("type") == "diagram" and v.get("image"):
            imgs.append(v["image"])
        for st in v.get("states") or []:
            if st.get("image"):
                imgs.append(st["image"])
        for im in imgs:
            if isinstance(im, str) and im.startswith("D-"):
                box = v.get("img_box") or {}
                used[im] = (int(box.get("w", def_box_w)), int(box.get("h", def_box_h)))

    # Support declarative diagram_fonts in elements.json or manifest.json in addition to gen_assets.py regex
    declared_fonts: dict[str, list[int]] = {}
    for meta_file in (el_path, edir / "frames/manifest.json"):
        if meta_file.exists():
            try:
                raw_meta = json.loads(meta_file.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                raw_meta = {}
            if isinstance(raw_meta, dict) and isinstance(raw_meta.get("diagram_fonts"), dict):
                for k, v in raw_meta["diagram_fonts"].items():
                    if isinstance(v, list):
                        declared_fonts[str(k)] = [int(x) for x in v if isinstance(x, (int, float))]

    gen = edir / "gen_assets.py"
    if (gen.exists() or declared_fonts) and used:
        funcs: dict[str, list[int]] = {}
        if gen.exists():
            src = gen.read_text(encoding="utf-8")
            for m in re.finditer(r"def (d\w+)\(\s*\)(?:\s*->[^:]+)?\s*:(.*?)(?=\ndef |\Z)", src, re.S):
                sizes = [int(x) for x in re.findall(r"ctext\((?:[^,]*,){3}[^,]*,\s*(\d+)", m.group(2))]
                funcs[m.group(1)] = sizes
            if not funcs and not declared_fonts:
                warnings.append("gen_assets.py は存在しますが d*() の ctext フォント定義を検出できませんでした")
        for name, (bw, bh) in sorted(used.items()):
            fn = name.lower().replace("-", "")
            sizes = declared_fonts.get(name) or funcs.get(fn) or []
            if not sizes:
                continue
            scale = min(bw / base_w, bh / base_h)
            eff = [round(s * scale) for s in sizes]
            small = [e for e in eff if e < min_font_px]
            if small:
                warnings.append(
                    f"{name}: 実効フォント {min(eff)}px（最小）< {min_font_px}px "
                    f"（元サイズ {sizes} × 表示倍率 {scale:.2f}）"
                )
            else:
                info.append(f"[diagram_text] {name}: min effective {min(eff)}px OK")

    return {
        "tool_version": TOOL_VERSION,
        "passed": len(errors) == 0,
        "cuts_checked": checked_cuts,
        "errors": errors,
        "warnings": warnings,
        "info": info,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="段5の機械検証（要素重なり＋図解実効フォントサイズ）")
    parser.add_argument("episode_dir", help="エピソードディレクトリ（episode.json / frames/ を含む）")
    parser.add_argument("--profile", default=None, help="番組プロファイル（YAML/JSON）")
    parser.add_argument("--host-key", default=None, help="elements.json 内の常駐進行役キー名（既定: host）")
    parser.add_argument("--json", action="store_true", help="結果を JSON で出力する")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        profile = load_profile(args.profile)
        result = verify_frames(args.episode_dir, profile=profile, host_key_override=args.host_key)
    except (OSError, ValueError, KeyError, TypeError, IndexError, yaml.YAMLError) as exc:
        if args.json:
            print(json.dumps({"passed": False, "fatal": str(exc)}, ensure_ascii=False, indent=2))
        else:
            print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for line in result["info"]:
            print(line)
        print(f"[verify_frames] errors={len(result['errors'])} warnings={len(result['warnings'])}")
        for e in result["errors"]:
            print("ERROR:", e)
        for w in result["warnings"]:
            print("WARN:", w)
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
