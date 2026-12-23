#!/usr/bin/env python3
"""企画（plan.md）と構成（structure.md）に、必要な欄がそろっているかを見る。

使い方:
  python3 check_plan.py plan.md                  # 段1の終わり
  python3 check_plan.py plan.md structure.md     # 段3の終わり

欄の有無だけを見る。分かりやすいか・見たくなるかは判定しない（利用者が決める）。
終了コード: 0 通過 / 1 欠けている / 2 読めない
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
PLAN_KEYS = ("何の動画か", "誰に", "得るもの", "約束", "ジャンル", "別冊")
PLACEHOLDER_RE = re.compile(r"[<＜][^>＞\n]+[>＞]|\bTODO\b|\bTBD\b")
FIELD_RE = re.compile(r"^\s*[-*]\s*\*\*([^*]+)\*\*[ \t]*[：:][ \t　]*(.*)$", re.M)


def fields(text: str) -> dict[str, str]:
    return {m.group(1).strip(): m.group(2).strip() for m in FIELD_RE.finditer(text)}


def blank(value: str) -> bool:
    return value.strip("`　 —-") == "" or bool(PLACEHOLDER_RE.search(value))


def table_under(text: str, heading: str) -> list[list[str]]:
    """「## 見出し」の下の最初の表を、見出し行を除いて返す。"""
    m = re.search(rf"^##\s*{re.escape(heading)}.*$", text, re.M)
    if not m:
        return []
    rows: list[list[str]] = []
    for line in text[m.end():].splitlines():
        s = line.strip()
        if s.startswith("## "):
            break
        if s.startswith("|"):
            rows.append([c.strip() for c in s.strip("|").split("|")])
        elif rows:
            break
    rows = [r for r in rows if not all(re.fullmatch(r":?-+:?", c) for c in r if c)]
    return rows[1:]


def genres() -> dict[str, Path]:
    return {p.stem: p for p in sorted((ROOT / "genres").glob("*.md"))}


def annexes() -> set[str]:
    return {p.name for p in (ROOT / "annex").iterdir() if p.is_dir() and not p.name.startswith("__")}


def split_names(value: str) -> list[str]:
    return [t for t in re.split(r"[、,・\s`]+", value) if t and t != "なし"]


def in_sections(value: str, names) -> bool:
    """区間の名前そのもの、または「1、締め」のように並べた区間が、全部表にあるか。"""
    parts = split_names(value)
    return value in names or (bool(parts) and all(p in names for p in parts))


def required_items(genre: str) -> list[str]:
    """ジャンルの文書の「必ず要るもの」の太字の項目名。"""
    text = genres()[genre].read_text(encoding="utf-8")
    m = re.search(r"^## 必ず要るもの\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    return re.findall(r"^- \*\*([^*]+)\*\*", m.group(1), re.M) if m else []


def check_plan(plan: str) -> tuple[list[str], dict[str, str]]:
    errors: list[str] = []
    got = fields(plan)
    for key in PLAN_KEYS:
        if key not in got or (blank(got[key]) and got[key] != "なし"):
            errors.append(f"企画: 「{key}」が書かれていない")
    genre = split_names(got.get("ジャンル", ""))
    if "ジャンル" in got and not blank(got["ジャンル"]):
        if len(genre) != 1:
            errors.append("企画: ジャンルは1つだけ選ぶ")
        elif genre[0] not in genres():
            errors.append(f"企画: ジャンル「{genre[0]}」がない（{'／'.join(genres())}）")
    if "別冊" in got and not blank(got["別冊"]):
        for name in split_names(got["別冊"]):
            if name not in annexes():
                errors.append(f"企画: 別冊「{name}」がない（{'／'.join(sorted(annexes()))}）")
    panels = table_under(plan, "何の動画かの絵")
    if not 1 <= len(panels) <= 5 or any(len(r) < 2 or blank(r[1]) for r in panels):
        errors.append("企画: 「何の動画かの絵」が1〜5コマで書かれていない")
    return errors, got


def check_structure(structure: str, genre: str) -> list[str]:
    errors: list[str] = []
    got = fields(structure)
    for key in ("約束", "答え"):
        if blank(got.get(key, "")):
            errors.append(f"構成: 「{key}」が書かれていない")
    sections = table_under(structure, "区間")
    names = [r[0] for r in sections]
    if not sections:
        errors.append("構成: 「## 区間」の表がない")
    for i, row in enumerate(sections):
        cells = (row + [""] * 6)[:6]
        for label, value in zip(("見出し", "問い", "分かること", "前とのつながり", "見せる物"), cells[1:]):
            if blank(value) and not (i == 0 and label == "前とのつながり"):
                errors.append(f"構成: 区間「{cells[0]}」の「{label}」が空")
    seen: dict[str, str] = {}
    for row in sections:
        if len(row) > 3 and not blank(row[3]):
            if row[3] in seen:
                errors.append(f"構成: 区間「{seen[row[3]]}」と「{row[0]}」の「分かること」が同じ")
            seen[row[3]] = row[0]
    needs = {r[0]: r for r in table_under(structure, "必ず要るもの")}
    for item in required_items(genre):
        row = needs.get(item)
        if row is None or len(row) < 3 or blank(row[1]) or blank(row[2]):
            errors.append(f"構成: このジャンルに必ず要る「{item}」の中身か区間がない")
        elif not in_sections(row[2], names):
            errors.append(f"構成: 「{item}」の区間「{row[2]}」が、区間の表にない")
    if not re.search(r"^##\s*前提", structure, re.M):
        errors.append("構成: 「## 前提」がない（なければ「なし：理由」と書く）")
    for row in table_under(structure, "前提"):
        if len(row) < 3 or any(blank(c) for c in row[:3]):
            errors.append(f"構成: 前提「{row[0]}」の説明か区間が空")
        elif not in_sections(row[2], names):
            errors.append(f"構成: 前提「{row[0]}」を説明する区間「{row[2]}」が、区間の表にない")
    return errors


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="企画と構成の欄がそろっているかを見る")
    ap.add_argument("plan")
    ap.add_argument("structure", nargs="?")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    try:
        errors, got = check_plan(Path(args.plan).read_text(encoding="utf-8"))
        if args.structure:
            text = Path(args.structure).read_text(encoding="utf-8")
            genre = split_names(got.get("ジャンル", ""))
            if len(genre) == 1 and genre[0] in genres():
                errors += check_structure(text, genre[0])
    except OSError as exc:
        print(f"エラー: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps({"passed": not errors, "errors": errors}, ensure_ascii=False, indent=2))
    else:
        print(f"欠けている所: {len(errors)} 件")
        for e in errors:
            print("  " + e)
        if not errors:
            print("欄はそろっている。分かりやすいかどうかは、利用者に見てもらう。")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
