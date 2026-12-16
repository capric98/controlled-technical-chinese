#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///
"""Deterministic checks of the two harness fixes of decision 016. No model calls.

usage: uv run dev/inbox/bl1/selfcheck.py
Exits non-zero on the first failed assertion. Works in a temporary directory; writes nothing
under eval/reports.
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import ctc_eval  # noqa: E402

# The line that bl1's judge reply did not parse on, inside a reply of the shape the prompt asks for.
BL1_LINE = "reasoning: `503` 逐字符保留，仍然是检查上游状态和部署记录的触发条件。"
REPLY = f"""verdicts:
  - case_id: G-S-007
    model: gemini
    invariant_verdicts:
      - kind: token
        verdict: preserved
        {BL1_LINE}
      - kind: fact
        verdict: preserved
        reasoning: it's kept, with `a` and 'b' inside
    pending_items: []
    overall: pass
"""


def main() -> None:
    # 1. the reply that failed in bl1 fails a plain parse, and parses once the value is quoted
    try:
        yaml.safe_load(REPLY)
    except yaml.YAMLError:
        pass
    else:
        raise AssertionError("the bl1 reply was expected not to parse as it stands")
    doc, quoted = ctc_eval.parse_judge_reply(REPLY)
    assert quoted == 1, quoted
    first, second = doc["verdicts"][0]["invariant_verdicts"]
    assert first["reasoning"] == BL1_LINE.removeprefix("reasoning: "), first["reasoning"]
    assert second["reasoning"] == "it's kept, with `a` and 'b' inside", second["reasoning"]
    print("1 ok  a value that begins with a backtick is quoted and its text is unchanged")

    # 2. the same reply inside a code fence, and a value that itself holds a single quote
    fenced = "```yaml\n" + REPLY.replace("触发条件。", "触发条件，it's so。") + "```"
    doc, quoted = ctc_eval.parse_judge_reply(fenced)
    assert quoted == 1 and doc["verdicts"][0]["invariant_verdicts"][0]["reasoning"].endswith("it's so。")
    print("2 ok  a fenced reply and a single quote inside the value")

    # 3. a reply that parses is returned as it parses, with nothing quoted
    good = REPLY.replace(BL1_LINE, 'reasoning: "`503` kept"')
    doc, quoted = ctc_eval.parse_judge_reply(good)
    assert quoted == 0 and doc == yaml.safe_load(good)
    # a backtick value in a block scalar is content, and a parsing reply is never rewritten
    block = "verdicts:\n  - case_id: X\n    reasoning: |\n      note: `x` stays\n"
    doc, quoted = ctc_eval.parse_judge_reply(block)
    assert quoted == 0 and doc["verdicts"][0]["reasoning"].strip() == "note: `x` stays"
    print("3 ok  a reply that parses is not touched")

    # 4. any other defect still raises, with or without a backtick value in the reply
    for bad in ("verdicts:\n  - case_id: [unclosed\n",
                REPLY + "    broken: [unclosed\n"):
        try:
            ctc_eval.parse_judge_reply(bad)
        except yaml.YAMLError:
            continue
        raise AssertionError("a reply with another defect was expected to raise")
    print("4 ok  another defect still raises")

    # 5. `run` does not overwrite an output that another run wrote during its call
    case = ctc_eval.load_cases(["G-S-003"])[0]
    saved = (ctc_eval.REPORTS, ctc_eval.call_model)
    with tempfile.TemporaryDirectory() as tmp:
        ctc_eval.REPORTS = Path(tmp)
        target = Path(tmp) / "raw" / "t" / f"{case['id']}.gemini.json"
        calls = []

        def other_run_wins(model: str, prompt: str) -> str:
            calls.append(model)
            target.write_text(json.dumps({"output": "the other run's answer"}), encoding="utf-8")
            return case["source"]

        def plain(model: str, prompt: str) -> str:
            calls.append(model)
            return case["source"]

        args = argparse.Namespace(model="gemini", run_id="t", case_id=[case["id"]],
                                  cases_dir=None, force=False)
        try:
            ctc_eval.call_model = other_run_wins
            assert ctc_eval.cmd_run(args) == 0
            assert json.loads(target.read_text(encoding="utf-8")) == {"output": "the other run's answer"}
            # an output that is present is skipped without a call, as before
            ctc_eval.call_model = plain
            assert ctc_eval.cmd_run(args) == 0 and len(calls) == 1, calls
            # --force still overwrites
            args.force = True
            assert ctc_eval.cmd_run(args) == 0 and len(calls) == 2, calls
            rec = json.loads(target.read_text(encoding="utf-8"))
            assert rec["case_id"] == case["id"] and rec["output"] == case["source"].strip()
            # and a first run writes its record
            target.unlink()
            args.force = False
            assert ctc_eval.cmd_run(args) == 0 and len(calls) == 3, calls
            assert json.loads(target.read_text(encoding="utf-8"))["model"] == "gemini"
        finally:
            ctc_eval.REPORTS, ctc_eval.call_model = saved
    print("5 ok  the first answer written is kept; a present output is skipped; --force overwrites")

    # 6. a reply that fails twice is saved with the parser's message
    records = [{"case_id": "G-S-007", "model": "gemini", "source": "s", "output": "o"}]
    root = ctc_eval.ROOT
    with tempfile.TemporaryDirectory() as tmp:
        # cmd_judge prints its output path relative to ROOT
        ctc_eval.REPORTS = ctc_eval.ROOT = Path(tmp)
        (Path(tmp) / "bundle-t.json").write_text(json.dumps(records), encoding="utf-8")
        # the marker sits on a line that the parser's message does not quote
        ctc_eval.call_model = lambda model, prompt: "# reply-7f3\nverdicts:\n  - case_id: [unclosed\n"
        args = argparse.Namespace(run_id="t", judge="claude", batch=3, exclude_self=True, prompt="v2")
        try:
            assert ctc_eval.cmd_judge(args) == 0
            saved_text = (Path(tmp) / "judge-error-t-0.txt").read_text(encoding="utf-8")
            assert saved_text.count("# reply-7f3") == 2 and "## attempt 2" in saved_text
            # the backtick reply now gives a verdict on the first call
            ctc_eval.call_model = lambda model, prompt: REPLY
            assert ctc_eval.cmd_judge(args) == 0
            out = yaml.safe_load((Path(tmp) / "verdicts-t.claude.yaml").read_text(encoding="utf-8"))
            assert [v["case_id"] for v in out["verdicts"]] == ["G-S-007"]
            assert out["verdicts"][0]["overall"] == "pass"
        finally:
            ctc_eval.REPORTS, ctc_eval.call_model = saved
            ctc_eval.ROOT = root
    print("6 ok  a reply that fails twice is kept; the bl1 reply now yields its verdict")


if __name__ == "__main__":
    main()
