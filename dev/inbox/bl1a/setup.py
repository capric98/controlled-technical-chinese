#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///
"""bl1a — put bl1's outputs on the ten amended cases into run directories. No model calls.

usage: uv run dev/inbox/bl1a/setup.py first
       uv run dev/inbox/bl1a/setup.py again MODEL CASE_ID [CASE_ID ...]
       uv run dev/inbox/bl1a/setup.py again-b MODEL CASE_ID [CASE_ID ...]

first  For each candidate (claude, gpt, gemini) writes eval/reports/raw/bl1a-MODEL/ with its ten
       outputs on the cases that decision 016 amended. The outputs are read from the committed
       dev/inbox/bl1/outputs.jsonl and are not changed. `deterministic` is computed again with the
       current checker and the current corpus, and compared with what bl1 saved.
again  Copies the named records of bl1a-MODEL/ to bl1a-rj1-MODEL/ and bl1a-rj2-MODEL/, for a second
       and a third judgment by the same judge (the rule is in judge.sh).
again-b  The same into bl1a-rk1-MODEL/ and bl1a-rk2-MODEL/, for the records of judge.sh's rule (b),
       which are known only after the first verdicts. A directory of their own keeps the verdict
       files of rule (a) as they were written.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import ctc_eval  # noqa: E402

RAW = ROOT / "eval" / "reports" / "raw"
OUTPUTS = ROOT / "dev" / "inbox" / "bl1" / "outputs.jsonl"
AMENDED = ["G-A-003", "G-A-005", "G-L-007", "G-L-013", "G-P-001", "G-P-004", "G-R-014", "G-S-003",
           "G-T-101", "G-T-103"]
MODELS = ("claude", "gpt", "gemini")


def first() -> None:
    cases = {c["id"]: c for c in ctc_eval.load_cases()}
    # every amended case carries the note of decision 016; no other case does
    noted = sorted(i for i, c in cases.items() if "决定 016" in (c.get("notes") or ""))
    assert noted == AMENDED, noted
    recs = [json.loads(line) for line in OUTPUTS.read_text(encoding="utf-8").splitlines()]
    for model in MODELS:
        run_dir = RAW / f"bl1a-{model}"
        run_dir.mkdir(parents=True, exist_ok=True)
        n = changed = 0
        for rec in recs:
            if rec["model"] != model or rec["case_id"] not in AMENDED:
                continue
            case = cases[rec["case_id"]]
            assert rec["source"] == case["source"], rec["case_id"]
            now = ctc_eval.deterministic_checks(case["source"], rec["output"], case).as_dict()
            if now != rec["deterministic"]:
                changed += 1
                print(f"  deterministic differs from bl1: {rec['case_id']} ({model})")
            out = {k: v for k, v in rec.items() if k != "run"}
            out["deterministic"] = now
            (run_dir / f"{rec['case_id']}.{model}.json").write_text(
                json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
            n += 1
        assert n == len(AMENDED), (model, n)
        print(f"bl1a-{model}: {n} records, {changed} with a changed deterministic result")


def again(model: str, case_ids: list[str], tag: str = "rj") -> None:
    runs = []
    for rnd in (tag + "1", tag + "2"):
        dst = RAW / f"bl1a-{rnd}-{model}"
        dst.mkdir(parents=True, exist_ok=True)
        for case_id in case_ids:
            assert case_id in AMENDED, case_id
            src = RAW / f"bl1a-{model}" / f"{case_id}.{model}.json"
            shutil.copyfile(src, dst / src.name)
        runs.append(dst.name)
    print(" ".join(runs))


if __name__ == "__main__":
    if sys.argv[1:] == ["first"]:
        first()
    elif len(sys.argv) > 3 and sys.argv[1] in ("again", "again-b") and sys.argv[2] in MODELS:
        again(sys.argv[2], sys.argv[3:], "rj" if sys.argv[1] == "again" else "rk")
    else:
        sys.exit(__doc__)
