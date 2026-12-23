"""別冊「笑い」の検査。tools/check_script.py --annex humor=neta.md から呼ばれる。"""
import difflib
from pathlib import Path
import re

ROLES = {"笑い"}
PATTERNS = {f"H{i}" for i in range(1, 11)}


def known_ids(path):
    return set(re.findall(r"^\|\s*(K-\d+)\s*\|", Path(path).read_text(encoding="utf-8"), re.M))


def check(sections, source, profile):
    errors, warnings = [], []
    for s in sections:
        laughs = [r for r in s["rows"] if "笑い" in r["roles"]]
        if len(laughs) > 3:
            errors.append(f"笑い: 区間「{s['name']}」に {len(laughs)} 行ある（3行まで）")
        for r in laughs:
            cid, opts = r["id"], r["options"]
            if r["pattern"] not in PATTERNS | {"—"}:
                errors.append(f"笑い {cid}: 型「{r['pattern']}」が H1〜H10 にない")
            if not opts:
                continue
            if len(opts) not in (1, 3):
                errors.append(f"笑い {cid}: 候補は3つ（選んだ後は1つ）。いまは {len(opts)}")
            for i, a in enumerate(opts):
                for b in opts[i + 1:]:
                    if difflib.SequenceMatcher(None, a, b).ratio() > 0.8:
                        errors.append(f"笑い {cid}: 候補「{a[:12]}」と「{b[:12]}」がほぼ同じ")
            if "→" not in r["visual"]:
                warnings.append(f"笑い {cid}: 画の状態が変わらない（オチの語で切り替える所がない）")
        rows = s["rows"]
        for a, b in zip(rows, rows[1:]):
            if "笑い" in a["roles"] and "笑い" in b["roles"]:
                warnings.append(f"笑い {b['id']}: 笑いの行が続いている（前のオチが弱くなる）")
    return errors, warnings
