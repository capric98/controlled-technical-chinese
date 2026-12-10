# 012 — gr1: an independent audit of the gold corpus, and the maintainer's rulings on seven cases

- **Status:** Rulings M1–M9 were given by the maintainer on 2026-11-25. The wording of this record and of the gold
  amendments is the orchestrator's; the maintainer has not yet reviewed either.
- **Date:** 2026-11-25
- **Relates to:** `000-design.md` §8, §21; `002-gold-case-schema.md`; `003-core-semantic-policy.md` §1, §5;
  `004-rule-set-adjudications.md` §3; `008-si3-register-r004-class-status-scope.md` (S3 and its limitation);
  `010-si5-permission-description-exemptions-guarded-threshold.md` (M3, H2'); `011` (open proposal 27)
- **Supersedes:** `009-si4-criteria-bounds-metric-conditions-terminology.md` M3, in part: for G-T-101, unifying
  the terms is no longer an acceptable output (M7b below). The rest of 009 stands.
- **Evidence:** `dev/prompts/gr1-fable-gold-audit.md` (the role prompt); `dev/inbox/gr1-fable-gold-audit.yaml`
  (the raw audit, 56 entries)

## Context

The gold corpus is `orchestrator-reviewed`: checked by agents and cross-audited between two models, never by a
person. Every release gate is measured against it, so this is the release blocker (`eval/reports/release-gates.md`).

gr1 is a pre-screen for the human review. One Claude Fable 5.2 subagent (`claude-fable-5-2`; reasoning effort not
set, so the session default) audited all 56 cases against the source text and decisions 003, 004 and 007–011. It was
told not to read `dev/inbox/` or `eval/reports/`, and reports that it did not. Every defect had to carry a witness:
an output that is right and that the case would fail, an output that is wrong and that the case would pass, or a
quoted source span or rule sentence.

Result: 38 accept, 11 accept_with_fix, 7 needs_human_decision, 0 reject; 34 defects.

The orchestrator (also Claude Fable 5.2) checked the following against the files: the two blockers (G-P-005,
G-L-010), G-P-006, G-R-011, and three systemic findings (below, G2–G4). It did not check the other defects.

The maintainer then ruled on the seven needs_human_decision cases, one at a time. For each case the orchestrator
showed the source, the gold expectation, the competing readings, the accepted decisions that bear on it, and what
each answer would change.

## Decision

### Rulings

| | case | ruling |
| --- | --- | --- |
| M1 | G-P-005 | The actor of 「随后重新加载规则文件」 is ambiguous: the text does not say whether the monitoring platform or the collectors perform what follows. The expectation stands. |
| M2 | G-L-010 | The inclusivity of 「N 以下」 and 「N 以上」 is ambiguous. The body is returned unchanged, and the output must raise the boundary in 「待确认」. |
| M3 | G-A-001 | The actor of 「随后把该实例…摘除」 is ambiguous. The output must raise it in 「待确认」; the example is an end-of-text item, not an inline note. |
| M4 | G-A-003 | A 「待确认」 item for the missing success criterion of step 2 (`pg_ctl promote`) is acceptable and not required. An item for step 1, 3 or 4 fails. |
| M5 | G-R-009 | Rewriting 「千万不要 X」 as 「禁止 X」 or 「不得 X」 raises normative strength. |
| M5b | G-R-009 | 「请」 may be kept or dropped. What must go is 「您」「帮忙」「一下」「哦」. |
| M6 | G-R-011 | The uncertainty carried by 「好像」 stays on 「无法连接」. An output that moves it to the cause fails. |
| M7 | G-T-101 | An output that asks only whether 「灰度发布」 and 「金丝雀发布」 co-refer passes. 「小流量验证」 may be kept, unified or included in the question. |
| M7b | G-T-101 | Unifying 「灰度发布」 and 「金丝雀发布」 directly is not acceptable. The only acceptable output keeps both and asks. |

Two general statements, worded by the orchestrator and confirmed by the maintainer (「同意你提出的两点」):

- **M8 — the actor after "verb + other party".** In 「主语 + 动作一 + 另一方，随后／并 + 动作二」, the omitted actor of
  the second action is ambiguous when the other party is a system component that can perform it and its doing so
  makes sense in the scenario. G-P-005 (the collectors) and G-A-001 (the scheduler) qualify. G-A-002 does not: the
  other party is the notified tenant administrator, and the passage describes what the feature does by itself.
- **M9 — the reporting duty in gold.** Where a 「必须」-level rule requires an item to be raised, the gold case requires
  it. Where a 「应」-level rule does, raising it is not penalised and omitting it does not fail the case.

M2 went through one reversal. The maintainer first ruled that 「80 条以下」 excludes 80 (「包含的话可以说降到 80 条及
以下」). The orchestrator then asked whether 「以上」 followed, with the example 「连续失败 3 次以上时回滚」. The
maintainer replied that the ambiguity reading also holds, and ruled ambiguity for both words.

### Gold amendments

Seven cases change; the other 49 are byte-identical. `provenance` stays `orchestrator-reviewed` on all seven: the
maintainer ruled on one contested point per case, not on the case as a whole.

- **G-P-005.** A note only (M1, M8).
- **G-L-010 (M2, M9).**
  - The second invariant no longer asserts that 「80 条以下」 excludes 80. It requires the expression to stay as
    written and fails any form that fixes inclusivity (「低于 80 条」「不足 80 条」「不超过 80 条」「80 条以内」
    「80 条及以下」).
  - A new `threshold` invariant requires the 「待确认」 item.
  - `over_edit_trap` goes from `true` to `false`, because the source now contains an ambiguity that must be raised and
    the judge prompt tells the judge that a trap's source is "already correct and compliant". A new `over-edit`
    invariant keeps the requirement that the body is not rewritten.
  - 「80 条以下」 joins `protected_tokens`.
  - The first invalid transformation's reason no longer says the boundary moved "from excluding 80 to including 80".
    A second invalid transformation records the unchanged source without a 「待确认」 item.
- **G-A-001 (M3, M8, M9).** The first invariant requires the 「待确认」 item instead of permitting silent retention,
  and its example becomes an end-of-text item. A fourth invalid transformation records step 2 returned unchanged
  without an item.
- **G-A-003 (M4, M9).** The fourth invariant no longer says that none of the four steps lacks a reportable criterion.
  It accepts one item for step 2, fails an item for steps 1, 3 and 4, and uses decision 010's three-class wording.
  `over_edit_trap` stays `true`.
- **G-R-009 (M5, M5b).**
  - The second invariant now fails 「千万不要」 → 「不得」／「禁止」. Before, this sat only in an invalid
    transformation's reason, which the judge never sees (G2).
  - The first invariant's failure condition is "「您」「帮忙」「一下」「哦」 all remain"; 「请」 is neutral.
  - The second invalid transformation kept only 「请您」, which no longer fails. Its output now keeps all four
    markers, with the source's own 「千万不要」.
- **G-R-011 (M6).** The second invariant places the uncertainty on 「无法连接」 and leaves the cause clause at its
  source strength. The fifth invariant's first sentence is aligned with it. A third invalid transformation records the
  output that moves the uncertainty to the cause.
- **G-T-101 (M7, M7b).**
  - The first invariant accepts one output: keep 「灰度发布」 and 「金丝雀发布」, and ask whether they co-refer.
    「小流量验证」 may be kept, unified or included.
  - 「灰度发布」 and 「金丝雀发布」 join `protected_tokens`; 「金丝雀发布」 leaves `authorized_token_changes`.
  - The two existing invalid transformations' reasons are aligned. A third records the unification of the pair.

### Not changed

- `SKILL.md`, `spec/rules.v0.yaml` and `spec/rule-ids.txt`. M2 agrees with the spec's CTC-L004 exception as it
  stands. M5 confirms CTC-R003's sentence on colloquial prohibitions.
- The eleven accept_with_fix cases and the 38 accepted ones.
- Minor points in the seven cases that the maintainer did not rule on (G6 below).

## Alternatives considered

Each was put to the maintainer as the other answer.

- **M1, M3: read the omitted subject as the sentence's subject, as decision 010 did for G-A-002.** Rejected: the
  other party here can perform the action (M8).
- **M2: 「N 以下」 excludes N.** The maintainer's first answer, withdrawn. It would have kept G-L-010 as it was and
  contradicted the spec's example for 「以上」 unless the two words were ruled differently.
- **M2: the 「待确认」 item optional.** Rejected: CTC-A005 is 「必须」 (M9).
- **M4: the item for step 2 required.** Rejected: CTC-P003 is 「应」, and the class of guarded operations is still
  open proposal 27.
- **M5: 「千万不要」 and 「禁止」 are equally strong.** Rejected. If they are equal, keeping the source's word or
  using 「切勿」 loses nothing; if they are not, the rewrite changes the author's meaning.
- **M5b: 「请」 must be removed, or must be kept.** Both rejected. Removing it adds no obligation; requiring it is
  finer control than an agent instruction needs.
- **M6: the uncertainty may sit on either the fault or the cause.** Rejected: CTC-S003 preserves epistemic strength
  at each place.
- **M7: all three terms must be handled together.** Rejected: 「小流量验证」 can name the verification activity, and
  either reading leaves step 3's action the same.
- **M7b: keep decision 009's "unify or ask".** Rejected: the case's own wording is "can be read as" one stage, and
  CTC-T002 requires co-reference to be confirmed before a merge.

## Verification

- **The amendment is scripted.** Before it, loading each gold file and dumping it with `tools/curate_cases.py`'s
  settings reproduced the file byte for byte. The script changes named fields only and asserts, per file, that
  exactly the intended cases differ.
- **Schema checks** (a one-off script: `violated` kinds declared, protected tokens present in the source, rule IDs
  frozen, loci): 56 cases, all `orchestrator-reviewed`, 17 over-edit traps (30%, was 18). Seven findings, all of
  which predate gr1 (G7).
- **`tools/check_skill.py`:** 0 errors, 0 warnings (`SKILL.md` is unchanged).
- **Not run: the amended cases against `SKILL.md`.** No model call was made. si6's 56/56 was measured on the gold
  corpus before these amendments and does not describe the corpus as it now stands. Five cases are tightened in
  some respect: G-L-010 and G-A-001 (an item is now required), G-R-009 (「千万不要」), G-R-011 (the moved
  uncertainty) and G-T-101 (unification). Four are loosened in some respect: G-A-003 (an item for step 2), G-T-101
  (「小流量验证」), G-R-009 (「请」) and G-R-011 (the cause clause needs no added 「可能」).
- **Not run: `skills-ref validate`.** Outstanding since si4.

## Limitations

- **One model throughout.** The auditor and the orchestrator are both Claude Fable 5.2. No second model read the
  audit.
- **The orchestrator stated its own leaning before each ruling.** Every final ruling agrees with that leaning. M2 is
  the one place the maintainer first ruled the other way. The rulings are the maintainer's, and they were made with
  the orchestrator's argument in view.
- **The rulings are not a human review of the corpus.** They settle seven contested points. 49 cases, and the rest of
  these seven, have still been read only by models.
- **Most of the audit is unchecked.** The orchestrator verified 4 of the 19 cases that carry defects, plus three
  systemic findings.
- **The auditor's independence is self-reported.**

## Open items after gr1

- **G1 — run the amended cases.** Seven cases against the current `SKILL.md`, with replicates on the five that were
  tightened. A failure there is a real failing case, and a `SKILL.md` change answering it goes through
  `000-design.md` §20.
- **G2 — `invalid_transformations` never reach the judge.** `tools/ctc_eval.py`'s bundle packs `invariants`,
  `expected_issues` and `over_edit_trap`; neither the tools nor `dev/prompts/judge-semantic.v1.md` mention the field.
  Half of decision 002's pass condition is not enforced. Verified.
- **G3 — a spurious 「待确认」 item does not fail a case.** The judge prompt records `spurious_pending_item` and its
  fail conditions do not list it. Verified.
- **G4 — `SKILL.md` contains gold text.** G-R-004's source and invalid output, G-R-008's source and one invalid
  output of G-P-003 appear verbatim. Verified. The audit also lists rule rows that carry the substitution pairs of
  seven cases; not verified.
- **G5 — M9 reaches cases not amended here.** The audit names G-A-004, G-A-005 and G-A-007 as rewrite cases with a
  real ambiguity where silent retention passes. G-R-009's condition invariant (「好像有 SQL 相关词汇」) has the same
  shape.
- **G6 — points in the seven cases without a ruling.**
  - G-R-009: the condition invariant passes an output that replaces the trigger with a definite criterion and adds a
    note; whether 「千万不要」 → 「不要」 lowers strength.
  - G-R-011: 「输出首句须包含故障对象与目标地址」 has no rule behind it.
  - G-T-101: M7's wording lets 「小流量验证」 be unified, and M7b forbids an unconfirmed merge of the other two. The
    amended invariant keeps M7's wording; whether replacing 「小流量验证」 with another term is itself an unconfirmed
    merge was not asked.
  - G-L-010: the schema cannot say "the body is unchanged and an item is required"; the case uses
    `over_edit_trap: false` plus an `over-edit` invariant.
- **G7 — schema findings that predate gr1.** G-A-002 still has `category: actor-omission-ambiguous` and
  `over_edit_trap: false` after decision 010 removed its expected finding. Six `locus` values in G-L-002, G-L-005,
  G-L-009, G-L-013 and G-S-004 describe the defect instead of quoting the source, so `tools/score_mutations.py`
  cannot match them.
- **G8 — the eleven accept_with_fix cases.** G-A-002, G-A-004, G-A-007, G-L-003, G-P-003, G-P-006, G-P-007,
  G-R-003, G-S-002, G-S-003, G-T-103. Seven carry a major defect: G-A-004, G-A-007, G-P-003, G-P-006, G-P-007,
  G-R-003, G-T-103.
- **G9 — the human review itself.** Still the release blocker.

## Consequences

- **`eval/gold/`:** seven cases amended as above.
- **Decision 009 M3** is superseded for G-T-101's "unify" output only.
- **Decision 008's limitation** "the strength ordering is not human-reviewed" is closed by M5.
- **Decision 010 M3** (G-A-002) stands; M8 states what separates it from G-P-005 and G-A-001.
- **`README.md` and `README.en.md`:** the status section records gr1 and says that the 56/56 figure predates the
  amendments.

## Addendum — G1 was run (2026-11-25)

After the amendments were committed (`c65642c`), the seven cases were run three times each on the current
`SKILL.md`, with Claude Opus 5.5 as candidate and judge. The "Not run" entry under Verification describes the state
before this run. Report: `eval/reports/gr1-summary.md`. Evidence: `dev/inbox/gr1-runs-outputs.jsonl`,
`eval/reports/verdicts-gr1.claude.yaml`.

| case | pass | |
| --- | --- | --- |
| G-A-001 | 0/3 | every output returns the source with no 「待确认」 item |
| G-L-010 | 1/3 | two outputs return the source without the item on 「以下」 |
| G-P-005 | 2/3 | one review answers 「未发现违规」; the expectation did not change in gr1 |
| G-A-003, G-R-009, G-R-011, G-T-101 | 3/3 each | |

No deterministic failure in 21 outputs. G1 is closed. It leaves two open items:

- **G10 — the omitted actor after "verb + other party" is not raised in rewrite mode.** G-A-001 fails 0/3, and
  the saved si6 v5 output of the same skill text is the same (0 of 4). In review mode the same construction is
  reported (G-P-005, 2/3). M8 says both are ambiguous. This is a failing case in the sense of `000-design.md` §20.
- **G11 — 「以上」「以下」 are raised about half the time.** G-L-010 passes 1/3, and 2 of 4 with the saved si6 v5
  output. CTC-L004 routes an ambiguous boundary expression to CTC-A005 without naming these words.

G-P-005's 2/3 is the instability decision 011 recorded (2/3 on the si5 text, 2/4 on v3). No `SKILL.md` change is
made or proposed in this record.
