#!/usr/bin/env python3
"""Consolidate the si7 evidence out of the gitignored eval/reports/raw/ into tracked files.

usage: uv run --with pyyaml python dev/inbox/si7/consolidate.py
Writes:
- dev/inbox/si7/runs/outputs.jsonl — one line per candidate output of every si7 run (fields `run`, `model`).
  The self-hosting records drop `source`, which is the whole SKILL.md under review (dev/inbox/si7/base/ and
  cand/ hold those texts).
- eval/reports/verdicts-si7.yaml — every si7 verdict file merged under `runs:`, keyed `<run>.<judge>`.
  No model judged its own outputs.
Adapted from dev/inbox/si6/consolidate.py. The per-run verdict and bundle files can be deleted afterwards.
"""
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
REP = ROOT / "eval" / "reports"
RAW = REP / "raw"
JUDGE_ID = {"claude": "claude-opus-5-5", "gpt": "gpt-6.2-sol (effort high)", "gemini": "gemini-4-neon-high"}

rows = []
for d in sorted(p for p in RAW.glob("si7-*-r*") if p.is_dir()):
    for f in sorted(d.glob("*.json")):
        rec = json.loads(f.read_text(encoding="utf-8"))
        if d.name.startswith("si7-selfhost-"):
            rec.pop("source", None)
        rows.append({"run": d.name, **rec})
out = ROOT / "dev" / "inbox" / "si7" / "runs" / "outputs.jsonl"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
by_model = {}
for r in rows:
    by_model[r["model"]] = by_model.get(r["model"], 0) + 1
print(f"wrote {out.relative_to(ROOT)} — {len(rows)} output(s) from {len({r['run'] for r in rows})} run(s): {by_model}")

runs, n, fails = {}, 0, 0
for vf in sorted(REP.glob("verdicts-si7-*.yaml")):
    run, judge = vf.name[len("verdicts-"):-len(".yaml")].rsplit(".", 1)
    doc = yaml.safe_load(vf.read_text(encoding="utf-8"))
    assert doc["prompt"] == "judge-semantic.v1.md" and doc["judge"] == judge
    vs = doc.get("verdicts", [])
    assert all(v.get("model") != judge for v in vs), vf.name
    runs[f"{run}.{judge}"] = vs
    n += len(vs)
    fails += sum(1 for v in vs if v.get("overall") != "pass")
merged = REP / "verdicts-si7.yaml"
merged.write_text(yaml.dump({
    "judges": JUDGE_ID,
    "prompt": "judge-semantic.v1.md",
    "note": "si7 verdicts merged from per-run files, keyed <run>.<judge>; a judge never saw its own model's "
            "outputs (--exclude-self). Outputs are in dev/inbox/si7/runs/outputs.jsonl (fields run, model).",
    "runs": runs,
}, allow_unicode=True, sort_keys=False), encoding="utf-8")
print(f"wrote {merged.relative_to(ROOT)} — {n} verdict(s) in {len(runs)} file(s), {fails} not pass")
