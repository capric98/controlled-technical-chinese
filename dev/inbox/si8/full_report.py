#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///
"""Set the verdicts on the candidate's full run (si8f) beside the baseline's. No model calls.

usage: uv run dev/inbox/si8/full_report.py [--why] [--rejudge] [--merge]

The baseline of a case and model is the first verdict of the judge that counts: bl1a's for the ten
cases that decision 016 amended, bl1's for the other 46 (eval/reports/verdicts-bl1.yaml,
verdicts-bl1a.yaml). The candidate's verdicts come from eval/reports/verdicts-si8f-*.yaml while they
exist, and otherwise from the merged eval/reports/verdicts-si8.yaml.
A run si8f-MODEL-FAMILY holds one model's outputs on one gold family; si8f-rj1-MODEL and
si8f-rj2-MODEL are the second and third judgments of the records that dev/inbox/si8/full.sh names.
--why      prints the reasons of every verdict that fails or that moved.
--rejudge  copies the outputs of those records into raw run directories si8f-rj1-MODEL and
           si8f-rj2-MODEL, ready for `full.sh judge`.
--merge    writes eval/reports/verdicts-si8.yaml from the per-run files.
"""
from __future__ import annotations

import importlib.util
import re
import shutil
import sys
from collections import defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
REPORTS = ROOT / "eval" / "reports"
RAW = REPORTS / "raw"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fullruns import FULL_RUNS, MERGED_NAME, PFX  # noqa: E402

# Which full run: SI8_FULL=si8f is the run on candidate v6, si8g (the default) the run on the proposed text.
MERGED = REPORTS / MERGED_NAME[PFX]
KEY = re.compile(rf"({PFX}-(?:(rj[12])-)?(claude|gpt|gemini)(?:-([A-Z]))?)\.(claude|gpt|gemini)$")
MODELS = ("claude", "gpt", "gemini")
FIRST_JUDGE = {"claude": "gpt", "gpt": "claude", "gemini": "claude"}


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


bl1 = _load("bl1_report", "dev/inbox/bl1/report.py")
bl1a = _load("bl1a_report", "dev/inbox/bl1a/report.py")


def baseline() -> dict:
    """{(candidate, judge): {case_id: first verdict}} — bl1, with bl1a on the amended cases."""
    old, _ = bl1.load_verdicts()
    new, _ = bl1a.load()
    out: dict = {}
    for cand in MODELS:
        for judge in ("claude", "gpt"):
            first = dict(old.get((cand, judge, "first"), {}))
            first.update(new.get((cand, judge, "first"), {}))
            if first:
                out[(cand, judge)] = first
    return out


def load() -> tuple[dict, dict]:
    """({(candidate, judge, round): {case_id: verdict}}, {run key: verdict list})."""
    # The merged file first, then the per-run files over it: a run judged after an earlier merge (Opus's
    # judgment of Gemini's outputs on v9, made after GPT's second reading had been merged) is added to what
    # the merged file holds and does not replace it.
    files: dict = {}
    if MERGED.exists():
        files = dict((yaml.safe_load(MERGED.read_text(encoding="utf-8")) or {}).get("runs") or {})
    for path in sorted(REPORTS.glob(f"verdicts-{PFX}-*.yaml")):
        doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        files[path.name.removeprefix("verdicts-").removesuffix(".yaml")] = doc.get("verdicts") or []
    table: dict = defaultdict(dict)
    for name, verdicts in files.items():
        m = KEY.search(name)
        assert m, name
        _run, rj, cand, _fam, judge = m.groups()
        for v in verdicts or []:
            if isinstance(v, dict):
                table[(cand, judge, rj or "first")][v.get("case_id")] = v
    return table, files


def ok(v: dict | None) -> bool | None:
    return None if v is None else v.get("overall") == "pass"


def cell(v: dict | None) -> str:
    if v is None:
        return "—"
    return "pass" if v.get("overall") == "pass" else "FAIL " + ",".join(v.get("fail_reasons") or [])


def family(case_id: str) -> str:
    return case_id.split("-")[1]


def main() -> None:
    base = baseline()
    new, files = load()
    todo: dict = defaultdict(list)

    for cand in MODELS:
        for judge in ("gpt", "claude"):
            first = new.get((cand, judge, "first"))
            if not first:
                continue
            counts = FIRST_JUDGE[cand] == judge
            before = base.get((cand, judge), {})
            cases = sorted(before)
            print(f"## candidate {cand}, judge {judge} ({'counts' if counts else 'second reading'})\n")
            missing = [c for c in cases if c not in first]
            if missing:
                print(f"  NO VERDICT YET ({len(missing)}): {missing}\n")
            judged = [c for c in cases if c in first]
            passed = [c for c in judged if ok(first[c])]
            was = [c for c in judged if ok(before[c])]
            print(f"  pass: {len(passed)}/{len(judged)}   baseline on the same cases: {len(was)}/{len(judged)}")
            for label, pick in (("fail -> pass", lambda c: not ok(before[c]) and ok(first[c])),
                                ("pass -> FAIL", lambda c: ok(before[c]) and not ok(first[c])),
                                ("fail -> FAIL", lambda c: not ok(before[c]) and not ok(first[c]))):
                hit = [c for c in judged if pick(c)]
                print(f"  {label}: {hit}")
                for c in hit:
                    again = [v for v in (new.get((cand, judge, r), {}).get(c) for r in ("rj1", "rj2")) if v]
                    rep = ""
                    if again:
                        fails = sum(1 for a in [first[c], *again] if not ok(a))
                        rep = f"   [{fails} of {1 + len(again)} judgments fail]"
                    print(f"    {c}: baseline {cell(before[c])}  ->  candidate {cell(first[c])}{rep}")
                    if "--why" in sys.argv:
                        for tag, v in [("baseline", before[c]), ("candidate", first[c]),
                                       *[(f"candidate, judged again", a) for a in again]]:
                            for line in bl1.why(v):
                                print(f"         {tag}: {line}")
                    if counts and not again:
                        todo[cand].append(c)
            print()

    a, b = new.get(("gemini", "claude", "first"), {}), new.get(("gemini", "gpt", "first"), {})
    both = sorted(set(a) & set(b))
    if both:
        diff = [c for c in both if ok(a[c]) != ok(b[c])]
        print(f"## Gemini's outputs, the two judges: {len(both) - len(diff)} of {len(both)} agree\n")
        for c in diff:
            print(f"  {c}: claude {cell(a[c])} | gpt {cell(b[c])}")
        print()

    if "--rejudge" in sys.argv:
        for cand, cases in todo.items():
            for rj in ("rj1", "rj2"):
                dest = RAW / f"{PFX}-{rj}-{cand}"
                dest.mkdir(parents=True, exist_ok=True)
                for c in cases:
                    src = RAW / f"{PFX}-{cand}-{family(c)}" / f"{c}.{cand}.json"
                    if not (dest / src.name).exists():
                        shutil.copyfile(src, dest / src.name)
            print(f"rejudge {cand} ({len(cases)}): {cases} -> {PFX}-rj1-{cand}, {PFX}-rj2-{cand}")

    if "--merge" in sys.argv:
        if not list(REPORTS.glob(f"verdicts-{PFX}-*.yaml")):
            sys.exit("no per-run verdict files to merge")
        MERGED.write_text(yaml.dump({
            "judges": {"claude": "claude-opus-5-5 (effort xhigh)", "gpt": "gpt-6.3-astra (effort high)"},
            "prompt": "judge-semantic.v2.md",
            "candidate": f"dev/inbox/si8/cand/{FULL_RUNS[PFX]}/SKILL.md",
            "note": f"si8 verdicts on the full run of candidate {FULL_RUNS[PFX]}, merged from per-run files, keyed "
                    f"<run>.<judge>. A run is {PFX}-<candidate model>-<gold family>; {PFX}-rj1-<model> and "
                    f"{PFX}-rj2-<model> are second and third judgments, by the judge that counts, of the "
                    "records that failed or whose first verdict differs from the baseline's "
                    "(dev/inbox/si8/full.sh). The outputs are in dev/inbox/si8/runs/outputs.jsonl.",
            "runs": files,
        }, allow_unicode=True, sort_keys=False), encoding="utf-8")
        print(f"wrote {MERGED.relative_to(ROOT)} — {sum(len(v) for v in files.values())} verdicts")


if __name__ == "__main__":
    main()
