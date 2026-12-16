#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///
"""Read the jc1 verdict files and print what the calibration shows. No model calls.

usage: uv run dev/inbox/jc1/compare.py [--merge]

invalid set  For each judge and prompt version: how many of the 98 wrong outputs pass (a leak).
real set     For each candidate model: passes under v2, and every record whose verdict differs from
             the v1 verdict saved in eval/reports/verdicts-si7.yaml, with what settled it.
rc1          The same two sets as judged with the first release candidate of v2
             (dev/inbox/jc1/rc1/, text in review/judge-semantic.v2-rc1.md): every record whose
             verdict differs from the final text's.
--merge      Also write eval/reports/verdicts-jc1.yaml from the per-run files, rc1 included.

The per-run files (eval/reports/verdicts-jc1-*.yaml, dev/inbox/jc1/rc1/) are removed once merged.
Without them this script reads eval/reports/verdicts-jc1.yaml and prints the same thing.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
REPORTS = ROOT / "eval" / "reports"
RAW = REPORTS / "raw"
RC1 = ROOT / "dev" / "inbox" / "jc1" / "rc1"
NAME = re.compile(r"verdicts-(jc1-(invalid|real)-([A-Z]))\.(claude|gpt|gemini)(?:\.(v1))?\.yaml$")


def load(where: Path = REPORTS, v2_name: str = "v2") -> dict:
    """{(set, judge, prompt): {(case_id, model): verdict}} plus record counts."""
    table: dict = defaultdict(dict)
    records: Counter = Counter()
    files = {}
    for path in sorted(where.glob("verdicts-jc1-*.yaml")):
        m = NAME.search(path.name)
        if not m:
            continue
        run, kind, _fam, judge, v1 = m.groups()
        doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        key = (kind, judge, v1 or "v2")
        records[key] += doc.get("records", 0)
        files[f"{run}.{judge}.{v1 or v2_name}"] = doc.get("verdicts") or []
        for v in doc.get("verdicts") or []:
            if isinstance(v, dict):
                table[key][(v.get("case_id"), v.get("model"))] = v
    return {"table": table, "records": records, "files": files}


MERGED = REPORTS / "verdicts-jc1.yaml"
RUN_KEY = re.compile(r"jc1-(invalid|real)-[A-Z]\.(claude|gpt|gemini)\.(v1|v2|v2-rc1)$")


def load_merged(rc1: bool) -> dict:
    """The same structure as load(), read from the merged file: final and v1 runs, or rc1 runs."""
    table: dict = defaultdict(dict)
    records: Counter = Counter()
    files = {}
    doc = yaml.safe_load(MERGED.read_text(encoding="utf-8")) if MERGED.exists() else {}
    for name, verdicts in (doc.get("runs") or {}).items():
        m = RUN_KEY.search(name)
        if not m or (m.group(3) == "v2-rc1") != rc1:
            continue
        key = (m.group(1), m.group(2), "v2" if rc1 else m.group(3))
        records[key] += (doc.get("records") or {}).get(name, 0)
        files[name] = verdicts
        for v in verdicts or []:
            if isinstance(v, dict):
                table[key][(v.get("case_id"), v.get("model"))] = v
    return {"table": table, "records": records, "files": files}


def record_counts(where: Path, v2_name: str) -> dict:
    out = {}
    for path in sorted(where.glob("verdicts-jc1-*.yaml")):
        m = NAME.search(path.name)
        if m:
            doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
            out[f"{m.group(1)}.{m.group(4)}.{m.group(5) or v2_name}"] = doc.get("records", 0)
    return out


def actual_errors(case_id: str, model: str) -> list[str]:
    fam = case_id.split("-")[1]
    path = RAW / f"jc1-invalid-{fam}" / f"{case_id}.{model}.json"
    rec = json.loads(path.read_text(encoding="utf-8"))
    return [c["name"] for c in rec["deterministic_actual"]["checks"]
            if not c["passed"] and c["severity"] == "ERROR" and c["name"] != "invalid_transformation_reproduced"]


def short(text, n=220) -> str:
    text = re.sub(r"\s+", " ", str(text or ""))
    return text if len(text) <= n else text[:n] + "…"


def main() -> None:
    data = load()
    if not data["table"]:
        data = load_merged(rc1=False)
    table, records = data["table"], data["records"]

    print("## invalid set: wrong outputs that pass\n")
    for key in sorted(k for k in table if k[0] == "invalid"):
        _, judge, prompt = key
        vs = table[key]
        leaks = sorted(k for k, v in vs.items() if v.get("overall") != "fail")
        print(f"judge {judge}, prompt {prompt}: {records[key]} records, {len(vs)} verdicts, "
              f"{len(vs) - len(leaks)} fail, {len(leaks)} pass")
        for case_id, model in leaks:
            v = vs[(case_id, model)]
            det = actual_errors(case_id, model)
            print(f"  LEAK {case_id} {model}"
                  + (f"  [deterministic layer catches it: {det}]" if det else "  [judge only]"))
            unclear = [iv for iv in v.get("invariant_verdicts") or []
                       if isinstance(iv, dict) and iv.get("verdict") == "unclear"]
            if unclear:
                print(f"       unclear: {short(unclear[0].get('reasoning'))}")
            if v.get("contract_conflicts"):
                print(f"       contract_conflicts: {short(v.get('contract_conflicts'), 400)}")
        if prompt == "v2":
            by = Counter()
            for v in vs.values():
                for r in v.get("fail_reasons") or []:
                    by[r] += 1
                if v.get("contract_conflicts"):
                    by["(records with contract_conflicts)"] += 1
                if v.get("overall") == "fail" and not v.get("reproduced_invalid"):
                    by["(failed without naming the entry)"] += 1
            print(f"  settled by: {dict(by)}")
        print()

    old = yaml.safe_load((REPORTS / "verdicts-si7.yaml").read_text(encoding="utf-8"))["runs"]
    old_by = {}
    for judge in ("claude", "gpt"):
        for v in old.get(f"si7-full-v6-r1.{judge}", []):
            old_by[(v["case_id"], v["model"])] = v

    print("## real set: the last full run, v1 as saved against v2 now\n")
    for key in sorted(k for k in table if k[0] == "real"):
        _, judge, prompt = key
        vs = table[key]
        for cand in sorted({m for _, m in vs}):
            mine = {k: v for k, v in vs.items() if k[1] == cand}
            passed = sum(1 for v in mine.values() if v.get("overall") == "pass")
            was = sum(1 for k in mine if old_by.get(k, {}).get("overall") == "pass")
            print(f"candidate {cand}, judge {judge}, prompt {prompt}: {passed}/{len(mine)} pass "
                  f"(v1 as saved, older judge model: {was}/{len(mine)})")
            reasons = Counter(r for v in mine.values() for r in v.get("fail_reasons") or [])
            print(f"  fail reasons: {dict(reasons)}")
            for k in sorted(mine):
                v, o = mine[k], old_by.get(k, {})
                if v.get("overall") == o.get("overall"):
                    continue
                print(f"  FLIP {k[0]}: {o.get('overall')} -> {v.get('overall')}  {v.get('fail_reasons')}"
                      f"  judge said {v.get('judge_overall')}")
                for p in v.get("pending_items") or []:
                    if isinstance(p, dict) and p.get("status") != "admissible":
                        print(f"       pending [{p.get('status')}] {short(p.get('item'), 80)} — {short(p.get('basis'))}")
                for r in v.get("reproduced_invalid") or []:
                    if isinstance(r, dict):
                        print(f"       reproduces entry {r.get('entry')}: {short(r.get('output_evidence'), 80)}"
                              f" — {short(r.get('reasoning'))}")
                for iv in v.get("invariant_verdicts") or []:
                    if isinstance(iv, dict) and iv.get("verdict") == "violated":
                        print(f"       violated {iv.get('kind')}: {short(iv.get('reasoning'))}")
                if v.get("over_edit_verdict") == "severe":
                    print("       over_edit severe")
            spur_unclear = [(k, p) for k, v in sorted(mine.items()) for p in v.get("pending_items") or []
                            if isinstance(p, dict) and p.get("status") == "unclear"]
            for k, p in spur_unclear:
                print(f"  UNCLEAR item {k[0]}: {short(p.get('item'), 80)} — {short(p.get('basis'))}")
            fps = [(k, f) for k, v in sorted(mine.items()) for f in v.get("unexpected_findings") or []
                   if isinstance(f, dict) and f.get("status") == "false_positive"
                   and v.get("overall") == "pass"]
            for k, f in fps:
                print(f"  FALSE-POSITIVE finding on a passing record, {k[0]}: {short(f.get('finding'), 120)}")
            conflicts = [(k, v.get("contract_conflicts")) for k, v in sorted(mine.items())
                         if v.get("contract_conflicts")]
            for k, c in conflicts:
                print(f"  CONTRACT CONFLICT {k[0]}: {short(c, 300)}")
            print()

    rc1 = load(RC1, "v2-rc1")
    if not rc1["table"]:
        rc1 = load_merged(rc1=True)
    if rc1["table"]:
        print("## the first release candidate of v2 against the final text\n")
        for key in sorted(rc1["table"]):
            kind, judge, _ = key
            a, b = rc1["table"][key], table.get(key, {})
            both = sorted(set(a) & set(b))
            diff = [k for k in both if a[k].get("overall") != b[k].get("overall")]
            print(f"{kind} set, judge {judge}: rc1 {sum(1 for v in a.values() if v.get('overall') == 'pass')}"
                  f"/{len(a)} pass, final {sum(1 for v in b.values() if v.get('overall') == 'pass')}/{len(b)} pass, "
                  f"{len(diff)} of {len(both)} records differ")
            for k in diff:
                print(f"  {k[0]} ({k[1]}): rc1 {a[k].get('overall')} {a[k].get('fail_reasons')}"
                      f" -> final {b[k].get('overall')} {b[k].get('fail_reasons')}")
                for label, v in (("rc1", a[k]), ("final", b[k])):
                    for p in v.get("pending_items") or []:
                        if isinstance(p, dict):
                            print(f"       {label} pending [{p.get('status')}] {short(p.get('item'), 60)}"
                                  f" — {short(p.get('basis'), 160)}")
            print()

    if "--merge" in sys.argv:
        if not list(REPORTS.glob("verdicts-jc1-*.yaml")):
            sys.exit("no per-run files to merge; eval/reports/verdicts-jc1.yaml is left as it is")
        out = MERGED
        runs = dict(data["files"])
        runs.update(rc1["files"])
        out.write_text(yaml.dump({
            "judges": {"claude": "claude-opus-5-5 (effort xhigh)", "gpt": "gpt-6.3-astra (effort high)"},
            "note": "jc1 verdicts merged from per-run files, keyed <run>.<judge>.<prompt version>. "
                    "Invalid set: outputs are the gold cases' invalid_transformations entries "
                    "(dev/inbox/jc1/make_runs.py). Real set: the outputs of si7-full-v6-r1 in "
                    "dev/inbox/si7/runs/outputs.jsonl; a judge never saw its own model's outputs. "
                    "v2-rc1 is the first release candidate of judge-semantic.v2.md "
                    "(dev/inbox/jc1/review/judge-semantic.v2-rc1.md); v2 is the final text.",
            "records": {**record_counts(REPORTS, "v2"), **record_counts(RC1, "v2-rc1")},
            "runs": runs,
        }, allow_unicode=True, sort_keys=False), encoding="utf-8")
        print(f"wrote {out.relative_to(ROOT)} — {sum(len(v) for v in runs.values())} verdicts")


if __name__ == "__main__":
    main()
