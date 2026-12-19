#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///
"""si8a — put the outputs on the four cases that decision 018 amended into run directories. No model calls.

usage: uv run dev/inbox/si8a/setup.py first
       uv run dev/inbox/si8a/setup.py again TEXT MODEL CASE_ID [CASE_ID ...]
       uv run dev/inbox/si8a/setup.py again-b TEXT MODEL CASE_ID [CASE_ID ...]

TEXT is `old` (the text released before 2026-12-18; the outputs are bl1's, from the committed
dev/inbox/bl1/outputs.jsonl) or `new` (the text adopted on 2026-12-18; the outputs are those of its full
run, runs si8h-MODEL-FAMILY in dev/inbox/si8/runs/outputs.jsonl).

first  For each text and candidate (claude, gpt, gemini) writes eval/reports/raw/si8a-TEXT-MODEL/ with its
       four outputs. The outputs are not changed. `deterministic` is computed again with the current
       checker and the current corpus, and compared with what was saved.
again  Copies the named records of si8a-TEXT-MODEL/ to si8a-TEXT-rj1-MODEL/ and si8a-TEXT-rj2-MODEL/, for
       a second and a third judgment by the same judge (rule (a) of judge.sh).
again-b  The same into si8a-TEXT-rk1-MODEL/ and si8a-TEXT-rk2-MODEL/, for the records of judge.sh's rule
       (b), which are known only after the first verdicts.

Adapted from dev/inbox/bl1a/setup.py.
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import ctc_eval  # noqa: E402

RAW = ROOT / "eval" / "reports" / "raw"
AMENDED = ["G-L-012", "G-R-007", "G-S-001", "G-T-101"]
MODELS = ("claude", "gpt", "gemini")
TEXTS = ("old", "new")
FULL_RUN = re.compile(r"si8h-(claude|gpt|gemini)-[ALPRST]")


def records(text: str) -> list[dict]:
    if text == "old":
        path = ROOT / "dev" / "inbox" / "bl1" / "outputs.jsonl"
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    path = ROOT / "dev" / "inbox" / "si8" / "runs" / "outputs.jsonl"
    recs = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    return [r for r in recs if FULL_RUN.fullmatch(r["run"])]


def first() -> None:
    cases = {c["id"]: c for c in ctc_eval.load_cases()}
    # every amended case carries the note of decision 018; no other case does
    noted = sorted(i for i, c in cases.items() if "决定 018" in (c.get("notes") or ""))
    assert noted == AMENDED, noted
    for text in TEXTS:
        recs = records(text)
        for model in MODELS:
            run_dir = RAW / f"si8a-{text}-{model}"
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
                    print(f"  deterministic differs from the saved one: {rec['case_id']} ({text}, {model})")
                out = {k: v for k, v in rec.items() if k != "run"}
                out["deterministic"] = now
                (run_dir / f"{rec['case_id']}.{model}.json").write_text(
                    json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
                n += 1
            assert n == len(AMENDED), (text, model, n)
            print(f"si8a-{text}-{model}: {n} records, {changed} with a changed deterministic result")


def again(text: str, model: str, case_ids: list[str], tag: str = "rj") -> None:
    runs = []
    for rnd in (tag + "1", tag + "2"):
        dst = RAW / f"si8a-{text}-{rnd}-{model}"
        dst.mkdir(parents=True, exist_ok=True)
        for case_id in case_ids:
            assert case_id in AMENDED, case_id
            src = RAW / f"si8a-{text}-{model}" / f"{case_id}.{model}.json"
            shutil.copyfile(src, dst / src.name)
        runs.append(dst.name)
    print(" ".join(runs))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["first"]:
        first()
    elif len(a) > 3 and a[0] in ("again", "again-b") and a[1] in TEXTS and a[2] in MODELS:
        again(a[1], a[2], a[3:], "rj" if a[0] == "again" else "rk")
    else:
        sys.exit(__doc__)
