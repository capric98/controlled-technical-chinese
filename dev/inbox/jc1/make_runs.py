#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///
"""Build the two jc1 calibration sets as run directories under eval/reports/raw/. No model calls.

usage: uv run dev/inbox/jc1/make_runs.py

invalid  One record per `invalid_transformations` entry of every gold case: the entry's output stands
         in as the candidate output, and `model` is `invalid-<k>` for entry k. Every one of them is,
         by the corpus, a wrong output. `deterministic` is left empty on purpose, so that the judge
         decides alone; what the deterministic layer says of the output is kept in
         `deterministic_actual`. Run ids: jc1-invalid-<family>.
real     The 112 outputs of the last full run on the current SKILL.md (si7-full-v6-r1), read from
         dev/inbox/si7/runs/outputs.jsonl, with `deterministic` recomputed by the current checker.
         Run ids: jc1-real-<family>.

The sets are split by gold family (A, L, P, R, S, T) so that the judge calls can run side by side.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import ctc_eval  # noqa: E402

RAW = ROOT / "eval" / "reports" / "raw"
FULL_RUN = "si7-full-v6-r1"


def family(case_id: str) -> str:
    return case_id.split("-")[1]


def write(run_id: str, name: str, record: dict) -> None:
    run_dir = RAW / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / name).write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> None:
    cases = {c["id"]: c for c in ctc_eval.load_cases()}
    count: Counter = Counter()

    for case in cases.values():
        for k, entry in enumerate(case.get("invalid_transformations") or [], 1):
            output = entry["output"].strip()
            actual = ctc_eval.deterministic_checks(case["source"], output, case).as_dict()
            run_id = f"jc1-invalid-{family(case['id'])}"
            write(run_id, f"{case['id']}.invalid-{k}.json", {
                "case_id": case["id"], "model": f"invalid-{k}", "mode": case.get("mode"),
                "task": case.get("task"), "source": case["source"], "output": output,
                "deterministic": {"passed": True, "checks": []},
                "deterministic_actual": actual,
            })
            count[run_id] += 1

    with (ROOT / "dev" / "inbox" / "si7" / "runs" / "outputs.jsonl").open(encoding="utf-8") as fh:
        for line in fh:
            rec = json.loads(line)
            if rec.get("run") != FULL_RUN or rec["case_id"] not in cases:
                continue
            case = cases[rec["case_id"]]
            run_id = f"jc1-real-{family(rec['case_id'])}"
            write(run_id, f"{rec['case_id']}.{rec['model']}.json", {
                "case_id": rec["case_id"], "model": rec["model"], "mode": rec.get("mode"),
                "task": rec.get("task"), "source": rec["source"], "output": rec["output"],
                "deterministic": ctc_eval.deterministic_checks(
                    rec["source"], rec["output"], case).as_dict(),
            })
            count[run_id] += 1

    for run_id, n in sorted(count.items()):
        print(f"{run_id}: {n} record(s)")
    print(f"invalid: {sum(n for r, n in count.items() if '-invalid-' in r)}; "
          f"real: {sum(n for r, n in count.items() if '-real-' in r)}")


if __name__ == "__main__":
    main()
