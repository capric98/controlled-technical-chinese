# 013 — si7: the system-description exemption, the omitted actor after a handoff, and 「以上」「以下」

- **Status:** Accepted by the maintainer on 2026-12-10 (「LGTM，完成后可以提交到main」), after summaries of the
  results through v6. The acceptance came before the G-R-007 result below was known; shown that result the same day, the
  maintainer kept v6 (「保留新版」). The maintainer
  delegated the iteration's judgment calls (「你自行判断就好」) and answered none of the four open questions.
- **Date:** 2026-12-10
- **Relates to:** `000-design.md` §20; `012-gr1-gold-audit-maintainer-rulings.md` (M2, M3, M8, M9; open items G10,
  G11); `010-si5-permission-description-exemptions-guarded-threshold.md` (M3, D1')
- **Evidence:** `eval/reports/si7-summary.md`; `eval/reports/verdicts-si7.yaml`; `dev/inbox/si7/`, which holds:
  - the probes, the decisions and the scorer (`probes/`);
  - the candidates with `cand/build.py`;
  - the reviews and the adjudication (`review/`);
  - the self-hosting cases;
  - `runs/outputs.jsonl`.
- **Candidate:** `dev/inbox/si7/cand/v6/SKILL.md` (sha256 `49af2981…`)

## Context

Decision 012 left two open items with a failing gold case: G10 (the omitted actor after "verb + other party" is
reported in review and not raised in rewrite; G-A-001 0/3) and G11 (「以上」「以下」 are raised about half the time;
G-L-010 1/3).

si7 is the first iteration since r1 to use three models. The maintainer's instruction was
「这次用一下GPT-6.2-Sol、Gemini 4 Neon」. The orchestrator is Claude Fable 5.2.

- **Candidates:** Claude Opus 5.5, GPT-6.2-Sol (effort high) and Gemini 4 Neon (high) all run the skill.
- **Judges:** cross-model. GPT-6.2-Sol judges Opus's outputs and Opus judges GPT's; no model judges its own.
- **Reviewers:** GPT-6.2-Sol as formalizer, adversarial reviewer and cold decoder; Gemini 4 Neon as Chinese
  reader and naturalness reviewer.

The method is si3–si6's: every expectation registered before any output of its probe; text changed only where
a probe or a review fails. 39 probes were registered in five batches, each with a recorded time and hash
(`eval/reports/si7-summary.md` §2).

**Who decided what** (`dev/inbox/si7/probes/resolutions.yaml`):

- **M1, the maintainer:** the two models take part.
- **O1–O8, the orchestrator under delegation.** For each product question it first took two independent answers,
  from the formalizer and from the Chinese reader. Where they agreed it decided; where they disagreed it did not.
- **Q1–Q4, open:** see "Open items".

**What the baseline showed.** The same ambiguity is raised where the reader acts and passed over where the
text describes system behaviour, on Opus and on GPT:

| | where the reader acts | in a description of system behaviour |
| --- | --- | --- |
| omitted actor after a handoff | AC-03: Opus 3/3, GPT 2/2 | AC-01: Opus 0/3, GPT 0/2 |
| 「3 次以上」 | BD-01: Opus 3/3, GPT 1/2 | BD-03: Opus 0/3, GPT 0/2 |

Gemini 4 Neon raises all four on the baseline. Gold G-A-001 and G-L-010 both describe system behaviour.

The cause is a rendering drift. `spec/rules.v0.yaml` says that in a description of system behaviour a missing
criterion or threshold is not raised. `SKILL.md` §5 lists 「文本只描述系统行为，不要求读者据此行动」 under
「不算真歧义」, which also covers a competing reading.

## Decision

Three exact replacements in `SKILL.md` (`build.py`, `VARIANTS["v6"]`). No rule ID, level, 「待确认」 category,
mode heading or ladder row changes.

**E1v — §5 「不算真歧义」 (G11, G10; O1).** After 「…按 CTC-P002 保持省略。」:

> 对只描述系统行为的文本，免于提出或报告的仅限于所缺的判据或阈值；这类文本中的竞争读法（如动作由谁执行、是否包含边界值）仍按 CTC-A005 处理。

**E3w — §5, a new paragraph before 「不算真歧义」 (G10; 012 M3, M8).**

> **交接之后省略的执行者**：前一个动作把通知、事件、任务、配置等交给另一个组件，其后另起的小句省略了执行者，而原执行者和接收方执行后一个动作在该场景下都说得通时，由谁执行是竞争读法，按 CTC-A005 处理。下列情形默认仍由原执行者执行，来源或上下文另有说明的除外：两个动作由「并」连成同一谓语；接收方是被通知的人，而文本描述的是某项功能自动执行的流程；后一个动作处理的是原执行者自己的对象，或是它原有工作的继续。两个动作都是发给读者的祈使步骤时，默认都由读者执行。

**E2 — CTC-L004 (G11; 012 M2).** 「来源的边界表述本身歧义且边界值会改变行为时」 becomes:

> 来源的边界表述本身歧义（「N 以上」「N 以下」是否含 N）且边界值会改变行为时，转 CTC-A005。

### Gate items (`000-design.md` §20)

| | E1v | E3w | E2 |
| --- | --- | --- | --- |
| failing input | BD-03 0/3 (Opus), 0/2 (GPT); gold G-L-010 2/3, 0/2 | AC-01 0/3, 0/2; AC-02 0/3, 0/2, 0/2 (Gemini); gold G-A-001 0/3, 0/2 | BD-01 1/2 and BD-02 1/2 on GPT (0/2 each on v4) |
| risk | the engineer who reads the description expects the wrong behaviour at the boundary value | on-call looks for the action on the wrong component | the third failure does or does not roll back |
| existing rules insufficient | the spec already says it; the rendering says more | with E1 alone AC-01 stays 0/3: the model reads the omitted actor as the sentence's subject | CTC-L004 routes an ambiguous boundary to CTC-A005 and names no word |
| test that fails before and passes after | BD-03 → 3/3, 2/2; G-L-010 → 3/3, 2/2 | AC-01 → 3/3, 2/2; AC-02 → 3/3, 2/2; G-A-001 → 3/3, 2/2 | BD-01, BD-02 → 2/2 on GPT |
| boundary | OR-03 (a vague threshold in a description) and PM-01 (a permission condition) are not raised | thirteen probes that expect no item (below) | BD-05 (「及以上」), BD-06, BD-07, BD-10 |

E3w is new normative text, not a clarification: the adversarial review classified it so and the orchestrator
agrees. E1v and E2 are clarifications.

Every clause of E3w is there because a run or a review failed without it (`cand/build.py`,
`review/adjudication.md`):

- **v1a, v1b (E1 only).** Fix the boundary half, not the actor half. v1b, which restructured the paragraph, raised
  the omitted object of a permission sentence once (ZA-01); the additive form is kept.
- **v2 (E3, no exclusions).** Fixes every target. Raises AC-15 and AC-13 in every run.
- **v3 (「另一个系统组件」).** Changes nothing: a qualifier inside the trigger does not bound it.
- **v4 (E3d, four hard exclusions).** Holds the boundaries. The naturalness review scored the paragraph 2 of 5;
  the adversarial review gave five counterexamples in which a hard exclusion silences a real ambiguity.
- **v5 (E3v, the exclusions as defaults; E2 added).** Holds on Opus and Gemini. On GPT two defaults leak
  (AC-17, AC-22: an actor item in 2/2 runs each).
- **v6 (E3w).** 「接收方是被通知的人」 for 「接收方只需知情」; 「或是它原有工作的继续」 added. Both leaks close.

## Alternatives considered

- **Restructure 「不算真歧义」 so that its fourth item is itself limited** (the adversarial review's wording; v1b).
  Not taken: ZA-01 regressed once, and the additive form works on all three models. The item still stands in the
  list; both cold decodes read the two sentences together without contradiction.
- **Hard exclusions (v4).** Rejected on the adversarial review's counterexamples; two are registered as AC-20, AC-21.
- **"May consider" evidence instead of defaults** (the adversarial review's wording). Not taken: with no firm
  exclusion Opus raised AC-15 and AC-13 in every run.
- **Implement 012 M8's 「并」.** Not done; see Q1.

## Verification

Full tables: `eval/reports/si7-summary.md`; every probe run: `dev/inbox/si7/probes/summary-table.md`.

- **Probes on v6**, scored on the registered expectations (Opus three runs, GPT two, Gemini one):

  | group | Opus base → v6 | GPT base → v6 | Gemini base → v6 |
  | --- | --- | --- | --- |
  | 12 probes that expect an item or finding | 23/36 → 36/36 | 14/24 → 24/24 | 16/18 (9 probes) → 12/12 |
  | 17 probes that expect none | 50/51 → 51/51 | 30/34 → 31/34 | 20/22 (11 probes) → 17/17 |
  | 5 regression probes from si6 | 15/15 → 15/15 | 8/10 → 10/10 | 10/10 → 5/5 |

  GPT's three misses on v6 are edits to the body of a trap (AC-15 twice, AC-17 once) with no item raised; it
  makes the same edits on the baseline.
- **Held-out probes.** AC-16 to AC-19 were registered before v4's first output, AC-23 and AC-24 before v6's, and
  none was used for the wording. All pass on v6 on Opus and GPT except AC-17's body edit above.
- **Gold replicates**, nine cases, cross-judged:

  | | base | v6 |
  | --- | --- | --- |
  | Opus (judge: GPT) | 21/27 | 27/27 |
  | GPT (judge: Opus) | 11/18 | 16/18 |
  | Gemini (judge: Opus) | not run | 9/9, one run |

  G-A-001: 0/5 → 5/5. G-L-010: 2/5 → 5/5. G-P-005: 2/5 → 5/5. GPT's two misses on v6 are G-A-003, an edit to a
  trap's body that it also makes on the baseline.
- **Full gold on v6**, 56 cases, one run each:
  - Opus: 0 deterministic errors; 55/56 (judge: GPT); naturalness 4.70; no severe over-edit. The miss is G-P-001:
    the output names example metrics inside a 「待确认」 item, which the baseline text's output does as well.
  - GPT: 1 deterministic error; 52/56 (judge: Opus); naturalness 4.68. The misses are G-A-003 and G-A-006 (body
    edits, also on base), G-T-101 (merges 「金丝雀发布」 into 「灰度发布」; 1 of 2 on base) and G-R-007 (below).
- **Registered failure: gold G-R-007 on GPT-6.2-Sol.** 「备份数据库后，将流量路由至备用集群。」, review mode,
  gold expects no finding. GPT reports the backup's missing success criterion (CTC-P003, WARNING) in 5 of 7 runs
  on v6 against 1 of 8 on the baseline. Opus: 0 of 7 on v6; Gemini: 0 of 1. Two ablations of v6 each raise GPT's rate (E3w with
  E2: 2/6; E1v alone: 2/6), so no single edit is the cause and no wording answers it.
- **Hard gates.** `tools/compare_skill.py` base → v6: all pass (`cand/gate-v6.json`). The file grows from 13 834 to
  14 164 characters (+2.4%), 232 to 234 lines.
- **Format.** `tools/check_skill.py`: 0 errors, 0 warnings. `skills-ref validate` on the packaged layout: `Valid
  skill` (skills-ref 0.1.5, through `tools/package.sh`). It had not been run since si3.
- **Reviews.** Product questions: one formal and two Chinese-reader answers. v4: adversarial, naturalness and cold
  decode. v6: a second cold decode. Rulings: `dev/inbox/si7/review/adjudication.md`.
  - The decode of v6 matches the intent on every probe but two, where it reads a fork (below, 37 and 38).
- **Self-hosting.** Opus, two runs each on base and v6; GPT, one run on v6. No finding on any run concerns the
  three edits. Opus reports 2 and 4 findings on base, 4 and 2 on v6; GPT reports 13 on v6.

## Limitations

- **The maintainer accepted v6 before the G-R-007 result existed**, and kept it once shown the result.
- **The orchestrator decided O1–O8.** They are not maintainer rulings.
- **Gemini 4 Neon ran v6 once**, after its quota was exhausted, and has no gold baseline; its v5 probe results
  are from two runs.
- **GPT and Gemini ran two replicates, Opus three.** A 2/2 is not a rate.
- **GPT has no baseline for 44 of the 56 gold cases.** Its four misses on the full run were checked against the
  baseline case by case; anything else that changed there would not have been seen.
- **The reviews of the wording are of v4.** v5 and v6 answer them; only the cold decode was repeated.
- **Probe scores are surface features.** Every parser miss and every edited body was read by hand; the scorer was
  corrected three times for output formats it did not know.
- **The gold corpus is still not human-reviewed** (decision 012).
- **E3w's first sentence is long**: three conditions before 「时」.

## Open items after si7

- **Resolved:** 012 G1 (run), G10 and G11.
- **For the maintainer** (`probes/resolutions.yaml`):
  - **Q1** — 012 M8 names 「随后／并」; the candidate makes 「并」 a default for the original actor. The formal
    review reads M8 literally; the Chinese reader, decision 010 and every run go the other way.
  - **Q2** — a notified person who can perform the second action (AC-06). Raised by GPT and Gemini on every
    version they ran; by Opus on v1b, v2 and v3 in every run, and not on base, v4 or v6.
  - **Q3** — standard mode (AC-11, BD-08): no text changed.
  - **Q4** — a boundary word inside a permission condition (PM-01): not raised by any model on any version.
- **Registered failure:** 36 — gold G-R-007 on GPT-6.2-Sol (above).
- **New:**
  - 37 — 「自己的」 does not fix the actor by itself. The cold decoder reads 「…随后删除自己的暂存目录」 as still
    ambiguous; the Chinese reader does not, and no model raises AC-13 or AC-18 on v6.
  - 38 — the sentence after a 「并」 predicate. The decoder asks who performs it; AC-19 passes on every model.
  - 39 — GPT-6.2-Sol edits the body of over-edit traps (AC-15, AC-17, OR-01 on base; gold G-A-003, G-A-006) and
    merges terms without confirmation (G-T-101). Not caused by si7; the skill does not hold this model to
    CTC-R001 as it holds the other two.
  - 40 — G-P-001: the two judges disagree on whether example metric names inside a 「待确认」 item break the
    invariant. `SKILL.md`'s own example has such a parenthesis.
  - 41 — CTC-P004 against CTC-L001 for a precondition set by a heading (self-hosting, Opus v6 r1 and GPT v6).
  - 42 — GPT's self-hosting review of v6: thirteen findings on text si7 did not touch, not adjudicated
    (`dev/inbox/si7/runs/outputs.jsonl`, run `si7-selfhost-v6-r1`, model `gpt`).
- **Still open from 006–012:** 1, 2, 7, 9, 17, 24, 25, 27 (in part), 28, 30 (in part), 10 (in part), 32–35; 012
  G2–G9.

## Consequences

- **`SKILL.md`** becomes `dev/inbox/si7/cand/v6/SKILL.md`, byte for byte.
- **`spec/rules.v0.yaml`:** A005's trigger takes the handoff cue; its exceptions take E1v and the four defaults;
  L004's exception names the two words; a revisions entry records these and what was not decided.
- **`tools/ctc_eval.py`:** `CTC_GPT_MODEL`, `CTC_GPT_EFFORT` and `CTC_GEMINI_MODEL` pin the models behind `gpt` and
  `gemini`. The defaults are unchanged, so earlier runs reproduce.
- **Decision 001's invocation lines** name `gpt-5.6-sol` and `gemini-3.7-flash-high`. si7 used `gpt-6.2-sol` and
  `gemini-4-neon-high` on the maintainer's instruction; 001 and `AGENTS.md` are not edited here.
- **Decision 012 M8** is implemented for 「，随后」 and not for 「并」 (Q1).
