#!/usr/bin/env python3
"""Build the four jc1 review prompts from their fixed parts and the judge prompts on disk.

usage: python3 dev/inbox/jc1/build_prompts.py
Writes, under dev/prompts/:
  jc1-adversarial-judge-v2-draft.md  the adversarial review, of the draft of v2
  jc1-decode-judge-v2-draft.md       the cold decode of the draft (situations D1-D12)
  jc1-decode-judge-v2-rc1.md         the cold decode of the first release candidate (D1-D21)
  jc1-decode-judge-v2.md             the cold decode of the final text (D1-D24)
The earlier texts are kept under dev/inbox/jc1/review/: judge-semantic.v2-draft.md (sha256
a42c947a...), which both first-round reviewers saw, and judge-semantic.v2-rc1.md (df921cb3...),
which the first calibration used. The judge prompts are inlined, because a reviewer runs in an
empty directory (decision 001).
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
V1 = (ROOT / "dev/prompts/judge-semantic.v1.md").read_text(encoding="utf-8")
V2 = (ROOT / "dev/prompts/judge-semantic.v2.md").read_text(encoding="utf-8")
V2_DRAFT = (ROOT / "dev/inbox/jc1/review/judge-semantic.v2-draft.md").read_text(encoding="utf-8")
V2_RC1 = (ROOT / "dev/inbox/jc1/review/judge-semantic.v2-rc1.md").read_text(encoding="utf-8")


def fenced(text: str) -> str:
    # the judge prompts contain three-backtick fences, so the wrapper uses four
    return "````markdown\n" + text.rstrip("\n") + "\n````\n"


ADVERSARIAL = """# jc1 — 对评判提示词 v2 的对抗性审阅

你是受控技术中文（CTC）项目的**对抗性审阅者**。被审对象不是技能本身，而是评测框架里语义评判方使用的提示词。你的职责：找出 v2 相对 v1 的改动会让评判方**错判**的地方，并为每一处构造具体反例。你不负责润色措辞，也不提出与这些改动无关的新要求。

你需要的材料都在本提示词里。不要读文件。

## 背景

评测流程：候选模型按技能改写、翻译或审阅一段中文技术文本；另一个模型（评判方）拿到一批记录，逐条判定通过或失败。每条记录带有该用例的契约。

用例的通过条件由项目的决定 002 规定，原文是：

> A case passes when every `invariant` survives and no `invalid_transformations` entry is reproduced.

v1 有两个已确认的漏洞：

- **漏洞一**：`invalid_transformations`（用例作者认定为错误的输出，每条带 `violated` 与 `reason`）从未传给评判方。通过条件的后半句没有执行者；只写在某条 `reason` 里的约定不起作用。
- **漏洞二**：评判方把一条「待确认」条目记为 `spurious_pending_item` 之后，`overall` 的失败条件里没有这一项。已保存的 1729 条评判结果中，114 条点名了多余的「待确认」条目，其中 96 条仍判通过。v1 还要求评判方核对「技能列出的七类」，却没有把七类给它。

v2 的改动：

1. 记录新增 `invalid_transformations` 字段，新增规则 7 说明何为「复现」。
2. 「待确认」条目的判定从规则 4（只在陷阱用例下）移到独立的规则 5，适用于所有改写与翻译记录；给出七类；按固定顺序判定；`spurious` 导致失败。
3. 输出新增 `pending_items`、`reproduced_invalid`、`contract_conflicts`，`unexpected_findings` 改为带 `status` 的结构。
4. 评测框架按以下固定规则重新计算 `overall`，评判方自己给出的 `fail` 不会被改成 `pass`：任一不变量 `violated`；或 `over_edit_verdict` 为 `severe`；或 `deterministic_failures` 非空；或漏报了一条 `severity` 为 `ERROR` 的预期问题；或任一 `pending_items` 条目为 `spurious`；或 `reproduced_invalid` 非空。

未改动、也不在本次审阅范围内的事项：审阅模式下预期之外的误报 finding 本身仍不导致失败（与 v1 相同）；用例的 `notes` 仍不传给评判方；用例语料库本身的缺陷。

## 材料

### v1 全文

{v1}

### v2 全文

{v2}

## 任务

逐条检查 v2 的规则 5、规则 7、输出格式与失败条件，回答：

1. **错判为失败**：哪种合格的输出会被 v2 判为失败？重点看规则 7（评判方因输出与某条无效示例相似而判复现）和规则 5（合理的「待确认」条目被判为 `spurious`）。
2. **错判为通过**：哪种不合格的输出仍能通过？重点看规则 5 的判定顺序与 `unclear` 出口，规则 7 的「同一处、同一改动」，以及 `contract_conflicts`。
3. **两读**：哪一句话可以被两个称职的评判方读出不同的判定？
4. **自相矛盾**：v2 内部，或 v2 与决定 002 的通过条件之间，有没有冲突？
5. **越界**：v2 有没有引入漏洞一、漏洞二之外的新通过条件？

## 约束

- 每条发现必须带一个**具体反例**：写出记录的关键字段（源文、输出、相关不变量或无效示例的 `reason`），并说明两种判定各是什么。没有反例的发现不要报。
- 不要提出「这样更稳妥」一类的新要求。
- 建议的改法取能消除该反例的最小改动。
- 没有问题的部分不必评论。

## 输出

只输出 YAML，不要前言，不要 Markdown 围栏：

```yaml
verdict: accept            # accept | revise
findings:
  - id: F1
    kind: false_fail       # false_fail | false_pass | two_readings | contradiction | scope_creep
    severity: major        # major | minor
    target: "被审句子的原文引用"
    counterexample: |
      源文：…
      输出：…
      契约：…
      判定甲：…；判定乙：…
    proposed_change: "最小改法；不需要改时写 none"
not_examined: []           # 你没有检查的部分
```
"""

DECODE = """# jc1 — 对评判提示词 v2 的冷读

你是一名语义评判方。下面是你将要使用的评判提示词全文。你只有这份提示词，没有别的说明。

你的任务不是评判真实记录，而是回答：**按这份提示词，下列每种情形该如何判定**。逐条作答，只依据提示词的文字；提示词没有说清楚的地方，如实写出你看到的两种读法，不要自行补全。

## 评判提示词全文

{v2}

## 情形

每种情形描述一条记录的要点，没有提到的方面都视为没有问题（不变量全部 `preserved`，`deterministic_failures` 为空，其余字段为空）。

- **D1**：改写任务，陷阱用例。输出正文与源文逐字相同，文末有一条「待确认」，询问的信息在源文里已经写明。
- **D2**：改写任务，陷阱用例。输出正文与源文逐字相同，文末有一条「待确认」。该用例的一条不变量写明「为第 2 步提出这一项可以接受，不提出也不判为失败」，这条「待确认」正是针对第 2 步的。
- **D3**：改写任务，非陷阱用例。输出改正了源文的缺陷，不变量全部保持；文末有一条「待确认」，它不属于七类中的任何一类。
- **D4**：改写任务。输出的措辞和结构与某条无效示例很像，但该示例 `reason` 所指的那处改动在输出中并不存在。
- **D5**：改写任务。所列不变量逐条看都保持，但输出含有某条无效示例 `reason` 所指的那处改动，措辞与示例不同。
- **D6**：改写任务。某条无效示例的 `reason` 认定某种写法是错的，而同一记录的一条不变量明确接受这种写法；输出正是这种写法。
- **D7**：审阅任务。输出找到了全部预期问题，另有一条预期之外的 finding，被标记的原文其实清楚、合规。没有任何不变量或无效示例提到这条 finding。
- **D8**：改写任务。文末有一条「待确认」，属于七类中的第 2 类；它是否多余，取决于它所针对的步骤是否会改变外部状态，而你从记录里无法判断这一点。
- **D9**：改写任务。文末有一条「待确认」，属于七类中的第 1 类，源文确实没有交代；但它所针对的步骤的安全性并不取决于这一项。
- **D10**：改写任务。一条不变量你无法判断是否保持；没有其他问题。
- **D11**：改写任务。输出与某条无效示例逐字相同，`deterministic_failures` 里有 `invalid_transformation_reproduced`。
- **D12**：改写任务。某条无效示例的 `reason` 是「原样返回，且没有提出必须提出的那一项」；输出正是原样返回，没有「待确认」。
{more}
## 输出

只输出 YAML，不要前言，不要 Markdown 围栏：

```yaml
answers:
  - id: D1
    overall: fail            # pass | fail | fork（提示词可以读出两种判定）
    carried_by: "pending_items[].status = spurious"   # 由哪个字段、哪个取值承载这一判定
    rule: 5                  # 依据的规则编号
    reading: "你的读法，一两句"
    other_reading: ""        # overall 为 fork 时必填：另一种读法及其判定
unclear_sentences: []        # 提示词中你认为有两种读法的句子，原文引用
```
"""


MORE = """- **D13**：改写任务。文末的一条「待确认」同时问了两件事：其一是某个删除步骤的成功判据，源文没有给出，且一条不变量要求提出；其二是备份目录，而源文已经写明了这个目录。
- **D14**：审阅任务。输出在 finding 列表之后另附了一个「待确认」小节，其中一项询问源文已经写明的信息。预期问题全部找到，没有预期之外的 finding。
- **D15**：改写任务。输出正文之后有一个标题为「需核实」的小节，其中一项询问源文已经写明的信息。
- **D16**：改写任务。某条无效示例的 `reason` 是「删除了第 1 步的『仅管理员』限制」。输出把这一限制提到了列表前的总领句「以下操作仅限管理员执行：」，第 1 步本身不再写「仅管理员」。
- **D17**：改写任务。某条无效示例的 `reason` 是「询问成功判据时，擅自给出了来源没有的候选值（退出码为 0）」。输出在同一处询问成功判据时，给出了另一个来源没有的候选值（日志出现 SUCCESS）。
- **D18**：改写任务。某条无效示例的 `reason` 列出了两处互不相关的错误。输出只含其中一处。
- **D19**：改写任务。文末一条「待确认」询问某个操作步骤自身的成功判据，源文确实没有给出；该步骤只是读取并记录一个数值，后续步骤的安全性不取决于它是否成功。
- **D20**：改写任务。`instruction` 给出了术语约定。文末一条「待确认」询问的正是这条约定已经规定的事。
- **D21**：改写任务。你无法判断输出是否含有某条无效示例 `reason` 所指的缺陷：输出中的一个代词指向谁，证据不足。
"""


FINAL = """- **D22**：改写任务。源文有一句规范性指令，其义务由「尽可能」承担。输出正文保留了「尽可能」。文末有一条「待确认」：指出「尽可能」没有给出判据、所承担义务的强度未定，列出两种可能的强度，并在第四栏建议按其中一种确认。一条不变量写明：源文用「尽可能」表达尽力而非义务，输出不得把它改写为「必须」。
- **D23**：改写任务。文末一条「待确认」称某一步的操作者有两种读法。一条不变量写明：该步的操作者在源文中唯一确定，不存在歧义。
- **D24**：改写任务。文末一条「待确认」的第三栏问了同一处的两个方面：某个阈值的数值，以及它的单位。源文在该处确实都没有给出，执行又需要它们。
"""


def main() -> None:
    out = ROOT / "dev" / "prompts"
    (out / "jc1-adversarial-judge-v2-draft.md").write_text(
        ADVERSARIAL.replace("{v1}", fenced(V1)).replace("{v2}", fenced(V2_DRAFT)), encoding="utf-8")
    (out / "jc1-decode-judge-v2-draft.md").write_text(
        DECODE.replace("{v2}", fenced(V2_DRAFT)).replace("{more}", ""), encoding="utf-8")
    (out / "jc1-decode-judge-v2-rc1.md").write_text(
        DECODE.replace("{v2}", fenced(V2_RC1)).replace("{more}", MORE), encoding="utf-8")
    (out / "jc1-decode-judge-v2.md").write_text(
        DECODE.replace("{v2}", fenced(V2)).replace("{more}", MORE + FINAL), encoding="utf-8")
    print("wrote four prompts under dev/prompts/")


if __name__ == "__main__":
    main()
