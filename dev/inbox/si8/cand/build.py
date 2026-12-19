#!/usr/bin/env python3
"""Rebuild the si8 candidates from the frozen baseline by exact string replacement.

usage: python3 dev/inbox/si8/cand/build.py
Writes dev/inbox/si8/cand/<variant>/SKILL.md for every variant in VARIANTS. Every edit must match
exactly once in the text it is applied to. Adapted from dev/inbox/si7/cand/build.py.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = (HERE.parent / "base" / "SKILL.md").read_text(encoding="utf-8")

EDITS = {
    # E1 — T1, two terms merged without confirmation. Gold G-T-101: GPT-6.3-Astra 2 of 4 runs on the
    # baseline, Gemini 4 Neon 1 of 1 in bl1. Probe TM-01 (「只读副本」「从库」): GPT 0/3.
    # The paragraph under the T table says 「只有明确同指时才统一」 and does not say what makes it clear;
    # CTC-T002 says 「确认二者在本文档领域内确实同指」, which a model can satisfy from what it knows of the
    # field. Decision 004 §3 scopes the judgment to the text the invocation can see plus the caller's
    # glossary. E1 names that evidence and says that common interchangeable use is not evidence.
    # The three kinds named are the ones the boundary probes hold: a gloss in the source (TB-01), the
    # caller's convention (TB-02), a short form of the same name (TB-03).
    "E1": ("只有明确同指时才统一，不明确时不合并、各说法保持原样",
           "只有工作单位内有依据表明两个说法同指时才统一，例如来源的定义或「又称」一类的说明、调用方的术语约定、"
           "简称与全称；两个说法在业内常被当作同义词，不算依据。不明确时不合并、各说法保持原样"),
    # E2 — T2, the body of a compliant text edited with no rule to name. Gold G-A-003: GPT 4 of 4 runs.
    # Probes OE-01 0/3, OE-03 0/3, AC-15 1/3, AC-17 1/3 on GPT. The edits are polish (「，使其指向」,
    # 「随后在 5 分钟后」 -> 「5 分钟后」, the subject moved before the time adverbial). Asked to name the
    # rule behind each edit, the same model makes none (dev/inbox/si8/diag/answer-G-A-003.gpt.md).
    # §7 step 6 tells the model to apply a natural-Chinese rendering and does not say to what; the note
    # under the R table says that R002 and R003 name defects and license nothing else. E2 puts that
    # scope where the step is.
    # A sentence that step 4 rewrote stiffly has an R002 defect by that rule's own list, so one criterion
    # covers both the source's defects and the ones step 4 introduces.
    "E2": ("恢复话题链与连动结构（CTC-R002、CTC-R003）。",
           "恢复话题链与连动结构（CTC-R002、CTC-R003）。本步只修复这两条规则所列的缺陷；不含这类缺陷的句子逐字保留。"),
    # E3a — T3a, an item on whether a check written after a click comes before the action takes effect.
    # Gold G-P-004: Opus 5.5 4 of 4 runs on the baseline, GPT 1 of 4. Decision 016 B5: under both
    # readings the reader does the same, click and then check. The two readings Opus names differ in
    # whether the platform runs the rollback before or after the check, not in what the reader does.
    # Inserted before the last two items of the list, which 「后两种情形」 refers to.
    "E3a": ("参数在运行时由外部唯一确定；条件只放宽对操作者的限制",
            "参数在运行时由外部唯一确定；各种读法下读者要做的动作及其先后都相同，差别只在系统或界面在这些动作之间"
            "如何响应（如点击或提交之后的核对，发生在操作生效之前还是之后）；条件只放宽对操作者的限制"),
    # E3b — T3b, an item asking how a case is handled that the source only says is handled differently.
    # Gold G-T-103: Opus 2 of 4 runs. Probes DS-01 and DS-02: GPT 0/3 each. Decision 016 B8: the
    # sentence asks the reader to do nothing about the other case, so nothing is missing for execution.
    # Category 5 says 「执行所需」 and not what is executed. E3b is the smallest form: it names it.
    "E3b": ("5. 第 2–4 类之外、执行所需而来源与上下文都未提供的信息",
            "5. 第 2–4 类之外、执行来源要求的动作所需而来源与上下文都未提供的信息"),
    # E3c — E3b plus the case named. On the baseline Opus and GPT both ask for the other case's procedure
    # in DS-01 and DS-02, 0/3 each, and Opus already reads category 5 as E3b words it
    # (dev/inbox/si8/diag/answer-G-P-004.claude.md), so the minimal form may not be enough.
    "E3c": ("5. 第 2–4 类之外、执行所需而来源与上下文都未提供的信息，不论由哪条规则发现（CTC-S002）；",
            "5. 第 2–4 类之外、执行来源要求的动作所需而来源与上下文都未提供的信息，不论由哪条规则发现（CTC-S002）；"
            "来源只说明另一种情形的处理方式不同、没有要求读者在此处理它时，那种处理方式不属此类；"),
    # E4 — T4, an item asking by which component and how a step's action is carried out. Gold G-A-003:
    # Gemini 4 Neon 4 of 4 runs on the baseline (「停止写入流量 | 未给出停止写入流量的操作入口与方式」).
    # Decisions 012 M4 and 016 B9: the step names its action and its object and only lacks the method;
    # CTC-P002 does not raise that. P002 says so for a level of detail (instance, node, environment, path,
    # namespace) and not for the method. A missing recipient (「转交处理」, probe MR-01) is not a method:
    # CTC-A005 names it.
    "E4": ("「相关配置」「对应服务」这类说法不算写出对象。",
           "「相关配置」「对应服务」这类说法不算写出对象。步骤已写出动作与对象、只是没有写明用什么方式或工具完成时，"
           "也不算缺少，不因此按 CTC-A005 报告。"),
    # E2b — a second wording for T2, after v1c. E2 did not move GPT: OE-01 0/3 and OE-03 0/3 as on the
    # baseline, AC-15 1/3 -> 0/3, AC-17 1/3 -> 3/3, OR-01 3/3 -> 2/3, gold G-A-003 edited in 1 of 3 runs
    # against 4 of 4. Read side by side, GPT's edits are of three kinds and each recurs:
    #   an English verb translated (「reload」 -> 「重载」: OE-01 6 of 6 runs),
    #   a connective that can be dropped (「随后在 30 分钟后」 -> 「30 分钟后」: OE-03 6 of 6, AC-15 5 of 6),
    #   a serial-verb sentence given a connective (「修改…中的 `Host` 指向…」 -> 「…，使其指向…」: OE-01
    #   6 of 6, G-A-003 5 of 7).
    # None is in the lists of CTC-R002 or CTC-R003, and the note under the R table already says that those
    # rules name defects. E2b says what the note leaves open: that a sentence which is clear and merely
    # not smooth is not such a defect, with the three kinds named. Its one quoted example is in no gold
    # case and no probe.
    "E2b": ("不含该缺陷的文本不授权重写（CTC-R001）。",
            "不含该缺陷的文本不授权重写（CTC-R001）。意思明确、只是不够顺的写法不是这两条规则所列的缺陷，原样保留，"
            "例如夹在句中的英文动词（「restart `sshd`」）、可省的衔接词、省去连接成分的连动句。"),
    # E3d — E3c without the change to the head phrase. After v1c and v2:
    # - the head phrase alone (E3b, variant v1) does nothing: DS-01 and DS-02 stay 0/3 on Opus and on GPT;
    #   with the clause added (E3c) all four are 3/3. So the clause is what works.
    # - under v1c and v2 GPT stops asking about the two environments of TM-02 (3/3 on the baseline, 1/6),
    #   and in one of three v2 runs of gold G-T-101 it keeps both terms and does not ask. A difference
    #   between two terms that hinders execution is reported through this same category, and
    #   「执行来源要求的动作所需」 may read as narrower than that. E3d leaves the head phrase as released,
    #   to see whether the asking comes back.
    "E3d": ("不论由哪条规则发现（CTC-S002）；",
            "不论由哪条规则发现（CTC-S002）；来源只说明另一种情形的处理方式不同、没有要求读者在此处理它时，"
            "那种处理方式不属此类；"),
    # ---- v4: the five edits after the three reviews of v3 (dev/inbox/si8/review/adjudication.md) ----
    # E1r — the adversarial review: 「有依据表明」 can be read as weaker than the released 「明确同指」, and
    # 「简称与全称」 needs judging itself (「压力测试和压缩性能测试…压测报告」, probe RV-01). The naturalness
    # review: 「工作单位内」 reads as a workplace, the list runs into the clause after the semicolon, and
    # 「不明确时」 lost the word it answers. The reviewer's wording is taken, with the examples in brackets.
    "E1r": ("只有明确同指时才统一，不明确时不合并、各说法保持原样",
            "只有在这一工作单位内能明确判定两个说法同指时才统一（依据例如来源的定义或「又称」一类的说明、"
            "调用方的术语约定、可以明确对应的简称与全称）；仅凭两个说法在业内常被当作同义词，不能判定同指。"
            "不明确时不合并、各说法保持原样"),
    # E2r — both reviews: 「…不是这两条规则所列的缺陷，原样保留」 reads as a universal claim and as
    # protection for the three kinds, so it could keep a sentence that has a listed defect as well
    # (RV-04, RV-05) or that another rule changes (RV-03). 「本身不触发」 limits the sentence to what
    # triggers R002 and R003; returning untriggered text is CTC-R001's, as before. The naturalness review:
    # the examples hung on 「原样保留」 and not on 「写法」; 「可省的衔接词」 reads two ways; the quoted
    # example did not show the verb inside a Chinese sentence.
    "E2r": ("不含该缺陷的文本不授权重写（CTC-R001）。",
            "不含该缺陷的文本不授权重写（CTC-R001）。意思明确、只是不够顺的写法（如句中夹用英文动词的"
            "「并 restart `sshd`」、删去也不影响意思的衔接词、不带连接成分的连动句）本身不触发这两条规则。"),
    # E3ar — both reviews: 「读者要做的动作及其先后都相同，差别只在系统…如何响应」 covers every ambiguity
    # in what the system does between two reader actions, a modifier's scope and a grouping of 「或」 and
    # 「且」 among them (RV-07, RV-08), and decision 016 B5 rules on one thing only. The item now names
    # that thing. The naturalness review: 「核对」 in the bracket could be the system's; the new item says
    # whose it is.
    "E3ar": ("参数在运行时由外部唯一确定；条件只放宽对操作者的限制",
             "参数在运行时由外部唯一确定；来源把确认写在点击或提交之后，各种读法下读者都是先点击或提交、"
             "再确认同一内容，差别只在操作是在这次确认之前还是之后生效；条件只放宽对操作者的限制"),
    # E3dr — the adversarial review: the test in B8 is that executing the source does not need what is
    # missing, and 「没有要求读者在此处理它」 is not that test (a form to fill in with the other case's
    # method needs it: RV-09). The naturalness review scored E3d 2: 「在此处理它」 is translationese,
    # five demonstratives in 41 characters, 「它」 can attach to 「处理方式」. The sentence now states the
    # test and gives the case as its example.
    "E3dr": ("不论由哪条规则发现（CTC-S002）；",
             "不论由哪条规则发现（CTC-S002）；执行来源要求的动作用不到的信息不属于此类，"
             "例如来源只说明另一种情形的处理方式不同时，那种情形怎样处理；"),
    # E4r — the naturalness review: 「也不算缺少」 has no object and can be read as 「不算缺少执行信息」.
    # Its rewording is taken. The adversarial review asked for the clause on CTC-A005 to go, so that the
    # sentence only limits what CTC-P002 calls missing; it stays, because the sentence before it in the
    # same cell has the same clause for the same purpose and 「因此」 limits it to this ground. The
    # reviewer's two counterexamples, where another ground exists, are probes RV-13 and RV-14.
    "E4r": ("「相关配置」「对应服务」这类说法不算写出对象。",
            "「相关配置」「对应服务」这类说法不算写出对象。步骤已写出动作与对象、只是未写明用什么方式或工具完成时，"
            "不算缺少动作、对象或位置，也不因此按 CTC-A005 报告。"),
    # ---- v5: v4 and one bracket ----
    # E5 — under every candidate that carries E1 or E1r, GPT keeps the two terms of gold G-T-101 and in
    # some runs no longer asks about them (decision 012 M7b needs both), and on held-out TM-02 it asks in
    # 1 of 3 runs where it asks in 3 of 3 under the released text. The released sentence already says the
    # difference is reported when it hinders execution; the bracket says what hindering looks like. The
    # boundary is probe NQ-01: two terms in a description that asks the reader to do nothing.
    "E5": ("只有当它妨碍执行时按第 5 类（CTC-S002）报告",
           "只有当它妨碍执行时（如某一步的对象、范围或起止时间取决于两个说法是否同指）按第 5 类（CTC-S002）报告"),
    # ---- v6: v4 and the bracket as the adversarial review of E5 narrowed it ----
    # E5r — the review (review/adversarial-t5.yaml): 「某一步的对象、范围或起止时间」 can be read as the
    # system's own object, scope or time, which decisions 016 B5 and B8 keep out, and nothing shown fails on
    # 「范围」. Taken: 「操作者」 names whose execution is hindered, and 「范围」 goes. Not taken: dropping
    # 「起止时间」 as well. The reviewer was not shown step 2 of gold G-T-101 (「金丝雀发布期间每 5 分钟
    # 检查一次错误率」), where what depends on the two terms is when the check starts and ends; that case
    # is the reason for the edit. 「操作或」 stays beside 「核对」 for probe RV-02, where the second step
    # switches the queries to one of the two names.
    "E5r": ("只有当它妨碍执行时按第 5 类（CTC-S002）报告",
            "只有当它妨碍执行时（如同指与否会改变操作者在某一步操作或核对的对象，或该步的起止时间）"
            "按第 5 类（CTC-S002）报告"),
    # ---- a test of where GPT's extra item on gold G-S-001 comes from ----
    # E3e — the adversarial reviewer's own wording for E3d (review/adversarial-v3.yaml), which E3dr
    # generalised into 「执行来源要求的动作用不到的信息不属于此类，例如…」. With E3dr alone GPT raises the
    # spurious item on G-S-001 in 12 of 30 runs, with the released text in 5 of 31. The question is whether
    # the general sentence does it: it can be read backwards, as "what execution needs must be asked".
    "E3e": ("不论由哪条规则发现（CTC-S002）；",
            "不论由哪条规则发现（CTC-S002）；来源只说明另一种情形的处理方式不同、执行当前任务也不需要知道该方式时，"
            "那种处理方式不属此类；"),
    # ---- the adversarial review of the six final wordings (review/adversarial-v6.yaml) ----
    # It accepts E1r, E2r, E3dr and E5r and returns `revise` on E3ar and E4r. Both wordings below are the
    # reviewer's, verbatim.
    # E3as — E3ar with one more condition: the operator's whole sequence of actions is the same under every
    # reading. The reviewer's counterexample is a later step whose action depends on when the click takes
    # effect (probe RV-20). The risk in taking it: Opus may hold that confirming a dialog and checking a
    # displayed value are not the same action, and raise G-P-004's item again; so it is run on that case.
    "E3as": ("参数在运行时由外部唯一确定；条件只放宽对操作者的限制",
             "参数在运行时由外部唯一确定；来源写明先点击或提交、再确认同一内容，各种读法下操作者的全部动作及其次序相同，"
             "差别仅在操作于确认之前还是之后生效；条件只放宽对操作者的限制"),
    # E4s — E4r without 「也不因此按 CTC-A005 报告」. The reviewer made the same point on v3; the clause was
    # kept then on the orchestrator's prediction that the sentence would not reach Gemini's item without it.
    # E4s is the test of that prediction.
    "E4s": ("「相关配置」「对应服务」这类说法不算写出对象。",
            "「相关配置」「对应服务」这类说法不算写出对象。步骤已写出动作与对象时，未写明方式或工具本身不算缺少动作、对象或位置。"),
    # ---- the naturalness review of the text with E3as (review/naturalness-v9.yaml, Gemini 4 Neon) ----
    # Scores: E1r 3, E2r 4, E3as 2, E3dr 2, E5r 3 of 5. For each sentence the reviewer gives a rewording that it
    # holds to be equivalent, with its reason; the five below are those rewordings, verbatim. What they remove:
    # two garden paths (「如同指与否」 read as 「如同」; 「动作用不到」 read as 「作用」), the stiff 「操作于确认
    # 之前还是之后生效」, and the missing 「等」 after lists that 「如」 or 「例如」 opens.
    "E1n": ("只有明确同指时才统一，不明确时不合并、各说法保持原样",
            "只有在这一工作单位内能明确判定二者同指时才统一（例如依据来源中的定义或「又称」一类的说明、调用方的术语约定、"
            "可明确对应的简称与全称等）；仅凭二者在业内常被当作同义词，不能判定同指。"
            "不明确时不合并、各说法保持原样"),
    "E2n": ("不含该缺陷的文本不授权重写（CTC-R001）。",
            "不含该缺陷的文本不授权重写（CTC-R001）。意思明确、只是不够通顺的写法（如句中夹用英文动词的「并 restart `sshd`」、"
            "删去也不影响意思的衔接词、不带连接成分的连动句等）本身不触发 CTC-R002 与 CTC-R003。"),
    # E3n — the naturalness reviewer's rewording of E3as, the adversarial reviewer's wording.
    "E3n": ("参数在运行时由外部唯一确定；条件只放宽对操作者的限制",
            "参数在运行时由外部唯一确定；来源写明先点击或提交、再确认同一内容，且各种读法下操作者的全部动作及其次序相同、"
            "差别仅在于该操作是在确认前还是确认后生效；条件只放宽对操作者的限制"),
    "E3dn": ("不论由哪条规则发现（CTC-S002）；",
             "不论由哪条规则发现（CTC-S002）；在执行来源所要求的动作时用不到的信息不属于此类（例如当来源只说明另一种情形的"
             "处理方式不同时，那种情形怎样处理的信息）；"),
    "E5n": ("只有当它妨碍执行时按第 5 类（CTC-S002）报告",
            "只有当它妨碍执行时（例如，是否同指会改变操作者在某一步所操作或核对的对象，或改变该步的起止时间）"
            "按第 5 类（CTC-S002）报告"),
}

VARIANTS = {
    "v1": ["E1", "E2", "E3a", "E3b", "E4"],
    # v1c differs from v1 only in category 5: E3c for E3b
    "v1c": ["E1", "E2", "E3a", "E3c", "E4"],
    # v2 differs from v1c only in the answer to T2: E2b for E2
    "v2": ["E1", "E2b", "E3a", "E3c", "E4"],
    # v3 differs from v2 only in category 5: E3d for E3c
    "v3": ["E1", "E2b", "E3a", "E3d", "E4"],
    # single edits, to find which one changes how often GPT asks about two terms it keeps
    "a1": ["E1"],
    "a3c": ["E3c"],
    "a3d": ["E3d"],
    "a4": ["E4"],
    # v4: every edit reworded after the reviews of v3
    "v4": ["E1r", "E2r", "E3ar", "E3dr", "E4r"],
    # v4 without the edit on the method of a step, to see whether that edit is what changes Gemini's
    # item on gold G-A-003
    "v4n": ["E1r", "E2r", "E3ar", "E3dr"],
    # v5: v4 and the bracket on when a difference between two terms hinders execution
    "v5": ["E1r", "E2r", "E3ar", "E3dr", "E4r", "E5"],
    # the paragraph on terms alone, as v5 has it: what the reviewers of E5 are shown. Not a candidate.
    "t5": ["E1r", "E5"],
    # v6: v4 and the bracket in the wording that answers the review of E5
    "v6": ["E1r", "E2r", "E3ar", "E3dr", "E4r", "E5r"],
    # v6 without the edit on the method of a step: what Gemini is run on to see whether that edit is
    # what removes its item on gold G-A-003
    "v6n": ["E1r", "E2r", "E3ar", "E3dr", "E5r"],
    # the paragraph on terms alone, as v6 has it: what the naturalness reviewer of E5r is shown
    "t6": ["E1r", "E5r"],
    # single-edit texts of v6's edits, for the ablation on gold G-L-012: under v6 GPT asks for the
    # success criterion of 「暂停写入」 in 4 of 4 runs, under the released text in 1 of 4
    "b1": ["E1r"], "b2": ["E2r"], "b3a": ["E3ar"], "b3d": ["E3dr"], "b4": ["E4r"], "b5": ["E5r"],
    # v6 with one edit left out, for the same question on gold G-L-012 and G-S-001 (v6 without E4r is
    # v6n above, v6 without E5r is v4)
    "n1": ["E2r", "E3ar", "E3dr", "E4r", "E5r"],
    "n2": ["E1r", "E3ar", "E3dr", "E4r", "E5r"],
    "n3a": ["E1r", "E2r", "E3dr", "E4r", "E5r"],
    "n3d": ["E1r", "E2r", "E3ar", "E4r", "E5r"],
    # the reviewer's wording of the clause on the other case: alone, and in place of E3dr in v6
    "b3e": ["E3e"],
    "v7": ["E1r", "E2r", "E3ar", "E3e", "E4r", "E5r"],
    # v6 with the reviewer's wording for the click-then-check item (v8a), for the method sentence (v8b),
    # and for both (v8)
    "v8a": ["E1r", "E2r", "E3as", "E3dr", "E4r", "E5r"],
    "v8b": ["E1r", "E2r", "E3ar", "E3dr", "E4s", "E5r"],
    "v8": ["E1r", "E2r", "E3as", "E3dr", "E4s", "E5r"],
    # v8a without any sentence on the method of a step: the text if Gemini shows the edit is not needed
    "v9": ["E1r", "E2r", "E3as", "E3dr", "E5r"],
    # the naturalness reviewer's rewordings: with E3ar kept as it is (v10), and with its rewording of the
    # adversarial reviewer's wording for that item (v11). v6n is the same five edits without the rewordings.
    # v10 IS THE PROPOSED TEXT (decision 017). Why E3ar and not E3as or E3n: on probe RV-21 GPT raises no
    # item on the order in 34 runs of 34 with E3ar, and raises one in 12 of 21 with E3as and 6 of 10 with E3n
    # (review/adjudication.md, "After the runs of v9").
    "v10": ["E1n", "E2n", "E3ar", "E3dn", "E5n"],
    "v11": ["E1n", "E2n", "E3n", "E3dn", "E5n"],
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
