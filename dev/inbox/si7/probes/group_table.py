#!/usr/bin/env python3
"""Sum the si7 probe scores by group, model and variant.

usage: python3 dev/inbox/si7/probes/group_table.py VARIANT [VARIANT ...]
Groups: probes that expect an item or a finding; probes that expect none; the regression probes copied
from si6; and the measure-only probes, where the count is how often the item was raised (no expectation).
BD-09 is scored on "raise" (resolutions.yaml O2).
"""
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
_spec = importlib.util.spec_from_file_location("s7", Path(__file__).parent / "score.py")
s7 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s7)

GROUPS = {
    "expects an item or finding": ["AC-01", "AC-02", "AC-03", "AC-12", "AC-16", "AC-20", "AC-21",
                                   "BD-01", "BD-02", "BD-03", "BD-04", "BD-09"],
    "expects none": ["AC-05", "AC-07", "AC-08", "AC-09", "AC-10", "AC-13", "AC-15", "AC-17", "AC-18",
                     "AC-19", "AC-22", "AC-23", "AC-24", "BD-05", "BD-06", "BD-07", "BD-10"],
    "si6 regression": ["OR-01", "OR-03", "ZA-01", "PR-13", "P3-01"],
}
MEASURE = ["AC-04", "AC-06", "AC-11", "BD-08", "PM-01"]


def cell(pids, var, model):
    k = n = 0
    for pid in pids:
        for r in range(1, 10):
            p = s7.RAW / f"si7-probe-{var}-r{r}" / f"{pid}.{model}.json"
            if p.exists():
                ok, _ = s7.score(pid, json.loads(p.read_text(encoding="utf-8")))
                n += 1
                k += bool(ok)
    return f"{k}/{n}" if n else "—"


variants = sys.argv[1:]
head = ["group", "probes"] + [f"{m} {v}" for m in s7.MODELS for v in variants]
print("| " + " | ".join(head) + " |\n|" + " --- |" * len(head))
for name, pids in GROUPS.items():
    print(f"| {name} | {len(pids)} | " + " | ".join(cell(pids, v, m) for m in s7.MODELS for v in variants) + " |")
for pid in MEASURE:
    print(f"| measure: {pid} raised | 1 | " + " | ".join(cell([pid], v, m) for m in s7.MODELS for v in variants) + " |")
