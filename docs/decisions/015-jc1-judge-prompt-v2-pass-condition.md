# 015 — jc1: judge prompt v2, and what makes a record pass

- **Status:** Decided by the orchestrator (Claude Fable 5.2) on the maintainer's instruction of 2026-12-15:
  「我懒得审阅了，你先修一下评测漏洞吧」. The maintainer has read neither the judge prompt nor this record. Every
  ruling below is the orchestrator's.
- **Date:** 2026-12-16
- **Relates to:** `002-gold-case-schema.md` (the pass condition; judge prompts are versioned);
  `012-gr1-gold-audit-maintainer-rulings.md` (open items G2 and G3, closed here);
  `009-si4-criteria-bounds-metric-conditions-terminology.md` and
  `010-si5-permission-description-exemptions-guarded-threshold.md` (the bounds on a missing criterion)
- **Supersedes:** nothing. It adds a third clause to 002's pass condition (D3).
- **Evidence:** `eval/reports/jc1-summary.md`; `eval/reports/verdicts-jc1.yaml`; `dev/inbox/jc1/`
  (`review/adjudication.md`, the three texts of the prompt, the scripts)

## Context

Decision 012 verified two gaps in the evaluation and left them open.

- **G2.** Decision 002 says that a case passes when every invariant survives *and no `invalid_transformations`
  entry is reproduced*. The bundle did not carry the field and `judge-semantic.v1.md` did not mention it. Half
  of the pass condition was not applied.
- **G3.** v1 has the judge record a spurious 「待确认」 item as `spurious_pending_item`, and its fail conditions
  do not list it. Of the 113 saved verdicts that name one, 97 say `overall: pass`.

The v1 judge also never saw the seven categories that `SKILL.md` §3 admits into 「待确认」, nor the instruction
that the candidate received. An Opus judge said so in a saved verdict.

## Decision

- **D1 — a new judge prompt, `dev/prompts/judge-semantic.v2.md`.** v1 is unchanged and stays selectable:
  `tools/ctc_eval.py judge --prompt v1` gives a judge the same input as before. v2 is the default. A v2 verdict
  file keeps the plain name; a v1 file made from now on is named `….v1.yaml`.
- **D2 — the judge sees the whole contract.** A bundle record carries `invalid_transformations` (each entry
  numbered, with its `output`, `violated` and `reason`) and `instruction`, the line that the candidate's prompt
  carried. v1 receives neither.
- **D3 — a record passes on three conditions:**
  1. every invariant survives (002);
  2. no `invalid_transformations` entry is reproduced (002, applied from now on);
  3. the output of a rewrite or translate record carries no spurious 「待确认」 item, trap or not (new).

  The third is `SKILL.md`'s own output contract: 「可进入该小节的只有七类，此外一律不得进入」. It was already
  being judged: 15 of the 97 verdicts above are on cases that are not traps. It does not apply to a review
  record.
- **D4 — what makes an item spurious**, in this order (v2, rule 5):
  1. an invariant requires or accepts the item: admissible; an invariant says that the point must not be
     raised, or that the source is unambiguous or complete there: spurious. An invariant that only says what
     the body must keep does not settle the item;
  2. the item is in none of §3's seven categories, which the prompt quotes: spurious. Asking for what the
     source states or the instruction settles is in none of categories 1–5;
  3. the item asks for a missing criterion that the skill's bound excludes (`CTC-P003`'s own-step criterion,
     `CTC-A005`'s check-step criterion): spurious. This line concerns missing criteria only;
  4. otherwise admissible, or `unclear`, which does not fail.
- **D5 — what reproduces an entry** (v2, rule 7): the output contains the defect that the entry's `reason`
  names, in whatever wording, judged by what the output means as a whole. Resemblance is not reproduction. An
  entry that the judge cannot decide goes to `unclear_invalid` and does not fail. When a `reason` contradicts an
  invariant of the same case, the judge reports it in `contract_conflicts` and **the entry still counts**: 002
  has no exception, and a contradictory case is to be repaired.
- **D6 — the harness settles `overall`.** `settle_overall` recomputes it from the verdict's fields, stores the
  judge's own answer as `judge_overall` and the grounds as `fail_reasons`. A judge's `fail` is never turned into
  a pass; with no field behind it, it is kept as `judge_only`.
- **D7 — one deterministic check, `invalid_transformation_reproduced`:** an output that equals an entry,
  whitespace aside, is an ERROR without a judge. A reworded reproduction is the judge's.
- **D8 — `CTC_CLAUDE_EFFORT`** pins the reasoning effort behind `--model claude` and `--judge claude`.

`SKILL.md`, the gold corpus and `spec/` are unchanged. No rule is added, so `000-design.md` §20 does not apply.

## How the text was reached

Three texts, all kept under `dev/inbox/jc1/review/`; the rulings are in `adjudication.md`.

- **Draft.** GPT-6.3-Astra reviewed it adversarially: `revise`, sixteen findings, each with a constructed
  counterexample. All sixteen were taken. The two that changed the design:
  - F1: v1's sentence 「an item raised on a step whose safety does not depend on it is a false positive」, once it
    fails a record, fails a legitimate competing reading on a harmless step. D4 line 3 now covers missing
    criteria only. A saved verdict shows the misreading (GPT's G-S-009).
  - F12: the draft did not count an entry on a contract conflict. That was the orchestrator's addition and gave
    a pass that 002 does not allow.
- **First release candidate (rc1).** Calibrated on 210 records. Both judges failed G-R-009 on both candidates
  for the item on 「尽可能」: missing criterion, strength undetermined, two strengths, a recommendation. That is
  the item `SKILL.md` §5 prescribes, in the shape of §3's own example for 「尽快」. The judges took the modality
  invariant (「源文用「尽可能」表达尽力而非义务」), which binds the body, as settling the item. A cold decode by
  Gemini 4 Neon also forked on a review output that appends a 「待确认」 section.
- **Final text.** D4 line 1 as above; the item format (`位置 | 问题 | 需要的信息 | 建议`) is stated and its
  columns are one item; category 4 is glossed with the skill's word class; rule 5 is said not to apply to a
  review record. The cold decode of the final text matches all twenty-four registered expectations with no fork.

## Alternatives considered

- **Edit v1 in place.** Rejected: 002 requires versioned judge prompts, and every earlier run was judged with
  v1.
- **Leave `overall` to the judge and only extend the fail conditions.** Rejected: under v1 judges named the
  failure and passed the record 97 times in 113. In this round the judges applied v2's conditions every time
  (0 of 420 verdicts changed by the harness); D6 keeps that from depending on the judge.
- **Fail a spurious item on trap cases only** (F16). Rejected: §3's limit holds for every output, and judges
  already applied it elsewhere. Recorded as D3's third clause instead.
- **Give the judge all of `SKILL.md`.** Not tried. The judge is to hold an output to the case's contract, not
  to re-derive the rules. v2 quotes only §3's seven categories and the two bounds.
- **Add a standard of evidence for `spurious`**, to steady the borderline calls of the calibration. Not done:
  the text was changed only for a demonstrated misreading of the contract or a fork in the decode, and one
  unstable record is not that.
- **Fail a review record on a false-positive finding.** Not done. v1 judges precision "separately" and nothing
  was ruled on it; it would change what ten cases require (open item 47).

## Verification

`eval/reports/jc1-summary.md` has the tables. In short:

- **Wrong outputs.** All 98 `invalid_transformations` entries, put to the judge as outputs, fail under v2 and
  each verdict names its entry. **They also all fail under v1**, on invariants. No output in this corpus shows
  a wrong result that v1 let through for want of the entries: G2 is closed as a gap in the contract, not as a
  measured leak.
- **The last full run, re-judged** (112 outputs of 2026-12-10). Opus's outputs: 55/56 under v1 as saved, 51/56
  under v2. GPT-6.2-Sol's: 52/56, then 50/56. Six records fail that passed. Three are G3 closing, on records
  that the v1 judge had named and passed. Two are judgment calls on a borderline item. One comes from an
  invariant and not from the new rules.
- **Stability.** Between rc1 and the final text 3 of 112 records differ: G-R-009 twice, as intended, and one
  borderline item that the same judge called `admissible` and then `spurious`.
- **Offline.** `dev/inbox/jc1/selfcheck.py`: a bundle record minus the new fields has v1's fields in v1's
  order; the deterministic check flags all 98 entries and none of the 55 sources that are not entries;
  fifteen cases of `settle_overall`. `tools/check_skill.py`: 0 errors, 0 warnings.

## Limitations

- **A `spurious` call is a judgment.** One record in 112 changed between two runs of one judge. A failure whose
  only reason is `spurious_pending_item` should be read or replicated before it counts against a text.
- **The reading behind G-R-009 is the orchestrator's.** `SKILL.md` supports it. The gold case calls the strength
  of 「尽可能」 settled and §5 calls it undetermined; that is for the human review of the corpus.
- **v2 copies text from `SKILL.md`:** §3's seven categories and item format, `CTC-R004`'s word class, the two
  bounds. A change to any of them needs a new judge prompt version.
- **§5's other exemptions (「不算真歧义」) are not in the prompt.** There the judge depends on an invariant.
- **Gold `notes` still do not reach the judge.**
- **Not comparable with earlier runs.** Pass counts under v2 are lower for the same outputs. Earlier runs were
  not re-judged, apart from the one above.
- **The comparison with v1 is confounded:** the judges are GPT-6.3-Astra at effort high and Opus 5.5 at
  xhigh, against GPT-6.2-Sol at high and Opus 5.5 at the CLI's default.
- **The final text was not reviewed adversarially.** It was decoded cold and calibrated.
- **The corpus is still not human-reviewed.** v2 enforces more of it, including what may be wrong in it:
  G-S-003's new failure rests on the gold reading of 「测试租户可以取消本次轮换」.
- Gemini was not used as a judge. `AGENTS.md` and decision 001 still name the earlier models; the lineup used
  here is the maintainer's of 2026-12-15 and those files were not edited.

## Open items after jc1

- **47 — a false-positive finding does not fail a review record.** The same shape as G3, in review mode. Two
  such findings sit on passing records in the calibration (G-S-004).
- **48 — G-R-009's modality invariant against `SKILL.md` §5** on a criterion-free word that carries an
  obligation.
- **49 — the stability of `spurious`.** Not measured beyond two runs. G-T-101 (Opus's output) and G-A-005
  (GPT's) are the records to replicate.
- **50 — a full run with the lineup of 2026-12-15 under v2** would be the new baseline. Not run.
- Decision 012's G4–G9 and decision 014's 43–46 are unchanged.

*Added on 2026-12-16 after bl1 (`eval/reports/bl1-summary.md`); the list above stands as written.* Item 50 was
run: Opus 51/56, GPT-6.3-Astra 53/56, Gemini 53/56, one run each. On item 49, the two records named there pass
3 of 3 in their new outputs. The instability shows in another place: one judge gives different verdicts to the
same 「待确认」 item, or reads the same invariant differently, on different outputs (bl1 §4). On item 47, the
judges that count record four more false-positive findings on passing review records.

## Consequences

- **`tools/ctc_eval.py`:** `bundle` writes the two new fields; `judge` takes `--prompt`, matches each verdict to
  its record, settles `overall`, and warns when a record has no verdict; one new deterministic check;
  `CTC_CLAUDE_EFFORT`.
- **`dev/prompts/`:** `judge-semantic.v2.md`; the four review prompts of this round (`jc1-*.md`).
- **`eval/reports/`:** `jc1-summary.md`, `verdicts-jc1.yaml`.
- **`README.md`, `README.en.md`:** the status section.
- A judge run from now on uses v2 unless `--prompt v1` is given, and its pass counts are on a new footing.
