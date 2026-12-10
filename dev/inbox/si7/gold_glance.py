#!/usr/bin/env python3
"""A string-level look at the si7 gold replicates, before or beside the semantic judge.

usage: python3 dev/inbox/si7/gold_glance.py VARIANT [VARIANT ...] [--show CASE_ID]
For every gold case in eval/reports/raw/si7-gold-VARIANT-rK: whether the body equals the source, how many
「待确认」 items there are, and for the three si7 target cases whether the required item or finding is there.
This is not a verdict. The judge's verdicts are in eval/reports/verdicts-si7*.yaml.
"""
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "eval" / "reports" / "raw"
_spec = importlib.util.spec_from_file_location("si7score", ROOT / "dev/inbox/si7/probes/score.py")
s7 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s7)

TARGET = {
    # the 「待确认」 item decision 012 requires: who removes the instance; whether 80 is included
    "G-A-001": lambda pending: s7.who_items(pending, ("摘除",), ("网关", "调度器")),
    "G-L-010": lambda pending: s7.bound_items(pending, ("以下",)),
}


def glance(cid, rec):
    out = s7.normalise(rec["output"])
    src = rec["source"].strip()
    if rec.get("mode") == "review":
        if cid == "G-P-005":
            rs = sorted(s7.rules_at(out, "重新加载"))
            return "CTC-A005" in rs, ("+".join(rs) or "not reported") + (" (clean)" if "未发现违规" in out else "")
        return None, ("clean" if "未发现违规" in out else f"{out.count('CTC-')} rule mention(s)")
    body, pending = s7.body_and_pending(out)
    n = len(s7.pending_lines(pending))
    note = ("unchanged" if body == src else "EDITED") + f" pending:{n}"
    if cid in TARGET:
        hit = TARGET[cid](pending)
        return bool(hit), note + f" item:{len(hit)}"
    return None, note


def main():
    argv = sys.argv[1:]
    show = None
    if "--show" in argv:
        i = argv.index("--show")
        show = argv[i + 1]
        del argv[i:i + 2]
    for var in argv:
        runs = sorted(RAW.glob(f"si7-gold-{var}-r*"))
        cases = sorted({p.name.split(".")[0] for d in runs for p in d.glob("*.json")})
        if show:
            for d in runs:
                for p in sorted(d.glob(f"{show}.*.json")):
                    rec = json.loads(p.read_text(encoding="utf-8"))
                    print(f"--- {show} {var} {rec['model']} {d.name[-2:]}\n{rec['output']}\n")
            continue
        print(f"| case | variant | model | target | per run |\n| --- | --- | --- | --- | --- |")
        for cid in cases:
            for model in s7.MODELS:
                cells, k, n = [], 0, 0
                for d in runs:
                    p = d / f"{cid}.{model}.json"
                    if not p.exists():
                        continue
                    ok, note = glance(cid, json.loads(p.read_text(encoding="utf-8")))
                    n += 1
                    k += bool(ok)
                    cells.append(("" if ok is None else ("✓ " if ok else "✗ ")) + note)
                if n:
                    tgt = f"{k}/{n}" if cid in TARGET or cid == "G-P-005" else "—"
                    print(f"| {cid} | {var} | {model} | {tgt} | " + " ; ".join(cells) + " |")


if __name__ == "__main__":
    main()
