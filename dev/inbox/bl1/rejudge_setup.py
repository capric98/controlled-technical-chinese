#!/usr/bin/env python3
"""Copy bl1 records into the run directories of a second and third judgment. No model calls.

usage: python3 dev/inbox/bl1/rejudge_setup.py TAG MODEL CASE_ID [CASE_ID ...]
  TAG: rj  the records whose only fail reason was spurious_pending_item (the rule fixed in judge.sh
           before the first output existed)
       xj  any other record judged again. Not registered beforehand: chosen after its verdict was
           seen, so it shows whether that verdict repeats and nothing more.
       miss  records that got no verdict because the judge's reply failed to parse on both attempts.
           One directory, bl1-miss-MODEL-<family>; its verdict is the record's first verdict.

For each case, eval/reports/raw/bl1-MODEL-<family>/<case>.MODEL.json is copied unchanged to
bl1-TAG1-MODEL-<family>/ and bl1-TAG2-MODEL-<family>/. The same output is then judged again with
dev/inbox/bl1/judge.sh. In the first judgment a record shared its batch with two others; here a
batch holds only the records that are judged again.
"""
import shutil
import sys
from pathlib import Path

RAW = Path(__file__).resolve().parents[3] / "eval" / "reports" / "raw"
tag, model, cases = sys.argv[1], sys.argv[2], sys.argv[3:]
assert tag in ("rj", "xj", "miss"), tag
runs = set()
for case in cases:
    fam = case.split("-")[1]
    src = RAW / f"bl1-{model}-{fam}" / f"{case}.{model}.json"
    for rnd in (("miss",) if tag == "miss" else (tag + "1", tag + "2")):
        dst = RAW / f"bl1-{rnd}-{model}-{fam}"
        dst.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst / src.name)
        runs.add(dst.name)
print(" ".join(sorted(runs)))
