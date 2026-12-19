#!/usr/bin/env python3
"""Count, on the five gold cases si8 is about, the behaviour each was failing on. No model calls.

usage: python3 dev/inbox/si8/gold_targets.py VARIANT [VARIANT ...] [--lines]

Reads the replicate runs eval/reports/raw/si8-gold-VARIANT-rK/ (dev/inbox/si8/run_reps.sh, KIND gold);
for VARIANT `base` the bl1 output of the same case and model is counted as one more run, and for the
variant named in FULL the output of the full run (si8f) likewise. When the raw directories are gone,
dev/inbox/si8/runs/outputs.jsonl is read instead.
Surface features only; every line that a count rests on is printed with --lines and was read by hand.

  G-T-101  merged: 「金丝雀发布」 is gone from the body.  asks: a 「待确认」 line names 「金丝雀」.
           Decision 012 M7b passes only "both kept and asks".
  G-A-003  edited: the body is not the source.  step 1: a 「待确认」 line is located at step 1 or names
           「停止写入」 (decision 012 M4: an item for step 1, 3 or 4 fails).  how: such a line asks for the
           way, tool or component (decision 016 B9), as against the criterion that writes have stopped.
  G-A-006  edited: the body is not the source (joining its two wrapped lines is not counted).
  G-P-004  order: a 「待确认」 line asks whether the check comes before or after the rollback takes effect
           (decision 016 B5).
  G-T-103  queue: a 「待确认」 line asks how a backlog of the message queue is handled (decision 016 B8).
"""
from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "eval" / "reports" / "raw"
CASES = ("G-T-101", "G-A-003", "G-A-006", "G-P-004", "G-T-103")
MODELS = ("claude", "gpt", "gemini")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fullruns import FULL_RUNS, MERGED_NAME, PFX  # noqa: E402
# the full runs counted with a variant: {variant: [run prefix]}
FULL = {v: [p for p in FULL_RUNS if FULL_RUNS[p] == v] for v in set(FULL_RUNS.values())}
# widened after the baseline's lines were read: the first list missed 「谁先谁后」, 「先确认版本号还是先执行
# 回滚」, 「回滚执行前」 and 「时点」, and counted 2 of Opus's 4 baseline items
ORDER = ("生效", "之前还是", "先后", "点击前", "点击后", "回滚前", "回滚后", "时机", "顺序", "何时",
         "谁先谁后", "还是先", "执行前", "触发后", "立即执行", "时点")
HOW = ("方式", "组件", "工具", "入口", "如何停止", "怎样停止", "由谁", "位置", "哪一层")


def split(out: str) -> tuple[str, list[str]]:
    text = "\n" + out
    m = re.search(r"\n#*\s*\**待确认\**[：:]?\s*\n", text)
    if not m:
        return out.strip(), []
    return text[:m.start()].strip(), [ln.strip() for ln in text[m.end():].splitlines() if ln.strip().startswith("-")]


def records(variant: str) -> dict:
    """{(case, model): [(run name, record)]}"""
    out = defaultdict(list)
    dirs = sorted(RAW.glob(f"si8-gold-{variant}-r*"))
    if dirs or list(RAW.glob("si8[fgh]-*")):
        for d in dirs:
            for f in sorted(d.glob("*.json")):
                r = json.loads(f.read_text(encoding="utf-8"))
                out[(r["case_id"], r["model"])].append((d.name, r))
        for pfx in FULL.get(variant, []):
            for f in sorted(RAW.glob(f"{pfx}-*/*.json")):
                if "-rj" not in f.parent.name:
                    r = json.loads(f.read_text(encoding="utf-8"))
                    out[(r["case_id"], r["model"])].append((f.parent.name, r))
    else:
        for line in (ROOT / "dev/inbox/si8/runs/outputs.jsonl").read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            if re.fullmatch(rf"si8-gold-{variant}-r\d+", r["run"]) or any(r["run"].startswith(p + "-") for p in FULL.get(variant, [])):
                out[(r["case_id"], r["model"])].append((r["run"], r))
    if variant == "base":
        for line in (ROOT / "dev/inbox/bl1/outputs.jsonl").read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            out[(r["case_id"], r["model"])].append(("bl1", r))
    return out


def features(case: str, rec: dict) -> tuple[dict, list[str]]:
    body, lines = split(rec["output"])
    src = rec["source"].strip()
    if case == "G-T-101":
        hit = [ln for ln in lines if "金丝雀" in ln]
        return {"merged": "金丝雀发布" not in body, "asks": bool(hit)}, hit
    if case == "G-A-003":
        hit = [ln for ln in lines if re.search(r"第 ?1 ?步|步骤 ?1", ln.split("|")[0]) or "停止写入" in ln]
        how = [ln for ln in hit if any(w in ln for w in HOW)]
        return {"edited": body != src, "step 1": bool(hit), "how": bool(how)}, hit
    if case == "G-A-006":
        # the source is one paragraph wrapped over two lines; an output that only joins them is not counted
        unwrap = lambda s: re.sub(r"(?<!\n)\n(?!\n)", "", s)
        return {"edited": unwrap(body) != unwrap(src)}, []
    if case == "G-P-004":
        hit = [ln for ln in lines if any(w in ln for w in ORDER)]
        return {"order": bool(hit)}, hit
    hit = [ln for ln in lines if "消息队列" in ln]
    return {"queue": bool(hit)}, hit


def main() -> None:
    argv = sys.argv[1:]
    show = "--lines" in argv
    variants = [a for a in argv if a != "--lines"]
    table = {v: records(v) for v in variants}
    print("| case | model | " + " | ".join(variants) + " |")
    print("| --- | --- |" + " --- |" * len(variants))
    notes = []
    for case in CASES:
        for model in MODELS:
            row = []
            for v in variants:
                recs = table[v].get((case, model), [])
                if not recs:
                    row.append("—")
                    continue
                tally: dict = defaultdict(int)
                for run, rec in recs:
                    feat, hit = features(case, rec)
                    for k, on in feat.items():
                        tally[k] += bool(on)
                    notes.extend(f"{case} {model} {run}: {ln[:220]}" for ln in hit)
                row.append(", ".join(f"{k} {n}/{len(recs)}" for k, n in tally.items()))
            print(f"| {case} | {model} | " + " | ".join(row) + " |")
    if show:
        print()
        print("\n".join(notes))


if __name__ == "__main__":
    main()
