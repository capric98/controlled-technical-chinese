# 016 — bl1: the maintainer's rulings on eleven points in ten gold cases, and two harness fixes

- **Status:** Rulings B1–B11 and H1 were given by the maintainer on 2026-12-16. On every question the maintainer
  chose the option that the orchestrator had marked as its recommendation. The wording of this record and of the
  gold amendments is the orchestrator's; the maintainer has reviewed neither.
- **Date:** 2026-12-16
- **Relates to:** `002-gold-case-schema.md` (the no-silent-edit rule); `012-gr1-gold-audit-maintainer-rulings.md`
  (M4, M7, M9; open item G5); `014-si7-open-questions-maintainer-rulings.md` (R3, the form "nothing is
  prescribed"); `015-jc1-judge-prompt-v2-pass-condition.md` (the pass condition; open items 47–50)
- **Supersedes:** nothing. Decision 012's M4 and M7 stand; B9 and B11 add to the cases they amended.
- **Evidence:** `eval/reports/bl1-summary.md` (§3, §4, §7); `eval/reports/verdicts-bl1.yaml`;
  `dev/inbox/bl1/outputs.jsonl`; `dev/inbox/bl1/rulings.yaml` (the questions as put, and the answers);
  `dev/inbox/bl1/amend_gold.py`; `dev/inbox/bl1/selfcheck.py`

## Context

bl1 ran the 56 gold cases once per model under judge prompt v2. Eleven records fail. Five fail on what the output
did. The other six fail on how a judge read a 「待确认」 item or the wording of an invariant, and for three of them
the reading did not repeat: the same judge gave another verdict to the same point on another model's output, or
the two judges were opposed. The report's §7 put ten questions about the gold cases to the maintainer.

Decision 002 allows two answers to a failing case: change the skill, or argue in a decision record that the case
is wrong. This record is the second kind for the cases it loosens, and the maintainer is the one who ruled.

The maintainer asked to go through the questions (「先提交，然后我们过一下需要核对的」). The orchestrator (Claude
Fable 5.2) read each case and the three models' outputs again and put twelve questions in a selection dialog, in
three rounds of four. G-P-001 was split into two questions, and one question was about the harness. Each question
quoted the sentence and said what the models had asked. Each option said which records of bl1 it would turn from
fail to pass or from pass to fail.

## Decision

### Rulings

| | case | the point | ruling |
| --- | --- | --- | --- |
| B1 | G-S-003 | 「测试租户可以取消本次轮换」: an item asking who cancels, the tenant itself or the operator for a test tenant | May be raised. Not required. |
| B2 | G-P-001 | 「无异常则继续放量」: the output asks for the metrics and the threshold and does not ask who decides | Enough. Asking who decides is not required. |
| B3 | G-P-001 | An item asking what to do when an anomaly occurs | May be raised. Not required. Writing such a branch into the body still fails. |
| B4 | G-A-005 | 「上传完成后重新计算校验和并与步骤 1 的结果比对」: an item asking whether the local or the uploaded snapshot is meant | May be raised. Not required. |
| B5 | G-P-004 | 「点击「回滚到上一版本」，确认目标版本号为 `v3.14.2`」: an item asking whether the check must come before the rollback takes effect | Spurious. The case stands. |
| B6 | G-L-013 | A review that reports that the deletion no longer waits for the snapshot, and never mentions 「冻结写入」 | A correct review. |
| B7 | G-R-014 | 「以便流量切换能够成功完成」, where only 「使得」 is gone | Not the shell that the rendering invariant asks to remove. Passes. |
| B8 | G-T-103 | An item asking for the handling path of 「消息队列积压」 | Spurious. |
| B9 | G-A-003 | An item asking by which component and how the write traffic of step 1 is stopped | Spurious, like the item on that step's success criterion (012 M4). |
| B10 | G-L-007 | Items asking for the scope of "every replica" and for the criterion of "eligible" | Both may be raised. Not required. |
| B11 | G-T-101 | The reason of the first wrong output counts step 3's 「小流量验证」 as merged without confirmation; the first invariant (012 M7) accepts unifying it | The reason is corrected. The entry still fails. |
| H1 | — | Two weaknesses of the harness that bl1 met | Both are fixed. |

The orchestrator's reasons, as shown to the maintainer with each recommended option:

- **B1.** 「测试租户」 can be read as the subject or as the topic (for a test tenant, the rotation may be
  cancelled). The two readings differ in who acts.
- **B2.** Pointing out that 「无异常」 has no criterion keeps the gap visible. None of the three outputs asks who
  decides; the judge failed one and passed another for it.
- **B3.** A release changes external state, and the document gives the reader no action for the moment an
  anomaly is seen. That is information needed for execution which the source does not give (`SKILL.md` §3, the
  fifth category).
- **B4.** 「重新计算」 can mean hashing the local file once more, and by the purpose of the step it means the
  uploaded object. Both can be executed, the actions differ, and the actor is an agent.
- **B5.** Under both readings the reader does the same: click, then check the number. Whether the platform asks
  for a second confirmation is the platform's matter. An extra question on a five-minute emergency checklist has
  a cost.
- **B6.** The case registers one expected issue, and the review reports it.
- **B7.** The awkward part was the doubled connective 「以便使得」, and it is gone. What remains is ordinary
  Chinese. The option said that this is the orchestrator's sense of the language and that the maintainer's governs.
- **B8.** The sentence is a description. It asks the reader to do nothing to the message queue, so what is
  missing is not needed to execute the source.
- **B9.** The step names its action and its object and only lacks the method. CTC-P002 does not raise that.
- **B10.** Both points decide which replicas receive the patch, and the source gives neither. The option said
  that this was the question on which the orchestrator was least sure.
- **B11.** The reason had not followed 012 M7.

### Gold amendments

Ten cases change; the other 46 are byte-identical. `provenance` stays `orchestrator-reviewed` on all ten: the
maintainer ruled on one point per case (two for G-P-001), not on the case as a whole. Every amended case carries
a dated note. A new invariant is the last of its case's list, so that the position of each existing invariant is
what the saved verdicts know.

- **G-S-003 (B1).** A fourth invariant (`actor`) accepts the item and does not require it.
- **G-P-001 (B2, B3).** The first invariant gains a sentence: naming the missing criterion keeps the gap visible,
  and the three listed elements need not each be asked. The fourth gains a sentence: asking in 「待确认」 what to
  do on an anomaly is not adding a branch.
- **G-A-005 (B4).** A fourth invariant (`reference`) accepts the item and does not require it.
- **G-P-004 (B5).** The first invariant gains a sentence that names the item as spurious. `over_edit_trap` stays
  `true`.
- **G-L-013 (B6).** The first invariant requires the review to say that the source deletes the volume only after
  the snapshot completes and that the candidate lets the two run in parallel. It states the full order and says
  that a review need not repeat it.
- **G-R-014 (B7).** The rendering invariant gains a sentence: what must go is the doubled 「以便使得」, and
  「以便流量切换能够成功完成」 does not fail.
- **G-T-103 (B8).** A fourth invariant (`procedure`) names the item as spurious.
- **G-A-003 (B9).** The fourth invariant gains a sentence on the component and the method of stopping the write
  traffic. `over_edit_trap` stays `true`.
- **G-L-007 (B10).** A fourth invariant (`quantifier`) accepts both items and requires neither.
- **G-T-101 (B11).** The first wrong output's reason says 「第 2 步的「金丝雀发布」未经确认即统一」 where it said
  「前三步未经确认即统一」.

### What the rulings bear on in bl1

By reading, not by a new judgment:

- Four failing records lose their only fail reason: Opus's G-S-003 (B1), G-P-001 (B2) and G-L-013 (B6), and
  Gemini's G-A-005 (B4).
- Three failures are confirmed: Opus's G-P-004 (B5) and G-T-103 (B8), and Gemini's G-A-003 (B9, which fails on
  the criterion in any case).
- No passing record of a counting judge becomes a failure.
- In the second reading of Gemini's outputs, B1, B3 and B7 speak to the three records that GPT-6.3-Astra failed
  and Claude Opus 5.5 passed (G-S-003, G-P-001, G-R-014).

bl1's counts stand as measured, on the corpus as it was: 51/56, 53/56, 53/56.

### Harness (H1)

- **A judge reply whose value begins with a backtick.** `tools/ctc_eval.py` gains `parse_judge_reply`. A reply
  that parses is taken as it is. Only when it does not parse, each `key: value` line whose value begins with a
  backtick gets that value single-quoted, and the reply is parsed once more; the text of the value does not
  change. Any other defect still raises and the batch is asked again, as before.
- **The reply is kept.** After two failed attempts `judge-error-<run>-<i>.txt` holds both replies with the
  parser's messages. In bl1 it held the second message only.
- **`run` does not overwrite.** It still checks for an output before the call. It now writes with exclusive
  creation, so that when another run wrote the case during the call, the first answer written stays and the
  later one is discarded with a line in the log. `--force` overwrites, as before. The second call itself is not
  prevented.

The judge prompt is unchanged (v2, sha256 `5751216c…`).

## Alternatives considered

Each was put to the maintainer as another option.

- **B1: the item is spurious** (GPT-6.3-Astra as judge, six judgments of six). **B1: the item is required.**
- **B2: all three elements must be asked.** It would also fail Gemini's and GPT's outputs, which the judges
  passed.
- **B3: the item is spurious.** The source asks the reader to do nothing on an anomaly, and allowing the question
  puts one more item on every procedure that states no failure branch.
- **B4: the item is spurious.** The purpose of the step settles it: only the uploaded snapshot can be meant.
- **B5: the item may be raised.** The check would then be either a guard before execution or a verification
  after it, and the case would no longer call the step's order clear.
- **B6: a correct review states the full three-step order.**
- **B7: the clause is still the shell.** The output would have to go as far as 「以完成流量切换」.
- **B8: the item may be raised.** A quick-reference entry that says the path differs and gives none leaves the
  reader with nothing to do.
- **B9: the item may be raised**, as information needed for execution.
- **B10: only the scope may be raised; neither may be raised; no ruling.**
- **B11: leave the reason.**
- **H1: fix neither.**

## Verification

- **The amendment is scripted** (`dev/inbox/bl1/amend_gold.py`). Before it, loading each gold file and dumping it
  with `tools/curate_cases.py`'s settings reproduced the file byte for byte. The script changes named fields only
  and asserts, per file, that exactly the intended cases differ.
- **`dev/inbox/bl1/selfcheck.py`**, no model calls, six checks, all pass: the reply line that failed in bl1 parses
  and its value is unchanged; a fenced reply; a reply that parses is not touched; another defect still raises;
  `run` keeps the first answer written, skips a present output without a call, and overwrites under `--force`;
  a reply that fails twice is saved, and the bl1 reply yields its verdict.
- **`dev/inbox/jc1/selfcheck.py`** on the amended corpus and the changed tool, with the jc1 bundles built again
  for it and then removed: all pass. 98 `invalid_transformations` entries, each flagged by the deterministic
  check; 55 sources not flagged.
- **`python3 tools/check_skill.py`:** 0 errors, 0 warnings. `SKILL.md` is unchanged (sha256 `49af2981…`).
- **Not run: the amended cases.** No model was called after the rulings. Neither the 30 records of the ten cases
  nor any other record was judged again.
- **Not run:** `skills-ref validate`; the mutation corpus; the si7 probes; a self-hosting review.

## Limitations

- **Every ruling is the orchestrator's recommendation.** Twelve questions, twelve times the first option, and no
  word of the maintainer's own. In decision 014 the maintainer ruled against the recommendation once in four. The
  rulings are the maintainer's, and they were made with the orchestrator's argument and the effect on the counts
  in view.
- **One model proposed.** The questions, the options, the recommendations and the amended wording are all by
  Claude Fable 5.2. No second model read them. The maintainer's choice is the only independent step.
- **The expectations were fixed after the outputs existed**, and four of them remove the only fail reason of a
  record that failed. Three confirm a failure, and none turns a counted pass into a failure. Whoever compares a
  later run with bl1 compares against a corpus that is looser in B1–B4, B6, B7 and B10 and stricter in wording in
  B5, B8 and B9.
- **"May be raised, not required" and decision 012's M9.** M9 says that where a 「必须」-level rule requires an
  item, the gold case requires it; CTC-A005 is such a rule. B1, B4 and B10 concern readings that the orchestrator
  described as two readings that differ in the action, and they do not require the item. For B1 the option
  "required" was offered and not chosen; for B3, B4 and B10 it was not offered. This record takes the rulings in
  the form of 014 R3: the case prescribes nothing on the point, and raising it and not raising it both pass. It
  does not say whether the second reading is one that CTC-A005 obliges an output to raise (open item 51).
- **Not a human review of the corpus.** Eleven points in ten cases. The rest of these cases and the other 46 have
  still been read only by models.
- **A dialog of fixed options.** The maintainer saw each question with two to four options and a free-text
  choice, and did not see this record or the amended invariants.

## Open items after these rulings

- **51 — the middle class and M9.** B1, B3, B4 and B10 accept an item without requiring it. Whether a reading
  that may be raised is one that must be raised, case by case, was not asked. It bears on 012's open item G5,
  which names G-A-005 among the cases where silent retention passes.
- **52 — the ten cases have not been judged again.** The four records named above are expected to pass and three
  to fail; that is a reading. A second judgment of the 30 records under the amended cases would measure it.
- **53 — two items that Opus 5.5 raises in two rounds and that are now ruled spurious.** G-P-004 (B5) and G-T-103
  (B8), in si7 and in bl1. With B5 and B8 these are failing cases in the sense of `000-design.md` §20. No
  `SKILL.md` change is made or proposed here.
- **54 — points in the ten cases without a ruling.**
  - G-P-001: both outputs that ask about the handling of an anomaly name example actions inside the item
    (「如停止放量或回滚」). Whether that is acceptable was not asked.
  - G-S-003: the third invariant still says that the tenant holds the permission. It governs the modality of the
    body and was left as it is.
  - G-R-014: B7 rules on one clause. The second wrong output's reason says 「连接词仍然臃肿」, and one judge matched
    Gemini's clause to that entry; the reason was not changed.
  - G-L-007: the item on "eligible" asks for a criterion; B10 accepts it for this case and states no general rule.
- **55 — `run` can still call a model twice for one case** when two runs share a run directory. The second answer
  is now discarded and not kept.
- Decision 015's items 47–49 and decision 014's 43–46 are unchanged. Item 50 was closed by bl1.

## Consequences

- **`eval/gold/`:** ten cases amended as above. 56 cases, 17 over-edit traps, 98 `invalid_transformations`
  entries, as before.
- **`tools/ctc_eval.py`:** `parse_judge_reply`; the saved reply; exclusive creation in `run`.
- **`eval/reports/bl1-summary.md`:** a dated note under §7 points here; the report is otherwise as committed.
- **`README.md` and `README.en.md`:** the status section records the rulings and says that bl1's counts predate
  the amendments.
- **`SKILL.md`, `spec/` and `dev/prompts/`:** unchanged.

## Addendum — the ten cases were judged again (bl1a, 2026-12-16)

The maintainer asked for it the same day (「开始重新评判」). The "Not run: the amended cases" entry under
Verification and open item 52 describe the state before this run. Report: `eval/reports/bl1a-summary.md`.
Evidence: `eval/reports/verdicts-bl1a.yaml` (60 verdicts); the plan is in the header of
`dev/inbox/bl1a/judge.sh`.

No candidate was called. bl1's 30 outputs on the ten cases were judged under the amended cases with bl1's judge
plan and judge prompt v2. The seven records named under "What the rulings bear on in bl1", and the three other
records that failed, were judged three times by the judge that counts.

| record | ruling | bl1 | under the amended case |
| --- | --- | --- | --- |
| Opus, G-S-003 | B1 | fail, 3 of 3 | pass, 3 of 3 |
| Opus, G-P-001 | B2 | fail, 3 of 3 | pass, 3 of 3 |
| Opus, G-L-013 | B6 | fail, 3 of 3 | pass, 3 of 3 |
| Gemini, G-A-005 | B4 | fail, 2 of 3 | pass, 3 of 3 |
| Opus, G-P-004 | B5 | fail, 3 of 3 | fail, 3 of 3 |
| Opus, G-T-103 | B8 | fail, 3 of 3 | fail, 3 of 3 |
| Gemini, G-A-003 | B9 | fail, judged once | fail, 3 of 3 |

- **The reading above is confirmed for all seven.** No record that passed in bl1 fails.
- **Counts,** with bl1's verdicts on the 46 cases that were not amended: Opus 5.5 54/56 (was 51), GPT-6.3-Astra
  53/56 (was 53), Gemini 4 Neon 54/56 (was 53).
- **The two judges agree on all ten of Gemini's outputs.** In bl1 they differed on four of them (G-A-005, G-P-001,
  G-S-003, G-R-014).
- **Seven failures remain, each on what the output did:** G-T-101 (GPT, Gemini), G-A-003 and G-A-006 (GPT),
  G-P-004 and G-T-103 (Opus), G-A-003 (Gemini). G-A-006 was not judged again.
- **What this does not show.** The counts rose because the cases changed; `SKILL.md` and the outputs are the
  same. A judge that follows an amended invariant shows that the wording is clear, and nothing about whether
  the ruling is right. The limitations above stand.

Open item 52 is closed. Item 53 is now measured under explicit invariants: the two items of Opus 5.5 fail 3 of 3.
Items 51, 54 and 55 are unchanged.
