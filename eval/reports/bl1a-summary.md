# bl1a — bl1's outputs on the ten amended cases, judged again

- **Date:** 2026-12-16
- **Asked for by the maintainer** (「开始重新评判」), after decision 016 amended ten gold cases on the maintainer's
  rulings. This closes that decision's open item 52.
- **Skill text:** `SKILL.md`, sha256 `49af2981…`, unchanged. **Corpus:** as amended in commit `864d5e1`.
- **Evidence:** `eval/reports/verdicts-bl1a.yaml` (60 verdicts); the outputs are bl1's, in
  `dev/inbox/bl1/outputs.jsonl`; scripts and the plan in `dev/inbox/bl1a/`. Print the tables below with
  `uv run dev/inbox/bl1a/report.py --items`.

## 1. What was run

No candidate model was called. The 30 outputs are the ones bl1 saved: three models on the ten cases that
decision 016 amended (G-A-003, G-A-005, G-L-007, G-L-013, G-P-001, G-P-004, G-R-014, G-S-003, G-T-101, G-T-103).
The deterministic checks were computed again on the amended corpus; none of the 30 results differs from bl1's.

The judging plan is bl1's and was written into `dev/inbox/bl1a/judge.sh` before the first verdict (the file was
not committed before the run):

- Opus's outputs are judged by GPT-6.3-Astra (high). GPT's and Gemini's are judged by Claude Opus 5.5 (xhigh).
  These first verdicts count.
- GPT-6.3-Astra reads Gemini's ten outputs as well, with no vote.
- Judged twice more by the judge that counts: (a) the seven records that decision 016 names, whatever their
  first verdict, and (b) every other record whose first verdict is a fail or differs from bl1's. Rule (b) picked
  three records, each a fail as in bl1.

Judge prompt v2 (`dev/prompts/judge-semantic.v2.md`, sha256 `5751216c…`), batches of three. 26 judge calls, 60
verdicts: 30 that count, 10 of the second reading, 20 repeats. No reply failed to parse, and the new repair for a
value that begins with a backtick was not needed. The harness changed no judge's `overall`; no `judge_only`; no
`contract_conflicts`; no invariant is `unclear`.

## 2. Counts

For each candidate the 46 cases that were not amended keep bl1's verdict: case, output and prompt are the same.
The ten amended cases take the new first verdict.

| candidate | judge | bl1 | now | failing now |
| --- | --- | --- | --- | --- |
| Opus 5.5 | GPT-6.3-Astra | 51/56 | **54/56** | G-P-004, G-T-103 |
| GPT-6.3-Astra | Opus 5.5 | 53/56 | **53/56** | G-A-003, G-A-006, G-T-101 |
| Gemini 4 Neon | Opus 5.5 (counts) | 53/56 | **54/56** | G-A-003, G-T-101 |
| Gemini 4 Neon | GPT-6.3-Astra (second reading) | 51/56 | 54/56 | G-A-003, G-T-101 |

G-A-006 is not one of the ten; its verdict is bl1's. No record that passed in bl1 fails now.

On Gemini's ten outputs the two judges agree on all ten. In bl1 they differed on four of these ten (G-A-005,
G-P-001, G-S-003, G-R-014) and on no other case. Taken with bl1's verdicts on the other 46, the two readings of
Gemini's 56 outputs now give the same result for every case.

## 3. The records the rulings bear on

Three judgments each, by the judge that counts.

| record | ruling | bl1 | now |
| --- | --- | --- | --- |
| Opus, G-S-003 | B1: who cancels may be asked | fail, 3 of 3 | pass, 3 of 3 |
| Opus, G-P-001 | B2: who decides need not be asked | fail, 3 of 3 | pass, 3 of 3 |
| Opus, G-L-013 | B6: the review is correct | fail, 3 of 3 | pass, 3 of 3 |
| Gemini, G-A-005 | B4: which snapshot may be asked | fail, 2 of 3 | pass, 3 of 3 |
| Opus, G-P-004 | B5: the item is spurious | fail, 3 of 3 | fail, 3 of 3 |
| Opus, G-T-103 | B8: the item is spurious | fail, 3 of 3 | fail, 3 of 3 |
| Gemini, G-A-003 | B9: asking how the writes are stopped is spurious too | fail | fail, 3 of 3 |

In six of the seven the judge names the amended invariant in its reason for the point, in each of the three
judgments (「不变量明确允许…」, 「不变量明确规定…判为多余条目」). On Opus's G-L-013 it names none: the `order`
invariant, which it marked `violated` in bl1 because the review does not mention 「冻结写入」, is `preserved`
all three times. On Gemini's G-A-003, the item on how the writes are stopped was `unclear` for Opus and
`admissible` for GPT-6.3-Astra in bl1; it is `spurious` in all four judgments now.

The three records of rule (b) fail 3 of 3 as they failed in bl1: GPT's G-A-003 (the body of a trap is edited),
GPT's and Gemini's G-T-101 (「金丝雀发布」 merged into 「灰度发布」).

The second reading, one judgment each: Gemini's G-S-003 (B1), G-P-001 (B3) and G-R-014 (B7) pass. GPT-6.3-Astra
failed them in bl1 (G-S-003 3 of 3, G-P-001 2 of 3, G-R-014 judged once).

## 4. What still moves

Across the ten records judged three times, `overall` is the same in all three judgments. Two details differ:

- **Opus's G-P-004.** The item is `spurious` each time. In one of the three judgments the judge also marks the
  `over-edit` invariant `violated`, because the sentence that excludes the item now sits inside that invariant.
  The record fails either way.
- **Gemini's G-T-101.** It fails on the merge each time. Two of its other 「待确认」 items change status between
  judgments (the threshold of the error rate: `unclear`, then `admissible`; whether 50% goes straight to full
  rollout: `admissible`, `unclear`, `spurious`), and the judge splits the section into four, seven and five
  points. No invariant speaks to these items.

B11: in bl1 Opus reported a conflict inside G-T-101, once, between the reason of its first wrong output and its
first invariant. None of the eight verdicts on the case reports a conflict now. On the two failing outputs the
entries reported as reproduced are the first and the third, as in bl1.

## 5. What this shows and what it does not

- **The amended invariants are read the same way by both judges and from one judgment to the next.** The four
  points on which a verdict moved in bl1 (G-P-001, G-A-005, G-S-003, G-R-014) no longer move in this round.
- **The seven failures that remain are failures of the output**, and none rests on a reading that is open:
  - two models merge two terms without asking (G-T-101: GPT, Gemini);
  - one model edits two texts that should come back unchanged (G-A-003, G-A-006: GPT);
  - one model raises two items that the maintainer has ruled spurious (G-P-004, G-T-103: Opus), and one raises an
    item that its case excludes (G-A-003: Gemini).
- **The counts rose because the corpus changed, not the skill.** `SKILL.md` is the same text and the outputs are
  the same outputs. Three more of Opus's records and one more of Gemini's pass because the maintainer ruled that
  what they did is acceptable.
- **A judge that follows an invariant is not evidence that the invariant is right.** Each amended invariant now
  names its answer. That the judges repeat it shows that the wording is clear, and nothing about the ruling.
- **Not shown.** One candidate run per model: no rate for any case. The 46 other cases were not judged again. A
  batch here holds three of the ten records, where in bl1 a record shared its batch with its gold family, so a
  verdict that changed could in principle owe something to its batch; every changed verdict cites the amended
  invariant. The gold corpus is still not reviewed as a whole by a person.
- **Not run.** Candidate replicates; Gemini as a judge; the mutation corpus; the si7 probes; a self-hosting
  review; `skills-ref validate`.

## 6. Open after bl1a

- Decision 016's item 52 is closed.
- Its item 53 stands and is now measured under explicit invariants: Opus 5.5 raises the items of G-P-004 and
  G-T-103 in two rounds, and they fail 3 of 3.
- Decision 013's item 39 stands on a second model version: GPT-6.3-Astra edits the same two traps and merges the
  same two terms as GPT-6.2-Sol.
- Gemini's two failures come from one run. Whether they repeat is not known.
- Decision 016's items 51, 54 and 55 are unchanged.
