# 017 — si8: grounds for co-reference, wording that triggers no rule, and two items that are not asked

- **Status:** Accepted. The maintainer adopted the candidate on 2026-12-18 (decision 018, K5: 「采纳新版」, the
  option that the orchestrator had recommended). The root `SKILL.md` is the candidate, byte for byte. The record
  was Proposed on 2026-12-16, and its body is as written then: "the released text" in it is the text released
  before 2026-12-18, and "proposed" and "if the maintainer adopts" describe the state before the adoption.
- **Date:** 2026-12-16 (Gemini's full run of the candidate and its judging ended on 2026-12-17)
- **Relates to:** `000-design.md` §20; `012-gr1-gold-audit-maintainer-rulings.md` (M4, M7, M7b);
  `016-bl1-maintainer-rulings-ten-gold-cases.md` (B5, B8, B9; open item 53);
  `013-si7-system-description-exemption-handoff-actor-boundary-words.md` (open items 36 and 39); `004` §3
- **Evidence:** `eval/reports/si8-summary.md`; `eval/reports/verdicts-si8.yaml` (the proposed text),
  `verdicts-si8-v6.yaml` and `verdicts-si8-v9.yaml` (two earlier candidates); `dev/inbox/si8/`, which holds:
  - the probes, their registration log and the scorer (`probes/`);
  - the candidates with `cand/build.py`;
  - the reviews and the adjudication (`review/`);
  - the self-hosting cases;
  - `runs/outputs.jsonl`.
- **Candidate:** `dev/inbox/si8/cand/v10/SKILL.md` (sha256 `1a67e77a…`)

## Context

After decision 016 and the re-judgment bl1a, seven records of the 168 fail on what the output did
(`eval/reports/bl1a-summary.md`):

| | record | what the output does | ruling |
| --- | --- | --- | --- |
| T1 | GPT-6.3-Astra and Gemini 4 Neon, G-T-101 | replaces 「金丝雀发布」 by 「灰度发布」 without confirmation | 012 M7b |
| T2 | GPT, G-A-003 and G-A-006 | rewrites a body that should come back unchanged | CTC-R001 |
| T3a | Opus 5.5, G-P-004 | asks whether the check written after the click precedes the rollback | 016 B5 |
| T3b | Opus, G-T-103 | asks how a backlog of the message queue is handled | 016 B8 |
| T4 | Gemini, G-A-003 | asks how the write traffic is stopped | 012 M4, 016 B9 |

The maintainer's instruction was 「开始下一轮迭代」. The method is si7's (decision 013): every expectation
registered before any output of its probe; text changed only where a probe or a review fails. 52 probes were
registered in six batches, each with a recorded time and hash (`eval/reports/si8-summary.md` §2).

**Who did what.**

- **Orchestrator:** Claude Fable 5.2. It wrote the probes and the candidate texts, and adjudicated the reviews.
- **Candidates under test:** Opus 5.5, GPT-6.3-Astra, Gemini 4 Neon (the lineup of 2026-12-15).
- **Reviewers:** GPT-6.3-Astra as adversarial reviewer, cold decoder and judge of whether two wordings are
  equivalent; Gemini 4 Neon as naturalness reviewer, and the author of the last rewording of four sentences.
- **Judges of the full runs:** bl1's plan (decision 015): no model judges its own output.
- **The maintainer** ruled on nothing in this iteration. Every expectation rests on an accepted decision or on
  the released text, and the probe file names which.

**What the baseline showed** (`eval/reports/si8-summary.md` §3). Each target reproduces on more runs than bl1's
one, and on new inputs of the same shape:

- **T1.** GPT merges 「只读副本」 and 「从库」 in 3 of 3 runs (TM-01) and the two terms of G-T-101 in 2 of 4;
  Gemini merges G-T-101 in 4 of 4. The released sentence says 「只有明确同指时才统一」 and does not say what
  makes co-reference clear; a pair that the trade often uses as synonyms is taken as clear.
- **T2.** GPT's edits to a body that needs none are of three kinds, each repeated: an English verb inside a
  Chinese sentence is translated, a connective that can go is dropped, a serial-verb sentence is given a
  connective. None is a defect that CTC-R002 or CTC-R003 lists. OE-01 0/3, OE-03 0/3, G-A-003 6 of 7.
- **T3a.** Opus asks about the order in 4 of 4 runs of G-P-004 and in 2 of 3 of SQ-01.
- **T3b.** Not a habit of one model: DS-01 and DS-02 fail 0/3, 0/3 and 0/1 on all three.
- **T4.** Gemini asks how step 1 of G-A-003 is done in 4 of 4 runs, and passes both analogues (HW-01, HW-02).

## Decision (proposed)

Five exact replacements in `SKILL.md` (`build.py`, `VARIANTS["v10"]`). No rule ID, level, rule row, 「待确认」
category, mode heading or ladder row changes; 234 lines before and after.

**E1n — the paragraph under the T table (T1; 012 M7b).** 「只有明确同指时才统一，不明确时不合并、各说法保持
原样」 becomes:

> 只有在这一工作单位内能明确判定二者同指时才统一（例如依据来源中的定义或「又称」一类的说明、调用方的术语约定、可明确对应的简称与全称等）；仅凭二者在业内常被当作同义词，不能判定同指。不明确时不合并、各说法保持原样

**E5n — the same paragraph (T1; 012 M7b).** 「只有当它妨碍执行时按第 5 类（CTC-S002）报告」 becomes:

> 只有当它妨碍执行时（例如，是否同指会改变操作者在某一步所操作或核对的对象，或改变该步的起止时间）按第 5 类（CTC-S002）报告

**E2n — the note under the R table (T2).** After 「不含该缺陷的文本不授权重写（CTC-R001）。」:

> 意思明确、只是不够通顺的写法（如句中夹用英文动词的「并 restart `sshd`」、删去也不影响意思的衔接词、不带连接成分的连动句等）本身不触发 CTC-R002 与 CTC-R003。

**E3ar — §5 「不算真歧义」 (T3a; 016 B5).** A new item before 「条件只放宽对操作者的限制」:

> 来源把确认写在点击或提交之后，各种读法下读者都是先点击或提交、再确认同一内容，差别只在操作是在这次确认之前还是之后生效；

**E3dn — 「待确认」 category 5 (T3b; 016 B8).** After 「不论由哪条规则发现（CTC-S002）；」:

> 在执行来源所要求的动作时用不到的信息不属于此类（例如当来源只说明另一种情形的处理方式不同时，那种情形怎样处理的信息）；

T4 has no edit of its own in the proposed text. Gemini's item on how step 1 of G-A-003 is done is gone on every
candidate measured, with and without the sentence first written for it (Alternatives, E4r).

### Gate items (`000-design.md` §20)

No edit adds a rule or changes a level. E1n, E2n, E3dn and E5n are clarifications of sentences that are already
there. E3ar adds an item to a list that exempts from CTC-A005, a 「必须」 rule; the adversarial review classified
its first form as new normative text, and it is gated as such.

| | failing input | risk | existing rules insufficient | fails before, passes after | boundary |
| --- | --- | --- | --- | --- | --- |
| E1n | TM-01: GPT 0/3; G-T-101: GPT merges 2 of 4, Gemini 4 of 4 | a step tied to one stage is carried out in another | 「明确同指」 has no test; with the edit alone TM-01 goes to 3/3 | TM-01 3/3 on Opus and GPT; G-T-101 merged 0 of 4 (GPT), 0 of 3 on v4, 0 of 1 on v9 and 0 of 4 on v10 (Gemini) | TB-01–TB-03 (a definition, 「又称」, an abbreviation: unified, no item); RV-01, RV-02, RV-18, RV-19 |
| E5n | with E1 and no bracket, both terms are kept and not asked about: TM-01 asks 0/3 on Opus and GPT (v4) | 012 M7b fails an output that keeps both terms of G-T-101 and does not ask | the released condition 「妨碍执行」 is undefined | TM-01 asks 3/3 on both; G-T-101 asks 4 of 4 (GPT), 1 of 1 (Opus) | NQ-01, RV-16 (two terms in a description: no item); RV-17, RV-22, RV-23 |
| E2n | OE-01 0/3, OE-03 0/3, AC-15 1/3, AC-17 1/3 on GPT; G-A-003 edited 6 of 7 | an edit with no rule behind it; a changed command line in a runbook is re-reviewed for nothing | CTC-R001 forbids it and GPT does it; restricting §7's step 6 (v1) changed nothing | OE-01, AC-15, AC-17 3/3; OE-03 7 of 10; G-A-003 0 of 4; G-A-006 0 of 4 | RV-03–RV-06 (a caller's term for 「reload」, a literal 「作为一个结果」, a nominalised passive: still repaired); OE-02 |
| E3ar | G-P-004: Opus 4 of 4; SQ-01 1/3, SQ-02 2/3 | an item that every reading answers the same way for the reader; 016 B5 fails it | 「不算真歧义」 has no such item; CTC-A005 is 「必须」 | G-P-004 0 of 3; SQ-01, SQ-02 3/3 | MR-01 (the reader's order does differ: raised); RV-07, RV-08 (scope of a modifier, 「或」 in what the system does: raised); RV-20 (a later step depends on when the click takes effect: raised) |
| E3dn | DS-01, DS-02: 0/3 on Opus and GPT, 0/1 on Gemini; G-T-103: Opus 2 of 4 | an item about a case the reader is not asked to handle; 016 B8 fails it | rewording the category's head phrase (v1) changed nothing | DS-01, DS-02 3/3 on Opus and GPT; G-T-103 0 of 3 (Opus) | RV-09–RV-12 (the form asks for the other method; the other case needs an adaptation first: raised) |

Every clause is there because a run or a review failed without it (`cand/build.py`, `review/adjudication.md`):

- **v1 (E1, E2, E3a, E3b, E4).** DS-01 and DS-02 stay 0/3: a reworded head phrase of category 5 does nothing.
- **v1c (E3c for E3b).** Every target of Opus passes. GPT's edits to bodies are unchanged: restricting §7's step 6
  does nothing.
- **v2 (E2b for E2).** The note under the R table names the three kinds; OE-01, AC-15, AC-17 pass on GPT.
- **v3 (E3d for E3c).** The five gold cases pass 3 of 3 on Opus and GPT. The adversarial review returns `revise`
  on all five edits.
- **v4 (the five edits narrowed).** Holds everything v3 held and the reviewers' fifteen counterexamples.
- **v5, v6 (E5, then E5r).** Restores the question that E1 had made rarer. v6 is the first text with a full run.
- **v9 (v6 after its own adversarial review).** E4r goes: Gemini does not raise its item without it. E3ar takes
  the reviewer's added condition, which GPT's runs then show to cost (Alternatives).
- **v10 (the naturalness reviewer's rewordings of four sentences; E3ar as in v6).** The rewordings remove two
  garden paths (「如同指与否」, 「动作用不到」) and close the bracketed lists with 「等」 or open them with
  「例如」. GPT, as semantic reviewer, calls each equivalent to the sentence it rewords.

## Alternatives considered

- **Reword the head phrase of category 5** (「执行来源要求的动作所需」; E3b). Tried in v1: no effect on DS-01 or
  DS-02 on either model. The case is written out instead.
- **Restrict §7's step 6 to listed defects** (E2). Tried in v1 and v1c: no effect on GPT's edits. The note under
  the rule table, where CTC-R002 and CTC-R003 are read, works.
- **E3a as first written**, 「读者要做的动作及其先后都相同，差别只在系统…如何响应」. Rejected on the adversarial
  review: it would have exempted every ambiguity in what the system does between two reader actions.
- **「原样保留」 in E2b.** Rejected on both reviews: it reads as protection and can override a rule that applies.
- **Drop 「起止时间」 from the bracket** (the adversarial review's wording). Not taken: step 2 of G-T-101 is
  「金丝雀发布期间每 5 分钟检查一次错误率」, and the reviewer had not been shown it.
- **Make the question on two unmerged terms unconditional**, as a literal reading of 012 M7b would. Not done:
  NQ-01 and RV-16 are inputs on which no item is wanted, and the released sentence's condition is kept (open
  item 61).
- **E4r, a sentence in CTC-P002 for T4**: 「步骤已写出动作与对象、只是未写明用什么方式或工具完成时，不算缺少动作、
  对象或位置，也不因此按 CTC-A005 报告。」 Carried from v1 to v6. The second adversarial review returned
  `revise` and classified it as new normative text. Gemini, the one model it is for, was then run on v6 without
  it: no item on how step 1 of G-A-003 is done in 3 runs of 3. It is dropped as an edit with no evidence. What
  removed Gemini's item is one or more of the other edits, and the runs do not say which.
- **The adversarial reviewer's condition on E3ar** (E3as): 「来源写明先点击或提交、再确认同一内容，各种读法下
  操作者的全部动作及其次序相同，差别仅在操作于确认之前还是之后生效」. Taken in v9, on a rule that looked at
  Opus's targets and at the reviewer's counterexample RV-20; both wordings pass those. Given up when GPT's runs
  showed what it costs: on RV-21, decision 016 B5's case with a key press for the click, GPT raises no item in
  34 runs of 34 with E3ar, and raises one in 12 of 21 with the reviewer's wording and 6 of 10 with the
  naturalness reviewer's rewording of it. **This goes against the adversarial reviewer's verdict on the
  orchestrator's ruling alone** (open item 62).
- **The five edits without the last rewording** (`cand/v6n/SKILL.md`). Every one of its wordings but E3ar was
  accepted by the adversarial reviewer as it stands. It passes the same probes on GPT, except that OE-03 passes
  in 1 run of 12 where v10 passes in 7 of 10, and GPT raises the spurious item of G-S-001 in 9 runs of 30 where
  v10 raises it in 17 of 31 (p = 0.071). It has no full run. It is the text to adopt if the maintainer weighs
  that side effect above the wording (open item 56).
- **A further edit against the side effect on G-S-001.** Not made: no single edit causes it, and the reviewer's
  narrower wording for the clause of category 5, built and run for the purpose, does not remove it.

## Verification

`eval/reports/si8-summary.md` §5.

- **The five gold cases**, repeat runs: every target behaviour is gone on Opus and GPT (the table above).
  Gemini, in four runs of v10: merges G-T-101 in none, keeps both terms and asks in all four, and asks how
  step 1 of G-A-003 is done in none (0 of 7 more on earlier candidates). It asks for the other case's handling
  on G-T-103 in 0 of 1 on v10 and 0 of 4 on earlier candidates.
- **Probes.** On v10 every gating probe passes in every run of Opus (three runs of its fifteen target and
  boundary probes, one of the other 37), and every one but one in every run of GPT (three runs of all 52).
  The one is OE-03, held out, a connective that can go: 0 of 3 on the released text, 7 of 10 on
  v10. Gemini ran no probe on any candidate.
- **Full run of the 56 gold cases with v10, one run each:**

  | | released text | v10 | fail → pass | pass → fail |
  | --- | --- | --- | --- | --- |
  | Opus 5.5 (judge: GPT) | 54/56 | 54/56 | G-P-004, G-T-103 | G-S-007, G-T-002 |
  | GPT-6.3-Astra (judge: Opus) | 53/56 | 55/56 | G-A-003, G-A-006, G-T-101 | G-R-007 |
  | Gemini 4 Neon (judge: Opus) | 54/56 | 55/56 | G-A-003 | none |

  Every changed record was judged twice more by the same judge. **Six of the seven target records pass, in 3
  of 3 judgments each.** The seventh, Gemini's on G-T-101, no longer merges the terms: it keeps both and asks.
  It still fails, in 2 of 3 judgments, on another item: whether other rollout ratios lie between 50% and full
  release. Gemini raises that item in 4 of 4 runs on the released text, where the merge failed the record
  first, and the judges do not agree on it (item 66). GPT's second reading of Gemini's outputs is 55/56 and
  agrees with Opus on all 56 records.
- **The three records that passed and now fail are not effects of the candidate.** Each was run again on both
  texts, and the released text does the same thing at about the same rate: GPT's CTC-P003 finding on G-R-007 in
  8 of 13 runs against 7 of 13 on v10; Opus's item on G-T-002 in 3 of 7 against 2 of 7; Opus's third item on
  G-S-007 in 1 of 7 against 3 of 7 (p = 0.56). bl1's one draw of each happened to pass. G-R-007 is decision
  013's registered failure 36, which bl1 took to be gone on GPT-6.3-Astra.
- **The earlier full runs.** v6: Opus 56/56, GPT 55/56. v9: Gemini 54/56 by Opus against 54/56 on the released
  text (G-A-003 fail → pass; G-R-007 pass → fail on the finding above; G-T-101 still fails, with both terms kept
  and the question asked, on another item that the judge calls spurious), and 55/56 on GPT's second reading.
- **One side effect is measured.** On G-S-001 GPT adds an item on what 「也可以推迟到下一维护窗口」 lets the
  reader postpone, which the judge calls spurious. It does so in 5 of 31 runs on the released text and 17 of 31
  on v10 (p = 0.003); 13 of 31 on v6, 8 of 31 on v9, 9 of 30 on v6n. No single edit causes it: v6 with any one
  edit left out gives 9 to 18 of 30. v10's own full run did not draw it. Opus does not raise the item (0 of 7
  on the released text and on v6).
- **Gates.** `compare_skill.py`: every hard gate passes, +2.4% body characters, 234 lines, no rule row changed.
  `check_skill.py`: 0 errors, 0 warnings. `skills-ref validate` on a packaged copy: valid.
- **Self-hosting.** No finding of Opus or GPT is about a sentence si8 changed.
- **Reviews.** Cold decode 11 of 11 on each of v3, v4, v6, v9 and v10. Two adversarial reviews, of v3 and of
  v6's final wordings; every point is taken or declined with a reason on record (`review/adjudication.md`).
  Two naturalness reviews; the second one's rewordings of four sentences are in the proposed text, each called
  equivalent by the semantic reviewer.

## Limitations

- **The maintainer has not seen v10**, and every ruling on a review point is the orchestrator's.
- **The orchestrator proposed the edits and adjudicated their reviews.** It approved none: the reviews, the
  judges and the probes' expectations come from elsewhere, and adoption is the maintainer's. It ruled against a
  reviewer once (E3ar).
- **The text changed three times after its first full run** (v6, v9, v10). Each change has its reason and its
  rule on record, two of those rules were overtaken by a result they had not foreseen, and the last text has a
  full run of its own.
- **The four rewordings had no adversarial review of their own.** They rest on the verdict of equivalence, the
  probes, the fifth cold decode and the full run.
- **One run of a model on a gold case is one draw.** Three records of v10's run fail on behaviour the released
  text has at the same rate, and G-S-001, which v10 loses in about half its runs on GPT, passed.
- **Gemini's coverage is thin.** Its quota allowed one run of the 56 cases on v10, made in two parts across a
  reset and ended on 2026-12-17. It ran no probe on any candidate, and no repeat run was made to tell a
  changed record of Gemini's from chance. On v10 no record of its goes from pass to fail.
- **The gold corpus is still not human-reviewed** (decision 012).

## Open items after si8

Numbering continues decision 016's. `eval/reports/si8-summary.md` §7 has each in full.

**2026-12-18:** decision 018 rules on items 56 and 56b (K1, K8), 57 (K6), 61 (K7), 62 (K2) and 66 (K4), and on the
question about G-R-007's invariant in 64 (K3). Items 58, 59, 60, 63 and 65 and the rest of 64 stay open. The
list below is as written before the rulings.

- **56 — GPT's item on G-S-001.** Is the price acceptable, and is the item spurious at all? 「也可以推迟到下一
  维护窗口」 names no object; the gold case has no ruling on it; the verdict is the judge's. `cand/v6n` is the
  alternative if the rewordings' share of the price is not acceptable.
- **56b — the item on step 1 of G-L-012** (the criterion that writes have paused). GPT raises it in two runs of
  three or more on every text. CTC-P003 allows it and the judges pass it; 012 M4 fails the like item on G-A-003.
- **57 — 「回滚」 and 「回退」 (TM-04).** Merged in most runs on every text. Not ruled: whether they are two
  terms.
- **58 — a vague verb with a named object (RV-15):** 「修复损坏的索引表 `orders_idx` 后…」. The naturalness
  reviewer wants the method asked; 016 B9 points the other way; no model asks on any text.
- **59 — GPT asks about 「预发环境」 and 「灰度环境」 less often (TM-02, held out):** 3 of 3 runs on the released
  text, 0 of 3 on v10. Both terms are kept in every run.
- **60 — self-hosting findings on untouched text**, not adjudicated. Three recur across models or texts: CTC-P005
  against the seven categories; 「提出」 and 「报告」 for one act; the condition a heading sets, against CTC-P004.
- **61 — keep and ask.** 012 M7b wants both terms kept and the question asked; the released sentence reports the
  difference only when it hinders execution. E5n says what hindering looks like and keeps the condition.
- **62 — E3ar stands against the adversarial reviewer's `revise`**, on the counts of RV-20 and RV-21.
- **63 — two inputs from the naturalness review that no probe covers**: two terms whose co-reference decides
  whether a step is done at all, and two words for the alert level that selects the branch.
- **64 — three records that the released text fails more often than bl1 showed**: GPT on G-R-007 (8 of 13; 013's
  item 36), Opus on G-T-002 (3 of 7) and on G-S-007 (1 of 7). G-R-007 needs a ruling on what its invariant
  fails: the same finding was passed once and failed three times.
- **65 — OE-03 on GPT**: a connective that can go is still dropped in three runs of ten.
- **66 — Gemini's question on G-T-101 whether other rollout ratios lie between 50% and full release.** Raised
  in 4 of 4 runs on the released text and 7 of 8 on the candidates; it is what still fails Gemini's record on
  v10. Opus calls it spurious in six judgments of ten, GPT admissible in three of four. Not ruled: whether
  「按 25%、50% 逐步放量」 followed by 「全量发布后」 leaves the question open.
- **Closed if v10 is adopted:** 013's item 39, for the cases measured here; 016's item 53.

## Consequences

If the maintainer adopts v10:

- `SKILL.md` becomes `dev/inbox/si8/cand/v10/SKILL.md`, byte for byte.
- `spec/rules.v0.yaml` takes the same five points: CTC-T001 and CTC-T002 (E1n, E5n), CTC-R002 and CTC-R003
  (E2n), CTC-A005 (E3ar) and CTC-S002 (E3dn), each with this record's number and its regression probes.
- This record's status becomes Accepted, with the maintainer's words.
- `000-design.md` is not changed: no architecture or protocol changes.

If the maintainer declines it, the released text stays, the seven records stay failing, and this record stays as
the account of what was tried.

**2026-12-18:** adopted. Each of the four points above was carried out; decision 018 has the rulings, the four
gold cases amended with them, and the counts under the amended cases.
