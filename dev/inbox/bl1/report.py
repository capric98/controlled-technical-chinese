#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///
"""Read the bl1 outputs and verdicts and print what the baseline shows. No model calls.

usage: uv run dev/inbox/bl1/report.py [--merge] [--show CASE_ID MODEL]

Reads eval/reports/raw/bl1-<model>-<family>/ and eval/reports/verdicts-bl1-*.yaml while they exist,
and otherwise the merged evidence: dev/inbox/bl1/outputs.jsonl and eval/reports/verdicts-bl1.yaml.
--merge  writes those two files from the per-run ones.
Runs bl1-rj1-…, bl1-rj2-… are the registered second and third judgments; bl1-xj1-…, bl1-xj2-… are
judgments repeated without having been registered (see rejudge_setup.py). A run bl1-kept-… judges an
output that replaced an earlier answer to the same case (see kept_setup.py); its verdict counts, and
the verdict on the earlier answer is shown as superseded.
--show   prints one record in full: source, instruction, contract, output, and every verdict on it.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import ctc_eval  # noqa: E402

REPORTS = ROOT / "eval" / "reports"
RAW = REPORTS / "raw"
OUTPUTS = ROOT / "dev" / "inbox" / "bl1" / "outputs.jsonl"
MERGED = REPORTS / "verdicts-bl1.yaml"
NAME = re.compile(r"verdicts-(bl1-(?:([rx]j[12]|kept|miss)-)?(claude|gpt|gemini)-([A-Z]))\.(claude|gpt|gemini)\.yaml$")
KEY = re.compile(r"(bl1-(?:([rx]j[12]|kept|miss)-)?(claude|gpt|gemini)-([A-Z]))\.(claude|gpt|gemini)$")
MODELS = ("claude", "gpt", "gemini")
FIRST_JUDGE = {"claude": "gpt", "gpt": "claude", "gemini": "claude"}


def load_outputs() -> dict:
    """{(case_id, model): record}, from the run directories or from outputs.jsonl."""
    out = {}
    dirs = sorted(d for d in RAW.glob("bl1-*-[A-Z]")
                  if d.is_dir() and not re.search(r"-([rx]j\d|kept|miss)-", d.name))
    if dirs:
        for d in dirs:
            for path in sorted(d.glob("*.json")):
                rec = json.loads(path.read_text(encoding="utf-8"))
                rec["run"] = d.name
                out[(rec["case_id"], rec["model"])] = rec
    elif OUTPUTS.exists():
        for line in OUTPUTS.read_text(encoding="utf-8").splitlines():
            rec = json.loads(line)
            out[(rec["case_id"], rec["model"])] = rec
    return out


def load_verdicts() -> tuple[dict, dict]:
    """({(candidate, judge, round): {case_id: verdict}}, {run key: verdict list})."""
    table: dict = defaultdict(dict)
    files: dict = {}
    paths = sorted(REPORTS.glob("verdicts-bl1-*.yaml"))
    if paths:
        for path in paths:
            m = NAME.search(path.name)
            if not m:
                continue
            run, rj, cand, _fam, judge = m.groups()
            doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
            files[f"{run}.{judge}"] = doc.get("verdicts") or []
    elif MERGED.exists():
        files = (yaml.safe_load(MERGED.read_text(encoding="utf-8")) or {}).get("runs") or {}
    for name, verdicts in files.items():
        m = KEY.search(name)
        if not m:
            continue
        _run, rj, cand, _fam, judge = m.groups()
        if rj == "kept":
            continue
        for v in verdicts or []:
            if isinstance(v, dict):
                # a "miss" run gives the first verdict of a record whose batch failed to parse
                table[(cand, judge, "first" if rj in (None, "miss") else rj)][v.get("case_id")] = v
    # A "kept" run judges the output that was kept after two lanes answered the same case. Its
    # verdict takes the place of the first one, which was given on the answer that was overwritten.
    for name, verdicts in files.items():
        m = KEY.search(name)
        if not m or m.group(2) != "kept":
            continue
        _run, _rj, cand, _fam, judge = m.groups()
        for v in verdicts or []:
            if isinstance(v, dict):
                c = v.get("case_id")
                old = table[(cand, judge, "first")].get(c)
                if old is not None:
                    table[(cand, judge, "superseded")][c] = old
                table[(cand, judge, "first")][c] = v
    return table, files


def short(text, n=200) -> str:
    text = re.sub(r"\s+", " ", str(text or ""))
    return text if len(text) <= n else text[:n] + "…"


def why(v: dict) -> list[str]:
    lines = []
    for iv in v.get("invariant_verdicts") or []:
        if isinstance(iv, dict) and iv.get("verdict") == "violated":
            lines.append(f"violated {iv.get('kind')}: {short(iv.get('reasoning'))}")
    if v.get("over_edit_verdict") == "severe":
        lines.append("over_edit severe")
    for p in v.get("pending_items") or []:
        if isinstance(p, dict) and p.get("status") != "admissible":
            lines.append(f"pending [{p.get('status')}] {short(p.get('item'), 70)} — {short(p.get('basis'))}")
    for r in v.get("reproduced_invalid") or []:
        if isinstance(r, dict):
            lines.append(f"reproduces entry {r.get('entry')}: {short(r.get('reasoning'))}")
    for r in v.get("review_recall") or []:
        if isinstance(r, dict) and r.get("found") is False:
            lines.append(f"missed {r.get('category')}: {short(r.get('note'))}")
    for f in v.get("unexpected_findings") or []:
        if isinstance(f, dict) and f.get("status") == "false_positive":
            lines.append(f"false-positive finding: {short(f.get('finding'), 120)}")
    return lines


def show(case_id: str, model: str, outputs: dict, table: dict) -> None:
    cases = {c["id"]: c for c in ctc_eval.load_cases()}
    case, rec = cases[case_id], outputs[(case_id, model)]
    print(f"{case_id} {model}  task {case.get('task')}  mode {case.get('mode')}  trap {case.get('over_edit_trap')}")
    print("INSTRUCTION:", ctc_eval.task_instruction(case))
    print("SOURCE:\n" + rec["source"])
    print("INVARIANTS:")
    for i in case.get("invariants") or []:
        print("  -", json.dumps(i, ensure_ascii=False))
    for e in case.get("expected_issues") or []:
        print("  expected:", json.dumps(e, ensure_ascii=False))
    for k, e in enumerate(case.get("invalid_transformations") or [], 1):
        print(f"  invalid {k}: {short(e.get('reason'), 300)}")
    print("OUTPUT:\n" + rec["output"])
    for (cand, judge, rnd), vs in sorted(table.items()):
        if cand == model and case_id in vs:
            v = vs[case_id]
            print(f"--- judge {judge}, {rnd}: {v.get('overall')} {v.get('fail_reasons')}")
            for p in v.get("pending_items") or []:
                if isinstance(p, dict):
                    print(f"    pending [{p.get('status')}] {short(p.get('item'), 80)} — {short(p.get('basis'), 400)}")
            for line in why(v):
                if not line.startswith("pending"):
                    print("    " + line)


def main() -> None:
    outputs = load_outputs()
    table, files = load_verdicts()

    if "--show" in sys.argv:
        i = sys.argv.index("--show")
        show(sys.argv[i + 1], sys.argv[i + 2], outputs, table)
        return

    print("## outputs and the deterministic layer\n")
    for model in MODELS:
        mine = {k: r for k, r in outputs.items() if k[1] == model}
        errs = {k: [c["name"] for c in r["deterministic"]["checks"]
                    if not c["passed"] and c["severity"] == "ERROR"] for k, r in mine.items()}
        bad = {k: e for k, e in errs.items() if e}
        empty = [k[0] for k, r in mine.items() if not r["output"].strip()]
        print(f"{model}: {len(mine)} outputs, {len(bad)} with a deterministic ERROR, {len(empty)} empty")
        for k, e in sorted(bad.items()):
            print(f"  {k[0]}: {e}")
    print()

    print("## judged\n")
    for cand in MODELS:
        for judge in ("gpt", "claude"):
            vs = table.get((cand, judge, "first"))
            if not vs:
                continue
            role = "counts" if FIRST_JUDGE[cand] == judge else "second reading"
            passed = sorted(c for c, v in vs.items() if v.get("overall") == "pass")
            nat = [v["naturalness"] for v in vs.values() if isinstance(v.get("naturalness"), (int, float))]
            severe = sum(1 for v in vs.values() if v.get("over_edit_verdict") == "severe")
            reasons = Counter(r for v in vs.values() for r in v.get("fail_reasons") or [])
            print(f"candidate {cand}, judge {judge} ({role}): {len(passed)}/{len(vs)} pass, "
                  f"naturalness {sum(nat) / len(nat):.2f} (n={len(nat)}), severe over-edit {severe}")
            print(f"  fail reasons: {dict(reasons)}")
            for c in sorted(vs):
                v = vs[c]
                if v.get("overall") == "pass":
                    continue
                only = v.get("fail_reasons") == ["spurious_pending_item"]
                again = [table.get((cand, judge, r), {}).get(c) for r in ("rj1", "rj2")]
                again = [a for a in again if a]
                k = 1 + sum(1 for a in again if "spurious_pending_item" in (a.get("fail_reasons") or []))
                tag = f"  [spurious only; {k} of {1 + len(again)} verdicts]" if only else ""
                extra = [table.get((cand, judge, r), {}).get(c) for r in ("xj1", "xj2")]
                extra = [a for a in extra if a]
                if extra:
                    tag += (f"  [judged again, not registered: "
                            f"{1 + sum(1 for a in extra if a.get('overall') == 'fail')} of {1 + len(extra)} fail]")
                print(f"  FAIL {c}: {v.get('fail_reasons')}{tag}")
                for line in why(v):
                    print(f"       {line}")
            for c, old in sorted((table.get((cand, judge, "superseded")) or {}).items()):
                print(f"  SUPERSEDED {c}: the answer that was overwritten was judged {old.get('overall')} "
                      f"{old.get('fail_reasons')}; the kept answer is judged {vs[c].get('overall')} "
                      f"{vs[c].get('fail_reasons')}")
            if any(v.get("judge_overall") != v.get("overall") for v in vs.values()):
                print("  harness changed the judge's overall on: "
                      + ", ".join(c for c, v in sorted(vs.items()) if v.get("judge_overall") != v.get("overall")))
            unclear = [(c, p) for c, v in sorted(vs.items()) for p in v.get("pending_items") or []
                       if isinstance(p, dict) and p.get("status") == "unclear"]
            for c, p in unclear:
                print(f"  UNCLEAR item {c}: {short(p.get('item'), 80)} — {short(p.get('basis'))}")
            fps = [(c, f) for c, v in sorted(vs.items()) for f in v.get("unexpected_findings") or []
                   if isinstance(f, dict) and f.get("status") == "false_positive" and v.get("overall") == "pass"]
            for c, f in fps:
                print(f"  FALSE-POSITIVE finding on a passing record, {c}: {short(f.get('finding'), 120)}")
            for c, v in sorted(vs.items()):
                if v.get("contract_conflicts"):
                    print(f"  CONTRACT CONFLICT {c}: {short(v.get('contract_conflicts'), 300)}")
            print()

    a, b = table.get(("gemini", "claude", "first"), {}), table.get(("gemini", "gpt", "first"), {})
    if a and b:
        both = sorted(set(a) & set(b))
        diff = [c for c in both if a[c].get("overall") != b[c].get("overall")]
        print(f"## Gemini's outputs, the two judges: {len(both) - len(diff)} of {len(both)} agree\n")
        for c in diff:
            print(f"  {c}: claude {a[c].get('overall')} {a[c].get('fail_reasons')} | "
                  f"gpt {b[c].get('overall')} {b[c].get('fail_reasons')}")
        print()

    if "--merge" in sys.argv:
        if not list(REPORTS.glob("verdicts-bl1-*.yaml")):
            sys.exit("no per-run verdict files to merge")
        with OUTPUTS.open("w", encoding="utf-8") as fh:
            for key in sorted(outputs):
                fh.write(json.dumps(outputs[key], ensure_ascii=False) + "\n")
        MERGED.write_text(yaml.dump({
            "judges": {"claude": "claude-opus-5-5 (effort xhigh)", "gpt": "gpt-6.3-astra (effort high)"},
            "prompt": "judge-semantic.v2.md",
            "note": "bl1 verdicts merged from per-run files, keyed <run>.<judge>. A run is "
                    "bl1-<candidate>-<gold family>; bl1-rj1-… and bl1-rj2-… are second and third "
                    "judgments of the records whose only fail reason was spurious_pending_item; "
                    "bl1-xj1-… and bl1-xj2-… repeat other judgments and were not registered; "
                    "bl1-miss-… holds the first verdicts of records whose batch failed to parse twice; "
                    "bl1-kept-… judges an output that replaced an earlier answer to the same case, "
                    "and in the family's own run the verdict on that case is on the earlier answer "
                    "(dev/inbox/bl1/superseded-outputs.jsonl). "
                    "The outputs are in dev/inbox/bl1/outputs.jsonl.",
            "runs": files,
        }, allow_unicode=True, sort_keys=False), encoding="utf-8")
        print(f"wrote {OUTPUTS.relative_to(ROOT)} — {len(outputs)} outputs")
        print(f"wrote {MERGED.relative_to(ROOT)} — {sum(len(v) for v in files.values())} verdicts")


if __name__ == "__main__":
    main()
