#!/usr/bin/env python3
"""Set each output of the candidate's full run beside the baseline's output on the same case. No model calls.

usage: python3 dev/inbox/si8/full_diff.py [MODEL ...] [--show CASE_ID MODEL] [--reps CASE_ID ...]

The baseline outputs are bl1's (dev/inbox/bl1/outputs.jsonl); the candidate's are in
eval/reports/raw/si8f-MODEL-FAMILY/ while those exist, and otherwise in dev/inbox/si8/runs/outputs.jsonl.
Prints, for every case whose body or number of 「待确认」 items differs: whether each body equals the source,
and the two item counts. One run of a model on a case is one draw, so most of what this prints is chance;
it says which records to read, and nothing about which text is better.
--show  prints the two outputs of one record in full.
--reps  prints, for the named cases, the 「待确认」 lines of every replicate run on the baseline and on the
        candidates (runs si8-full-VARIANT-rK, written by run_reps.sh with KIND full).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "eval" / "reports" / "raw"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fullruns import FULL_RUNS, MERGED_NAME, PFX  # noqa: E402
MODELS = ("claude", "gpt", "gemini")


def split(out: str) -> tuple[str, list[str]]:
    text = "\n" + out
    m = re.search(r"\n#*\s*\**待确认\**[：:]?\s*\n", text)
    if not m:
        return out.strip(), []
    return text[:m.start()].strip(), [ln.strip() for ln in text[m.end():].splitlines() if ln.strip().startswith("-")]


def baseline() -> dict:
    rows = {}
    for line in (ROOT / "dev/inbox/bl1/outputs.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        rows[(r["case_id"], r["model"])] = r
    return rows


def candidate() -> dict:
    rows = {}
    files = sorted(RAW.glob(f"{PFX}-*/*.json"))
    if files:
        for f in files:
            if "-rj" in f.parent.name:
                continue
            r = json.loads(f.read_text(encoding="utf-8"))
            rows[(r["case_id"], r["model"])] = r
    else:
        for line in (ROOT / "dev/inbox/si8/runs/outputs.jsonl").read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            if r["run"].startswith(PFX + "-"):
                rows[(r["case_id"], r["model"])] = r
    return rows


def main() -> None:
    argv = sys.argv[1:]
    old, new = baseline(), candidate()
    if "--show" in argv:
        i = argv.index("--show")
        key = (argv[i + 1], argv[i + 2])
        print("=== source\n" + new[key]["source"])
        print("=== baseline (bl1)\n" + old[key]["output"])
        print(f"\n=== candidate ({PFX})\n" + new[key]["output"])
        return
    if "--reps" in argv:
        for cid in argv[argv.index("--reps") + 1:]:
            for d in sorted(RAW.glob("si8-full-*-r*")):
                for f in sorted(d.glob(f"{cid}.*.json")):
                    r = json.loads(f.read_text(encoding="utf-8"))
                    body, pend = split(r["output"])
                    same = "body = source" if body == r["source"].strip() else "body differs"
                    print(f"{cid} {r['model']} {d.name}: {same}; {len(pend)} item(s)")
                    for ln in pend:
                        print(f"    {ln[:230]}")
        return
    for model in [a for a in argv if a in MODELS] or MODELS:
        keys = sorted(k for k in new if k[1] == model)
        if not keys:
            continue
        changed = 0
        print(f"## {model}: {len(keys)} output(s)")
        for key in keys:
            o, n = old[key], new[key]
            (b1, p1), (b2, p2) = split(o["output"]), split(n["output"])
            if b1 == b2 and len(p1) == len(p2):
                continue
            changed += 1
            src = n["source"].strip()
            print(f"  {key[0]} {n['mode']}/{n['task']}: body {'same' if b1 == b2 else 'differs'} "
                  f"(baseline = source: {b1 == src}; candidate = source: {b2 == src}); "
                  f"items {len(p1)} -> {len(p2)}")
        print(f"  {len(keys) - changed} unchanged in body and item count, {changed} changed\n")


if __name__ == "__main__":
    main()
