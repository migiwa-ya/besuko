#!/usr/bin/env python3
"""台本（script.md）の機械検査。共通の検査だけを持ち、別冊の検査は annex/<名前>/check.py を読み込む。

使い方:
  python3 check_script.py script.md [script2.md ...] --facts facts.md \
    [--structure structure.md] [--profile program_profile.yaml] [--ng ng_list.md] \
    [--annex humor=neta.md --annex tech=tech.md]

ファイルは再生する順に並べる。1つのファイルに複数の区間（「見出し：」の行＋表）を入れてよい。
見るのは、欠け・食い違い・読めない、という故障だけ。分かりやすさと面白さは判定しない。
終了コード: 0 エラーなし / 1 エラーあり / 2 読めない
"""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path
import re
import sys
from typing import Any

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_plan import table_under  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
VISUAL_TYPES = {"実物", "実物＋数値", "記録画面", "図解", "入力画像", "カード", "タイトル", "進行役のみ"}
REAL_TYPES = {"実物", "実物＋数値", "入力画像"}
CORE_ROLES = {"つかみ", "何の動画か", "得るもの", "前提", "事実", "手順", "意味", "答え", "定型"}
NO_ID_ROLES = {"つかみ", "何の動画か", "得るもの", "定型"}  # 番組と企画の言葉なので、事実の番号を求めない
SILENT = ("—", "-", "", "（無言）")
OPENING_LIMIT_SEC = {"何の動画か": 15.0, "得るもの": 30.0}
LONG_SECTION_SEC = 30.0
POINTING_RE = re.compile(r"矢印|枠|囲|丸を|塗り分け|色を付け|色分け|下線|並べ|並ぶ|並び|→")
QUANTIFIERS = ("全部", "何も", "すべて", "ずっと", "一度も", "必ず")
HEADING_RE = re.compile(r"^\s*(?:[-*#>]+\s*)?\**見出し\**\s*[：:]\s*(.+?)\s*$")
NOW_RE = re.compile(r"【今[：:]([^】]*)】")
BUBBLE_RE = re.compile(r"【吹き出し[：:]([^】「]*)(?:「([^」]*)」)?[^】]*】")
SPEECH_WORDS = "指摘|所見|感想|返答|返事|注文|要望|発言|言葉|意見|コメント|質問"
ID_RE = re.compile(r"[A-Z]-\d+[a-z]?")


def table_rows(path: str | Path) -> list[list[str]]:
    out = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip().startswith("|"):
            out.append([c.strip() for c in line.strip().strip("|").split("|")])
    return out


def options(serif: str) -> list[str]:
    """セリフの候補。「候補1「…」／候補2「…」」の形なら分け、なければ1つ。"""
    parts = re.split(r"候補\d[:：]?", serif)[1:]
    texts = []
    for p in parts:
        q = re.findall(r"[「『](.*?)[」』]", p, re.S)
        texts.append("".join(q) if q else p.strip().strip("／").strip())
    if not texts:
        texts = [] if serif in SILENT else [serif]
    return [re.sub(r"[（(]間[^）)]*[）)]", "", t).strip() for t in texts]


def load_sections(paths: list[str]) -> tuple[list[dict[str, Any]], str]:
    sections: list[dict[str, Any]] = []
    whole = ""
    clock = 0.0
    for path in paths:
        text = Path(path).read_text(encoding="utf-8")
        whole += text + "\n"
        current: dict[str, Any] | None = None
        for line in text.splitlines():
            m = HEADING_RE.match(line)
            if m:
                current = {"heading": m.group(1), "name": re.split(r"[｜|]", m.group(1))[-1].strip(), "rows": []}
                sections.append(current)
                continue
            if not line.strip().startswith("|"):
                continue
            c = [x.strip() for x in line.strip().strip("|").split("|")]
            if len(c) < 9 or not re.fullmatch(r"([A-Z]+-?\d+|\d+)", c[0]):
                continue
            if current is None:
                current = {"heading": "", "name": "", "rows": []}
                sections.append(current)
            row: dict[str, Any] = dict(zip(("id", "dur_s", "vtype", "visual", "serif", "pause_s", "ids_s", "pattern", "role_s"), c))
            for key, src in (("dur", "dur_s"), ("pause", "pause_s")):
                try:
                    row[key] = float(row[src])
                except ValueError:
                    row[key] = None if key == "dur" else 0.0
            row["start"] = clock
            clock += row["dur"] or 0.0
            row["ids"] = ID_RE.findall(re.sub(r"（[^）]*）", "", row["ids_s"]))
            row["roles"] = [r for r in re.split(r"[・／/、]", re.sub(r"（[^）]*）", "", row["role_s"])) if r]
            row["options"] = options(row["serif"])
            row["section"] = len(sections) - 1
            current["rows"].append(row)
    return [s for s in sections if s["rows"]], whole


def load_facts(path: str) -> tuple[dict[str, set[str]], dict[str, str]]:
    values: dict[str, set[str]] = {}
    texts: dict[str, str] = {}
    for c in table_rows(path):
        if re.fullmatch(r"[FD]-\d+[a-z]?", c[0]):
            texts[c[0]] = " ".join(c)
            vals = set()
            for n in re.findall(r"\d[\d,]*\.?\d*", texts[c[0]]):
                n = n.replace(",", "")
                vals |= {n, n.rstrip("0").rstrip(".") if "." in n else n}
            values[c[0]] = vals
    return values, texts


def load_ng(path: str | None) -> tuple[set[str], set[str]]:
    chars: set[str] = set()
    words: set[str] = set()
    if path:
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("文字（エラー）"):
                chars |= {ch for tok in re.split(r"[:：\s]+", line)[1:] for ch in tok}
            elif line.startswith("語（エラー）"):
                body = re.split(r"[:：]", line, maxsplit=1)
                words |= {w.strip() for w in body[-1].split("／") if w.strip()} if len(body) > 1 else set()
    return chars, words


def load_annex(name: str):
    if not (ROOT / "annex" / name).is_dir():
        raise ValueError(f"別冊「{name}」がない")
    path = ROOT / "annex" / name / "check.py"
    if not path.is_file():
        return None
    spec = importlib.util.spec_from_file_location(f"annex_{name}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check_flow(sections: list[dict[str, Any]], structure: str | None, explains: set[str] = frozenset()) -> list[str]:
    """原則2・3・4・6：冒頭で伝える、前提を先に説明する、区間ごとに分かる、最後に答える。"""
    errors: list[str] = []
    rows = [r for s in sections for r in s["rows"]]
    for role in ("何の動画か", "得るもの"):
        hit = [r for r in rows if role in r["roles"]]
        if not hit:
            errors.append(f"冒頭: 役目「{role}」の行がない")
        elif hit[0]["start"] > OPENING_LIMIT_SEC[role]:
            errors.append(f"冒頭: 「{role}」が {hit[0]['start']:.1f} 秒から始まる（{OPENING_LIMIT_SEC[role]:.0f} 秒まで）")
        elif not hit[0]["options"] and "「" not in hit[0]["visual"]:
            errors.append(f"冒頭: 「{role}」の行に、セリフも画面の文字もない")
    if sections and not any("答え" in r["roles"] for r in sections[-1]["rows"]):
        errors.append("締め: 最後の区間に、役目「答え」の行がない（冒頭の約束に答えていない）")
    for i, s in enumerate(sections):
        sec = sum(r["dur"] or 0.0 for r in s["rows"])
        useful = {"意味", "答え", "手順", "前提"} | explains
        if sec > LONG_SECTION_SEC and not any(useful & set(r["roles"]) for r in s["rows"]):
            errors.append(f"区間{i + 1}「{s['name']}」: {sec:.0f} 秒あるのに、分かることを言う行（意味・前提・手順・答え）がない")
    if structure:
        for c in table_under(structure, "前提"):
            for term in [t for t in c[0].split("／") if t]:
                used = [r for r in rows if any(term in o for o in r["options"])]
                told = [r for r in used if "前提" in r["roles"]]
                if used and not told:
                    errors.append(f"前提: 「{term}」を使っているが、役目「前提」の行で説明していない")
                elif told and used[0]["start"] < told[0]["start"]:
                    errors.append(f"前提: 「{term}」を、説明する前の {used[0]['id']} で使っている")
    return errors


def check_rows(sections, facts, known, prof, ng, annex_roles) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    values, texts = facts
    max_cps = float(prof.get("reading_cps_max", 10.0))
    warn_cps = float(prof.get("reading_cps_warn", 7.0))
    speech_cps = float(prof.get("speech_chars_per_sec", 8.0))
    fixed = [str(p) for p in (prof.get("teikei_patterns") or []) if str(p).strip()]
    ids_seen: set[str] = set()
    silent = 0.0
    for r in (r for s in sections for r in s["rows"]):
        cid = r["id"]
        if cid in ids_seen:
            errors.append(f"{cid}: カットの番号が重なっている")
        ids_seen.add(cid)
        if r["dur"] is None:
            errors.append(f"{cid}: 尺が数値でない「{r['dur_s']}」")
        dur = r["dur"] or 0.0
        if r["vtype"] not in VISUAL_TYPES:
            errors.append(f"{cid}: 画の種別「{r['vtype']}」が決まりの8種にない")
        bad = [x for x in r["roles"] if x not in CORE_ROLES | annex_roles]
        if not r["roles"] or bad:
            errors.append(f"{cid}: 役目「{r['role_s']}」が使えない（別冊の役目なら --annex を付ける）")
        for t in r["ids"]:
            if t not in known:
                errors.append(f"{cid}: 番号 {t} が、ファクト表にも別冊の表にもない")
        allowed = set().union(*[values.get(t, set()) for t in r["ids"]]) if r["ids"] else set()
        spoken = re.sub(r"[A-Z]-\d+[a-z]?|受付\s*\d+\s*番|\d+\s*[行番つ]目|候補\d", "", r["serif"] + " " + r["visual"])
        for n in re.findall(r"\d[\d,]*\.?\d*", spoken):
            n = n.replace(",", "")
            plain = n.rstrip("0").rstrip(".") if "." in n else n
            if (len(n.replace(".", "")) >= 2 or "." in n) and not {n, plain} & allowed:
                errors.append(f"{cid}: 数値「{n}」が、付けた番号の事実と合わない")
        if r["options"] and not r["ids"] and not set(r["roles"]) & NO_ID_ROLES:
            errors.append(f"{cid}: セリフに、裏付けの番号がない")
        for ch in ng[0]:
            if ch in r["serif"]:
                errors.append(f"{cid}: 禁止文字「{ch}」")
        for w in ng[1]:
            if w in r["serif"]:
                errors.append(f"{cid}: 禁止語「{w}」")
        if fixed and r["roles"][:1] == ["定型"] and r["options"] and not any(re.match(p, r["serif"]) for p in fixed):
            errors.append(f"{cid}: 番組の定型の一覧にない文「{r['serif'][:20]}」")
        cited = " ".join(texts.get(t, "") for t in r["ids"])
        for q in QUANTIFIERS:
            if q in r["serif"] and r["ids"] and q not in cited:
                warnings.append(f"{cid}: 「{q}」が、付けた番号の事実より強い言い方になっていないか")
        quoted = "".join(q for q in re.findall(r"「([^」]*)」", r["visual"]))
        if re.search(r"[A-Z]-\d+", quoted):
            errors.append(f"{cid}: 画面の文字に、制作側の番号が出ている")
        need = len(quoted) / 7.0 + 0.5 if quoted else 0.0
        if need > dur:
            warnings.append(f"{cid}: 画面の文字を読む時間が足りない（{need:.1f} 秒必要、尺 {dur} 秒）")
        longest = max((len(o) for o in r["options"]), default=0)
        cps = longest / max(dur - r["pause"], 0.1)
        if longest and cps > max_cps:
            errors.append(f"{cid}: セリフが速すぎる（{cps:.1f} 字/秒、上限 {max_cps:.0f}）")
        elif longest and cps > warn_cps:
            warnings.append(f"{cid}: セリフが速め（{cps:.1f} 字/秒）")
        if any(o.count("。") >= 3 for o in r["options"]):
            warnings.append(f"{cid}: 1つのセリフが3文以上")
        rest = dur - longest / speech_cps - r["pause"]
        if longest and rest > 4.0:
            warnings.append(f"{cid}: セリフの後、画が {rest:.1f} 秒止まる")
        silent = 0.0 if longest else silent + dur
        if silent > 5.0:
            warnings.append(f"{cid}: セリフのない時間が {silent:.1f} 秒続く")
            silent = 0.0
        if "意味" in r["roles"] and r["vtype"] in REAL_TYPES and not POINTING_RE.search(r["visual"]):
            warnings.append(f"{cid}: どこを見ればよいかの印も、比べる相手も映像欄にない")
        for word, ok in (("図のとおり", {"図解"}), ("映像のとおり", REAL_TYPES)):
            if word in r["serif"] and r["vtype"] not in ok:
                errors.append(f"{cid}: 「{word}」と言っているが、画の種別は「{r['vtype']}」")
    return errors, warnings


def check_screen(sections, whole, prof, texts) -> tuple[list[str], list[str]]:
    """見出し・発言・留保。"""
    errors: list[str] = []
    warnings: list[str] = []
    speakers = {str(s.get("name", "") if isinstance(s, dict) else s).strip() for s in (prof.get("speakers") or [])} - {""}
    quotes = {str(x) for x in (prof.get("quote_review_fact_ids") or [])}
    quotes |= {k for k, t in texts.items() if "ユーザー発言" in t or "要検閲" in t}
    notes = "\n".join(l for l in whole.splitlines() if l.strip().startswith("留保"))
    for i, s in enumerate(sections):
        free = s["heading"].startswith("なし")
        if not s["heading"]:
            errors.append(f"区間{i + 1}: 「見出し：」の行がない")
        elif not free and len(s["name"]) > 10:
            warnings.append(f"区間{i + 1}: 見出し「{s['name']}」が {len(s['name'])} 字（10字まで）")
        run, first = 0.0, True
        for r in s["rows"]:
            now = NOW_RE.findall(r["visual"])
            if not free and r["vtype"] not in ("タイトル", "進行役のみ"):
                if first and not now:
                    errors.append(f"{r['id']}: 区間の最初のカットに【今：】がない")
                first = False
                run = (r["dur"] or 0.0) if now else run + (r["dur"] or 0.0)
                if run >= 30.0:
                    warnings.append(f"{r['id']}: 【今：】が {run:.0f} 秒変わっていない")
                    run = 0.0
            for t in now:
                if len(t) > 16:
                    warnings.append(f"{r['id']}: 【今：{t}】が {len(t)} 字（16字まで）")
            bubbles = BUBBLE_RE.findall(r["visual"])
            if not bubbles and "発言は出さない" not in r["visual"]:
                named = [n for n in speakers if re.search(rf"{re.escape(n)}(?:[：:]|[^「」、。]{{0,6}}の(?:{SPEECH_WORDS}))", r["visual"])]
                if quotes & set(r["ids"]) or (named and "「" in r["visual"]):
                    errors.append(f"{r['id']}: 人の発言が、【吹き出し：話者「文」】になっていない")
            for who, text in bubbles:
                if not who.strip() or not text:
                    errors.append(f"{r['id']}: 吹き出しに、話者か文がない")
                elif speakers and who.strip() not in speakers:
                    errors.append(f"{r['id']}: 話者「{who.strip()}」が、番組の設定にない")
            if quotes & set(r["ids"]) and "検閲" not in notes:
                errors.append(f"{r['id']}: 公開の確認が要る発言を使っているのに、留保に「検閲」がない")
            drawn = set(re.findall(r"作図[A-Z]", r["visual"]))
            if r["vtype"] == "図解" and "要作図" not in notes:
                errors.append(f"{r['id']}: 図解があるのに、留保に「要作図」がない")
            elif drawn - set(re.findall(r"作図[A-Z]", notes)):
                errors.append(f"{r['id']}: {sorted(drawn)} が、留保の要作図の一覧にない")
    return errors, warnings


def run(scripts, facts_path, structure=None, profile=None, ng=None, annex=None) -> dict[str, Any]:
    prof = profile or {}
    sections, whole = load_sections(scripts)
    if not sections:
        return {"passed": False, "errors": ["台本の表が読めない"], "warnings": [], "summary": {}}
    facts = load_facts(facts_path)
    known = set(facts[0])
    mods = []
    for name, source in (annex or {}).items():
        mod = load_annex(name)
        if mod:
            if source and hasattr(mod, "known_ids"):
                known |= mod.known_ids(source)
            mods.append((mod, source))
    roles = set().union(*[getattr(m, "ROLES", set()) for m, _ in mods]) if mods else set()
    structure_text = Path(structure).read_text(encoding="utf-8") if structure else None
    explains = set().union(*[getattr(m, "EXPLAINS", set()) for m, _ in mods]) if mods else set()
    errors = check_flow(sections, structure_text, explains)
    warnings: list[str] = []
    for e, w in [check_rows(sections, facts, known, prof, load_ng(ng), roles), check_screen(sections, whole, prof, facts[1])]:
        errors += e
        warnings += w
    for mod, source in mods:
        e, w = mod.check(sections, source, prof)
        errors += e
        warnings += w
    rows = [r for s in sections for r in s["rows"]]
    total = sum(r["dur"] or 0.0 for r in rows)
    return {
        "passed": not errors, "errors": errors, "warnings": warnings,
        "summary": {"rows": len(rows), "total_sec": round(total, 2), "headings": [s["heading"] for s in sections]},
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="解説動画の台本の機械検査")
    ap.add_argument("script", nargs="+")
    ap.add_argument("--facts", required=True)
    ap.add_argument("--structure")
    ap.add_argument("--profile")
    ap.add_argument("--ng")
    ap.add_argument("--annex", action="append", default=[], metavar="名前[=表]", help="使う別冊。humor=neta.md のように表も渡せる")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    try:
        prof = yaml.safe_load(Path(args.profile).read_text(encoding="utf-8")) if args.profile else {}
        if prof is not None and not isinstance(prof, dict):
            raise ValueError("番組の設定が、項目名と値の形になっていない")
        annex = {a.partition("=")[0]: a.partition("=")[2] or None for a in args.annex}
        result = run(args.script, args.facts, args.structure, prof, args.ng, annex)
    except (OSError, ValueError, yaml.YAMLError) as exc:
        print(f"エラー: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        s = result["summary"]
        if s:
            print(f"{s['rows']} カット、{s['total_sec']:.1f} 秒")
            print("見出しだけを順に読む: " + " → ".join(s["headings"]))
        for label, key in (("エラー", "errors"), ("警告", "warnings")):
            print(f"{label}: {len(result[key])} 件")
            for x in result[key]:
                print("  " + x)
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
