#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///
"""Read the bl1a verdicts and set them beside bl1's. No model calls.

usage: uv run dev/inbox/bl1a/report.py [--merge] [--items]

Reads eval/reports/verdicts-bl1a-*.yaml while they exist, and otherwise the merged
eval/reports/verdicts-bl1a.yaml. bl1's verdicts come from eval/reports/verdicts-bl1.yaml.
--merge  writes eval/reports/verdicts-bl1a.yaml from the per-run files.
--items  also prints every 「待确认」 item of the ten cases with its status in each judgment.

A run bl1a-MODEL holds a candidate's ten outputs on the amended cases; bl1a-rj1-MODEL and
bl1a-rj2-MODEL are the second and third judgments of the seven records of rule (a), bl1a-rk1-MODEL
and bl1a-rk2-MODEL those of the records of rule (b) (dev/inbox/bl1a/judge.sh).
"""
from __future__ import annotations

import importlib.util
import re
import sys
from collections import defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
REPORTS = ROOT / "eval" / "reports"
MERGED = REPORTS / "verdicts-bl1a.yaml"
KEY = re.compile(r"(bl1a-(?:(r[jk][12])-)?(claude|gpt|gemini))\.(claude|gpt|gemini)$")
MODELS = ("claude", "gpt", "gemini")
FIRST_JUDGE = {"claude": "gpt", "gpt": "claude", "gemini": "claude"}
AMENDED = ["G-A-003", "G-A-005", "G-L-007", "G-L-013", "G-P-001", "G-P-004", "G-R-014", "G-S-003",
           "G-T-101", "G-T-103"]

_spec = importlib.util.spec_from_file_location("bl1_report", ROOT / "dev" / "inbox" / "bl1" / "report.py")
bl1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bl1)


def load() -> tuple[dict, dict]:
    """({(candidate, judge, round): {case_id: verdict}}, {run key: verdict list})."""
    files: dict = {}
    paths = sorted(REPORTS.glob("verdicts-bl1a-*.yaml"))
    if paths:
        for path in paths:
            doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
            files[path.name.removeprefix("verdicts-").removesuffix(".yaml")] = doc.get("verdicts") or []
    elif MERGED.exists():
        files = (yaml.safe_load(MERGED.read_text(encoding="utf-8")) or {}).get("runs") or {}
    table: dict = defaultdict(dict)
    for name, verdicts in files.items():
        m = KEY.search(name)
        assert m, name
        _run, rj, cand, judge = m.groups()
        for v in verdicts or []:
            if isinstance(v, dict):
                # rk1, rk2 are the second and third judgments of rule (b); a record is in rj or in rk
                table[(cand, judge, (rj or "first").replace("rk", "rj"))][v.get("case_id")] = v
    return table, files


def cell(v: dict | None) -> str:
    if v is None:
        return "—"
    return "pass" if v.get("overall") == "pass" else "FAIL " + ",".join(v.get("fail_reasons") or [])


def main() -> None:
    old, _ = bl1.load_verdicts()
    new, files = load()

    for cand in MODELS:
        for judge in ("gpt", "claude"):
            first = new.get((cand, judge, "first"))
            if not first:
                continue
            role = "counts" if FIRST_JUDGE[cand] == judge else "second reading"
            before = old.get((cand, judge, "first"), {})
            print(f"## candidate {cand}, judge {judge} ({role})\n")
            missing = [c for c in AMENDED if c not in first]
            if missing:
                print(f"  NO VERDICT: {missing}")
            for c in AMENDED:
                if c not in first:
                    continue
                again = [new.get((cand, judge, r), {}).get(c) for r in ("rj1", "rj2")]
                again = [a for a in again if a]
                rep = ""
                if again:
                    fails = sum(1 for a in [first[c], *again] if a.get("overall") == "fail")
                    rep = f"   [{fails} of {1 + len(again)} judgments fail]"
                moved = "" if cell(before.get(c)).split()[0] == cell(first[c]).split()[0] else "   <- changed"
                print(f"  {c}: bl1 {cell(before.get(c))}  ->  bl1a {cell(first[c])}{rep}{moved}")
                for v in [first[c], *again]:
                    for line in bl1.why(v):
                        print(f"       {line}")
                if first[c].get("judge_overall") != first[c].get("overall"):
                    print("       the harness changed the judge's overall")
                if first[c].get("contract_conflicts"):
                    print(f"       contract conflict: {bl1.short(first[c].get('contract_conflicts'), 300)}")
                for iv in first[c].get("invariant_verdicts") or []:
                    if isinstance(iv, dict) and iv.get("verdict") == "unclear":
                        print(f"       unclear {iv.get('kind')}: {bl1.short(iv.get('reasoning'))}")
            # the 56: bl1's verdict on a case that was not amended, bl1a's on one that was
            both = {c: v for c, v in before.items() if c not in AMENDED} | first
            failing = sorted(c for c, v in both.items() if v.get("overall") != "pass")
            was = sorted(c for c, v in before.items() if v.get("overall") != "pass")
            print(f"\n  all cases: {len(both) - len(failing)}/{len(both)} pass "
                  f"(bl1: {len(before) - len(was)}/{len(before)})")
            print(f"  failing now:  {failing}")
            print(f"  failing in bl1: {was}\n")

    a, b = new.get(("gemini", "claude", "first"), {}), new.get(("gemini", "gpt", "first"), {})
    if a and b:
        diff = [c for c in AMENDED if c in a and c in b and a[c].get("overall") != b[c].get("overall")]
        print(f"## Gemini's ten outputs, the two judges: {len(AMENDED) - len(diff)} of {len(AMENDED)} agree\n")
        for c in diff:
            print(f"  {c}: claude {cell(a[c])} | gpt {cell(b[c])}")
        print()

    if "--items" in sys.argv:
        print("## 「待确认」 items of the ten cases, every judgment\n")
        for (cand, judge, rnd), vs in sorted(new.items()):
            for c in AMENDED:
                for p in (vs.get(c) or {}).get("pending_items") or []:
                    if isinstance(p, dict):
                        print(f"  {c} {cand}<-{judge} {rnd}: [{p.get('status')}] {bl1.short(p.get('item'), 60)}"
                              f" — {bl1.short(p.get('basis'), 160)}")
        print()

    if "--merge" in sys.argv:
        if not list(REPORTS.glob("verdicts-bl1a-*.yaml")):
            sys.exit("no per-run verdict files to merge")
        MERGED.write_text(yaml.dump({
            "judges": {"claude": "claude-opus-5-5 (effort xhigh)", "gpt": "gpt-6.3-astra (effort high)"},
            "prompt": "judge-semantic.v2.md",
            "note": "bl1a verdicts merged from per-run files, keyed <run>.<judge>. A run bl1a-<candidate> "
                    "holds that candidate's ten bl1 outputs on the cases amended by decision 016, judged "
                    "against the amended cases; bl1a-rj1-… and bl1a-rj2-… are second and third judgments "
                    "by the same judge of the seven records that decision 016 names, bl1a-rk1-… and "
                    "bl1a-rk2-… those of the other records whose first verdict was a fail "
                    "(dev/inbox/bl1a/judge.sh). The outputs are bl1's, unchanged, in "
                    "dev/inbox/bl1/outputs.jsonl.",
            "runs": files,
        }, allow_unicode=True, sort_keys=False), encoding="utf-8")
        print(f"wrote {MERGED.relative_to(ROOT)} — {sum(len(v) for v in files.values())} verdicts "
              f"in {len(files)} runs")


if __name__ == "__main__":
    main()
