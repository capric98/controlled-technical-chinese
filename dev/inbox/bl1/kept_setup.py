#!/usr/bin/env python3
"""Find bl1 outputs that were overwritten after they were bundled, and set up their judgment.

usage: python3 dev/inbox/bl1/kept_setup.py MODEL            (no model calls)

Why this exists. Gemini's 56 cases were run by several lanes at once (run.sh, and run_desc.sh from
the other end of a family). `ctc_eval.py run` checks whether an output exists before it calls the
model, not after, so two lanes that reach the same case within one call both ask the model, and the
answer that returns later overwrites the earlier one. run_desc.sh said beforehand that the later
answer is the one kept. Five families were bundled and sent to the judges while one lane was still
running, so a bundle can hold an answer that was overwritten afterwards.

For every record whose bundled output differs from the output now on disk, this script
  - appends the bundled record (the overwritten answer) to dev/inbox/bl1/superseded-outputs.jsonl,
  - copies the record on disk (the kept answer) to eval/reports/raw/bl1-kept-MODEL-<family>/,
and prints the run ids to judge with dev/inbox/bl1/judge.sh. report.py then counts the verdict on
the kept answer and shows the verdict on the overwritten one as superseded.
Run it only after every candidate lane has ended. Running it twice adds nothing.
"""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
REPORTS = ROOT / "eval" / "reports"
SUPERSEDED = ROOT / "dev" / "inbox" / "bl1" / "superseded-outputs.jsonl"
model = sys.argv[1]

seen = set()
if SUPERSEDED.exists():
    for line in SUPERSEDED.read_text(encoding="utf-8").splitlines():
        rec = json.loads(line)
        seen.add((rec["case_id"], rec["model"]))

runs = []
for bundle in sorted(REPORTS.glob(f"bundle-bl1-{model}-[A-Z].json")):
    fam = bundle.stem.rsplit("-", 1)[1]
    doc = json.loads(bundle.read_text(encoding="utf-8"))
    for rec in doc["records"] if isinstance(doc, dict) else doc:
        raw = REPORTS / "raw" / f"bl1-{model}-{fam}" / f"{rec['case_id']}.{model}.json"
        if json.loads(raw.read_text(encoding="utf-8"))["output"] == rec["output"]:
            continue
        if (rec["case_id"], model) not in seen:
            with SUPERSEDED.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        dst = REPORTS / "raw" / f"bl1-kept-{model}-{fam}"
        dst.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(raw, dst / raw.name)
        runs.append(dst.name)
        print(f"overwritten after bundling: {rec['case_id']} ({model})", file=sys.stderr)
print(" ".join(sorted(set(runs))))
