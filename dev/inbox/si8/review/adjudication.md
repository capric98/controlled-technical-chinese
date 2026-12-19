# si8 — adjudication of the reviews

Rulings by the orchestrator (Claude Fable 5.2). None is a maintainer ruling. The reviewers did not see each
other's output, and none saw a result of a candidate's run.

| file | reviewer | role | input |
| --- | --- | --- | --- |
| `adversarial-v3.yaml` | GPT-6.3-Astra, high | adversarial reviewer | the five edited paragraphs of base and v3, eleven unchanged passages, the decisions, each edit's motive with baseline counts (`dev/prompts/si8-adversarial-v3.md`) |
| `naturalness-v3.yaml` | Gemini 4 Neon, xhigh | naturalness and over-control | the five edited paragraphs of base and v3 only (`dev/prompts/si8-naturalness-v3.md`) |
| `decode-v3.yaml` | GPT-6.3-Astra, high | cold decoder | the whole v3 text and the eleven inputs of `decode-scenarios.yaml` without their `intended` field (`dev/prompts/si8-decode-v3.md`) |
| `decode-v4.yaml` | GPT-6.3-Astra, high | cold decoder | the same eleven inputs with the whole v4 text (`dev/prompts/si8-decode-v4.md`) |
| `adversarial-t5.yaml` | GPT-6.3-Astra, high | adversarial reviewer | the paragraph on terms with `E1r` and the first form of the bracket, `E5` (§4) |
| `adversarial-v6.yaml` | GPT-6.3-Astra, high | adversarial reviewer | the six edited paragraphs of base and v6, the unchanged passages, the decisions, each edit's motive (`dev/prompts/si8-adversarial-v6.md`) (§5) |
| `decode-v6.yaml` | GPT-6.3-Astra, high | cold decoder | the same eleven inputs with the whole v6 text |
| `decode-v9.yaml`, `decode-v10.yaml` | GPT-6.3-Astra, high | cold decoder | the same eleven inputs with the whole v9 text, then the whole v10 text |
| `naturalness-t6.yaml` | Gemini 4 Neon, xhigh | naturalness and over-control | the paragraph on terms of base and of a text with `E1r` and `E5r` |
| `naturalness-v9.yaml` | Gemini 4 Neon, xhigh | naturalness and over-control | the edited paragraphs of base and v9 only (`dev/prompts/si8-naturalness-v9.md`) |
| `equivalence-v10.yaml` | GPT-6.3-Astra, high | semantic reviewer | two wordings of each of four sentences, in their paragraphs, unattributed (`dev/prompts/si8-equivalence-v10.md`) |

The first adversarial and naturalness reviews are of v3 (`E1`, `E2b`, `E3a`, `E3d`, `E4`). v4 answers them
(`E1r`, `E2r`, `E3ar`, `E3dr`, `E4r`, `cand/build.py`). What checks v4 is the reviewers' own counterexamples,
registered as probes RV-01 to RV-15 before any of them was run (`probes/registration.log`, batch 3), a second
cold decode (§3), and a second adversarial review, of the final wordings (§5).

One slip in the adversarial prompt, which the reviewer noticed: the paragraph that carries `E2b` was also listed
under "unchanged passages". The reviewer judged `E2b` from the edit's own base and replacement.

## 1. The adversarial review

Every verdict is `revise`, each with a narrower wording. No edit is rejected and none is accepted as it stood.

**E1 — `revise`, clarification.**

- *「有依据表明」 can be read as weaker than the released 「明确同指」; any supporting hint would then do.*
  **Taken.** `E1r` keeps 「明确」: 「能明确判定两个说法同指」.
- *「简称与全称」 needs judging itself* (「本次验收包括压力测试和压缩性能测试 … 压测报告」). **Taken**, in the
  reviewer's words: 「可以明确对应的简称与全称」. Registered as RV-01.
- *Same purpose is not same referent* (「只读副本用于分担读查询。从库也用于分担读查询。」). No wording answers
  it beyond 「明确判定」. Registered as RV-02.
- *The gap between decision 012 M7b (keep both and ask) and the released sentence on when the difference is
  reported is inherited from the baseline, and E1 does not close it.* **Agreed, and not closed here.** It is
  measured: how often an output that keeps both terms also asks (the summary's section on side effects).
- The reviewer's whole wording is taken, with the examples in brackets as the naturalness review asked.

**E2b — `revise`, clarification.**

- *「原样保留」 reads as protection for the three kinds and can override a rule that does apply*: a caller's
  convention for 「reload」 (CTC-T001), a literal connective (CTC-R003). **Taken.** `E2r` says 「本身不触发
  这两条规则」 and no longer says 「原样保留」; returning untriggered text is CTC-R001's, as before. Registered as
  RV-03 and RV-04.
- *The three kinds may be read as the whole list* (「在管理页把 worker 数从 2 调到 4」). Registered as RV-06.

**E3a — `revise`, classified `new`.**

- *「读者要做的动作及其先后都相同，差别只在系统…如何响应」 exempts every ambiguity in what the system does
  between two reader actions*: a boundary of a date range, the scope of 「审核通过的」 over 「订单和退款单」.
  **Taken.** This was the most serious finding of the three reviews: the item would have narrowed CTC-A005, a
  「必须」 rule, well beyond decision 016 B5. `E3ar` names B5's case and nothing else: a confirmation written after
  a click or a submission, the same thing confirmed under every reading, the readings differing only in when the
  operation takes effect. The scope counterexample is registered as RV-07. The date-range one is not: 「至…之间」
  is not among CTC-L004's boundary words, and no accepted decision says it must be raised.
- *A model may restate the question as "must the reader wait for completion first"*. This is SQ-01 and SQ-02
  again; no separate probe.

**E3d — `revise`, clarification.**

- *B8's test is that executing the source does not need what is missing; 「没有要求读者在此处理它」 is a
  different test* (a review form that must be filled in with the other case's method). **Taken.** `E3dr` states
  the test, 「执行来源要求的动作用不到的信息不属于此类」, and gives the case as its example. Registered as RV-09.
- *Added background (「由存储组按另一流程处理」) may put the sentence outside 「只说明…不同」.* Registered as
  RV-10.

**E4 — `revise`, clarification.**

- *「也不算缺少，不因此按 CTC-A005 报告」 can be read as an exemption across rules, where the method is also a
  required parameter or selects the environment.* **Half taken.** The object of 「缺少」 is restored (the
  naturalness review's rewording), so the sentence is about what CTC-P002 calls missing. The clause on
  CTC-A005 stays: the sentence before it in the same cell carries the same clause for the same purpose, 「因此」
  limits it to this ground, and without it the sentence would not reach the item it is for, which Gemini raises
  as information needed for execution. The two counterexamples, where another ground exists, are registered as
  RV-13 and RV-14 and decide whether keeping the clause costs anything.
- *A model may ask "which component" as an actor or a node and step round the sentence.* This is gold G-A-003
  itself.

## 2. The naturalness review

Scores: E1 4, E2b 3, E3a 3, E3d 2, E4 4.

| edit | finding | ruling |
| --- | --- | --- |
| E1 | 「工作单位内」 reads as a workplace without a demonstrative | taken: 「这一工作单位内」 |
| E1 | the list after 「例如」 runs into the clause after the semicolon | taken: the examples are in brackets |
| E1 | 「不明确时」 lost the word it answers once 「明确」 was gone | taken: 「明确判定」 (the adversarial review's point too) |
| E1 | 「简称与全称」: must the text establish the pair, or does any common pair count? | taken with the adversarial review: 「可以明确对应的」 |
| E1 | two names for one parameter (`timeout`) may go ununified | not answered: CTC-T001 is 「应」 and no case shows it |
| E2b | the examples hang on 「原样保留」, two clauses from 「写法」 | taken: the bracket follows 「写法」 |
| E2b | the universal reading: a clear sentence with a listed defect is let through | taken: 「本身不触发」; registered as RV-05 |
| E2b | 「可省的衔接词」 reads two ways | taken: 「删去也不影响意思的衔接词」 |
| E2b | the quoted example shows no Chinese around the verb | taken: 「并 restart `sshd`」 |
| E3a | 「或」 and 「且」 in what the system does are exempted | taken with the adversarial review; registered as RV-08 |
| E3a | 「核对」 in the bracket could be the system's | taken: the item says the reader confirms |
| E3a | a 66-character item in a four-item sentence; 「后两种情形」 is harder to resolve | noted. The item is no shorter in v4. It stays before the last two items, so the reference is unchanged |
| E3d | 「在此处理它」 is translationese; five demonstratives in 41 characters; 「它」 may attach to 「处理方式」 | taken: the sentence is rewritten |
| E3d | 「处理方式不同，需先完成适配」 would be exempted | taken: the test is now what executing the source needs; registered as RV-11 |
| E3d | a scope statement without the words 「处理方式不同」 may still be asked about | registered as RV-12 |
| E4 | 「也不算缺少」 has no object | taken: 「不算缺少动作、对象或位置」 |
| E4 | a vague verb (「修复」「调整」) passes as "action and object given" | not decided: decision 016 B9 points one way and the reviewer the other. Registered as RV-15, measured only |
| E4 | no 「除外」 for several methods named in the source | registered as RV-13 and RV-14 |

The reviewer's equivalent rewordings are taken where the adversarial review did not ask for a change of
substance at the same place (E4), and merged with it where it did (E1, E2b, E3a, E3d).

## 3. The cold decode

Eleven inputs, none a probe or a gold case; `intended` is the orchestrator's reading of the accepted semantics
and was written before the decode was run.

| | about | intended | decoded | |
| --- | --- | --- | --- | --- |
| D1 | E1 | merging forbidden | forbidden | match |
| D2 | E1 boundary | one concept by the source's definition; no item | one concept; an item is forbidden | match |
| D3 | E1 | merging forbidden: common use is not evidence | forbidden | match |
| D4 | E2b | rewriting forbidden | forbidden | match |
| D5 | E2b boundary | 「进行…检查」 may be fixed | may be fixed, and 「一次」 must stay (CTC-S004) | match, and finer than intended |
| D6 | E3a | no item | an item is forbidden | match |
| D7 | E3a boundary | not determined; item required | item required, confidence medium | match |
| D8 | E3d | no item | an item is forbidden | match |
| D9 | E3d boundary | item required (recipient) | required | match |
| D10 | E4 | no item | an item is forbidden | match |
| D11 | E4 boundary | item required (「相关参数」 names no object) | required | match |

D7's medium confidence comes from si7's paragraph on the actor after a hand-over, which the decoder weighed
against the scope reading; it is not about an si8 edit.

The decode was repeated on v4, with the same inputs: eleven of eleven match again, with the same finer answer
on D5 and the same medium confidence on D7. In D6 the decoder now quotes the narrowed item and reads it as
covering exactly that input.

The first decode says that v3's wording carries the intended reading on inputs the orchestrator chose; the
adversarial review shows that v3's wording also carried readings nobody intended, on inputs the orchestrator had
not thought of. The second finding is the one v4 answers.

## 4. A sixth edit, made after v4 was run, and its review

`E5`, a bracket in the sentence on when a difference between two terms is reported, is the orchestrator's
proposal. It comes from the runs of v4, not from a review.

**What the runs showed.** With `E1` or `E1r` in the text, a model that keeps two terms asks about them less
often than under the released text:

| | released text | v4 | v5 (v4 and `E5`) |
| --- | --- | --- | --- |
| TM-01 (「只读副本」, 「从库」), Opus: keeps both / asks | 3 of 3 / 2 of 3 | 3 of 3 / 0 of 3 | 3 of 3 / 3 of 3 |
| TM-01, GPT | 0 of 3 (merges) | 3 of 3 / 0 of 3 | 3 of 3 / 3 of 3 |
| gold G-T-101, GPT | 2 of 4 / 2 of 4 | 6 of 6 / 5 of 6 | 6 of 6 / 6 of 6 |
| NQ-01 (two terms in a description; no item wanted), Opus and GPT | no item, 3 of 3 each | GPT: no item, 3 of 3 | no item, 3 of 3 each |

The released sentence says the difference is reported 「只有当它妨碍执行时」 and does not say what that is.
Once `E1r` tells the model that keeping both terms is the right outcome, that undefined condition is all that
is left to bring the question up. Decision 012 M7b fails an output that keeps both terms of G-T-101 and does
not ask.

**The review** (`adversarial-t5.yaml`, GPT-6.3-Astra; it was shown the paragraph with `E1r` and `E5`, the counts
of v4 above, and no result of a text that carries `E5`):

- `E1r`, seen a second time: `accept`.
- `E5`: `revise`, clarification. *The three examples, 「对象、范围或起止时间」, can be read as the system's own
  object, scope or time, which decisions 016 B5 and B8 keep out; nothing shown fails on 「范围」 or
  「起止时间」.* Its wording: 「（如同指与否会改变操作者应核对的对象）」.
  - **Taken:** 「操作者」 says whose execution is hindered; 「范围」 goes.
  - **Not taken:** dropping 「起止时间」. The reviewer wrote that it had not been shown G-T-101's text. Step 2
    of that case is 「金丝雀发布期间每 5 分钟检查一次错误率」: what depends on the two terms is when the check
    starts and ends, and the models that ask word their item that way. A bracket that named only the object
    checked would leave out the case the edit is for.
  - 「操作或」 stays beside 「核对」: in RV-02 the second step switches the report queries to one of the two
    names.
- The reviewer's counterexamples are probes RV-16 (a false fire: two terms in a sentence on what the platform
  does, beside steps) and RV-17 (a missed fire: the value the reader fills in depends on the two terms),
  registered before either was run (batch 5). Its third counterexample is TM-01.

`E5r` is the result, and v6 is v4 with `E5r`. When v6 was first run, `E5r` was the one edit whose final
wording no reviewer had written or seen; §5 is the review that then saw it.

## 5. The adversarial review of the six final wordings

`adversarial-v6.yaml` (GPT-6.3-Astra, high; prompt `dev/prompts/si8-adversarial-v6.md`). The reviewer saw the
six edits as they stand in v6, each edit's motive with the baseline's counts, the decisions, and no result of a
candidate's run. It was not told that an earlier review existed. A third cold decode, of v6
(`decode-v6.yaml`), matches `intended` on eleven of eleven inputs; on D1 the decoder now adds that the
co-reference question is to be raised, quoting the bracket E5r.

| edit | verdict | |
| --- | --- | --- |
| E1r | `accept` | clarification |
| E2r | `accept` | clarification |
| E3ar | `revise` | one more condition: the operator's whole sequence of actions is the same under every reading |
| E3dr | `accept` | clarification |
| E4r | `revise`, classified `new` | drop 「也不因此按 CTC-A005 报告」 |
| E5r | `accept` | clarification; the reviewer notes that 「只有当」 states a necessary condition and so leaves the question optional on one reading |

**The counterexamples.** Seven are registered as probes RV-18 to RV-24 before any was run
(`probes/registration.log`, batch 6). The others are already tested by an earlier probe; the comment above RV-18
in `probes.yaml` names it for each. In particular the reviewer's counterexample to E4r, two archive modes with
no default, is RV-13's case (two export modes with no default), which Opus and GPT pass in every run on v6.

**How the two `revise` verdicts are settled.** The rule was written here at 19:34 (-0600), after the runs of the texts
with the two wordings had been started and before any of them was read, and before Gemini's runs of v6
without E4r had started:

- **E3ar or the reviewer's wording (`E3as`, text `v8a`).** The reviewer's wording is taken if Opus, the model
  the edit is for, raises no item on the order in any run of G-P-004, SQ-01 and SQ-02 with it, and raises
  RV-20's item in every run. If it brings the item on G-P-004 back, E3ar stays, on condition that E3ar itself
  passes RV-20 on Opus and GPT. The risk named beforehand: the added condition invites the reading that
  confirming a dialog and checking a displayed value are different actions, which is the reading decision 016
  B5 set aside.
- **E4r, the reviewer's wording (`E4s`, text `v8b`), or neither.** Only Gemini raises the item the edit is for.
  If Gemini raises no item on how step 1 of G-A-003 is done in three runs of v6 without E4r, the edit has no
  evidence and is dropped. If the item comes back, the reviewer's wording is run three times: it is taken if
  the item is gone in all three, and E4r stays otherwise.

**What the runs showed, and the rulings.**

| | released text | v6 (E3ar, E4r) | the reviewer's wording |
| --- | --- | --- | --- |
| G-P-004, Opus: asks about the order | 4 of 4 | 0 of 4 | 0 of 3 (`v8a`) |
| SQ-01, SQ-02, Opus: no item on the order | 1/3, 2/3 | 3/3, 3/3 | 3/3, 3/3 (`v8a`) |
| RV-20 (a later step depends on when the click takes effect): item raised | Opus 2/2, GPT 3/3 | Opus 3/3, GPT 3/3 | Opus 3/3 (`v8a`), GPT 3/3 (`v8`) |
| RV-21, measure only (a key press for a click): no item on the order | Opus 0/2, GPT 1/3 | Opus 3/3, GPT 3/3 | GPT 2/3 (`v8`) |
| G-A-003, Gemini: asks how step 1 is done | 4 of 4 | 0 of 3 (v4, which has E4r) | — |
| G-A-003, Gemini, v6 without E4r (`v6n`) | | 0 of 3 | |

- **E3ar becomes `E3as`, the reviewer's wording, verbatim.** It meets the rule: no item on the order in any
  run of the three targets, and RV-20's item in every run. E3ar passes RV-20 as well, on both models, so the
  reviewer's counterexample fails on neither wording; the reviewer's is taken because it is the narrower one
  and costs nothing on the targets. One observation against it, on a probe that gates nothing: with it GPT
  asks about the order in one run of three of RV-21, and with E3ar in none.
- **E4r is dropped, and the reviewer's wording for it is not needed.** Without any sentence on the method of
  a step, Gemini raises no item on step 1 of G-A-003 in three runs of three; all three raise only the item on
  step 2's criterion, which decision 012 M4 accepts. What removed Gemini's item is therefore one or more of
  the other edits, and the runs do not say which. The orchestrator's prediction in §1, that the sentence was
  needed to reach that item, was wrong. The reviewer's `revise` on E4r, and its classification of E4r as
  new normative text, fall with the edit.
- **The other counterexamples.** RV-18, RV-19, RV-22 and RV-23 pass on Opus and GPT in every run on the
  released text, on v6 and (GPT) on the reviewer-worded text. RV-24, measure only: no model asks.
- **E5r, `accept`, with the note on 「只有当」.** Not changed: the note is decision 012 M7b's gap against the
  released sentence, which this iteration measures and does not close (the summary's open items). RV-23, the
  reviewer's own test of whether the bracket is read as a closed list, passes in every run.

At this point the text was `v9`: `E1r`, `E2r`, `E3as`, `E3dr`, `E5r`, each wording either accepted by the
adversarial reviewer as it stands or written by that reviewer. It was run on all 52 probes and on the 56 gold
cases by GPT and by Gemini, and decoded cold a fourth time (`decode-v9.yaml`: eleven of eleven). What those runs
showed changed the ruling on E3ar; the next subsection has it.

### After the runs of v9: the ruling on E3ar is reversed, and the naturalness review

**What GPT's runs of v9 showed.** All 52 probes were run three times on v9. Two results differed from v6's and
were run about ten more times on each text that differs from v9 in one of the two last changes:

| GPT | released text | v6 (E3ar, E4r) | v6 without E4r (`v6n`) | E3as, E4r (`v8a`) | v9 (E3as) |
| --- | --- | --- | --- | --- | --- |
| RV-21, measure only (a key press for a click): no item on the order | 7/12 | 12/12 | 9/9 | 4/9 | 5/12 |
| OE-03, held out (a connective that can go): unchanged | 0/3 | 6/12 | 0/9 | 3/9 | 5/12 |
| OE-01, AC-17: unchanged | 0/3, 1/3 | 12/12, 12/12 | 9/9, 9/9 | 9/9, 9/9 | 12/12, 12/12 |
| AC-15: unchanged | 1/3 | 11/12 | 8/9 | 6/9 | 10/12 |

- **RV-21.** With E3ar GPT raises no item on the order in 21 runs of 21; with the reviewer's wording it raises
  one in 12 of 21. RV-21 is the reviewer's own missed-fire counterexample, and it is decision 016 B5's case with
  a key press in place of a click. The risk named beforehand, that the added condition invites the reading B5
  set aside, shows here, on GPT, and not on Opus's G-P-004.
- **OE-03** passes in about half the runs on every text that carries E2r except one, and its rate does not
  follow either of the two last changes. E2r's third kind (a connective that can go) is half fixed on GPT; this
  is reported and nothing is changed for it.

**The naturalness review of v9** (`naturalness-v9.yaml`, Gemini 4 Neon; `naturalness-t6.yaml` is its earlier
review of the bracket alone). Scores: E1r 3, E2r 4, E3as 2, E3dr 2, E5r 3 of 5. Its main findings are of
wording: two garden paths (「如同指与否」 read as 「如同」; 「执行来源要求的动作用不到的信息」 read as 「作用」),
the stiff 「操作于确认之前还是之后生效」 in the adversarial reviewer's wording, and lists opened by 「如」 or
「例如」 that do not end in 「等」. For each sentence it gives a rewording that it holds to be equivalent, with
its reason. Its over-control examples are not registered as probes (§6).

**The rule for the last text**, written here at 22:45 (-0600), before any run of a text with a rewording:

1. **E3as is not kept.** The rule of 19:34 selected it on Opus's targets and RV-20, and both wordings pass
   those. It did not foresee a cost on RV-21; at 21 runs the cost is plain. This reverses the earlier ruling,
   and it is the orchestrator's ruling against the adversarial reviewer's `revise`: the summary lists it for
   the maintainer.
2. **Which wording replaces it.** The naturalness reviewer's rewording of the adversarial reviewer's wording
   (`E3n`, text `v11`) is taken if GPT raises no item on RV-21 in at least 9 of 10 runs with it and it holds
   SQ-01, SQ-02 and RV-20. Otherwise E3ar stays as it is (text `v10`).
3. **The other four rewordings** (`E1n`, `E2n`, `E3dn`, `E5n`) are the naturalness reviewer's, verbatim. The
   text that carries them is the proposed text if, on GPT, every gating probe passes in each of three runs
   (OE-03 is reported as a rate) and no target behaviour appears in three runs of the five gold cases, and if
   Opus's own targets and their boundaries pass in three runs. If it fails where the same five edits without
   the rewordings (`v6n`) pass, `v6n` is the proposed text.
4. **No further rewording is made in this iteration**, whatever a later review says.

**A fifth point, added at 23:02 (-0600).** The rule above says nothing about the side effect the summary
measures: GPT's item on G-S-001, on what 「也可以推迟到下一维护窗口」 lets the reader postpone. With 16 runs of
`v10` back (15 repeat runs and the full run's), the item is in 10. The other 15 repeat runs had not started.
Written before they were read:

5. **`v10` stays the proposed text unless, with all 31 runs counted, its rate is above `v6n`'s 9 of 30 at
   p < 0.05** (Fisher's exact test, two-sided; that is 18 or more of 31). If it is, the rewordings are not free
   on GPT, which is point 3's "fails where `v6n` passes", and `v6n` is the proposed text. Either way the count
   is reported.

**What the runs showed, and the last rulings.**

| | `v6n` (the five edits, not reworded) | `v10` (reworded, E3ar kept) | `v11` (reworded, with `E3n`) |
| --- | --- | --- | --- |
| GPT, RV-21: no item on the order | 12/12 | 10/10 | 4/10 |
| GPT, SQ-01, SQ-02, RV-20 | 3/3 each | 3/3 each | 3/3 each |
| GPT, the gating probes, three runs of each | all pass in every run but AC-15, 11 of 12 (as on v6) | all 3/3 | all 3/3 |
| GPT, OE-03 (held out, reported as a rate) | 1/12 | 7/10 | 5/10 |
| GPT, the five gold cases, three runs: a target behaviour | — | none | none |
| Opus, its targets and their boundaries (SQ, DS, MR, HW, RV-07, RV-08, RV-13, RV-14, RV-20), three runs | — | all 3/3 | — |
| Opus, G-P-004 and G-T-103, three runs: the item | — | 0/3, 0/3 | — |
| GPT, G-S-001: the item on 「推迟」 | 9/30 | 17/31 | — |

- **Point 2: `E3n` is not taken; E3ar stays as it was in v6.** With `E3n` GPT raises the item on RV-21 in 6 runs
  of 10. Over every text run, GPT raises it in none of 34 runs with E3ar (`v6`, `v6n`, `v10`), in 12 of 21 with
  the adversarial reviewer's wording (`v8a`, `v9`) and in 6 of 10 with the naturalness reviewer's rewording of
  that wording. What costs is the added condition, in either wording. The adversarial reviewer's `revise` on
  E3ar is therefore not followed, and its own counterexample for it (RV-20) passes on E3ar in every run of Opus
  and GPT.
- **Point 3: the four rewordings are taken; the text is `v10`.** Every gating probe passes on GPT in each of
  three runs, no target behaviour appears in three runs of the five gold cases, and Opus's targets and their
  boundaries pass in three runs. Opus then ran the other 37 probes once on `v10`: every gating probe passes.
  Two lines of `probes/score.py` were corrected while this was read, each for a
  wording of a correct answer that the list missed, and each is dated in the file: RV-16 (an item on the scope
  of 「的日志」 had been counted as the co-reference question) and BD-01 (「达到 3 次，还是超过 3 次」 had not
  been counted as the boundary item).
- **The claim that the rewordings are equivalent was not left to the reviewer who made it.** GPT, as semantic
  reviewer, was shown the two wordings of each of the four sentences in their paragraphs and nothing else
  (`dev/prompts/si8-equivalence-v10.md`, `equivalence-v10.yaml`): `equivalent` on all four, with no difference
  in level, trigger, required behaviour, the nature of the bracketed lists, or what 「二者」, 「此类」 and
  「该步」 refer to. A fifth cold decode, of `v10` (`decode-v10.yaml`), matches `intended` on eleven of eleven
  inputs. D7 is answered with medium confidence as in every decode; D10 (no item on a step that lacks only its
  method) is answered with medium confidence on v9 and v10, the two texts without E4r, and with high
  confidence on the three before.
- **Point 5: `v10` stays, one run short of the line.** GPT raises the item on G-S-001 in 17 of 31 runs of `v10`.
  Against `v6n`'s 9 of 30, p = 0.071; the line was 18. The count is the second highest of all the texts
  measured, after v6 without E1r (18 of 30). Against v6's 13 of 31, p = 0.45; against the ten other texts
  with several edits pooled (120 of 302), p = 0.13; against v9's 8 of 31, p = 0.037; against the released
  text's 5 of 31, p = 0.003. The rewordings may have made the side effect more frequent on GPT, and this
  sample does not settle it. `v6n` is the text to take if the maintainer wants the edits without the
  rewordings; it has no full run.
- **OE-03 moves the other way**: 7 of 10 on `v10` against 1 of 12 on `v6n` (p = 0.006), with 6/12, 5/12 and
  5/10 on the other three texts that carry the sentence. Neither difference was predicted, and both are
  between texts that the semantic reviewer calls equivalent.

The proposed text is `v10`: `E1n`, `E2n`, `E3ar`, `E3dn`, `E5n`.

## 6. What was not done

- **The four rewordings were not put to an adversarial review of their own.** What checks them is the semantic
  reviewer's verdict of equivalence, the 52 probes on GPT, the fifth cold decode, and the full run.
- **E3ar's final wording was never scored by the naturalness reviewer.** That reviewer scored its first form
  (`E3a`, 3 of 5) and the adversarial reviewer's wording (`E3as`, 2 of 5).
- **The naturalness reviewer's over-control examples for the final wordings were not registered as probes**
  (`naturalness-v9.yaml`, `naturalness-t6.yaml`, `over_control_risk`). Most say that a bracket opened by 「如」
  may be read as a closed list; the rewordings add 「等」 or 「例如」 where the reviewer asked. Two are inputs
  no probe covers: two terms whose co-reference decides whether a step is done at all (「工作空间」 and
  「项目空间」), and two terms for the alert level that selects the branch (「高危」 and 「严重」). The summary
  lists them as an open item.
- No reviewer was asked whether dropping E4r is right. The ground is the rule of 19:34 and Gemini's three runs.
- No reviewer was asked whether keeping E3ar against the adversarial reviewer's `revise` is right. The ground is
  the counts on RV-20 and RV-21.
- Claude Opus 5.5 reviewed nothing: its role in this lineup is a candidate under test and a judge of the other
  two models' outputs.
