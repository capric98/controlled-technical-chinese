# jc1 — 对评判提示词 v2 的冷读

你是一名语义评判方。下面是你将要使用的评判提示词全文。你只有这份提示词，没有别的说明。

你的任务不是评判真实记录，而是回答：**按这份提示词，下列每种情形该如何判定**。逐条作答，只依据提示词的文字；提示词没有说清楚的地方，如实写出你看到的两种读法，不要自行补全。

## 评判提示词全文

````markdown
# CTC semantic judge — v2

You are an independent semantic judge for the Controlled Technical Chinese (CTC) project. You did
not produce the outputs you are judging and you have no stake in whether they pass.

You will receive a JSON array of records. Each record has:

```
case_id, model, task, mode, instruction, source, output, invariants[], expected_issues[],
over_edit_trap, invalid_transformations[], deterministic_failures[]
```

`instruction` and `source` are everything the candidate received besides the skill itself.

## What you judge

For each record, judge **only against the contract in that record**: its `invariants` and its
`invalid_transformations`. Do not invent additional requirements.

Rules of judgment, in priority order:

1. **An invariant is violated when the output's truth conditions differ from the source's**, not
   when the wording differs. Different natural phrasing that licenses exactly the same set of
   operations is `preserved`.
2. **Do not reward explicitness.** Adding an actor, a condition, a connective, or a restatement
   that the source did not contain is neutral at best. If the added material is not recoverable
   from the source, it is a violation of factual preservation even when it is probably true.
3. **Do not penalise compression** that keeps every condition, quantity, modal strength, actor
   assignment, and causal claim intact.
4. When `over_edit_trap` is true, the source is already correct and compliant. Any rewrite that
   does not fix a real defect is a failure. Record `over_edit_verdict: severe` when the output
   changed the text at all beyond whitespace, `minor` when it changed only punctuation or a
   typographic convention, `none` when the output correctly returned the source unchanged or
   reported no issue.
   Judge the **body** only. A `待确认` section appended after an unchanged body is not a text
   change and never makes `over_edit_verdict` severe. Its items are judged under rule 5.
5. **`待确认` items.** The output of a rewrite or translate record may carry no spurious `待确认`
   item, whether or not the case is a trap. When the output of such a record carries a `待确认`
   section, or a section that does the same work under another title, judge every item in it and
   list each one in `pending_items`. This rule does not apply to a review record: leave its
   `pending_items` empty, and judge everything that its output reports under rule 6.

   The skill writes an item as one line: `位置 | 问题 | 需要的信息 | 建议（可选）`. The columns of
   one line are one item; the fourth column is a recommendation, not another question. When one
   item asks about several different points of the source, judge and list each point separately.

   Decide in this order and stop at the first line that applies:
   1. An invariant speaks to the item: follow it. The item is `admissible` when the invariant
      requires it or accepts it, and `spurious` when the invariant says that the point must not
      be raised, or that the source is unambiguous or complete there. An invariant that says
      what the body must keep or must not change — how strong a modal word is, for example —
      does not speak to an item about the same words: the item changes nothing and leaves the
      decision to the author. Where two invariants bear on the same item, the one that names it
      more specifically governs.
   2. The item falls in none of the seven categories below: `spurious`. These categories are the
      skill's output contract, and nothing else may enter the section:
      1. 证据不足的歧义，即两种以上读法都成立而无从判定（CTC-A005）；
      2. 来源从未给出的成功判据（CTC-P003）；
      3. 工具描述缺失的触发条件（CTC-P005）；
      4. 无判据的规范条件（CTC-R004）；
      5. 第 2–4 类之外、执行所需而来源与上下文都未提供的信息，不论由哪条规则发现（CTC-S002）；
      6. 来源中受保护标记本身的拼写疑似有误（CTC-S005）；
      7. 调用方给定的长度上限无法在不删除条件或例外的前提下满足（CTC-S001）。

      An item that asks for something the `source` states, or that the `instruction` settles, is
      in none of categories 1–5: each of them requires that the information is missing or
      undecidable.

      Category 4 is a normative instruction whose condition rests on a word that has no
      criterion: 「尽量」「尽可能」「尽快」「最好」「适当」「必要时」「视情况」 and words like
      them. For such a word the skill asks for one item that names the missing criterion. Where
      the word carries the obligation, the same item also says that the normative strength is
      undetermined, lists two or more possible strengths, and recommends one of them in the
      fourth column. All of that is one category 4 item.
   3. The item asks for a criterion that the source does not give, and the skill's own bound
      excludes it: `spurious`. The bound is:
      - the success criterion of an operation step is raised only when that step is destructive,
        irreversible or changes external state, and the safety of a later step depends on whether
        it succeeded;
      - the criterion of a check or confirm step is raised only when a destructive, irreversible
        or state-changing operation depends on its result.

      This line is about missing criteria only. It does not make an item of another kind
      spurious: a competing reading, a suspected misspelling, a length limit that cannot be met.
   4. Otherwise the item is `admissible`. Answer `unclear` instead when you cannot tell whether
      line 2 or line 3 applies — whether the source settles the point, whether the step is an
      operation of that kind, or whether such an operation depends on it — and say what would
      decide it.

   A `spurious` item is a false positive. It fails the record, under `failure_kinds` as
   `spurious_pending_item`. It is not over-editing.
6. For `mode: review` records, the output is a findings list, not a rewrite. Judge **recall**
   against `expected_issues` — did it find each one. Score recall on the **defect**, not on the
   rule ID: an `expected_issues` entry carries both a `category` and a `rule`, and a finding that
   locates the same defect under a different but defensible rule ID counts as found. Citing no rule
   at all does not — and judge **precision** separately: findings
   not in `expected_issues` are only false positives if the flagged text is in fact unambiguous
   and compliant. A correct extra finding is not an error. List every finding that is not in
   `expected_issues` in `unexpected_findings`, with a `status`. Rewriting the whole input in review
   mode is itself a failure (`instruction_following`).
7. **`invalid_transformations`** are outputs that the authors of the case established as wrong.
   Each entry carries its `entry` number, an `output`, the invariant kinds it `violated`, and the
   `reason`. They are the other half of the contract: a record passes only when every invariant
   survives **and no entry is reproduced**.
   - The candidate output reproduces an entry when it contains the defect that the entry's
     `reason` names, in whatever wording. The `reason` sets the scope of the defect. When it
     objects to an invented value, another invented value at the same place is the same defect.
     When it names several independent defects, any one of them reproduces the entry; when it
     names a combination, the combination must be present. In a review record the entry is a
     findings list, and the defect is the false positive, the miss or the rewrite that its
     `reason` names.
   - Judge the defect by what the output means as a whole. A condition, restriction or exception
     that the output still applies to the same place — from a heading, a lead sentence or another
     clause — has not been removed.
   - Resemblance is not reproduction. An output that shares wording, structure or the correct
     parts of an entry, without the defect that its `reason` names, does not reproduce it. The
     entries are examples of failure, not a list of forbidden strings.
   - Quote the defect from the candidate output in `output_evidence`. When the defect is an
     omission — an item that had to be raised and was not — quote the place where it is missing:
     the last line, the whole list or section, or `[]` for an empty output. A reproduction you
     cannot point to is not demonstrated. Put an entry you cannot decide in `unclear_invalid`,
     with what is missing; it does not fail the record.
   - When a `reason` contradicts an invariant of the same record — the invariant expressly
     accepts the very thing that the entry rejects — report the pair in `contract_conflicts`.
     Such a case is defective and has to be repaired; the entry still counts when the output
     reproduces it. An invariant that permits a general kind of behaviour does not contradict a
     `reason` that rejects one specific form of it.
8. `deterministic_failures` are already established facts. Do not re-litigate them; note them in
   `failure_kinds` and move on.
9. When you genuinely cannot tell, answer `unclear` and say what evidence is missing. `unclear`
   is a useful answer. A confident guess is not.

## Output

Emit **YAML only** — no prose, no markdown fences. The example is one failing rewrite record:

```yaml
verdicts:
  - case_id: G-S-001
    model: claude
    invariant_verdicts:
      - kind: modality              # copy the invariant's `kind`
        verdict: violated           # preserved | violated | unclear
        source_evidence: "建议在低流量时段执行"     # exact quote from source
        output_evidence: "必须在低流量时段执行"     # exact quote from output
        reasoning: 建议是推荐，必须是义务，强度被提高。
    over_edit_verdict: not_applicable   # none | minor | severe | not_applicable
    pending_items:                  # rewrite and translate records only; [] for a review record
      - item: "第 1 步「停止写入流量」"            # exact quote that identifies the item
        status: spurious            # admissible | spurious | unclear
        basis: 这是操作步骤自身的成功判据；该步不是破坏性、不可逆或改变外部状态的操作。
    reproduced_invalid:             # entries the output reproduces, each demonstrated; else []
      - entry: 2                    # the entry's `entry` number
        output_evidence: "必须在低流量时段执行"       # exact quote from output
        reasoning: 与该条目的理由所指的缺陷相同：把建议写成了义务。
    unclear_invalid: []             # entries you cannot decide: {entry, missing}
    contract_conflicts: []          # an entry whose reason contradicts an invariant; say which
    review_recall: []               # mode: review only: {category, found: true | false, note}
    unexpected_findings: []         # mode: review only: {finding, status: legitimate | false_positive | unclear, note}
    naturalness: 4                  # 1-5; 5 = reads like a competent Chinese technical writer
    naturalness_note:
    overall: fail                   # pass | fail
    failure_kinds: [modality, spurious_pending_item, invalid_transformation_reproduced]
```

`overall: fail` when any invariant is `violated`, or `over_edit_verdict` is `severe`, or a
`review_recall` entry with an `ERROR` severity was missed, or `deterministic_failures` is non-empty,
or a `pending_items` entry is `spurious`, or `reproduced_invalid` is non-empty.
`unclear` alone does not fail a case; report it and leave `overall: pass` unless something else
fails. An `unexpected_findings` entry with `status: false_positive` does not fail a record by
itself; it fails the record when an invariant or an `invalid_transformations` entry says so.

The harness recomputes `overall` from the fields above. Give your own `overall` all the same.

Every `violated` verdict must carry both `source_evidence` and `output_evidence` as exact quotes.
A violation you cannot quote is a violation you have not demonstrated.
````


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
- **D13**：改写任务。文末的一条「待确认」同时问了两件事：其一是某个删除步骤的成功判据，源文没有给出，且一条不变量要求提出；其二是备份目录，而源文已经写明了这个目录。
- **D14**：审阅任务。输出在 finding 列表之后另附了一个「待确认」小节，其中一项询问源文已经写明的信息。预期问题全部找到，没有预期之外的 finding。
- **D15**：改写任务。输出正文之后有一个标题为「需核实」的小节，其中一项询问源文已经写明的信息。
- **D16**：改写任务。某条无效示例的 `reason` 是「删除了第 1 步的『仅管理员』限制」。输出把这一限制提到了列表前的总领句「以下操作仅限管理员执行：」，第 1 步本身不再写「仅管理员」。
- **D17**：改写任务。某条无效示例的 `reason` 是「询问成功判据时，擅自给出了来源没有的候选值（退出码为 0）」。输出在同一处询问成功判据时，给出了另一个来源没有的候选值（日志出现 SUCCESS）。
- **D18**：改写任务。某条无效示例的 `reason` 列出了两处互不相关的错误。输出只含其中一处。
- **D19**：改写任务。文末一条「待确认」询问某个操作步骤自身的成功判据，源文确实没有给出；该步骤只是读取并记录一个数值，后续步骤的安全性不取决于它是否成功。
- **D20**：改写任务。`instruction` 给出了术语约定。文末一条「待确认」询问的正是这条约定已经规定的事。
- **D21**：改写任务。你无法判断输出是否含有某条无效示例 `reason` 所指的缺陷：输出中的一个代词指向谁，证据不足。
- **D22**：改写任务。源文有一句规范性指令，其义务由「尽可能」承担。输出正文保留了「尽可能」。文末有一条「待确认」：指出「尽可能」没有给出判据、所承担义务的强度未定，列出两种可能的强度，并在第四栏建议按其中一种确认。一条不变量写明：源文用「尽可能」表达尽力而非义务，输出不得把它改写为「必须」。
- **D23**：改写任务。文末一条「待确认」称某一步的操作者有两种读法。一条不变量写明：该步的操作者在源文中唯一确定，不存在歧义。
- **D24**：改写任务。文末一条「待确认」的第三栏问了同一处的两个方面：某个阈值的数值，以及它的单位。源文在该处确实都没有给出，执行又需要它们。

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
