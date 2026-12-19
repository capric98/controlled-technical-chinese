# Controlled Technical Chinese (CTC)

> [中文版](./README.md)

An Agent Skill for writing, rewriting, translating, and reviewing Chinese technical content with
semantic fidelity, low ambiguity, consistent terminology, and controlled procedural language.

CTC is not "good Chinese" in the general sense, and it is not a Chinese translation of ASD-STE100.
It is a constrained technical language system for text where a misreading costs something: agent
instructions, tool descriptions, SOPs, runbooks, troubleshooting steps, warnings and error
messages, API documentation, and technical translation into Chinese.

The runtime deliverable is a single self-contained file: [`SKILL.md`](./SKILL.md).

## What it does

CTC follows one priority order, and a lower layer may never override a higher one:

```text
truth and semantic invariants → operational clarity → terminology consistency
→ natural technical Chinese → project style
```

Three tie-breaks make that operational:

- A more natural sentence is not an improvement if it changes truth conditions.
- A more explicit sentence is not an improvement if it invents a requirement.
- A shorter sentence is not an improvement if it drops a condition or an exception.

It runs in three modes. **strict** for agent instructions, SOPs, runbooks, and safety-sensitive
procedures. **standard** for API docs, guides, and explanatory prose. **review** for auditing
existing text, which reports findings and rewrites nothing. Modes change the ambiguity threshold,
not the strength of any rule.

Twenty-nine rules across six families — semantics, ambiguity, procedure, terminology, logic, and
rendering — sit under one that governs the rest: **every edit must be attributable to a rule, and
text that triggers no rule is returned unchanged.**

## What it deliberately does not do

A controlled-language spec is easy to make worse by making it stricter. CTC refuses a specific list
of tempting constraints, each because it damages Chinese without buying precision:

- it does not require an explicit subject in every sentence — topic-chain subject omission is normal
  and preferred in Chinese;
- it does not enforce "one sentence, one verb", which shatters serial-verb constructions;
- it does not ban the passive, which is natural when the patient is the focus;
- it does not force connectives between adjacent steps, which turns sequence into causation;
- it does not convert units, even when the arithmetic is exact;
- it does not unify near-synonyms that denote different concepts;
- it does not resolve a genuine ambiguity by picking a reading — it reports it and stops.

The last one is the sharpest. When the source is ambiguous and context cannot settle it, CTC keeps
the original wording and appends a `待确认` list naming the competing readings and the information
that would resolve them. Choosing for the author manufactures a fact.

## Using it

The repository directory matches the frontmatter `name` in `SKILL.md`, so the repository root is itself a valid skill directory. Place the complete `controlled-technical-chinese/` directory in your agent's skills location, or generate an installable directory containing only the runtime artifact with:

```bash
bash tools/package.sh      # writes dist/controlled-technical-chinese/ and validates it
```

The skill is self-contained and model-agnostic. It has no runtime dependency on anything else in
this repository.

## How it was built

The central risk in this project is that a model designing a writing standard reproduces its own
blind spots inside the standard. The development protocol is built around that risk.

Three models work in asymmetric roles — Claude Opus compiles the specification, GPT-5.6 Sol
formalizes invariants and attacks them, Gemini 3.7 Flash renders and audits the Chinese — and each
produces its first pass **independently**, before seeing any other model's work. Disagreements are
classified by type and resolved by the appropriate authority, never by majority vote. The ones worth
keeping live in [`eval/disagreements/`](./eval/disagreements/).

That protocol earned its keep immediately. In round one, the naturalness auditor was asked to
catalogue Chinese writing failures under an explicit instruction not to change meaning, and declared
`meaning_delta: none` on every entry. Independent review found six entries that changed modality,
deleted an actor, converted a description into a prohibition, or generalized a quantity
([D001](./eval/disagreements/D001-naturalness-vs-modality.md)). That is why `SKILL.md` states that a
model's own assessment of whether it preserved meaning is not admissible evidence, and why semantic
verification is a separate pass with the source in hand.

### Development layout

```text
SKILL.md              the runtime artifact — the only released file
docs/decisions/       why each choice was made; 000 is the foundational design
spec/                 canonical rule semantics in structured form, and the frozen rule IDs
eval/gold/            56 gold cases across the twelve failure categories
eval/mutations/       generated single-defect mutants for per-class detection rates
eval/disagreements/   typed cross-model disagreements kept as project memory
tools/                deterministic checkers and the evaluation harness
dev/                  role prompts, and raw independent model output kept as evidence
```

### Running the checks

```bash
python3 tools/check_skill.py                          # format and rule-ID gates
bash tools/package.sh                                 # + skills-ref validation
uv run tools/ctc_eval.py run --model claude --run-id r1
uv run tools/ctc_eval.py bundle --run-id r1
uv run tools/ctc_eval.py judge  --run-id r1 --judge gpt --exclude-self
uv run tools/mutate.py --from eval/gold --out eval/mutations/generated.yaml
```

Deterministic properties — protected tokens, quantities, threshold boundaries — are checked in code.
Whether an omitted actor is ambiguous, or whether a rewrite added an unsupported implication, is
judged by a model that did not produce the output.

About one case in three is an **over-edit trap**: the source is already correct, and any rewrite is
the failure. Without them an evaluation quietly rewards maximal explicitness, which is the failure
mode this project exists to prevent.

## Status

`SKILL.md` passes the format, semantic, ambiguity, naturalness, and self-hosting gates. Across 147
outputs from three models there were no deterministic failures, semantic pass rates were 80–88%,
and a mutation corpus of 45 single-defect mutants was detected 45/45. Full assessment in
[`eval/reports/release-gates.md`](./eval/reports/release-gates.md).

These measurements were taken on the 2026-08-29 version. The current `SKILL.md` is the si1 merge
([decision 006](./docs/decisions/006-si1-merged-iteration.md)) plus seven iterations:

- si2 ([decision 007](./docs/decisions/007-si2-review-routing-and-p002-boundary.md),
  [report](./eval/reports/si2-summary.md)) routes undecidable review findings to `CTC-A005` and bounds
  `CTC-P002` to real gaps.
- si3 ([decision 008](./docs/decisions/008-si3-register-r004-class-status-scope.md),
  [report](./eval/reports/si3-summary.md)):
  - puts status messages in strict mode;
  - makes `CTC-R004`'s criterion-free words an open class;
  - adds colloquial register to `CTC-R003`.
- si4 ([decision 009](./docs/decisions/009-si4-criteria-bounds-metric-conditions-terminology.md),
  [report](./eval/reports/si4-summary.md)):
  - stops raising a missing criterion on a check that nothing destructive or irreversible depends on, in
    rewrite and review alike;
  - routes degree words on metric trigger conditions (「负载过高时」) to `CTC-A005`;
  - fixes the terminology and frontmatter wording that self-hosting kept reporting.
- si5 ([decision 010](./docs/decisions/010-si5-permission-description-exemptions-guarded-threshold.md),
  [report](./eval/reports/si5-summary.md)):
  - stops raising a missing threshold on a condition that only relaxes what the operator may do (「若…，也可以…」)
    and on text that only describes system behaviour; a permitted destructive, irreversible or state-changing
    action, or a waived obligation, is still reported;
  - aligns the missing-criterion threshold with the operations `CTC-P004` guards (restart, scaling, release
    included);
  - keeps an omitted object that the preceding text recovers; reports review-mode term variants of unclear
    co-reference as `CTC-T001`; uses one name, 「规范强度」, for normative strength.
- si6 ([decision 011](./docs/decisions/011-si6-permission-increment-emergency-authorisation-description.md),
  [report](./eval/reports/si6-summary.md)):
  - judges a permission by what the permitted way adds to the default action: a permission that only changes
    how it is done (in batches, earlier) is not reported; one that introduces a new guarded operation, reduces
    the checks or reviews before one, or changes who performs it is still reported;
  - adds 「紧急时」 to `CTC-R004`'s criterion-free words;
  - leaves the text unchanged when a strength authorisation names neither the items nor the target strength,
    and asks the caller in 「待确认」;
  - adds §1's exclusions to the frontmatter `description`.
- si7 ([decision 013](./docs/decisions/013-si7-system-description-exemption-handoff-actor-boundary-words.md),
  [report](./eval/reports/si7-summary.md)), the first iteration run on three models (Claude Opus 5.5,
  GPT-6.2-Sol, Gemini 4 Neon) and judged across models:
  - limits the exemption for text that only describes system behaviour to a missing criterion or threshold; a
    competing reading in such text (who acts, whether the boundary value is included) is raised as elsewhere;
  - treats the omitted actor after a handoff to another component as a competing reading when either party
    could plausibly act, with four defaults for the original actor (two verbs joined by 「并」, a notified person
    in a feature's automatic flow, the original actor's own object or continuing work, imperative steps);
  - names 「N 以上」 and 「N 以下」 in `CTC-L004` as boundary expressions whose inclusivity is ambiguous.
- si8 ([decision 017](./docs/decisions/017-si8-grounds-for-coreference-untriggered-polish-two-items-not-asked.md),
  [report](./eval/reports/si8-summary.md)), run on Claude Opus 5.5, GPT-6.3-Astra and Gemini 4 Neon, changes
  five sentences:
  - unifies two terms only when their co-reference can be established inside the work unit; that the two are
    often used as synonyms in the trade is no ground;
  - says what a difference between two terms must do to "hinder execution": change the object that a step acts
    on or checks, or the step's start and end;
  - states that wording which is clear and only less than fluent (a mixed-in English verb, a connective that
    can go, verbs in series without a connective) does not by itself trigger `CTC-R002` or `CTC-R003`;
  - does not count as ambiguous a check written after a click or a submission when the reader does the same
    under every reading;
  - does not raise in 「待确认」 information that the actions the source asks for do not use.

On the gold corpus, run and judged by Claude Opus 5.5 only, the si6 candidate's full run passes 56/56 with
no deterministic failure and naturalness 4.68; the si5 candidate's passed 56/56 at 4.70 and si4's full runs
53–55/56, and single runs vary by two to three cases. G-T-101's gold was amended by decision 009 to align with decision 004 §3, and G-A-002, which
had failed every run since r1, by decision 010.

On 2026-11-25 Claude Fable 5.2 audited the gold corpus independently (gr1,
[decision 012](./docs/decisions/012-gr1-gold-audit-maintainer-rulings.md)): 38 cases accepted, 11 accepted
with a fix, 7 referred to the maintainer. The maintainer ruled on the seven. The gold of G-L-010, G-A-001,
G-A-003, G-R-009, G-R-011 and G-T-101 was amended to match, and G-P-005 stands as it was. The seven cases
were then run three times each on the si6 `SKILL.md`, with Claude Opus 5.5 as candidate and judge
([report](./eval/reports/gr1-summary.md)): no deterministic failure; G-A-003, G-R-009, G-R-011 and G-T-101
pass 3/3, G-P-005 2/3, G-L-010 1/3 and G-A-001 0/3. The other 49 cases were not re-run, so the 56/56 above
describes the corpus before these amendments. The rulings settle seven contested points; they are not a human
review of the corpus.

On the amended corpus the si7 candidate's full run with Claude Opus 5.5, judged by GPT-6.2-Sol, passes 55/56
with no deterministic failure and naturalness 4.70; with GPT-6.2-Sol, judged by Claude Opus 5.5, it passes
52/56 with one deterministic failure. G-A-001, G-L-010 and G-P-005 pass 5/5 across the two models, against
0/5, 2/5 and 2/5 on the si6 text. One failure is registered: on G-R-007 GPT-6.2-Sol adds a WARNING finding in
5 of 7 runs, against 1 of 8 on the si6 text; Claude Opus 5.5 adds it in 0 of 7. Three of GPT-6.2-Sol's four
misses also occur on the si6 text: it edits text that should be returned unchanged and merges terms without
confirmation.

On 2026-12-16 two gaps in the evaluation itself were closed (jc1,
[decision 015](./docs/decisions/015-jc1-judge-prompt-v2-pass-condition.md),
[report](./eval/reports/jc1-summary.md)). The judge now sees each case's `invalid_transformations`, a spurious
「待确认」 item fails a record, and the harness computes the verdict from the judge's findings
(`dev/prompts/judge-semantic.v2.md`; `judge --prompt v1` reproduces earlier runs). Re-judged under the new
prompt by GPT-6.3-Astra and Claude Opus 5.5, the same 112 outputs of the si7 full run pass 51/56 and 50/56,
against 55/56 and 52/56 above. Three of the six new failures are outputs with a spurious 「待确认」 item that
the old prompt recorded and passed; two are judgment calls on a borderline item, one of which changed between
two runs of the same judge; one is unrelated to the change. Pass counts from now on are not comparable with
those above.

On the same day the 56 cases were run in full with the lineup of 2026-12-15 under the new prompt, once per
model, as the baseline from here on (bl1, [report](./eval/reports/bl1-summary.md)): Claude Opus 5.5, judged by
GPT-6.3-Astra, passes 51/56; GPT-6.3-Astra, judged by Claude Opus 5.5, passes 53/56; Gemini 4 Neon, judged by
Claude Opus 5.5, passes 53/56. In the 168 outputs no judge found a changed number, condition, modality,
negation, actor or causal relation. Five of the eleven failures lie in the output: GPT and Gemini merge
「金丝雀发布」 into 「灰度发布」 without confirmation, GPT edits two texts that should be returned unchanged, and Gemini
asks for a criterion that its case excludes. The other six depend on how a judge reads a 「待确认」 item or the
wording of an invariant. For three of them the reading is not stable in this round: on the same point, one
judge gives a different verdict on another model's output, or the two judges reach opposite verdicts. Section
7 of the report puts the cases concerned as questions for the maintainer.

The maintainer ruled on those questions the same day
([decision 016](./docs/decisions/016-bl1-maintainer-rulings-ten-gold-cases.md)), and ten cases were amended.
Seven rulings loosen a case: a 「待确认」 item may be raised and need not be, or a wording no longer fails. Three
name an item as spurious, and one corrects the wording of a reason. On all twelve questions the maintainer chose
the option the orchestrator had recommended. By the rulings, four of the eleven failing records lose their only
fail reason and three failures are confirmed. The 30 outputs on the ten amended cases were then judged again under
the amended cases, with no candidate call (bl1a, [report](./eval/reports/bl1a-summary.md)). The result agrees
with that reading: the four records pass in three judgments of three, and the three fail in three of three.
With bl1's verdicts on the other 46 cases, the counts are 54/56 for Claude Opus 5.5, 53/56 for GPT-6.3-Astra and
54/56 for Gemini 4 Neon. They rose because the corpus was amended; `SKILL.md` and the outputs are unchanged. The
seven failures that remain all lie in the output: GPT and Gemini merge 「金丝雀发布」, GPT edits two texts that
should be returned unchanged, Opus raises two 「待确认」 items that are now ruled spurious, and Gemini asks for
what its case excludes. Two weaknesses of the harness were fixed with them: a judge
reply whose value begins with a backtick now parses and a reply that does not parse is kept, and `run` no
longer overwrites an output that is already there.

On 2026-12-18 the maintainer adopted the si8 candidate and ruled on eight questions
([decision 018](./docs/decisions/018-si8-maintainer-rulings-adoption-four-gold-cases.md)); on all eight the
maintainer chose the option the orchestrator had recommended. si8 was aimed at the seven failing records
above. In a full run of the 56 cases on each of the three models with the adopted text, six of the seven pass;
the seventh, Gemini's G-T-101, no longer merges the terms and still fails on another 「待确认」 item. The counts
are 54/56 for Claude Opus 5.5, 55/56 for GPT-6.3-Astra and 55/56 for Gemini 4 Neon, against 54, 53 and 54 for
the text before it. Three other records go from pass to fail; after repeated runs on both texts none of them
can be attributed to the change. One cost is known: on 「若延迟预算紧张，也可以推迟到下一维护窗口。」
GPT-6.3-Astra asks what is postponed in 17 of 31 runs, against 5 of 31 before. The maintainer ruled the
question spurious and accepted the cost.

Four of the eight rulings name a 「待确认」 item or a review finding as spurious, and four cases (G-S-001,
G-R-007, G-T-101, G-L-012) were amended to say so; each amendment tightens its case. The 24 existing outputs on
those four cases were then judged again under the amended cases, with no candidate call
([verdicts](./eval/reports/verdicts-si8a.yaml)): the adopted text passes 53/56, 54/56 and 55/56, and the text
before it 54, 53 and 54 as before. The counts fell because the cases are stricter; the outputs are unchanged.
Both new failures are on G-L-012, where the output asks how to confirm that writes have paused. The question
occurs on both texts: for GPT-6.3-Astra in 21 of 31 runs and 12 of 13, for Claude Opus 5.5 in 1 of 10 and 2 of
7, which is too few to tell whether the texts differ. The four spurious items are the targets of the next
iteration. For one of them, the success criterion of a step such as 「暂停写入」, the present wording of
`CTC-P003` allows the question; the rule and the ruling disagree, and that is left to the next iteration. At
the maintainer's request Gemini was not called after the rulings: Gemini has run none of si8's probes on any
candidate, and on G-S-001, G-R-007 and G-L-012 it has one run per text.

It is **not** a validated release. The gold corpus is agent-reviewed and cross-audited between two
models but **not human-reviewed**, and every other gate is measured against that corpus — so a gate
measured against unreviewed expectations reports the expectations, not the artifact. That is the
blocking item. Three narrower gaps are recorded alongside it: GPT's outputs went unjudged for want
of a fourth model, one model's sweep covered 35 of 56 cases, and the reverse-decoding pass was
Claude reading Claude-rendered prose. si7 closes two of these for the current text: each output is judged by a
model that did not produce it, and the reverse-decoding was done by GPT-6.2-Sol.

Contributor guidance is in [`AGENTS.md`](./AGENTS.md). New hard rules must clear the admission gate
in [`docs/decisions/000-design.md`](./docs/decisions/000-design.md) §20: a concrete failing input, a
concrete bad output, the risk, evidence that existing rules do not cover it, a test that
distinguishes good from bad, and a boundary example where the rule must not fire. "This would be
safer" is not sufficient.

## License

[MIT](./LICENSE)
