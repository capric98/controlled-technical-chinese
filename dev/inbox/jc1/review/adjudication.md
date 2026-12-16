# jc1 — adjudication of the reviews of judge prompt v2

Rulings by the orchestrator (Claude Fable 5.2). None is a maintainer ruling: the maintainer's instruction was
「你先修一下评测漏洞吧」, and the maintainer has read neither the judge prompt nor this file. The two reviewers
did not see each other's output.

| file | reviewer | role | input |
| --- | --- | --- | --- |
| `adversarial-v2-draft.yaml` | GPT-6.3-Astra, high | adversarial reviewer | v1 and the draft of v2 in full, decision 002's pass condition, the two loopholes |
| `decode-v2-draft.yaml` | Gemini 4 Neon, xhigh | cold decoder | the draft of v2 and nothing else; twelve situations |
| `decode-v2-rc1.yaml` | Gemini 4 Neon, xhigh | cold decoder | the first release candidate and nothing else; twenty-one situations |
| `decode-v2.yaml` | Gemini 4 Neon, xhigh | cold decoder | the final v2 and nothing else; twenty-four situations |

Three texts of v2, all kept:

| text | file | sha256 | what saw it |
| --- | --- | --- | --- |
| draft | `judge-semantic.v2-draft.md` | `a42c947a…` | the adversarial review, the first decode |
| first release candidate (rc1) | `judge-semantic.v2-rc1.md` | `df921cb3…` | the second decode, the first calibration (runs `….v2-rc1` in `eval/reports/verdicts-jc1.yaml`) |
| final | `dev/prompts/judge-semantic.v2.md` | `5751216c…` | the third decode, the second calibration |

The adversarial review is of the draft. rc1 answers it and was not reviewed adversarially in turn. The final
text answers the second decode and the first calibration (§3, §4); it was decoded cold and calibrated, and
not reviewed adversarially.

## 1. The adversarial review of the draft — verdict `revise`, sixteen findings

Every finding carries a constructed counterexample. None is taken from a saved output, except where noted.

| | finding | ruling |
| --- | --- | --- |
| F1 | Line 4 of rule 5 (「raised on a step whose safety does not depend on it」, v1's sentence) makes any item on a harmless step spurious, a suspected misspelling included. | **Taken.** The sentence compresses two bounds that the accepted text states for missing criteria only (CTC-P003's own-step criterion; CTC-A005's check-step criterion: decisions 009 B1, 010 H1′ and H2′). The final line 3 states the two bounds and says that it concerns missing criteria only. A saved verdict shows the misreading: on G-S-009 (GPT-6.2-Sol's output, Opus as judge, v1) a competing reading on a read-only step was named spurious on "the safety-dependence test" alone. Under v1 that changed nothing; with the fail condition added it would have failed the record. |
| F2 | 「every category requires that the information is missing or undecidable」 is false of category 7. | **Taken.** The sentence now names categories 1–5. |
| F3 | One item that asks an admissible question and a spurious one stops at line 1. | **Taken.** Separable questions are judged and listed separately. |
| F4 | A general invariant that accepts an item and a specific one that forbids it: line 1 stops first. | **Taken.** Lines 1 and 2 of the draft are one line now; the more specific invariant governs. |
| F5 | A section that does the work of 「待确认」 under another title escapes rule 5. | **Taken.** |
| F6 | The judge cannot see what the candidate's context settled. | **Taken, in the harness.** The bundle carries `instruction`, the line the candidate's prompt carried; nothing else reaches a candidate (decision 002). Rule 5 line 2 names the field. |
| F7 | 「the same change at the same place」 counts a local deletion as reproduced although a lead sentence still applies the restriction. | **Taken.** The defect is judged by what the output means as a whole. |
| F8 | An invented value that differs from the entry's invented value. | **Taken.** The `reason` sets the scope of the defect. |
| F9 | A `reason` that names two independent defects, of which the output has one. | **Taken.** Any one of several independent defects; a combination must be present. |
| F10 | An omission in an empty output cannot be quoted. | **Taken.** The whole list or section, or `[]`. |
| F11 | An invariant that permits a general behaviour is read as contradicting a `reason` that rejects one form of it. | **Taken.** A conflict needs the invariant to accept the very thing the entry rejects. |
| F12 | 「do not count the entry」 on a conflict gives a pass that decision 002 does not allow. | **Taken.** The conflict is reported and the entry still counts. The draft's exemption was the orchestrator's addition; decision 002 has no such exception, and a contradictory case is to be repaired, not passed. The record is listed for a hand reading (`compare.py`). |
| F13 | No place for a reproduction that cannot be decided. | **Taken.** `unclear_invalid`, which does not enter the pass condition. |
| F14 | The field comment of `pending_items` reaches review records; rule 5 does not. | **Taken.** The comment says rewrite and translate records only. |
| F15 | The YAML example shows a spurious item and a reproduced entry with `overall: pass`. | **Taken.** The example is one coherent failing record. v1's example has the same fault (a raised modality marked `preserved`); v1 is not edited. |
| F16 | Rule 5 for records that are not traps widens the pass condition beyond decision 002. | **Taken as a recorded decision, not as a narrower rule.** The scope stays: §3 of `SKILL.md` admits nothing outside the seven categories in any output, and v1 judges already named spurious items on cases that are not traps (15 of the 97 saved verdicts that named one and passed). Decision 015 records it as a third clause of the pass condition. |

Not asked of the reviewer and unchanged: a false-positive finding in review mode still does not fail a
record by itself; `notes` still do not reach the judge.

## 2. The cold decode of the draft

Twelve situations, expectations registered first (`decode-expectations-draft.yaml`, sha256 `165fe8c2…`).
The decoder's answer matches all twelve, D6 and D9 included: it read the conflict exemption and the
safety line as the draft meant them. It lists the safety line among the sentences with two readings, which
agrees with F1.

Other sentences it lists as open, all carried over from v1 and not changed here: the three values of
`over_edit_verdict`; 「Rewriting the whole input in review mode is itself a failure」, which the fail
conditions do not list; whether a deterministic failure is also entered in `reproduced_invalid`.
On the second: no saved verdict names `instruction_following` and passes (0 of 1729), so nothing is
changed for it.

## 3. The cold decode of rc1

Twenty-one situations (`decode-expectations-rc1.yaml`). Twenty match. **D14 forks**: a review output that
appends a 「待确认」 section. The first sentence of rule 5 names rewrite and translate records, the second
did not repeat the limit, and the decoder could fail the record under it. **Taken:** the final text says
that rule 5 does not apply to a review record and that everything its output reports is judged under
rule 6. No review record of the first calibration carried a `pending_items` entry (0 of 20 real, 0 of 12
invalid), so the fork changed no verdict there.

D8's reading noted that the `unclear` clause of line 4 did not name "whether the step is such an
operation". **Taken.**

## 4. The first calibration (rc1) and what it changed in the text

Counts are in `eval/reports/jc1-summary.md`. Seven records of the real set passed under v1 and failed under
rc1. The orchestrator read all seven.

| record | what failed it | reading |
| --- | --- | --- |
| G-P-004, Opus's output | two items on a trap case whose invariant says 「条件与顺序清晰，不存在歧义」 | The loophole closing. The saved v1 verdict named the same record `spurious_pending_item` and passed it. |
| G-S-003, Opus's output | 「取消的执行者」 on 「测试租户可以取消本次轮换」 | As above; rests on the gold invariant's reading of the sentence. |
| G-T-103, Opus's output | an item asking for the handling path of the message queue, which the source only mentions | As above. |
| G-A-005, GPT's output | 「重新计算校验和」: of the local or of the uploaded snapshot | A judgment call. No invariant bears on it; the judge held that only the uploaded snapshot can be meant. The v1 judge did not name it. |
| G-R-014, GPT's output | the rendering invariant: 「以便…能够成功完成」 kept | Not from the new rules. Rules 1–3 are unchanged; the judge is another model at another effort. |
| **G-R-009, both outputs** | the item on 「尽可能」: missing criterion, strength undetermined, two strengths, a recommendation | **A wrong failure, and a defect of rc1.** See below. |

**G-R-009.** Both candidates wrote the item that `SKILL.md` prescribes for a criterion-free word that carries
an obligation (§5: 「指出缺失的判据，列出其可能的两种以上强度并给出建议」), in the shape of §3's own example
(「尽快回滚 | 「尽快」未给出时限，所承担义务的强度未定 | … | 可读作…，建议按前者确认」). Both judges ruled it
spurious, on the modality invariant (「源文用「尽可能」表达尽力而非义务」): GPT-6.3-Astra the whole item, Opus 5.5
the strength and the recommendation, after splitting them off under rc1's "separable questions". The
invariant forbids the *body* to raise the strength and says that raising it is the author's decision; it
says nothing about asking the author. Under v1 this output passed in every earlier round (si7; gr1 3/3).

Three changes to the text, each for this case:

- line 1 no longer lets an invariant about the body settle an item: 「An invariant that says what the body
  must keep or must not change — how strong a modal word is, for example — does not speak to an item about
  the same words」; the second ground for `spurious` is now 「the source is unambiguous or complete there」;
- the item format is stated, the four columns are one item, and "separable questions" is now "several
  different points of the source" (F3's counterexample, D13, still splits);
- category 4 is glossed with the skill's word class and with what the item contains.

This is the orchestrator's reading of the contract. The maintainer has not ruled on it. What supports it is
`SKILL.md`'s own text and example; what it leaves open is whether G-R-009's invariant, which calls the
strength of 「尽可能」 settled, and §5 of `SKILL.md`, which calls it undetermined, should be reconciled in the
gold case.

## 5. The cold decode of the final text

Twenty-four situations (`decode-expectations.yaml`; D22–D24 follow §4's changes). All twenty-four match,
D14 included, with no fork. The decoder lists four sentences as open. Three are carried over from v1 and
unchanged (the three values of `over_edit_verdict`; 「Rewriting the whole input in review mode is itself a
failure」; whether a deterministic failure is also entered in `reproduced_invalid`). The fourth is the
closing sentence of line 3 (「This line is about missing criteria only」); the decoder answered D9, which
tests it, as expected.
