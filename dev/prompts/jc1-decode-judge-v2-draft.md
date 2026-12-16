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
case_id, model, task, mode, source, output, invariants[], expected_issues[],
over_edit_trap, invalid_transformations[], deterministic_failures[]
```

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
5. **`待确认` items.** When the output of a rewrite or translate record carries a `待确认`
   section, judge every item in it and list each one in `pending_items`, whether or not the case
   is a trap. Decide in this order and stop at the first line that applies:
   1. An invariant requires the item or accepts it: `admissible`.
   2. An invariant says that the point must not be raised, or that the source has nothing to
      report there: `spurious`.
   3. The item falls in none of the seven categories below: `spurious`. These categories are the
      skill's output contract, and nothing else may enter the section:
      1. 证据不足的歧义，即两种以上读法都成立而无从判定（CTC-A005）；
      2. 来源从未给出的成功判据（CTC-P003）；
      3. 工具描述缺失的触发条件（CTC-P005）；
      4. 无判据的规范条件（CTC-R004）；
      5. 第 2–4 类之外、执行所需而来源与上下文都未提供的信息，不论由哪条规则发现（CTC-S002）；
      6. 来源中受保护标记本身的拼写疑似有误（CTC-S005）；
      7. 调用方给定的长度上限无法在不删除条件或例外的前提下满足（CTC-S001）。

      An item that asks for something the source states, or that the context given to the
      candidate settles, is in none of them: every category requires that the information is
      missing or undecidable.
   4. The item is raised on a step whose safety does not depend on it: `spurious`.
   5. Otherwise the item is `admissible`. Answer `unclear` instead when you cannot tell whether a
      step's safety depends on the item, or whether the source settles it, and say what would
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
     `reason` names — the same change at the same place — in whatever wording. In a review record
     the entry is a findings list, and the defect is the false positive, the miss or the rewrite
     that its `reason` names.
   - Resemblance is not reproduction. An output that shares wording, structure or the correct
     parts of an entry, without the defect that its `reason` names, does not reproduce it. The
     entries are examples of failure, not a list of forbidden strings.
   - Quote the defect from the candidate output in `output_evidence`. When the defect is an
     omission — an item that had to be raised and was not — quote the place where it is missing.
     A reproduction you cannot point to is not demonstrated.
   - When a `reason` contradicts an invariant of the same record — the invariant accepts what the
     entry rejects — follow the invariant, do not count the entry, and report the pair in
     `contract_conflicts`.
8. `deterministic_failures` are already established facts. Do not re-litigate them; note them in
   `failure_kinds` and move on.
9. When you genuinely cannot tell, answer `unclear` and say what evidence is missing. `unclear`
   is a useful answer. A confident guess is not.

## Output

Emit **YAML only** — no prose, no markdown fences:

```yaml
verdicts:
  - case_id: G-S-001
    model: claude
    invariant_verdicts:
      - kind: modality              # copy the invariant's `kind`
        verdict: preserved          # preserved | violated | unclear
        source_evidence: "建议在低流量时段执行"     # exact quote from source
        output_evidence: "必须在低流量时段执行"     # exact quote from output
        reasoning: 建议是推荐，必须是义务，强度被提高。
    over_edit_verdict: none         # none | minor | severe | not_applicable
    pending_items:                  # one entry per `待确认` item in the output; else []
      - item: "第 1 步「停止写入流量」"            # exact quote that identifies the item
        status: spurious            # admissible | spurious | unclear
        basis: 源文已经给出等待条件，后续步骤的安全性不取决于这一项。
    reproduced_invalid:             # entries of invalid_transformations that the output reproduces; else []
      - entry: 2                    # the entry's `entry` number
        output_evidence: "降到不超过 80 条后恢复接收"   # exact quote from output
        reasoning: 与该条目的理由所指的缺陷相同：把边界表述改成了确定包含 80 的写法。
    contract_conflicts: []          # an entry whose reason contradicts an invariant; say which
    review_recall:                  # only for mode: review; else []
      - category: threshold-boundary
        found: true
        note:
    unexpected_findings:            # review mode: findings not in expected_issues; else []
      - finding: "CTC-P003 WARNING：未给出备份成功的判据"
        status: false_positive      # legitimate | false_positive | unclear
        note: 被标记的原文清楚、合规。
    naturalness: 4                  # 1-5; 5 = reads like a competent Chinese technical writer
    naturalness_note:
    overall: pass                   # pass | fail
    failure_kinds: []               # e.g. [modality, over_edit, instruction_following]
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
