#!/usr/bin/env python3
"""Count si8's model calls from what is on disk. No model calls.

usage: python3 dev/inbox/si8/calls.py

Candidate runs are counted from dev/inbox/si8/runs/outputs.jsonl (run consolidate.py first). Judge calls
are counted from the verdict files of the full runs, merged or not: one call per batch of three records
(`--batch 3`). Review calls are the answer files in review/ and diag/. A call that returned an error and left no output
(Gemini's after its quota ran out) is not counted.
"""
from __future__ import annotations

import collections
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SI8 = ROOT / "dev" / "inbox" / "si8"


def main() -> None:
    runs = collections.Counter()
    kinds = collections.Counter()
    for line in (SI8 / "runs" / "outputs.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        runs[r["model"]] += 1
        m = re.match(r"si8-([a-z]+)-", r["run"])
        kinds[(r["model"], m.group(1) if m else "full")] += 1
    print("candidate runs:", dict(runs), "total", sum(runs.values()))
    for (m, k), n in sorted(kinds.items()):
        print(f"  {m:7s} {k:9s} {n}")

    # {<run>.<judge>: records}. The merged files first (the per-run files of a merged run are deleted), then
    # any per-run file that is still on disk, which replaces the merged count of the same run.
    reports = ROOT / "eval" / "reports"
    records: dict[str, int] = {}
    for name in ("verdicts-si8-v6.yaml", "verdicts-si8-v9.yaml", "verdicts-si8.yaml"):
        if not (reports / name).exists():
            continue
        key = None
        for line in (reports / name).read_text(encoding="utf-8").splitlines():
            m = re.fullmatch(r"  (si8[fgh]-[\w-]+\.(?:claude|gpt|gemini)):.*", line)
            if m:
                key = m.group(1)
                records[key] = 0
            elif key and re.match(r"\s*-?\s*case_id:", line):
                records[key] += 1
    for f in sorted(reports.glob("verdicts-si8[fgh]-*.yaml")):
        m = re.fullmatch(r"verdicts-(si8[fgh]-.+\.(?:claude|gpt|gemini))\.yaml", f.name)
        if m:
            records[m.group(1)] = len(re.findall(r"^\s*-?\s*case_id:", f.read_text(encoding="utf-8"), re.M))
    judge = collections.Counter()
    for key, n in records.items():
        judge[key.rsplit(".", 1)[1]] += -(-n // 3)
    print("judge calls (batches of three):", dict(judge), "total", sum(judge.values()),
          "— records judged:", sum(records.values()))

    reviews = [f.name for f in sorted((SI8 / "review").glob("*.yaml"))
               if f.name != "decode-scenarios.yaml" and f.stat().st_size > 0]
    diags = [f.name for f in sorted((SI8 / "diag").glob("answer-*.md"))]
    print("review answers:", len(reviews), reviews)
    print("diagnostic answers:", len(diags), diags)


if __name__ == "__main__":
    main()
