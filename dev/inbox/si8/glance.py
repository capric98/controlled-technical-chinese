#!/usr/bin/env python3
"""Show what the si8 runs of some cases did: the lines of the body that differ from the source, and
the 「待确认」 lines. No model calls, no scoring.

usage: python3 dev/inbox/si8/glance.py KIND VARIANT [--model claude|gpt|gemini] [--full] [CASE_ID ...]
Reads eval/reports/raw/si8-KIND-VARIANT-r*/<case>.<model>.json (dev/inbox/si8/run_reps.sh).
--full prints the whole output of each run.
"""
import difflib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "eval" / "reports" / "raw"
HEAD = re.compile(r"^\s*(?:#{1,6}\s*|\*\*)?待确认(?:\*\*)?[:：]?\s*$", re.M)


def split(output: str) -> tuple[str, list[str]]:
    """(body, lines of the 「待确认」 section)."""
    m = None
    for m in HEAD.finditer(output):
        pass
    if not m:
        return output.strip(), []
    pending = [ln.strip() for ln in output[m.end():].splitlines() if ln.strip()]
    return output[:m.start()].strip(), pending


def main() -> None:
    args = sys.argv[1:]
    model = None
    if "--model" in args:
        i = args.index("--model")
        model = args[i + 1]
        del args[i:i + 2]
    full = "--full" in args
    args = [a for a in args if a != "--full"]
    kind, variant, wanted = args[0], args[1], set(args[2:])
    rows: dict = {}
    for run in sorted(RAW.glob(f"si8-{kind}-{variant}-r*"), key=lambda p: int(p.name.rsplit("-r", 1)[1])):
        for path in sorted(run.glob("*.json")):
            case_id, m, _ = path.name.rsplit(".", 2)
            if (wanted and case_id not in wanted) or (model and m != model):
                continue
            rows.setdefault((case_id, m), []).append((run.name.rsplit("-", 1)[1], json.loads(path.read_text(encoding="utf-8"))))
    for (case_id, m), runs in sorted(rows.items()):
        print("=" * 100)
        print(f"{case_id}  {m}  {kind} {variant}  ({len(runs)} run(s))")
        for rep, rec in runs:
            body, pending = split(rec["output"])
            src = rec["source"].strip()
            same = body == src
            det = rec.get("deterministic") or {}
            errs = [c.get("name") for c in det.get("checks", []) if c.get("severity") == "error" and not c.get("passed", True)]
            print(f"--- {rep}: body {'= source' if same else 'DIFFERS'}; {len(pending)} 待确认 line(s)"
                  + (f"; deterministic: {errs}" if errs else ""))
            if full:
                print(rec["output"])
                continue
            if not same:
                for ln in difflib.unified_diff(src.splitlines(), body.splitlines(), lineterm="", n=0):
                    if not ln.startswith(("---", "+++", "@@")):
                        print("    " + ln)
            for ln in pending:
                print("    ? " + ln)


if __name__ == "__main__":
    main()
