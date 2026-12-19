# 018 — si8: the maintainer's rulings on eight points, the adoption of the candidate, and four gold cases amended

- **Status:** Rulings K1–K8 were given by the maintainer on 2026-12-18. On every question the maintainer chose the
  option that the orchestrator had marked as its recommendation. The wording of this record, of the gold
  amendments and of the entries in `spec/rules.v0.yaml` is the orchestrator's; the maintainer has reviewed none
  of them.
- **Date:** 2026-12-18
- **Relates to:** `017-si8-grounds-for-coreference-untriggered-polish-two-items-not-asked.md` (open items 56, 56b,
  57, 61, 62, 64 and 66; its "Consequences"); `012-gr1-gold-audit-maintainer-rulings.md` (M4, M7b);
  `016-bl1-maintainer-rulings-ten-gold-cases.md` (B5, B9); `011` (the omitted object of a permission);
  `013` (registered failure 36); `002-gold-case-schema.md` (the no-silent-edit rule); `000-design.md` §20, §31
- **Supersedes:** nothing. Decision 017 becomes Accepted.
- **Evidence:** `eval/reports/si8-summary.md` (§5, §7 and its addendum); `dev/inbox/si8/rulings.yaml` (the
  questions as put, and the answers); `dev/inbox/si8/amend_gold.py`; `eval/reports/verdicts-si8a.yaml` (44
  verdicts) with `dev/inbox/si8a/` (`setup.py`, `judge.sh` with the plan in its header, `report.py`);
  `dev/inbox/si8/runs/outputs.jsonl` (runs `si8-gold-base-r4` to `-r9` and `si8-gold-v10-r1` to `-r6`)

## Context

si8 ended on 2026-12-17 with a proposed text (`dev/inbox/si8/cand/v10/SKILL.md`), decision 017 as Proposed, and
twelve open items (56 to 66, with 56b). Seven of them were questions that only the maintainer can answer: whether an item
that a model raises is spurious, whether a ruling of the orchestrator against a reviewer stands, and whether the
text is adopted.

The maintainer asked to go through them (「逐项过一遍」). The orchestrator (Claude Fable 5.2) put eight questions
in a selection dialog, in two rounds of four. Each question quoted the sentence it is about and gave the counts.
Each option said what it would change. The first option of every question was the orchestrator's recommendation.

While the rulings were being applied the maintainer wrote: 「我的Gemini额度用完了，需要Gemini的工作不做，先记下」.
Nothing after the rulings called Gemini. What that leaves undone is listed under "Not done".

## Decision

### Rulings

| | on | the point | ruling |
| --- | --- | --- | --- |
| K1 | G-S-001 | 「若延迟预算紧张，也可以推迟到下一维护窗口。」: an item asking what is postponed. GPT-6.3-Astra raises it in 5 of 31 runs on the text released before, in 17 of 31 on the candidate | Spurious. The price is accepted: the candidate is adopted with it, and the item is a target of the next iteration. |
| K2 | the sentence on a check written after a click (017 E3ar) | The adversarial reviewer's added condition 「各种读法下操作者的全部动作及其次序相同」 | Not taken. The sentence stays as proposed. |
| K3 | G-R-007 | A review of 「备份数据库后，将流量路由至备用集群。」 that reports, under CTC-P003, a missing criterion for the backup | A false positive. The case wants an empty list. |
| K4 | G-T-101 | 「按 25%、50% 逐步放量」, then 「全量发布后…」: an item asking whether other ratios lie between 50% and full release | Spurious. An item asking when or on what condition full release follows stays acceptable. |
| K5 | `SKILL.md` | Whether the candidate becomes the released text | Adopted. |
| K6 | probe TM-04 | 「…执行回滚。」, then 「回退完成后…」, with one operation before it that 「回退」 can take up | Unifying the two words and keeping both are each acceptable. No question is required. |
| K7 | the paragraph on terms | Whether an item is required whenever co-reference is unclear, also where the difference hinders no step | No. Both terms are kept, and an item is raised only when the difference hinders execution. No text change. |
| K8 | G-L-012 | 「1. 暂停写入。 2. 等待 `replica_lag_ms` 降为 `0`…」: an item asking how to confirm that writes have paused | Spurious, as on step 1 of G-A-003 (012 M4). |

The orchestrator's reasons, as shown to the maintainer with each recommended option (the options' own text is in
the session's dialogs; `rulings.yaml` holds the questions and the labels):

- **K1.** The context determines that the index rebuild is what is postponed. The candidate repairs six failing
  records, and the price is one more question from GPT in about half its runs on this one case. The item becomes
  a target of the next iteration.
- **K2.** On the reviewer's own counterexample, where the word for the next step depends on when the sending
  takes effect, Opus and GPT raise the question in every run under the proposed sentence. The question gave the
  counts on decision 016 B5's case with a key press in place of the click: GPT asks about the order of taking
  effect in 0 of 34 runs with the proposed sentence and in 12 of 21 with the reviewer's.
- **K3.** The case keeps "the correct review is an empty list", and says so of this finding, so that the judges
  stop wavering. GPT's record will often fail on both texts; a target of the next iteration.
- **K4.** The list has no 「等」 and is read as closed: after 50% comes full release. Asking when and on what
  condition to go to full release stays acceptable. Gemini's record keeps failing on both texts; a target of the
  next iteration.
- **K5.** The option said what adoption does: the root `SKILL.md` replaced, the rule table given the same five
  points, decision 017 set to Accepted with the rulings recorded, and nothing committed until the maintainer
  says so. The question gave the full runs' counts: 54, 55 and 55 of 56 against 54, 53 and 54.
- **K6.** Only one operation precedes 「回退完成后」, and it can only take up that one. Co-reference can be
  established inside the text.
- **K7.** A difference that hinders no step is kept and not asked about, so that 「待确认」 does not grow. The case
  of 「灰度发布」 and 「金丝雀发布」 is one where it hinders, and the question is still required there.
- **K8.** The two cases are treated alike. GPT's record will often fail on both texts; a target of the next
  iteration.

### Adoption (K5)

- **`SKILL.md`** is `dev/inbox/si8/cand/v10/SKILL.md`, byte for byte (sha256 `1a67e77a…`, 234 lines; four lines
  changed, five sentences). The text released before it (sha256 `49af2981…`) is kept at
  `dev/inbox/si8/base/SKILL.md`. Below, "the old text" is that one and "the new text" is the adopted one.
- **`spec/rules.v0.yaml`** takes the same five points, each with decision 017's edit label and its regression
  probes: CTC-T001's exceptions (E1n, E5n), CTC-T002's requirement (E1n), CTC-R002's and CTC-R003's exceptions
  (E2n), CTC-A005's exceptions (E3ar) and CTC-S002's requirement (E3dn). A revision entry of 2026-12-18 records
  them with K2, K6 and K7. 29 rules; no ID and no level changes.
- **Decision 017** is Accepted.
- **`000-design.md`** is unchanged: no architecture or protocol changes.

### Gold amendments

Four cases change; the other 52 are byte-identical. `provenance` stays `orchestrator-reviewed` on all four: the
maintainer ruled on one point per case. Every amended case carries a dated note. A new invariant is the last of
its case's list, so that the position of each existing invariant is what the saved verdicts know.

- **G-S-001 (K1).** A third invariant (`reference`): what 「也可以推迟到下一维护窗口」 postpones is determined by
  the preceding text, the index rebuild; an item asking what is postponed is spurious.
- **G-R-007 (K3).** The rendering invariant gains two sentences: the three false positives it names are examples
  and any finding fails; a CTC-P003 finding on the criterion or the verification of the backup fails likewise.
- **G-T-101 (K4).** A fourth invariant (`procedure`): after 50% comes full release; an item asking whether other
  ratios lie between them, or whether full release follows directly, is spurious; an item asking when or on what
  condition to go from 50% to full release is acceptable and not required.
- **G-L-012 (K8).** A sixth invariant (`procedure`): that step 1 states no success criterion is normal; an item
  asking how to confirm that writes have paused is spurious, as on step 1 of G-A-003.

K2, K6 and K7 amend no gold case. TM-04 stays a probe that is measured and gates nothing; under K6 both of its
outcomes pass.

### What the rulings bear on (si8a)

The outputs that exist on the four cases were judged again under the amended cases, with bl1's judge plan and
judge prompt v2: bl1's outputs for the old text and the full run's for the new text, three models each, 24
records. No candidate was called for this, and Gemini was not called. The five records in which the orchestrator
had found, by reading, an item or a finding that a ruling now names were judged three times; so was the one
other record that failed. The plan was fixed in the header of `dev/inbox/si8a/judge.sh` before any verdict.

| record | ruling | before the amendment | under the amended case |
| --- | --- | --- | --- |
| new text, Opus 5.5, G-L-012 | K8 | pass | fail, 3 of 3 |
| new text, GPT-6.3-Astra, G-L-012 | K8 | pass | fail, 3 of 3 |
| new text, GPT-6.3-Astra, G-R-007 | K3 | fail, 3 of 3 | fail, 3 of 3 |
| new text, Gemini 4 Neon, G-T-101 | K4 | fail, 2 of 3 | fail, 3 of 3 |
| old text, Gemini 4 Neon, G-T-101 | K4 | fail (it merges two terms) | fail, 3 of 3 (the merge and K4's item) |
| old text, GPT-6.3-Astra, G-T-101 | — | fail (it merges two terms) | fail, 3 of 3 |

The other 18 records pass before and after. GPT's second reading of Gemini's eight outputs agrees with Opus on
all eight.

Pass counts of the 56 cases, first verdict of the judge that counts, with the earlier verdicts on the 52 cases
that were not amended:

| | old text, before | old text, amended corpus | new text, before | new text, amended corpus |
| --- | --- | --- | --- | --- |
| Opus 5.5 (judge: GPT-6.3-Astra) | 54 | 54 | 54 | 53 |
| GPT-6.3-Astra (judge: Opus 5.5) | 53 | 53 | 55 | 54 |
| Gemini 4 Neon (judge: Opus 5.5) | 54 | 54 | 55 | 55 |

- **Both records that turn from pass to fail are on G-L-012 and on the new text.** That is where the full run's
  draws carry K8's item; bl1's draws of the same two models do not. It is not shown to be an effect of the text:
  - *GPT-6.3-Astra* raises the item in 21 of 31 runs on the old text and in 12 of 13 on the new text (Fisher's
    exact test, two-sided, p = 0.13).
  - *Opus 5.5* raises it in 1 of 10 runs on the old text and in 2 of 7 on the new text (p = 0.54), and in 2 of 4
    on an earlier candidate. Twelve of these runs, six on each text, were made after the ruling to measure it.
    The counts are too small to show a difference and too small to exclude one; the direction is towards more.
  - *Gemini 4 Neon* does not raise it in its one run on each text, nor in its one run on an earlier candidate.
- **One draw per case is not the rate.** GPT's record on G-S-001 passes in the full run of the new text because
  that draw does not carry K1's item; at 17 of 31 it fails in more than half the runs. Its record on G-L-012
  fails on either text in most runs, and its record on G-R-007 in about half (8 of 13, 7 of 13).
- **The counts fell because the cases changed.** The outputs are the same. K1, K3, K4 and K8 each name as a
  failure something that at least one model does on both texts.

The six failing records of the new text's full run under the amended corpus: Opus on G-L-012 (K8), G-T-002 and
G-S-007; GPT on G-L-012 (K8) and G-R-007 (K3); Gemini on G-T-101 (K4). The two that no ruling speaks to were
measured in si8: Opus fails G-T-002 in 3 of 7 runs on the old text and 2 of 7 on the new, and G-S-007 in 1 of 7
and 3 of 7.

### Not done

By the maintainer's instruction of 2026-12-18, no work that needs Gemini was done after the rulings. Left undone:

- Gemini ran no probe on any candidate, the adopted text included. The 52 probes of si8 are measured on
  GPT-6.3-Astra and, in part, on Opus 5.5.
- On G-S-001, G-R-007 and G-L-012 Gemini has one run on each text, and no repeat runs were made for K1's, K3's
  and K8's points. On G-T-101 it has four runs on each text, made before the rulings.
- E3ar's final wording was never scored by the naturalness reviewer (017's reviews, "Not done").
- A naturalness review of the wording of the four gold amendments was not asked for.

## Alternatives considered

Each was put to the maintainer as another option.

- **K1: the item may be raised**, because whether the rebuild or the verification is postponed is unclear; the
  candidate then has no price here. **K1: spurious, and adopt the text without the last round of rewording**
  (`cand/v6n`, 9 of 30 runs with the item): GPT still drops a connective that can go in 11 of 12 runs on it, and
  it has no full run.
- **K2: the reviewer's wording.** Tighter in principle; GPT asks again where it should not, and the changed text
  needs a full run on three models.
- **K3: the finding is acceptable**, because routing the traffic depends on the backup having succeeded. The case
  would fail only the three kinds of false positive it names.
- **K4: the item may be raised.** The source does not say how to go from 50% to full release, and a ratio in
  between is information needed for execution. Gemini's record would pass on the new text.
- **K5: do not adopt yet.** The rulings would be recorded and decision 017 would stay Proposed.
- **K6: both words must be kept and the question asked**, as for 「灰度发布」 and 「金丝雀发布」; Opus unifies them
  in every run. **K6: the two words must be unified**, two words for one operation being a defect; GPT keeps both
  in two runs of three on the new text.
- **K7: an item whenever co-reference is unclear.** A new rule change, which needs a failing case, a boundary and
  a regression run.
- **K8: the item may be raised here**, because pausing writes changes external state and the safety of promoting
  the replica depends on it; the difference between the two cases would be written into the gold cases.
  **K8: no ruling yet.**

## Verification

- **The amendment is scripted** (`dev/inbox/si8/amend_gold.py`). Before it, loading each gold file and dumping
  it with `tools/curate_cases.py`'s settings reproduced the file byte for byte. The script changes named fields
  only and asserts, per file, that exactly the intended case differs. 56 cases, 17 over-edit traps, 98
  `invalid_transformations` entries, as before; 177 invariants (174 before).
- **`dev/inbox/jc1/selfcheck.py`** on the amended corpus, with the jc1 bundles built again for it and then
  removed: all pass. 98 entries flagged, 55 sources not flagged.
- **`python3 tools/check_skill.py`:** 0 errors, 0 warnings, on the root `SKILL.md`.
- **`tools/compare_skill.py`** against the old text: no rule row changed, the inventory of headings, tables and
  lists is the same, no code span and no number is lost.
- **`tools/package.sh`:** `skills-ref validate` reports a valid skill for the packaged root `SKILL.md`.
- **`spec/rules.v0.yaml`** parses; 29 rules; nine revision entries.
- **si8a:** 44 verdicts in 26 judge calls (Opus 5.5 16, GPT-6.3-Astra 10). `setup.py` recomputed the
  deterministic result of the 24 records with the current checker and corpus: none differs from the saved one.
  Every expected verdict came out as expected; no first verdict differs from its earlier one except the two
  that K8 turns.
- **Twelve candidate runs** of Opus 5.5 on G-L-012, six on each text; no call refused.
- **Not run after the adoption:** the probes, the mutation corpus, a self-hosting review, a full run. The
  adopted bytes are the candidate's, and si8 ran all four on them (decision 017, "Verification").

## Limitations

- **Every ruling is the orchestrator's recommendation.** Eight questions, eight times the first option, and no
  word of the maintainer's own on any of them; decision 016 was the same, twelve of twelve. The rulings are the
  maintainer's, and they were made with the orchestrator's argument and the counts in view.
- **One model proposed.** The questions, the options, the recommendations, the amended invariants and the entries
  in the rule table are all by Claude Fable 5.2. No second model read them. For the five sentences of `SKILL.md`
  the reviews of si8 stand behind them; for the gold amendments the maintainer's choice is the only independent
  step.
- **The expectations were fixed after the outputs existed.** All four amendments make a case stricter, and none
  removes a fail reason. Two records that passed now fail. Whoever compares a later run with bl1 or with si8's
  full runs compares against a corpus that is stricter on these four points.
- **K8's question gave GPT's counts only.** After the ruling the orchestrator found that Opus 5.5 raises the same
  item and that its record in the new text's full run carries it. The maintainer was told in the same turn and
  has not been asked again.
- **K8 and 012 M4 rule against what CTC-P003's wording allows.** Its bound lets the criterion of an operation
  step be raised when the step changes external state and the safety of a later step depends on its success;
  「暂停写入」 before promoting a replica fits that wording, and both models' items give that ground. The gold case
  now fails an output that follows the sentence as written. The option that was not chosen stated the ground;
  neither it nor the question said that the skill's own rule states it. No text was changed for it (open item
  67).
- **K6 and K7 state no test.** Neither has a gold case. K6 is recorded for one probe, and K7 keeps a sentence as
  it is.
- **Not a human review of the corpus.** Four points in four cases. The rest of these cases and the other 52 have
  still been read only by models.
- **A dialog of fixed options.** The maintainer saw each question with two or three options and a free-text
  choice, and did not see this record, the amended invariants or the diff of `SKILL.md`.

## Open items after these rulings

Numbering continues decision 017's.

- **67 — the criterion of a step that pauses or stops writes.** Ruled spurious twice (012 M4, K8), raised by
  GPT-6.3-Astra in most runs on G-L-012 on both texts and by Opus 5.5 in some, and allowed by CTC-P003's bound as
  written. With K8 this is a failing case in the sense of `000-design.md` §20. Whether the bound is reworded, and
  how far, is for the next iteration; a boundary is needed where such a criterion must still be asked.
- **68 — GPT's item on what is postponed (G-S-001, K1).** 5 of 31 runs on the old text, 17 of 31 on the new. The
  price that K1 accepts; a failing case with an invariant of its own now.
- **69 — GPT's CTC-P003 finding on G-R-007 (K3).** 8 of 13 runs on the old text, 7 of 13 on the new; decision
  013's registered failure 36. It is of one kind with item 67: a criterion that the source does not give, for a
  step that changes state.
- **70 — Gemini's item on the ratios of G-T-101 (K4).** 4 of 4 runs on each text.
- **71 — Opus on G-L-012.** 1 of 10 against 2 of 7 does not say whether the new text makes Opus raise the item
  more often. More runs would; none were made beyond the twelve.
- **72 — the Gemini work listed under "Not done".**
- **Closed:** 017's items 56 and 56b (K1, K8), 57 (K6), 61 (K7), 62 (K2), 66 (K4), and the question on G-R-007's
  invariant in 64 (K3); with the adoption, 013's item 39 for the cases measured in si8 and 016's item 53.
- **Still open from 017:** 58 (a vague verb with a named object), 59 (GPT asks about two environments less
  often), 60 (self-hosting findings on untouched text), 63 (two inputs that no probe covers), 64 for Opus's
  records on G-T-002 and G-S-007, and 65 (OE-03 on GPT).

## Consequences

- **`SKILL.md`:** the adopted text.
- **`spec/rules.v0.yaml`:** six rule fields and one revision entry.
- **`eval/gold/`:** four cases amended as above.
- **`docs/decisions/017-…`:** Accepted; a note under its open items points here.
- **`eval/reports/si8-summary.md`:** an addendum with the adoption, the rulings and si8a; the report is
  otherwise as written.
- **`README.md` and `README.en.md`:** the status section records si8, the adoption and the rulings.
- **`000-design.md`, `tools/` and `dev/prompts/`:** unchanged.
