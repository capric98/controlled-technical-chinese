#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///
"""si8 diagnostics — ask a model to name the rule behind each edit and each 「待确认」 item.

usage: uv run dev/inbox/si8/diag/make.py SKILL_PATH CASE_ID [CASE_ID ...]
Writes dev/inbox/si8/diag/prompt-<CASE_ID>.md: the prompt of tools/ctc_eval.py's `run`, with the line
「只输出结果本身，不要解释你的处理过程。」 replaced by a request for an attribution section after the result.

This is not the prompt of a scored run, and an answer to it is not evidence for or against a candidate:
a model that is asked to name its rules may edit less, and what it names afterwards is its own account.
The answers are read to see which rule text a model reaches for, so that a clarification can be put
where the misreading starts. Put a prompt to a model with dev/inbox/si8/ask.sh.
"""
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent

ATTRIBUTION = (
    "先按技能的输出契约给出结果。然后另起一行写「=== 归因 ===」，在其后逐项说明：\n"
    "(1) 正文与来源不同的每一处：原文片段、改后片段、所依据的规则 ID、触发该规则的原因。正文没有改动时写「正文无改动」。\n"
    "(2) 「待确认」的每一条：它属于技能 §3 所列七类中的哪一类、所依据的规则 ID；依据是竞争读法时，写出每种读法下读者各自要做的动作。没有「待确认」时写「无待确认」。\n"
    "(3) 来源中你考虑过改动或提出、最后决定不改也不提的地方（如果有），以及不改不提的依据。\n"
)


def main() -> None:
    skill_path, wanted = Path(sys.argv[1]), sys.argv[2:]
    text = skill_path.read_text(encoding="utf-8")
    if text.startswith("---\n"):
        end = text.find("\n---\n", 3)
        text = text[end + 5:]
    cases = {}
    for path in sorted((ROOT / "eval" / "gold").glob("*.yaml")):
        for case in yaml.safe_load(path.read_text(encoding="utf-8"))["cases"]:
            cases[case["id"]] = case
    for case_id in wanted:
        case = cases[case_id]
        mode = case.get("mode") or "strict"
        instruction = case.get("instruction") or f"请以 {mode} 模式改写下面的文本。"
        assert (case.get("task") or "rewrite") == "rewrite", case_id
        prompt = (
            "以下是你必须遵循的技能说明。\n\n"
            "<skill>\n" + text.strip() + "\n</skill>\n\n"
            f"任务：{instruction.strip()}\n"
            + ATTRIBUTION + "\n"
            "<input>\n" + case["source"].strip() + "\n</input>\n"
        )
        out = HERE / f"prompt-{case_id}.md"
        out.write_text(prompt, encoding="utf-8")
        print(f"wrote {out.relative_to(ROOT)} ({len(prompt)} chars)")


if __name__ == "__main__":
    main()
