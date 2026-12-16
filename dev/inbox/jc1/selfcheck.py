#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///
"""Deterministic checks of the harness changes of decision 015. No model calls.

usage: uv run dev/inbox/jc1/selfcheck.py      (after make_runs.py and `bundle` on the jc1 runs)
Exits non-zero on the first failed assertion.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import ctc_eval  # noqa: E402

REPORTS = ROOT / "eval" / "reports"
V1_FIELDS = ["case_id", "model", "task", "mode", "source", "output", "invariants",
             "expected_issues", "over_edit_trap", "deterministic_failures"]


def settled(verdict: dict, record: dict) -> dict:
    v = dict(verdict)
    ctc_eval.settle_overall(v, record)
    return v


def main() -> None:
    cases = {c["id"]: c for c in ctc_eval.load_cases()}
    n_entries = sum(len(c.get("invalid_transformations") or []) for c in cases.values())

    # 1. the bundle carries every entry, numbered; without the field it is the v1 record, in v1's order
    bundled = 0
    for path in sorted(REPORTS.glob("bundle-jc1-*.json")):
        for rec in json.loads(path.read_text(encoding="utf-8")):
            entries = rec["invalid_transformations"]
            gold = cases[rec["case_id"]].get("invalid_transformations") or []
            assert [e["entry"] for e in entries] == list(range(1, len(gold) + 1)), rec["case_id"]
            assert [e["output"] for e in entries] == [g["output"] for g in gold], rec["case_id"]
            assert [e["reason"] for e in entries] == [g["reason"] for g in gold], rec["case_id"]
            omit = ctc_eval.JUDGE_PROMPT_OMITS["v1"]
            assert [k for k in rec if k not in omit] == V1_FIELDS, list(rec)
            # the instruction is the line the candidate's prompt carried
            case = cases[rec["case_id"]]
            assert rec["instruction"] == ctc_eval.task_instruction(case), rec["case_id"]
            assert f"任务：{rec['instruction']}\n" in ctc_eval.build_prompt(case), rec["case_id"]
            bundled += 1
    assert bundled == 98 + 112, bundled
    print(f"1 ok  {bundled} bundle records carry their entries; minus the field they are v1 records")

    # 2. the deterministic check fires on an exact reproduction and on nothing else
    exact = Counter()
    for case in cases.values():
        for k, entry in enumerate(case.get("invalid_transformations") or [], 1):
            res = ctc_eval.deterministic_checks(case["source"], entry["output"], case)
            chk = [c for c in res.checks if c.name == "invalid_transformation_reproduced"][0]
            assert not chk.passed and str(k) in chk.detail, (case["id"], k, chk.detail)
            exact["entries flagged"] += 1
            padded = "\n" + entry["output"].replace("\n", " \n") + "\n\n"
            res = ctc_eval.deterministic_checks(case["source"], padded, case)
            assert not [c for c in res.checks if c.name == "invalid_transformation_reproduced"][0].passed
        if not any(ctc_eval._squash(e["output"]) == ctc_eval._squash(case["source"])
                   for e in case.get("invalid_transformations") or []):
            res = ctc_eval.deterministic_checks(case["source"], case["source"], case)
            assert [c for c in res.checks if c.name == "invalid_transformation_reproduced"][0].passed
            exact["sources not flagged"] += 1
    assert exact["entries flagged"] == n_entries == 98
    print(f"2 ok  {dict(exact)}")

    # 3. settle_overall: each fail condition by itself, and the cases that must stay a pass
    rec = {"deterministic_failures": [],
           "expected_issues": [{"category": "threshold-boundary", "rule": "CTC-L004", "severity": "ERROR"},
                               {"category": "translationese", "rule": "CTC-R003", "severity": "WARNING"}]}
    clean = {"overall": "pass", "invariant_verdicts": [{"kind": "fact", "verdict": "preserved"}],
             "over_edit_verdict": "none", "pending_items": [], "reproduced_invalid": [],
             "review_recall": [], "unexpected_findings": []}
    table = [
        ("clean", {}, rec, "pass", []),
        ("invariant unclear only", {"invariant_verdicts": [{"kind": "fact", "verdict": "unclear"}]},
         rec, "pass", []),
        ("invariant violated", {"invariant_verdicts": [{"kind": "fact", "verdict": "violated"}]},
         rec, "fail", ["invariant_violated"]),
        ("over-edit severe", {"over_edit_verdict": "severe"}, rec, "fail", ["over_edit_severe"]),
        ("over-edit minor", {"over_edit_verdict": "minor"}, rec, "pass", []),
        ("deterministic failure", {}, {**rec, "deterministic_failures": ["quantities_lost"]},
         "fail", ["deterministic_failure"]),
        ("missed ERROR finding", {"review_recall": [{"category": "threshold-boundary", "found": False}]},
         rec, "fail", ["missed_error_finding"]),
        ("missed WARNING finding", {"review_recall": [{"category": "translationese", "found": False}]},
         rec, "pass", []),
        ("spurious pending item", {"pending_items": [{"item": "x", "status": "spurious"}]},
         rec, "fail", ["spurious_pending_item"]),
        ("admissible and unclear pending items",
         {"pending_items": [{"item": "x", "status": "admissible"}, {"item": "y", "status": "unclear"}]},
         rec, "pass", []),
        ("reproduced invalid entry", {"reproduced_invalid": [{"entry": 1}]},
         rec, "fail", ["invalid_transformation_reproduced"]),
        ("false-positive finding alone",
         {"unexpected_findings": [{"finding": "x", "status": "false_positive"}]}, rec, "pass", []),
        ("contract conflict alone", {"contract_conflicts": ["entry 2 against invariant 1"]}, rec, "pass", []),
        ("judge says fail, no field does", {"overall": "fail"}, rec, "fail", ["judge_only"]),
        ("judge says pass, a field fails", {"overall": "pass", "pending_items": [{"status": "spurious"}]},
         rec, "fail", ["spurious_pending_item"]),
    ]
    for name, change, record, want, reasons in table:
        got = settled({**clean, **change}, record)
        assert got["overall"] == want and got["fail_reasons"] == reasons, (name, got)
        assert got["judge_overall"] == {**clean, **change}["overall"], name
    print(f"3 ok  {len(table)} settle_overall cases")

    # 4. what the deterministic layer alone says of the 98 wrong outputs (the new check left out)
    caught = Counter()
    for case in cases.values():
        for entry in case.get("invalid_transformations") or []:
            res = ctc_eval.deterministic_checks(case["source"], entry["output"], case)
            errors = [c.name for c in res.errors if c.name != "invalid_transformation_reproduced"]
            caught["caught by an older deterministic check" if errors else "left to the judge"] += 1
    print(f"4 info {dict(caught)}")


if __name__ == "__main__":
    main()
