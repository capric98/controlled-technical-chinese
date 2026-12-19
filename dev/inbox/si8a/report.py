#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///
"""Read the si8a verdicts and set them beside the verdicts the same outputs had before decision 018
amended four gold cases. No model calls.

usage: uv run dev/inbox/si8a/report.py [--merge] [--items] [--rule-b]

Reads eval/reports/verdicts-si8a.yaml when it exists and then the per-run files
eval/reports/verdicts-si8a-*.yaml over it. The earlier verdicts come from verdicts-bl1.yaml,
verdicts-bl1a.yaml (the old text: bl1a's for the ten cases decision 016 amended, bl1's for the rest) and
verdicts-si8.yaml (the new text, runs si8h-*).
--merge   writes eval/reports/verdicts-si8a.yaml from what was read.
--items   also prints every 「待确认」 item and unexpected finding of the four cases in each judgment.
--rule-b  prints the records of judge.sh's rule (b) as setup.py commands.

A run si8a-TEXT-MODEL holds a candidate's four outputs made with one text (old or new);
si8a-TEXT-rj1-MODEL and -rj2- are the second and third judgments of the five records of rule (a),
si8a-TEXT-rk1-MODEL and -rk2- those of rule (b) (dev/inbox/si8a/judge.sh).
"""
from __future__ import annotations

import re
import sys
from collections import defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
REPORTS = ROOT / "eval" / "reports"
MERGED = REPORTS / "verdicts-si8a.yaml"
KEY = re.compile(r"si8a-(old|new)-(?:(r[jk][12])-)?(claude|gpt|gemini)\.(claude|gpt|gemini)$")
MODELS = ("claude", "gpt", "gemini")
TEXTS = ("old", "new")
FIRST_JUDGE = {"claude": "gpt", "gpt": "claude", "gemini": "claude"}
AMENDED = ["G-L-012", "G-R-007", "G-S-001", "G-T-101"]
RULE_A = {("new", "claude", "G-L-012"), ("new", "gpt", "G-L-012"), ("new", "gpt", "G-R-007"),
          ("new", "gemini", "G-T-101"), ("old", "gemini", "G-T-101")}


def runs_of(name: str) -> dict:
    return (yaml.safe_load((REPORTS / name).read_text(encoding="utf-8")) or {}).get("runs") or {}


def load() -> tuple[dict, dict]:
    """({(text, candidate, judge, round): {case_id: verdict}}, {run key: verdict list})."""
    files: dict = {}
    if MERGED.exists():
        files = dict(runs_of(MERGED.name))
    for path in sorted(REPORTS.glob("verdicts-si8a-*.yaml")):
        doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        files[path.name.removeprefix("verdicts-").removesuffix(".yaml")] = doc.get("verdicts") or []
    table: dict = defaultdict(dict)
    for name, verdicts in files.items():
        m = KEY.search(name)
        assert m, name
        text, rj, cand, judge = m.groups()
        for v in verdicts or []:
            if isinstance(v, dict):
                # rk1, rk2 are the second and third judgments of rule (b); a record is in rj or in rk
                rnd = {"rj1": "second", "rk1": "second", "rj2": "third", "rk2": "third"}.get(rj, "first")
                table[(text, cand, judge, rnd)][v.get("case_id")] = v
    return table, files


def earlier() -> dict:
    """{(text, candidate): {case_id: first verdict of the judge that counts, before decision 018}}."""
    out: dict = {(t, m): {} for t in TEXTS for m in MODELS}
    # bl1, as dev/inbox/bl1/report.py reads it: a "miss" run gives the first verdict of a record whose batch
    # failed to parse, and a "kept" run's verdict takes the place of the first one (the output it judges
    # replaced an earlier answer to the same case, and it is the one in dev/inbox/bl1/outputs.jsonl).
    bl1 = runs_of("verdicts-bl1.yaml")
    for kinds in ((None, "miss"), ("kept",)):
        for key, verdicts in bl1.items():
            m = re.fullmatch(r"bl1-(?:(kept|miss)-)?(claude|gpt|gemini)-[A-Z]\.(claude|gpt|gemini)", key)
            if m and m.group(1) in kinds and FIRST_JUDGE[m.group(2)] == m.group(3):
                for v in verdicts or []:
                    if isinstance(v, dict):
                        out[("old", m.group(2))][v["case_id"]] = v
    for key, verdicts in runs_of("verdicts-bl1a.yaml").items():
        m = re.fullmatch(r"bl1a-(claude|gpt|gemini)\.(claude|gpt|gemini)", key)
        if m and FIRST_JUDGE[m.group(1)] == m.group(2):
            for v in verdicts or []:
                if isinstance(v, dict):
                    out[("old", m.group(1))][v["case_id"]] = v
    for key, verdicts in runs_of("verdicts-si8.yaml").items():
        m = re.fullmatch(r"si8h-(claude|gpt|gemini)-[ALPRST]\.(claude|gpt|gemini)", key)
        if m and FIRST_JUDGE[m.group(1)] == m.group(2):
            for v in verdicts or []:
                if isinstance(v, dict):
                    out[("new", m.group(1))][v["case_id"]] = v
    return out


def ok(v: dict | None) -> bool | None:
    return None if v is None else v.get("overall") == "pass"


def cell(v: dict | None) -> str:
    if v is None:
        return "—"
    return "pass" if ok(v) else "FAIL " + ",".join(v.get("failure_kinds") or [])


def main() -> None:
    table, files = load()
    before = earlier()
    rule_b = []
    for text in TEXTS:
        label = "the text released before 2026-12-18 (bl1's outputs)" if text == "old" else \
            "the text adopted on 2026-12-18 (its full run)"
        print(f"## {text}: {label}\n")
        for cand in MODELS:
            judge = FIRST_JUDGE[cand]
            now = table.get((text, cand, judge, "first"), {})
            prior = before[(text, cand)]
            assert len(prior) == 56, (text, cand, len(prior))
            total_before = sum(ok(v) for v in prior.values())
            total_now = total_before
            for case_id in AMENDED:
                v0, v1 = prior.get(case_id), now.get(case_id)
                rounds = [table.get((text, cand, judge, r), {}).get(case_id) for r in ("first", "second", "third")]
                rounds = [r for r in rounds if r is not None]
                k = sum(not ok(r) for r in rounds)
                if v1 is not None:
                    total_now += int(ok(v1)) - int(ok(v0))
                mark = "(a)" if (text, cand, case_id) in RULE_A else "   "
                diff = "" if v1 is None or ok(v0) == ok(v1) else "   <-- changed"
                print(f"  {cand:6s} {case_id} {mark} before: {cell(v0):60s} now: {cell(v1)}"
                      f"   [{k} of {len(rounds)} judgments fail]{diff}")
                if v1 is not None and (text, cand, case_id) not in RULE_A and (not ok(v1) or ok(v0) != ok(v1)):
                    rule_b.append((text, cand, case_id))
            print(f"  {cand:6s} pass of 56, judge {judge}: before {total_before}, under the amended cases {total_now}\n")
        second = table.get((text, "gemini", "gpt", "first"), {})
        if second:
            first = table.get((text, "gemini", "claude", "first"), {})
            agree = sum(ok(first.get(c)) == ok(second.get(c)) for c in AMENDED if c in first and c in second)
            print(f"  Gemini's four outputs, GPT's second reading: "
                  f"{[c + ' ' + cell(second.get(c)) for c in AMENDED]}; agrees with Opus on {agree} of 4\n")
    if "--rule-b" in sys.argv:
        by: dict = defaultdict(list)
        for text, cand, case_id in rule_b:
            by[(text, cand)].append(case_id)
        print("rule (b):", rule_b or "no record")
        for (text, cand), ids in by.items():
            print(f"  uv run dev/inbox/si8a/setup.py again-b {text} {cand} {' '.join(ids)}")
    if "--items" in sys.argv:
        for (text, cand, judge, rnd), verdicts in sorted(table.items()):
            for case_id, v in sorted(verdicts.items()):
                print(f"\n== {text} {cand} {case_id}, judge {judge}, {rnd}: {cell(v)}")
                for iv in v.get("invariant_verdicts") or []:
                    if iv.get("verdict") != "preserved":
                        print(f"   invariant [{iv.get('kind')}] {iv.get('verdict')}: {(iv.get('reasoning') or '')[:260]}")
                for it in v.get("pending_items") or []:
                    print(f"   item [{it.get('status')}] {(it.get('item') or '')[:70]} — {(it.get('basis') or '')[:200]}")
                for f in v.get("unexpected_findings") or []:
                    print(f"   finding: {str(f)[:260]}")
    if "--merge" in sys.argv:
        if not files:
            sys.exit("no verdicts to merge")
        MERGED.write_text(yaml.dump({
            "judges": {"claude": "claude-opus-5-5 (effort xhigh)", "gpt": "gpt-6.3-astra (effort high)"},
            "prompt": "judge-semantic.v2.md",
            "note": "si8a: the outputs on the four gold cases that decision 018 amended (G-L-012, G-R-007, "
                    "G-S-001, G-T-101), judged under the amended cases. Keyed <run>.<judge>. A run is "
                    "si8a-<text>-<candidate model>: old is the text released before 2026-12-18 (bl1's outputs), "
                    "new is the text adopted on that day (the outputs of its full run, si8h). -rj1-/-rj2- and "
                    "-rk1-/-rk2- are second and third judgments by the judge that counts "
                    "(dev/inbox/si8a/judge.sh). No candidate was called.",
            "runs": files,
        }, allow_unicode=True, sort_keys=False), encoding="utf-8")
        print(f"wrote {MERGED.relative_to(ROOT)} — {sum(len(v) for v in files.values())} verdicts")


if __name__ == "__main__":
    main()
