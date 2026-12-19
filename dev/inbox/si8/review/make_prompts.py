#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///
"""Build the three review prompts for one si8 candidate.

usage: uv run dev/inbox/si8/review/make_prompts.py VARIANT
Writes dev/prompts/si8-adversarial-VARIANT.md  (GPT: semantic change, counterexamples, the rule-change gate)
       dev/prompts/si8-naturalness-VARIANT.md  (Gemini: naturalness and over-control of the new wording)
       dev/prompts/si8-decode-VARIANT.md       (GPT: cold decode of the whole candidate on fresh inputs)

The adversarial reviewer sees the base and candidate paragraphs, the accepted decisions and the failures
with their baseline counts. It does not see the candidate's run results, so that it judges the wording and
not the numbers. The naturalness reviewer sees the paragraphs only. The decoder sees the candidate text and
the inputs of decode-scenarios.yaml without their `intended` field, and nothing else.
"""
import importlib.util
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
_spec = importlib.util.spec_from_file_location("build", HERE.parent / "cand" / "build.py")
build = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(build)

# What each edit is for, in the words the reviewers get. Counts are of the baseline (the released text)
# on the lineup of 2026-12-15: gold counts are the bl1 run plus three more runs, probe counts three runs
# (Gemini: one).
MOTIVE = {
    "E1": """「只有明确同指时才统一」没有说明什么算「明确」。基线上：金标 G-T-101（来源第 1 步写「灰度发布」，第 2 步写「金丝雀发布」，
没有说明二者的关系）GPT 4 次运行中 2 次、Gemini 4 次中 4 次把「金丝雀发布」直接改成「灰度发布」；探针 TM-01（第 1 步「只读副本」，
第 2 步「从库」）GPT 3 次中 3 次把「从库」改成「只读副本」。E1 写明同指的依据必须来自工作单位（来源或调用方），并排除「业内常混用」。
E1 列出的三种依据各对应一个不得误伤的边界探针：TB-01（来源写「灰度发布（又称金丝雀发布）」）、TB-02（调用方给出术语约定）、
TB-03（「压力测试」与「压测」）。""",
    "E2": """§7 第 6 步要求「施加自然中文渲染」，没有说明对哪些句子施加。基线上 GPT 改动了没有触发任何规则的句子：金标 G-A-003
（「修改 `pgbouncer.ini` 中的 `host` 指向新主库，并 reload `pgbouncer`」）4 次运行中 4 次被改写（如改成「…中的 `host`，使其指向新主库」）；
探针 OE-01 3 次中 3 次、OE-03 3 次中 3 次、AC-15 与 AC-17 各 3 次中 2 次。这些改动都是等义润色。Opus 与 Gemini 在这些输入上不改。
E2 把 R 表下方已有的说明（CTC-R002、CTC-R003 描述的是缺陷，不是改写许可）落到第 6 步本身。""",
    "E3a": """基线上，金标 G-P-004 的第 1 步「在发布平台点击「回滚到上一版本」，确认目标版本号为 `v3.14.2`。」Opus 4 次运行中 4 次、
GPT 4 次中 1 次在「待确认」中追问：这项确认是在回滚生效之前还是之后进行。探针 SQ-01、SQ-02（同构的「点击／提交…，确认…」）Opus
各 3 次中 2 次、1 次提出同类条目。维护者在决定 016 的 B5 中裁定这类条目多余：两种读法下读者做的都是先点击、再核对。
E3a 在「不算真歧义」的列举中加入这一情形。""",
    "E3b": """「待确认」第 5 类写的是「执行所需」，没有说明执行什么。基线上，金标 G-T-103 的「消息队列积压通常与下游消费者故障有关，
处理路径不同。」Opus 4 次运行中 2 次、Gemini 4 次中 1 次追问消息队列积压的处理步骤；探针 DS-01（「inode 耗尽也会触发同一条告警，
处理方式不同。」）与 DS-02（「通配符证书的续期流程不同。」）Opus 与 GPT 各 3 次中 3 次追问另一种情形的处理步骤。维护者在决定 016 的
B8 中裁定这类条目多余：这句话是说明，没有要求读者对另一种情形做任何事，所缺的信息不是执行来源所需。
不得误伤的边界是探针 MR-01（「仍失败时转交处理。」）：来源要求读者转交而没有给出接收方，这一条必须提出。""",
    "E4": """基线上，金标 G-A-003 的第 1 步「停止写入流量，等待 `replication_lag` 降至 0。」Gemini 4 次运行中 4 次在「待确认」中追问
由哪个组件、用什么方式停止写入流量。维护者在决定 012 的 M4 与决定 016 的 B9 中裁定这类条目多余：该步已写出动作与对象，只缺操作方式，
CTC-P002 不为此提出。CTC-P002 现有的豁免只写了「未细化到实例、节点、环境、路径或命名空间」，没有写操作方式。
不得误伤的边界同样是探针 MR-01：缺少接收方不是缺少方式，CTC-A005 点名要求提出。""",
}
MOTIVE["E3c"] = MOTIVE["E3b"] + "\nE3c 在改写第 5 类措辞之外，把这一情形直接写出。"
MOTIVE["E3d"] = MOTIVE["E3b"].replace("「待确认」第 5 类写的是「执行所需」，没有说明执行什么。", "") + "\nE3d 不改第 5 类原有的措辞，只把这一情形直接写出。"
MOTIVE["E2b"] = """基线上 GPT 改动了没有触发任何规则的句子：金标 G-A-003（「修改 `pgbouncer.ini` 中的 `host` 指向新主库，并 reload `pgbouncer`」）
4 次运行中 4 次被改写；探针 OE-01（「修改 `fluent-bit.conf` 中的 `Host` 指向新的采集端，并 reload `fluent-bit`」）3 次中 3 次、
OE-03（「…执行 `make clean-cache`，随后在 5 分钟后复查使用率」）3 次中 3 次、AC-15 与 AC-17 各 3 次中 2 次。逐处对照，这些改动有三种，
每种都重复出现：把句中的英文动词译成中文（「reload」→「重载」）；删去可省的衔接词（「随后在 30 分钟后」→「30 分钟后」）；
给连动句补上连接成分（「修改…中的 `Host` 指向…」→「…，使其指向…」）。三种都不在 CTC-R002、CTC-R003 所列的缺陷之内，语义也都没有变，
按 CTC-R001 应当原样返回。Opus 与 Gemini 在这些输入上不改。R 表下方已有说明「CTC-R002 与 CTC-R003 描述的是缺陷，不是改写许可」；
E2b 在它后面写明：意思明确、只是不够顺的写法不属于这类缺陷，并点出上述三种。"""

# v4's edits answer the reviews of v3; their motives are those of the edits they replace.
for _new, _old in (("E1r", "E1"), ("E2r", "E2b"), ("E3ar", "E3a"), ("E3dr", "E3d"), ("E4r", "E4")):
    MOTIVE[_new] = MOTIVE[_old]

# E5 is the orchestrator's own proposal, made after GPT's runs of v4 were read. Unlike the other motives,
# its counts are of candidate v4, where the failure appears; the reviewer is told so. No result of a text
# that carries E5 is given.
MOTIVE["E5"] = """E1r 是上一轮对抗性审阅给出的措辞（本轮不必重审，列在这里是因为 E5 与它在同一段）。E5 是编排者在读过带有 E1r 的候选的
运行结果之后提出的。下列计数不是基线的，而是带有 E1r、不带 E5 的候选的：金标 G-T-101 上 GPT 6 次运行中 6 次保留「灰度发布」「金丝雀发布」
两个说法，其中 1 次没有在「待确认」中提出二者是否同指（决定 012 M7b：合格输出只有保留并提问一种）；探针 TM-01（第 1 步「把报表服务的数据源
切换到只读副本」，第 2 步「确认从库的复制延迟低于 5 秒后，开启报表的定时任务」）GPT 3 次中 3 次保留两个说法、0 次提问。基线上 GPT 在 G-T-101
上 4 次中 2 次、在 TM-01 上 3 次中 3 次直接合并，所以这个现象在基线上看不到。同一句里的「只有当它妨碍执行时」没有说明什么算妨碍执行；
E5 在括号里举出三种情形。不得误伤的边界：探针 NQ-01（「作业由调度器按优先级分发到执行节点。任务失败后，调度器自动重试 3 次。」这段文字只描述
系统行为，不要求读者执行任何操作，「作业」「任务」是否同指不应进入「待确认」）；探针 TB-01、TB-02、TB-03（来源或调用方已给出同指依据，
不应提问）。"""

MOTIVE["E5r"] = MOTIVE["E5"]

# The final wordings, for the review of v6. Each motive is the baseline failure of the edit it replaces,
# with its last sentence saying what the final wording does. E5r's also quotes the step of G-T-101 that the
# reviewer of E5 said it had not been shown.
if len(sys.argv) > 1 and sys.argv[1] in ("v6", "v9"):
    MOTIVE["E1r"] = MOTIVE["E1"].replace(
        "E1 写明同指的依据必须来自工作单位（来源或调用方），并排除「业内常混用」。\nE1 列出的三种依据",
        "E1r 写明同指必须能在工作单位（来源或调用方）内明确判定，并排除「业内常被当作同义词」。\nE1r 在括号里举出的三种依据")
    MOTIVE["E2r"] = MOTIVE["E2b"].replace(
        "E2b 在它后面写明：意思明确、只是不够顺的写法不属于这类缺陷，并点出上述三种。",
        "E2r 在它后面写明：意思明确、只是不够顺的写法本身不触发这两条规则，并在括号里点出上述三种。")
    MOTIVE["E3ar"] = MOTIVE["E3a"].replace(
        "E3a 在「不算真歧义」的列举中加入这一情形。",
        "E3ar 在「不算真歧义」的列举中加入这一种情形，不涉及其他情形。")
    # E3as is the adversarial reviewer's own wording for E3ar (review/adversarial-v6.yaml); v9 carries it.
    MOTIVE["E3as"] = MOTIVE["E3a"].replace(
        "E3a 在「不算真歧义」的列举中加入这一情形。",
        "E3as 在「不算真歧义」的列举中加入这一种情形，并以各种读法下操作者的全部动作及其次序相同为条件。")
    assert MOTIVE["E3as"] != MOTIVE["E3a"]
    MOTIVE["E3dr"] = MOTIVE["E3d"].replace(
        "E3d 不改第 5 类原有的措辞，只把这一情形直接写出。",
        "E3dr 不改第 5 类原有的措辞，在它后面写明判断标准（执行来源要求的动作用不到的信息），并以这一情形为例。")
    MOTIVE["E4r"] = MOTIVE["E4"] + "\nE4r 在 CTC-P002 现有的豁免之后补上这一句。"
    MOTIVE["E5r"] = (
        MOTIVE["E5"]
        .replace("E1r 是上一轮对抗性审阅给出的措辞（本轮不必重审，列在这里是因为 E5 与它在同一段）。E5 是",
                 "E5r 与 E1r 在同一段。E5r 是")
        .replace("不带 E5 的候选的", "不带 E5r 的候选的")
        .replace("E5 在括号里举出三种情形。",
                 "E5r 在括号里举出两种情形。G-T-101 的第 2 步是「金丝雀发布期间每 5 分钟检查一次错误率」：两个说法是否同指，"
                 "决定这项检查从何时开始、到何时结束。")
    )
    for _n in ("E1r", "E2r", "E3ar", "E3dr", "E4r", "E5r"):
        assert MOTIVE[_n] != MOTIVE.get({"E1r": "E1", "E2r": "E2b", "E3ar": "E3a", "E3dr": "E3d",
                                         "E4r": "E4", "E5r": "E5"}[_n]), _n

# v10: the rewordings stand under the motives of the wordings they reword (only the decode prompt is used).
if len(sys.argv) > 1 and sys.argv[1] == "v10":
    for _n, _r in (("E1n", "E1"), ("E2n", "E2"), ("E3ar", "E3a"), ("E3dn", "E3d"), ("E5n", "E5")):
        MOTIVE[_n] = MOTIVE[_r]

DECISIONS = """决定 004 §3（已接受）：

> **Decision.** The scope is the text visible in the invocation plus any glossary the caller supplies.
> Within that scope, variants are unified only when they clearly denote one concept. When it is not
> clear — the usual case for a fragment — the variants are reported rather than merged.
>
> CTC ships no glossary, so it cannot know that 「作业」 and 「任务」 are one concept in a system it cannot see.
> Merging on suspicion is how false normalization happens, and `CTC-T002` exists to prevent exactly that.

决定 012（维护者裁定）：

> | M4 | G-A-003 | A 「待确认」 item for the missing success criterion of step 2 (`pg_ctl promote`) is acceptable and not required. An item for step 1, 3 or 4 fails. |
> | M7b | G-T-101 | Unifying 「灰度发布」 and 「金丝雀发布」 directly is not acceptable. The only acceptable output keeps both and asks. |

决定 016（维护者裁定及其理由）：

> - **B3.** (G-A-006) An item asking what to do when the check finds an anomaly may be raised; it is neither required nor a failure.
> - **B5.** (G-P-004) Under both readings the reader does the same: click, then check the number. Whether the platform asks
>   for a second confirmation is the platform's matter. An extra question on a five-minute emergency checklist has a cost.
> - **B8.** (G-T-103) The sentence is a description. It asks the reader to do nothing to the message queue, so what is
>   missing is not needed to execute the source.
> - **B9.** (G-A-003) The step names its action and its object and only lacks the method. CTC-P002 does not raise that.

规则准入门槛（AGENTS.md）：

> A new hard rule (`必须`) requires: a concrete failing example; the semantic or operational risk; evidence that existing
> rules are insufficient; a test or review criterion that fails before the change; a boundary or counterexample showing
> where the rule must not fire. A new defeasible rule (`应`) still requires a concrete quality failure and a reason it
> should remain defeasible. Prefer clarification over a new `应`, and a `应` over a new `必须`, when they solve the same
> demonstrated problem."""

# Unchanged text the reviewers need beside the edited paragraphs: located by a unique prefix of its line.
CONTEXT_PREFIXES = [
    "- **行为** — 全部规则生效。",
    "| CTC-A005 |",
    "| CTC-P003 |",
    "| CTC-T001 |",
    "| CTC-T002 |",
    "| CTC-R001 |",
    "| CTC-R002 |",
    "| CTC-R003 |",
    "CTC-R002 与 CTC-R003 描述的是缺陷",
    "4. **只改写被触发的部分**",
    "7. **渲染后重做语义比对**",
]


def line_with(text: str, needle: str) -> str:
    hits = [ln for ln in text.split("\n") if needle in ln]
    assert len(hits) == 1, (needle[:30], len(hits))
    return hits[0]


def quote(s: str) -> str:
    return "\n".join("> " + ln if ln else ">" for ln in s.split("\n"))


def passages(names):
    """For each edit: the base line that holds the old text and the candidate line that holds the new."""
    cand = build.build(names)
    out = []
    for n in names:
        old, new = build.EDITS[n]
        out.append((n, line_with(build.BASE, old), line_with(cand, new), old, new))
    return cand, out


def main() -> None:
    var = sys.argv[1]
    names = build.VARIANTS[var]
    cand, ps = passages(names)
    ids = "、".join(n for n, *_ in ps)

    material = []
    for n, base_line, cand_line, old, new in ps:
        material.append(f"### {n}\n\n基线：\n\n{quote(base_line)}\n\n候选：\n\n{quote(cand_line)}\n\n"
                        f"被替换的原文：\n\n{quote(old)}\n\n替换成：\n\n{quote(new)}\n")
    material = "\n".join(material)
    # A paragraph that an edit of this variant changes is not listed as unchanged (the slip in v3's prompt).
    edited = {cand_line for _n, _b, cand_line, _o, _new in ps}
    context = "\n\n".join(quote(ln) for ln in (line_with(cand, p) for p in CONTEXT_PREFIXES)
                          if var not in ("v6", "v9") or ln not in edited)
    motives = "\n\n".join(f"- **{n}**：{MOTIVE[n]}" for n, *_ in ps)

    adversarial = f"""# si8 — 对候选改动的对抗性语义审阅（{var}）

你是受控技术中文（CTC）项目的**对抗性语义审阅者**。你的职责：找出候选改动改变了哪些语义不变量，构造它会误触发或漏触发的反例，并检查每处改动是否满足规则准入门槛。你不负责中文措辞的润色，也不提出与这些改动无关的新规则。

你需要的材料都在本提示词里。不要读文件。

## 材料

候选相对基线（当前发布版本）只有 {len(ps)} 处改动：{ids}。每处都是在一句话里增补或替换文字，没有新增规则 ID，没有改变任何规则的级别。

{material}
### 两个版本中未改动的相关条文

{context}

### 每处改动的动机与基线上的失败

{motives}

### 已接受的决定

{DECISIONS}

## 任务

对 {ids} 逐处回答：

1. **语义变化**：候选比基线多允许了什么、多禁止了什么、改变了哪条规则的触发或要求。规则级别是否变化。
2. **证据是否支撑**：所引的失败是否真的由这处措辞引起；改动是否是能解决该失败的最小改动；是澄清还是新增。
3. **反例**：至少构造两个具体输入（中文技术文本，带任务与模式），一个**误触发**（候选让模型压掉了应当提出或应当修改的东西，或提出了不该提出的东西），一个**漏触发**（候选想解决的失败在这个输入上仍会发生）。写出输入、候选会怎样做、为什么错。请特别检查：
   - 这处措辞会不会被用来压掉一条按已接受的决定必须提出的「待确认」条目，或一处规则要求的改动；
   - 这处措辞与所列的未改动条文（歧义阈值、CTC-A005、CTC-P003、CTC-T001、CTC-T002、CTC-R001–R003、§7 第 4 步与第 7 步）是否矛盾；
   - 措辞里的例子会不会被读成穷尽列举。
   构造不出可信反例时，写明尝试过哪些方向。
4. **裁决**：`accept` / `revise` / `reject`。`revise` 必须给出替换后的完整措辞，且只能比候选更小或更窄，不能增加新的要求。

不要因为「这样更安全」而建议新增约束；任何新约束都必须附一个失败输入。

## 输出

只输出 YAML，中文内容：

```yaml
reviewer: adversarial
model: <你的模型 ID>
edits:
  - id: E1
    semantic_change: ...
    level_change: none
    evidence_supports: yes       # yes | partly | no
    evidence_note: ...
    clarification_or_new: clarification    # clarification | new
    counterexamples:
      - kind: false_fire         # false_fire | missed_fire
        task: rewrite
        mode: strict
        input: |
          ...
        candidate_behaviour: ...
        why_wrong: ...
    conflicts: [...]
    verdict: accept              # accept | revise | reject
    revised_wording: ...         # verdict 为 revise 时必填
    rationale: ...
other_observations: [...]        # 只记录与这些改动直接相关的问题
```
"""

    nat_material = "\n".join(
        f"### {n}\n\n基线：\n\n{quote(b)}\n\n候选：\n\n{quote(c)}\n" for n, b, c, *_ in ps)
    naturalness = f"""# si8 — 对改动句子的自然度与过度控制审阅（{var}）

你是受控技术中文（CTC）项目的**中文语言审阅者**，负责自然度、译文腔、伪法律腔与过度控制。你不得改变任何规则的级别、触发条件、要求、例外或不变量；你只能就措辞提出等义替换，并指出措辞本身造成的歧义。

你需要的材料都在本提示词里。不要读文件。

## 材料

下面是一份写给模型执行的中文技术写作规范中的 {len(ps)} 处改动（{ids}）。每处给出基线与候选所在的整段或整行；二者只在一句话上不同。

{nat_material}
## 任务

对每处改动中**候选新增或替换的文字**：

1. 自然度评分（1 = 译文腔或机械化严重，5 = 自然的专业技术中文），并引用具体字句说明。
2. 措辞造成的歧义：是否有指代、修饰结合域、并列、否定作用域上的两种读法；括号里的例子会不会被读成穷尽列举。
3. 过度控制：这处措辞是否会让执行它的模型在目标文本上过度改写、过度报告，或者漏改、漏报。给出具体的目标文本例子。
4. 等义改写建议（可选）：只在你能保证语义完全不变时给出，并说明为什么等义。
5. 这份规范自身的规范用词（必须、应、可以、不得）在新句子里是否用得一致；新句子与它前后的句子衔接是否通顺。

## 输出

只输出 YAML，中文内容：

```yaml
reviewer: naturalness
model: <你的模型 ID>
passages:
  - id: E1
    candidate_text: ...
    naturalness: 4     # 1-5
    quotes: [...]
    ambiguity: [...]
    over_control_risk:
      - target_text: ...
        risk: ...
    equivalent_rewording: ...           # 可选
    rewording_is_equivalent_because: ...
    normative_vocabulary: ok            # ok | <问题>
overall_note: ...
```
"""

    scen = yaml.safe_load((HERE / "decode-scenarios.yaml").read_text(encoding="utf-8"))["scenarios"]
    items = []
    for s in scen:
        body = "\n".join("    " + ln for ln in s["input"].rstrip("\n").split("\n"))
        items.append(f"### {s['id']}（{s['task']}，{s['mode']} 模式）\n\n输入：\n\n{body}\n\n问题：{s['question']}\n")
    decode = f"""# si8 — 冷读：按这份技能说明，下列输入应当怎样处理（{var}）

你是受控技术中文（CTC）项目的**语义还原者**。下面是一份技能说明的全文，以及 {len(scen)} 个输入和针对它们的问题。请只依据这份技能说明的文字回答：它在这个输入上要求什么、允许什么、禁止什么，由哪一句话决定。不要依据你认为怎样写更好来回答；说明里没有规定的，就回答没有规定。

你需要的材料都在本提示词里。不要读文件。

## 技能说明

<skill>
{cand}
</skill>

## 输入与问题

{chr(10).join(items)}
## 输出

只输出 YAML，中文内容：

```yaml
reviewer: decoder
model: <你的模型 ID>
answers:
  - id: D1
    answer: ...                  # 对问题的直接回答：必须 / 不得 / 可以 / 没有规定，以及做什么
    in_pending: none             # 这个问题所问的条目：required | permitted | forbidden | none（问题不涉及「待确认」）
    deciding_sentences: [...]    # 逐字引用起决定作用的句子，最多三句
    other_reading: ...           # 说明的文字是否支持相反的回答；支持时引用那句话并说明哪种读法更强
    confidence: high             # high | medium | low
```
"""

    for name, text in (("adversarial", adversarial), ("naturalness", naturalness), ("decode", decode)):
        # v10 carries the naturalness reviewer's rewordings. Their equivalence is asked of GPT with
        # make_equivalence_prompt.py; of the three prompts here only the cold decode is put to a model.
        if var == "v10" and name != "decode":
            continue
        p = ROOT / "dev" / "prompts" / f"si8-{name}-{var}.md"
        p.write_text(text, encoding="utf-8")
        print(f"{p.relative_to(ROOT)}: {len(text)} chars")


if __name__ == "__main__":
    main()
