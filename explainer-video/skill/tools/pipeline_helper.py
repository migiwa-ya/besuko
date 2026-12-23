#!/usr/bin/env python3
"""explainer-video 取り回し用ヘルパー（派生値・書き手への材料・点検の集計）。

低コスト LLM へ渡す前処理・集計・汚染監査を決定論的に行う。
サブコマンド:
  derive               段2: ファクト表の F-番号から派生値（D-番号）を算出し表を出力
  used-table           既出の紙コンテから「使用済みの表」（ネタID・オチ・映像）を抽出
  mask-proxy           視聴者代理向けに列を絞り候補1のみ抜いた表を生成（意図漏れ防止）
  audit-contamination  書き手コール材料への固有文例混入を機械照合し監査記録を出力
  screen-stats         紙コンテの画の種別ごとの秒数・割合（(a) 画面時間の内訳）を集計

終了コード:
  0: 正常終了（audit-contamination では混入 0 件）
  1: 汚染検出（audit-contamination で混入あり）
  2: 引数エラー・入力読取り失敗・計算不能（ゼロ除算や数値欠落など）
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys
from typing import Any

import yaml

TOOL_VERSION = "1.0.0"

REAL_TYPES = {"実物", "実物＋数値", "入力画像"}
VISUAL_TYPE_ORDER = ("実物", "実物＋数値", "入力画像", "図解", "記録画面", "カード", "タイトル", "進行役のみ")


def parse_markdown_table_rows(path: str | Path) -> list[list[str]]:
    rows: list[list[str]] = []
    with open(path, encoding="utf-8") as fh:
        for raw_line in fh:
            line = raw_line.strip()
            if not line.startswith("|"):
                continue
            cells = [c.strip() for c in line.strip("|").split("|")]
            if all(re.fullmatch(r":?-+:?", c) for c in cells if c):
                continue
            rows.append(cells)
    return rows


def parse_konte_rows(path: str | Path) -> list[list[str]]:
    out: list[list[str]] = []
    for cells in parse_markdown_table_rows(path):
        if cells and re.fullmatch(r"([A-Z]+-?\d+|\d+)", cells[0]) and len(cells) >= 9:
            out.append(cells[:9])
    return out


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


def extract_first_number(cell: str) -> float | None:
    m = re.search(r"-?\d[\d,]*(?:\.\d+)?", cell)
    if not m:
        return None
    return float(m.group(0).replace(",", ""))


def parse_fact_numbers(facts_path: str | Path) -> dict[str, dict[str, Any]]:
    facts: dict[str, dict[str, Any]] = {}
    for cells in parse_markdown_table_rows(facts_path):
        if not cells or not re.fullmatch(r"F-\d+[a-z]?", cells[0]):
            continue
        fid = cells[0]
        raw_val = cells[3] if len(cells) >= 4 else ""
        num = extract_first_number(raw_val)
        facts[fid] = {
            "id": fid,
            "target": cells[1] if len(cells) >= 2 else "",
            "fact": cells[2] if len(cells) >= 3 else "",
            "raw_value": raw_val,
            "number": num,
        }
    return facts


def _format_num(v: float) -> str:
    if v.is_integer():
        return str(int(v))
    return f"{v:g}"


def cmd_derive(args: argparse.Namespace) -> int:
    facts = parse_fact_numbers(args.facts)
    specs: list[dict[str, Any]] = []
    if args.spec:
        loaded = yaml.safe_load(Path(args.spec).read_text(encoding="utf-8"))
        if isinstance(loaded, dict):
            loaded = loaded.get("derivations") or []
        if not isinstance(loaded, list):
            raise ValueError("spec file must contain a list or mapping with 'derivations'")
        specs.extend(loaded)
    for expr in args.expr or []:
        parts = expr.split(":")
        if len(parts) not in (4, 5):
            raise ValueError(f"invalid --expr '{expr}' (expected ID:OP:FA:FB[:DIGITS])")
        specs.append({
            "id": parts[0].strip(),
            "op": parts[1].strip(),
            "a": parts[2].strip(),
            "b": parts[3].strip(),
            "digits": int(parts[4]) if len(parts) == 5 else 1,
        })
    if not specs:
        raise ValueError("provide at least one --expr or --spec")

    derived_rows: list[dict[str, Any]] = []
    md_lines = [
        "| D-番号 | 式（F-番号で書く） | 値（丸めの桁を書く） |",
        "|---|---|---|",
    ]
    for item in specs:
        did = str(item["id"]).strip()
        op = str(item["op"]).strip().lower()
        fa_id = str(item["a"]).strip()
        fb_id = str(item["b"]).strip()
        digits = int(item.get("digits", 1))
        if fa_id not in facts or facts[fa_id]["number"] is None:
            raise ValueError(f"{did}: numeric value missing for {fa_id}")
        if fb_id not in facts or facts[fb_id]["number"] is None:
            raise ValueError(f"{did}: numeric value missing for {fb_id}")
        a = float(facts[fa_id]["number"])
        b = float(facts[fb_id]["number"])
        a_str, b_str = _format_num(a), _format_num(b)
        if op == "ratio":
            if b == 0:
                raise ValueError(f"{did}: division by zero ({fb_id}=0)")
            val = a / b
            formula = f"{fa_id}({a_str})÷{fb_id}({b_str})"
            display = f"約{val:.{digits}f}倍（{val:.4f}）"
        elif op == "pct":
            if b == 0:
                raise ValueError(f"{did}: division by zero ({fb_id}=0)")
            val = (a / b) * 100.0
            formula = f"{fa_id}({a_str})÷{fb_id}({b_str})×100"
            display = f"約{val:.{digits}f}%（{val:.4f}%）"
        elif op == "diff":
            val = a - b
            formula = f"{fa_id}({a_str})−{fb_id}({b_str})"
            sign = "+" if val > 0 else ""
            display = f"{sign}{val:.{digits}f}（{val:.4f}）"
        elif op == "sum":
            val = a + b
            formula = f"{fa_id}({a_str})+{fb_id}({b_str})"
            display = f"{val:.{digits}f}（{val:.4f}）"
        else:
            raise ValueError(f"{did}: unsupported op '{op}' (use ratio, pct, diff, sum)")

        derived_rows.append({
            "id": did,
            "op": op,
            "a": fa_id,
            "b": fb_id,
            "formula": formula,
            "value": round(val, 6),
            "rounded": round(val, digits),
            "digits": digits,
            "display": display,
        })
        md_lines.append(f"| {did} | {formula} | {display} |")

    md_text = "\n".join(md_lines) + "\n"
    if args.out:
        Path(args.out).write_text(md_text, encoding="utf-8")
    if args.json:
        print(json.dumps({"tool_version": TOOL_VERSION, "rows": derived_rows, "markdown": md_text}, ensure_ascii=False, indent=2))
    else:
        print(md_text, end="")
    return 0


def cmd_used_table(args: argparse.Namespace) -> int:
    entries: list[dict[str, Any]] = []
    used_neta: list[str] = []
    used_punchlines: list[str] = []
    for kpath in args.konte:
        p = Path(kpath)
        rows = parse_konte_rows(p)
        if not rows:
            raise ValueError(f"no konte rows parsed from {p}")
        for cid, _dur, _vtype, visual, serif, _ma, ids, _ptype, aim in rows:
            neta_ids = re.findall(r"K-\d+", ids)
            for nid in neta_ids:
                if nid not in used_neta:
                    used_neta.append(nid)
            is_key_line = aim.startswith("笑い") or aim.startswith("答え")
            if neta_ids or is_key_line:
                excerpt = first_candidate(serif) if serif not in ("—", "-", "") else "—"
                if is_key_line and excerpt != "—" and excerpt not in used_punchlines:
                    used_punchlines.append(excerpt)
                entries.append({
                    "source": p.name,
                    "cut_id": cid,
                    "neta_ids": neta_ids,
                    "aim": aim,
                    "serif": excerpt,
                    "visual": visual,
                })

    md_lines = [
        "| 出典 | # | 使用済みネタID | 狙い | オチ・セリフ（候補1） | 映像 |",
        "|---|---|---|---|---|---|",
    ]
    for e in entries:
        nstr = "・".join(e["neta_ids"]) if e["neta_ids"] else "—"
        md_lines.append(f"| {e['source']} | {e['cut_id']} | {nstr} | {e['aim']} | {e['serif']} | {e['visual']} |")
    md_text = "\n".join(md_lines) + "\n"
    if args.out:
        Path(args.out).write_text(md_text, encoding="utf-8")
    if args.json:
        print(json.dumps({
            "tool_version": TOOL_VERSION,
            "used_neta_ids": used_neta,
            "used_punchlines": used_punchlines,
            "entries": entries,
            "markdown": md_text,
        }, ensure_ascii=False, indent=2))
    else:
        print(md_text, end="")
    return 0


def cmd_mask_proxy(args: argparse.Namespace) -> int:
    header = "| # | 尺（秒） | 映像 | セリフ |\n|---|---|---|---|"
    masked_rows: list[dict[str, str]] = []
    for kpath in args.konte:
        rows = parse_konte_rows(kpath)
        if not rows:
            raise ValueError(f"no konte rows parsed from {kpath}")
        for cid, dur, _vtype, visual, serif, _ma, _ids, _ptype, _aim in rows:
            masked_rows.append({
                "cut_id": cid,
                "duration": dur,
                "visual": visual,
                "serif": first_candidate(serif),
            })

    row_lines = [f"| {r['cut_id']} | {r['duration']} | {r['visual']} | {r['serif']} |" for r in masked_rows]
    md_text = header + "\n" + "\n".join(row_lines) + "\n"
    char_count = len(md_text)
    max_chars = int(args.max_chars)
    needs_split = char_count > max_chars

    split_files: list[str] = []
    if args.split_dir:
        sdir = Path(args.split_dir)
        sdir.mkdir(parents=True, exist_ok=True)
        chunks: list[list[str]] = []
        current: list[str] = []
        cur_len = len(header) + 1
        for line in row_lines:
            if current and cur_len + len(line) + 1 > max_chars:
                chunks.append(current)
                current = [line]
                cur_len = len(header) + 1 + len(line) + 1
            else:
                current.append(line)
                cur_len += len(line) + 1
        if current:
            chunks.append(current)
        for idx, ch in enumerate(chunks, 1):
            out_p = sdir / f"proxy_part_{idx}.md"
            out_p.write_text(header + "\n" + "\n".join(ch) + "\n", encoding="utf-8")
            split_files.append(str(out_p))

    if args.out:
        Path(args.out).write_text(md_text, encoding="utf-8")

    payload = {
        "tool_version": TOOL_VERSION,
        "rows": len(masked_rows),
        "char_count": char_count,
        "max_chars": max_chars,
        "needs_split": needs_split,
        "split_files": split_files,
        "markdown": md_text,
    }
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(md_text, end="")
        if needs_split:
            print(f"# NOTE: {char_count} chars exceeds max_chars={max_chars}; split recommended", file=sys.stderr)
    return 0


def load_forbidden_terms(forbidden_path: str | None, extra_terms: list[str]) -> list[str]:
    terms: list[str] = []
    if forbidden_path:
        raw = Path(forbidden_path).read_text(encoding="utf-8")
        if forbidden_path.endswith((".yaml", ".yml", ".json")):
            loaded = yaml.safe_load(raw)
            if isinstance(loaded, dict):
                loaded = loaded.get("terms") or loaded.get("forbidden") or []
            if isinstance(loaded, list):
                terms.extend(str(x).strip() for x in loaded if str(x).strip())
        else:
            for line in raw.splitlines():
                s = line.strip()
                if not s or s.startswith("#"):
                    continue
                s = re.sub(r"^[-*]\s+", "", s).strip()
                if s:
                    terms.append(s)
    terms.extend(t.strip() for t in extra_terms if t.strip())
    return list(dict.fromkeys(terms))


def cmd_audit_contamination(args: argparse.Namespace) -> int:
    terms = load_forbidden_terms(args.forbidden, args.term or [])
    if not terms:
        raise ValueError("provide at least one forbidden term via --forbidden or --term")
    hits: list[dict[str, Any]] = []
    checked_files: list[str] = []
    for mpath in args.material:
        p = Path(mpath)
        text = p.read_text(encoding="utf-8")
        checked_files.append(str(p))
        for lineno, line in enumerate(text.splitlines(), 1):
            for term in terms:
                if term in line:
                    hits.append({
                        "file": str(p),
                        "line": lineno,
                        "term": term,
                        "excerpt": line.strip()[:120],
                    })
    status = "clean" if not hits else "contaminated"
    payload = {
        "tool_version": TOOL_VERSION,
        "status": status,
        "checked_terms": terms,
        "checked_term_count": len(terms),
        "checked_files": checked_files,
        "hit_count": len(hits),
        "hits": hits,
    }
    if args.out:
        Path(args.out).write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"contamination_audit: {status} (terms={len(terms)}, files={len(checked_files)}, hits={len(hits)})")
        for h in hits:
            print(f"  HIT {h['file']}:{h['line']} term={h['term']!r} -> {h['excerpt']}")
    return 0 if not hits else 1


def cmd_screen_stats(args: argparse.Namespace) -> int:
    by_type: dict[str, float] = {}
    total = 0.0
    row_count = 0
    for kpath in args.konte:
        rows = parse_konte_rows(kpath)
        if not rows:
            raise ValueError(f"no konte rows parsed from {kpath}")
        for cid, dur_s, vtype, *_ in rows:
            try:
                dur = float(dur_s)
            except ValueError as exc:
                raise ValueError(f"{kpath} {cid}: invalid duration '{dur_s}'") from exc
            by_type[vtype] = by_type.get(vtype, 0.0) + dur
            total += dur
            row_count += 1

    real_sec = sum(sec for vt, sec in by_type.items() if vt in REAL_TYPES)
    real_ratio = (real_sec / total) if total > 0 else 0.0
    ordered_types = [t for t in VISUAL_TYPE_ORDER if t in by_type] + [t for t in sorted(by_type) if t not in VISUAL_TYPE_ORDER]
    breakdown: list[dict[str, Any]] = []
    md_lines = [
        "| (a) 画の種別 | 秒 | 割合 |",
        "|---|---|---|",
    ]
    for vt in ordered_types:
        sec = round(by_type[vt], 2)
        pct = round((by_type[vt] / total * 100.0) if total > 0 else 0.0, 1)
        breakdown.append({"visual_type": vt, "seconds": sec, "percent": pct})
        md_lines.append(f"| {vt} | {sec:.1f} | {pct:.1f}% |")
    md_lines.append(f"| 合計（実物系 {real_sec:.1f} 秒 / {real_ratio * 100.0:.1f}%） | {total:.1f} | 100.0% |")
    md_text = "\n".join(md_lines) + "\n"

    if args.out:
        Path(args.out).write_text(md_text, encoding="utf-8")
    payload = {
        "tool_version": TOOL_VERSION,
        "rows": row_count,
        "total_sec": round(total, 2),
        "real_sec": round(real_sec, 2),
        "real_ratio": round(real_ratio, 4),
        "below_50_percent_real": total > 0 and real_ratio < 0.5,
        "breakdown": breakdown,
        "markdown": md_text,
    }
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(md_text, end="")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="explainer-video 取り回し用ヘルパー")
    sub = parser.add_subparsers(dest="command", required=True)

    p_der = sub.add_parser("derive", help="段2: ファクト表から派生値（D-番号）を算出")
    p_der.add_argument("facts", help="ファクト表 Markdown ファイル")
    p_der.add_argument("--expr", action="append", help="算出式 ID:OP:FA:FB[:DIGITS]（OP=ratio|pct|diff|sum、複数指定可）")
    p_der.add_argument("--spec", default=None, help="算出定義ファイル（YAML/JSON）")
    p_der.add_argument("--out", default=None, help="Markdown 表の出力先")
    p_der.add_argument("--json", action="store_true", help="JSON で出力")
    p_der.set_defaults(func=cmd_derive)

    p_used = sub.add_parser("used-table", help="既出の紙コンテから使用済みの表を抽出")
    p_used.add_argument("konte", nargs="+", help="既出の紙コンテ Markdown ファイル（時系列順）")
    p_used.add_argument("--out", default=None, help="Markdown 表の出力先")
    p_used.add_argument("--json", action="store_true", help="JSON で出力")
    p_used.set_defaults(func=cmd_used_table)

    p_mask = sub.add_parser("mask-proxy", help="視聴者代理向けに意図列を除き候補1のみ抽出")
    p_mask.add_argument("konte", nargs="+", help="紙コンテ Markdown ファイル（時系列順）")
    p_mask.add_argument("--max-chars", type=int, default=7000, help="1コールの文字数上限（既定: 7000）")
    p_mask.add_argument("--split-dir", default=None, help="上限超過時に分割ファイルを書き出す先ディレクトリ")
    p_mask.add_argument("--out", default=None, help="Markdown 表の出力先")
    p_mask.add_argument("--json", action="store_true", help="JSON で出力")
    p_mask.set_defaults(func=cmd_mask_proxy)

    p_aud = sub.add_parser("audit-contamination", help="書き手材料への固有文例混入を監査")
    p_aud.add_argument("--material", action="append", required=True, help="監査対象の材料ファイル（複数指定可）")
    p_aud.add_argument("--forbidden", default=None, help="禁止文例リストファイル（テキスト/YAML/JSON）")
    p_aud.add_argument("--term", action="append", help="禁止文例文字列（複数指定可）")
    p_aud.add_argument("--out", default=None, help="監査記録 JSON の出力先")
    p_aud.add_argument("--json", action="store_true", help="JSON で出力")
    p_aud.set_defaults(func=cmd_audit_contamination)

    p_stat = sub.add_parser("screen-stats", help="画の種別ごとの秒数・割合を集計")
    p_stat.add_argument("konte", nargs="+", help="紙コンテ Markdown ファイル")
    p_stat.add_argument("--out", default=None, help="Markdown 表の出力先")
    p_stat.add_argument("--json", action="store_true", help="JSON で出力")
    p_stat.set_defaults(func=cmd_screen_stats)

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except (OSError, ValueError, KeyError, yaml.YAMLError) as exc:
        if getattr(args, "json", False):
            print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2))
        else:
            print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
