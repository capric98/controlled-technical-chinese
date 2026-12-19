#!/usr/bin/env python3
"""Count two 「待确认」 items that GPT raises more often under the candidate. No model calls.

usage: python3 dev/inbox/si8/extra_items.py [--model gpt|claude|gemini] [--lines]

Both cases are over-edit traps whose source needs no change, and both items are raised under the released
text too:
  G-S-001  「若延迟预算紧张，也可以推迟到下一维护窗口」 — an item asking what may be postponed
           (the rebuild, the check on the replica, or both). The judge that counts calls it spurious.
  G-L-012  「1. 暂停写入。」 — an item asking for the criterion that writes have paused. The judge that
           counts calls it admissible under CTC-P003.
Reads the replicate runs eval/reports/raw/si8-full-VARIANT-rK/ (run_reps.sh, KIND full); the bl1 output
is counted with `base` and the full run's (si8f) with `v6`. When the raw directories are gone,
dev/inbox/si8/runs/outputs.jsonl is read instead.
Variants: base (the released text), v6 (the candidate), v4 (v6 without E5r), v6n (v6 without E4r),
n1, n2, n3a, n3d (v6 without E1r, E2r, E3ar, E3dr), b1 … b5 (the released text with one edit),
v3 (the candidate before the reviews), a3d (the released text with v3's wording of the clause on the other
case), b3e (the released text with the adversarial reviewer's wording of it), v7 (v6 with that wording).
"""
from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "eval" / "reports" / "raw"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fullruns import FULL_RUNS, MERGED_NAME, PFX  # noqa: E402
ORDER = ("base", "v6", "v4", "v6n", "n1", "n2", "n3a", "n3d", "b1", "b2", "b3a", "b3d", "b4", "b5",
         "v3", "a3d", "b3e", "v7", "v9", "v10")


def split(out: str) -> list[str]:
    text = "\n" + out
    m = re.search(r"\n#*\s*\**待确认\**[：:]?\s*\n", text)
    return [ln.strip() for ln in text[m.end():].splitlines() if ln.strip().startswith("-")] if m else []


def hit(case: str, lines: list[str]) -> list[str]:
    if case == "G-S-001":
        return [ln for ln in lines if "推迟" in ln]
    return [ln for ln in lines if "暂停写入" in ln or re.search(r"第 ?1 ?步|步骤 ?1|^- ?1\.", ln.split("|")[0])]


def rows():
    files = sorted(RAW.glob("si8-full-*-r*/*.json")) + sorted(RAW.glob("si8[fgh]-*/*.json"))
    if files:
        for f in files:
            run = f.parent.name
            if "-rj" in run:
                continue
            yield run, json.loads(f.read_text(encoding="utf-8"))
    else:
        for line in (ROOT / "dev/inbox/si8/runs/outputs.jsonl").read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            yield r["run"], r
    for line in (ROOT / "dev/inbox/bl1/outputs.jsonl").read_text(encoding="utf-8").splitlines():
        yield "bl1", json.loads(line)


def main() -> None:
    argv = sys.argv[1:]
    model = argv[argv.index("--model") + 1] if "--model" in argv else "gpt"
    tab: dict = defaultdict(lambda: [0, 0])
    notes = []
    for run, r in rows():
        if r["model"] != model or r["case_id"] not in ("G-S-001", "G-L-012"):
            continue
        m = re.fullmatch(r"si8-full-(.+)-r\d+", run)
        var = m.group(1) if m else {"bl1": "base"}.get(run, FULL_RUNS.get(run.split("-")[0]))
        if var is None:
            continue
        found = hit(r["case_id"], split(r["output"]))
        tab[(r["case_id"], var)][0] += bool(found)
        tab[(r["case_id"], var)][1] += 1
        notes.extend(f"{r['case_id']} {var} {run}: {ln[:200]}" for ln in found)
    print(f"| {model} | " + " | ".join(ORDER) + " |")
    print("| --- |" + " --- |" * len(ORDER))
    for case in ("G-S-001", "G-L-012"):
        print(f"| {case} | " + " | ".join(
            f"{tab[(case, v)][0]}/{tab[(case, v)][1]}" if tab[(case, v)][1] else "—" for v in ORDER) + " |")
    both = {v: [tab[("G-S-001", v)][i] + tab[("G-L-012", v)][i] for i in (0, 1)] for v in ORDER}
    print("| both | " + " | ".join(f"{both[v][0]}/{both[v][1]}" if both[v][1] else "—" for v in ORDER) + " |")
    if "--lines" in argv:
        print()
        print("\n".join(sorted(notes)))


if __name__ == "__main__":
    main()
