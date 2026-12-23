"""別冊「使った技術の見せ方」の検査。tools/check_script.py --annex tech=tech.md から呼ばれる。"""
from pathlib import Path
import re

ROLES = {"技術"}
EXPLAINS = {"技術"}  # 区間の「分かること」を言う行として数える


def cards(path):
    """T-番号 -> 使えない理由（使えるなら空）。列は見出しの名前で探す。"""
    out, head = {}, None
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip().startswith("|"):
            continue
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if c[0] == "T-番号":
            head = c
        elif re.fullmatch(r"T-\d+", c[0]):
            if not head or "公開" not in head or "判定" not in head:
                raise ValueError(f"技術カードの見出しに「公開」「判定」の列がない: {path}")
            row = dict(zip(head, c))
            reasons = []
            if row.get("判定") != "使う":
                reasons.append(f"判定が「{row.get('判定')}」")
            if row.get("公開") != "可":
                reasons.append(f"公開が「{row.get('公開')}」")
            out[c[0]] = "、".join(reasons)
    return out


def known_ids(path):
    return set(cards(path))


def check(sections, source, profile):
    errors, warnings = [], []
    table = cards(source) if source else None
    for s in sections:
        used = set()
        for r in s["rows"]:
            tids = [t for t in r["ids"] if t.startswith("T-")]
            used |= set(tids)
            for t in tids:
                if table and table.get(t):
                    errors.append(f"技術 {r['id']}: {t} は使えない（{table[t]}）")
            if "技術" not in r["roles"]:
                continue
            if not tids:
                errors.append(f"技術 {r['id']}: T-番号がない")
            if not any(t[0] in "FD" for t in r["ids"]):
                errors.append(f"技術 {r['id']}: 裏付けの F-番号がない")
            if "→" not in r["visual"] and "並べ" not in r["visual"]:
                warnings.append(f"技術 {r['id']}: 画が変わらず、比べる相手もない")
        if len(used) > 1:
            warnings.append(f"技術: 区間「{s['name']}」に技術が {len(used)} つある（1つまで）")
    return errors, warnings
