#!/usr/bin/env python3
"""Rebuild the si7 candidates from the frozen baseline by exact string replacement.

usage: python3 dev/inbox/si7/cand/build.py
Writes dev/inbox/si7/cand/<variant>/SKILL.md for every variant in VARIANTS. Every edit must match
exactly once in the text it is applied to. Adapted from dev/inbox/si6/cand/build.py.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = (HERE.parent / "base" / "SKILL.md").read_text(encoding="utf-8")

EDITS = {
    # E1a — 012 G10 and G11, one cause. §5 lists 「文本只描述系统行为，不要求读者据此行动」 under 「不算真歧义」.
    # spec/rules.v0.yaml (CTC-A005 exceptions, 010 D1') says something narrower: in these two cases a
    # missing criterion or threshold is not raised. On the baseline the same construction is raised where
    # the reader acts and passed over where the text describes system behaviour, on Opus 5.5 and
    # GPT-6.2-Sol alike: AC-03 3/3 and 2/2 against AC-01 0/3 and 0/2; BD-01 3/3 and 1/2 against BD-03 0/3
    # and 0/2. Gold G-A-001 and G-L-010 both describe system behaviour, and 012 M2 and M3 require an item.
    # E1a is the additive form: one sentence after the exemption, the list left as it is.
    "E1a": ("许可句省略的对象可由前文唯一确定时，按 CTC-P002 保持省略。",
            "许可句省略的对象可由前文唯一确定时，按 CTC-P002 保持省略。这两种情形免除的只是所缺判据或阈值的提出与报告；"
            "动作由谁执行、边界值是否包含在内存在竞争读法时，仍按 CTC-A005 处理。"),
    # E1b — the same content as a restructuring: the two cases leave the 「不算真歧义」 list and become
    # what the spec calls them, cases whose missing criterion or threshold is not raised. Two replacements.
    "E1b-1": ("参数在运行时由外部唯一确定；条件只放宽对操作者的限制",
              "参数在运行时由外部唯一确定。**缺少判据或阈值也不提出的情形**有两种：条件只放宽对操作者的限制"),
    "E1b-2": ("后两种情形即使缺少判据或阈值，也不按 CTC-A005 或 CTC-R004 提出或报告；",
              "这两种情形所缺的判据或阈值不按 CTC-A005 或 CTC-R004 提出或报告，"
              "其中的竞争读法（动作由谁执行、边界值是否包含在内）照常按 CTC-A005 处理；"),
    # E2 — 012 G11, M2. CTC-L004 routes an ambiguous boundary expression to CTC-A005 and names none.
    # GPT-6.2-Sol raises 「3 次以上」 in 1 of 2 runs even where the reader acts (BD-01, BD-02). Kept apart
    # from E1 so that the runs can say whether E1 alone is enough.
    "E2": ("来源的边界表述本身歧义且边界值会改变行为时，转 CTC-A005。",
           "来源的边界表述本身歧义（「N 以上」「N 以下」是否含 N）且边界值会改变行为时，转 CTC-A005。"),
}

# v2 — after the Opus 5.5 runs of v1a and v1b (three per probe) and the two independent answers to the
# product questions (dev/inbox/si7/review/pq-gpt.yaml, pq-gemini.yaml):
# - E1 fixes the boundary half and not the actor half. BD-03 0/3 -> 3/3 and BD-09 1/3 -> 3/3 on both
#   wordings; AC-01 and AC-02 stay 0/3 on both. v1b also raised the omitted object of a permission
#   sentence once (ZA-01 2/3; base and v1a 3/3), so the additive form is kept.
# - E1s narrows E1a to the case the rulings cover. 012 M2 and M3 are about descriptions of system
#   behaviour; no ruling says that a boundary inside a permission condition must be raised.
# - E3 writes 012 M8 into §5, because the exemption was not what kept AC-01 silent: with it removed the
#   model still reads the omitted actor as the sentence's subject. The trigger and its exclusions follow
#   the probes: a handoff to another party, a following clause without an actor, a recipient that can
#   perform the action and plausibly would (AC-01, AC-03, gold G-A-001, G-P-005); not two verbs joined by
#   「并」 (decision 010's reasoning; AC-04, AC-05, gold G-A-002), not imperative steps addressed to the
#   reader (AC-08). 012 M8 names 「并」 as well; E3 does not implement that half, and says so in the
#   summary as a question for the maintainer.
EDITS["E1s"] = ("许可句省略的对象可由前文唯一确定时，按 CTC-P002 保持省略。",
                "许可句省略的对象可由前文唯一确定时，按 CTC-P002 保持省略。只描述系统行为的文本，免除的只是所缺判据或"
                "阈值的提出与报告；其中动作由谁执行、边界值是否包含在内存在竞争读法时，仍按 CTC-A005 处理。")
EDITS["E3"] = ("**不算真歧义**：一种读法在该领域不对应任何可执行操作",
               "**交接之后省略的施事**：前一个动作把通知、任务或数据交给另一方（通知、上报、下发、推送），其后另起的小句"
               "省略了施事，而接收方有能力执行该小句的动作、由它执行在该场景下也说得通时，「原主语继续执行」与"
               "「接收方接手执行」是两种竞争读法，按 CTC-A005 处理。两个动作由「并」连成同一谓语时共用主语，"
               "全句是发给读者的祈使步骤时都由读者执行，这两种情形不在此列。\n\n"
               "**不算真歧义**：一种读法在该领域不对应任何可执行操作")

# v3 — after the Opus 5.5 runs of v2 (three per probe, nine gold cases):
# - v2 fixes every target: AC-01 and AC-02 0/3 -> 3/3, BD-03 0/3 -> 3/3, gold G-A-001 0/3 -> 3/3,
#   G-L-010 2/3 -> 3/3, G-P-005 1/3 -> 3/3. The earlier boundaries hold.
# - It over-triggers on AC-15, 0/3 against base 3/3: a feature description whose other party is a notified
#   person (「通知值班人，随后在 30 分钟后重试」). 012 M8 says "a system component" and excludes exactly
#   this for G-A-002. E3 said 「另一方」, which let a person in.
# - E3c says 「另一个系统组件」. That is also what the failing gold cases demonstrate (G-A-001 the
#   scheduler, G-P-005 the collectors); a capable person after 「，随后」 (AC-06) has no accepted failing
#   case and stays a question for the maintainer.
# - v2 also fails AC-13 0/3 (base 3/3): 「主节点把快照发送给备节点，随后删除自己本地的临时快照文件」.
#   The orchestrator first took the output's side (「自己」 follows whoever the actor is). The Chinese-reader
#   review went the other way (dev/inbox/si7/review/pq2-gemini.yaml, T02: no second reading), so the
#   registered expectation stands and AC-13 is an over-trigger that E3c does not address.
EDITS["E3c"] = ("**不算真歧义**：一种读法在该领域不对应任何可执行操作",
                "**交接之后省略的施事**：前一个动作把通知、任务或数据交给另一个系统组件（通知、上报、下发、推送），"
                "其后另起的小句省略了施事，而该组件有能力执行该小句的动作、由它执行在该场景下也说得通时，"
                "「原主语继续执行」与「该组件接手执行」是两种竞争读法，按 CTC-A005 处理。两个动作由「并」连成"
                "同一谓语时共用主语，全句是发给读者的祈使步骤时都由读者执行，这两种情形不在此列。\n\n"
                "**不算真歧义**：一种读法在该领域不对应任何可执行操作")

# v4 — after the Opus 5.5 runs of v3 (three per probe) and the second Chinese-reader review:
# - 「另一个系统组件」 changed nothing: AC-15 (a notified person, a feature's own flow) and AC-13 (the
#   sender's own temporary file) are still raised 3/3, and AC-04 now draws an item on the sentence after
#   the 「并」 predicate in 3/3. Once the paragraph exists the model applies it as a general heuristic,
#   so a qualifier inside the trigger does not bound it.
# - E3d names each demonstrated false positive as an exclusion instead. One clause per failing run:
#   「并」 and the sentence that continues it (AC-04; reader review T04: none); a person who is only told
#   the result, in a feature's automatic flow (AC-15; T03: weak; 012 M8's reason for G-A-002); an object
#   that is the original subject's own (AC-13; T02: none); imperative steps (AC-08; reader review S10:
#   none, formal review S10: raise — not ablated).
EDITS["E3d"] = ("**不算真歧义**：一种读法在该领域不对应任何可执行操作",
                "**交接之后省略的施事**：前一个动作把通知、事件、任务或配置交给另一个系统组件（通知、上报、下发、推送），"
                "其后另起的小句省略了施事，而原主语和该组件都可能执行这个动作时，由谁执行有两种竞争读法，按 CTC-A005 处理。"
                "下列情形施事可以确定，不在此列：两个动作由「并」连成同一谓语，共用主语，承接它的后续句子也沿用这一主语；"
                "接收方是只被告知结果的人，而文本描述的是某项功能自动执行的流程；后一个动作处理的是原主语自己的对象；"
                "全句是发给读者的祈使步骤，两个动作都由读者执行。\n\n"
                "**不算真歧义**：一种读法在该领域不对应任何可执行操作")

# v5 — rulings on the three reviews of v4 (dev/inbox/si7/review/adjudication.md) and the v4 runs on
# Opus 5.5 and GPT-6.2-Sol:
# - E1v rewords E1s. The naturalness review scored it 3: a nominalised 「免除的只是…的提出与报告」, 「其中」
#   two steps from its antecedent, 「包含在内存在」. Both reviews read the two named readings as possibly a
#   closed list, under which a grouping or reference ambiguity in a system description would go unreported;
#   「如」 makes them examples. The adversarial review's restructuring of the list item is not taken: v1b,
#   which restructured, raised ZA-01 once, and E1s works on both models that have run it.
# - E3v rewrites E3d. The naturalness review scored E3d 2: a 93-character first sentence, the verb list
#   attached to 「系统组件」, 「原主语」 with no antecedent, 「这个动作」 pointing at the first action, 「可以确定」
#   using a normative word for ability, 「施事」 beside the 「执行者」 the rest of the skill uses. The
#   adversarial review showed that each hard exclusion silences a real ambiguity once the source says
#   both parties can act (four counterexamples, registered as AC-20 and AC-21 among others). The
#   exclusions become defaults that the source or context can override, and the clause that carried
#   「并」 over to the following sentence goes (both reviews gave a counterexample to it).
# - E2 joins the candidate. GPT-6.2-Sol does not raise 「3 次以上」 in an instruction to the operator:
#   BD-01 1/2 on base and 0/2 on v4, BD-02 1/2 and 0/2. Opus 5.5 and Gemini 4 Neon raise it on base.
EDITS["E1v"] = ("许可句省略的对象可由前文唯一确定时，按 CTC-P002 保持省略。",
                "许可句省略的对象可由前文唯一确定时，按 CTC-P002 保持省略。对只描述系统行为的文本，免于提出或报告的"
                "仅限于所缺的判据或阈值；这类文本中的竞争读法（如动作由谁执行、是否包含边界值）仍按 CTC-A005 处理。")
EDITS["E3v"] = ("**不算真歧义**：一种读法在该领域不对应任何可执行操作",
                "**交接之后省略的执行者**：前一个动作把通知、事件、任务、配置等交给另一个组件，其后另起的小句省略了执行者，"
                "而原执行者和接收方执行后一个动作在该场景下都说得通时，由谁执行是竞争读法，按 CTC-A005 处理。"
                "下列情形默认仍由原执行者执行，来源或上下文另有说明的除外：两个动作由「并」连成同一谓语；"
                "接收方只需知情，文本描述的是某项功能自动执行的流程；后一个动作处理的是原执行者自己的对象。"
                "两个动作都是发给读者的祈使步骤时，默认都由读者执行。\n\n"
                "**不算真歧义**：一种读法在该领域不对应任何可执行操作")

# v6 — after the v5 runs on the three models (Opus 5.5 three per probe, the others two):
# - v5 holds every target on all three and every boundary on Gemini 4 Neon. Two defaults leak on
#   GPT-6.2-Sol: AC-17 0/2 (a notified person, a feature's own flow) and AC-22 0/2 (the scheduler goes on
#   listening; Opus 2/3). AC-15's 0/2 there is a body edit, as on base, not an actor item.
# - E3w changes two phrases in those defaults. 「接收方只需知情」 asked for the very judgment GPT gets
#   wrong, so it names what can be seen: the recipient is a person who is notified. 「原执行者自己的对象」
#   did not cover an action that merely continues the original actor's work.
EDITS["E3w"] = ("**不算真歧义**：一种读法在该领域不对应任何可执行操作",
                "**交接之后省略的执行者**：前一个动作把通知、事件、任务、配置等交给另一个组件，其后另起的小句省略了执行者，"
                "而原执行者和接收方执行后一个动作在该场景下都说得通时，由谁执行是竞争读法，按 CTC-A005 处理。"
                "下列情形默认仍由原执行者执行，来源或上下文另有说明的除外：两个动作由「并」连成同一谓语；"
                "接收方是被通知的人，而文本描述的是某项功能自动执行的流程；后一个动作处理的是原执行者自己的对象，"
                "或是它原有工作的继续。两个动作都是发给读者的祈使步骤时，默认都由读者执行。\n\n"
                "**不算真歧义**：一种读法在该领域不对应任何可执行操作")

VARIANTS = {
    "v1a": ["E1a"],
    "v1b": ["E1b-1", "E1b-2"],
    "v1c": ["E1a", "E2"],
    "v2": ["E1s", "E3"],
    "v2e": ["E1s", "E3", "E2"],
    "v3": ["E1s", "E3c"],
    "v3e": ["E1s", "E3c", "E2"],
    "v4": ["E1s", "E3d"],
    "v4e": ["E1s", "E3d", "E2"],
    "v5": ["E1v", "E3v", "E2"],
    "v5n": ["E1v", "E3v"],
    "v6": ["E1v", "E3w", "E2"],
    # ablations of v6, to find which edit makes GPT-6.2-Sol report the backup in gold G-R-007
    # (base 0/5 runs, v6 2/4)
    "v6x": ["E3w", "E2"],
    "v6y": ["E1v"],
}


def build(names):
    text = BASE
    for n in names:
        old, new = EDITS[n]
        assert text.count(old) == 1, f"{n}: old text occurs {text.count(old)} times"
        text = text.replace(old, new)
    return text


if __name__ == "__main__":
    for var, names in VARIANTS.items():
        out = HERE / var / "SKILL.md"
        out.parent.mkdir(parents=True, exist_ok=True)
        text = build(names)
        out.write_text(text, encoding="utf-8")
        print(f"{var}: {'+'.join(names)} — {len(text)} chars ({len(text) - len(BASE):+d}), "
              f"{text.count(chr(10))} lines")
