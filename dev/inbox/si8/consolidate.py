#!/usr/bin/env python3
"""Copy the si8 outputs out of the gitignored eval/reports/raw/ into one tracked file. No model calls.

usage: python3 dev/inbox/si8/consolidate.py
Writes dev/inbox/si8/runs/outputs.jsonl — one line per candidate output of every si8 run (fields `run`,
`model`). Runs si8-KIND-VARIANT-rK are the probe runs, the gold replicates and the self-hosting reviews
(dev/inbox/si8/run_reps.sh); runs si8f-MODEL-FAMILY are the full run of the gold corpus on the final
candidate (dev/inbox/si8/full.sh). The runs si8f-rj1-MODEL and si8f-rj2-MODEL hold copies of si8f outputs
for a second and a third judgment and are left out. The self-hosting records drop `source`, which is the
whole SKILL.md under review (dev/inbox/si8/base/ and cand/ hold those texts).
The verdicts are merged by dev/inbox/si8/full_report.py --merge.
Adapted from dev/inbox/si7/consolidate.py.
"""
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "eval" / "reports" / "raw"

rows = []
dirs = [p for p in RAW.glob("si8-*-r*") if p.is_dir()] + \
       [p for p in RAW.glob("si8[fgh]-*") if p.is_dir() and "-rj" not in p.name]
for d in sorted(dirs):
    for f in sorted(d.glob("*.json")):
        rec = json.loads(f.read_text(encoding="utf-8"))
        if d.name.startswith("si8-selfhost-"):
            rec.pop("source", None)
        rows.append({"run": d.name, **rec})
out = ROOT / "dev" / "inbox" / "si8" / "runs" / "outputs.jsonl"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
by_model = Counter(r["model"] for r in rows)
by_kind = Counter(r["run"].split("-")[1] if r["run"].startswith("si8-") else "full" for r in rows)
print(f"wrote {out.relative_to(ROOT)} — {len(rows)} output(s) from {len({r['run'] for r in rows})} run(s)")
print(f"  by model: {dict(by_model)}")
print(f"  by kind:  {dict(by_kind)}")
