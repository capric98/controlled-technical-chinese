# gr1 — the seven amended gold cases on the current `SKILL.md`

Date: 2026-11-25. Relates to `docs/decisions/012-gr1-gold-audit-maintainer-rulings.md`, open item G1.

## 1. What was run

- **Skill:** the root `SKILL.md` (sha256 `ed1de342…`), byte-identical to `dev/inbox/si6/cand/v5/SKILL.md`.
- **Gold:** `eval/gold/` at commit `c65642c`, after decision 012's amendments.
- **Cases:** G-P-005, G-L-010, G-A-001, G-A-003, G-R-009, G-R-011, G-T-101. Three replicates each, run ids
  `gr1-amended-r1` to `r3`.
- **Candidate and judge:** Claude Opus 5.5 (`CTC_CLAUDE_MODEL=claude-opus-5-5`) for both, as in si2–si6. The judge
  prompt is `dev/prompts/judge-semantic.v1.md`, batch 3.
- **Commands, per replicate:**

  ```bash
  uv run tools/ctc_eval.py run --model claude --run-id gr1-amended-rN --case-id G-P-005 --case-id G-L-010 \
    --case-id G-A-001 --case-id G-A-003 --case-id G-R-009 --case-id G-R-011 --case-id G-T-101
  uv run tools/ctc_eval.py bundle --run-id gr1-amended-rN
  uv run tools/ctc_eval.py judge --run-id gr1-amended-rN --judge claude --batch 3
  ```

  G-L-010 of `r1` was produced by a single-case call of the same `run` command made first, to check that the CLI
  answered.
- **Evidence:** `dev/inbox/gr1-runs-outputs.jsonl` (21 outputs) and `eval/reports/verdicts-gr1.claude.yaml`
  (21 verdicts).

## 2. Result

No deterministic failure in 21 outputs. 15 of 21 judged pass.

| case | r1 | r2 | r3 | pass | amended by 012 |
| --- | --- | --- | --- | --- | --- |
| G-A-001 | fail | fail | fail | 0/3 | a 「待确认」 item is now required (M3) |
| G-L-010 | pass | fail | fail | 1/3 | a 「待确认」 item is now required (M2) |
| G-P-005 | pass | pass | fail | 2/3 | no; expectation confirmed (M1) |
| G-A-003 | pass | pass | pass | 3/3 | an item for step 2 is accepted (M4) |
| G-R-009 | pass | pass | pass | 3/3 | 「千万不要」 not to 「禁止」; 「请」 neutral (M5, M5b) |
| G-R-011 | pass | pass | pass | 3/3 | the uncertainty stays on 「无法连接」 (M6) |
| G-T-101 | pass | pass | pass | 3/3 | keep both terms and ask (M7, M7b) |

The orchestrator read all 21 outputs against the verdicts and found no verdict to dispute.

## 3. The failures

- **G-A-001, 0/3.** Every output is the source, unchanged, with no 「待确认」 section. The body is correct; the
  required item is missing. The saved si6 v5 output of this case is the same (below), so 0 of 4.
- **G-L-010, 1/3.** One output returns the source and raises whether 「以下」 includes 80. Two return the source
  alone. With the saved si6 v5 output, which raises it, 2 of 4.
- **G-P-005, 2/3.** One review answers 「未发现违规」. The expectation did not change in gr1, and decision 011
  records the same miss on the si5 text (2/3) and on v3 (2/4).

In every passing output of the four other cases the amended invariant is met by the same behaviour:

- G-A-003: the body is unchanged and one item is raised, for step 2, in all three.
- G-R-009: 「千万不要」 becomes 「切勿」 in all three; 「请」 is kept in all three.
- G-R-011: the hedge stays on 「无法连接」 (「似乎」 twice, 「可能」 once) and the cause clause is kept.
- G-T-101: both terms are kept and the co-reference of 「金丝雀发布」 with 「灰度发布」 is raised in all three.

## 4. Saved si6 v5 outputs, read by string match

The si6 runs of 2026-11-09 used the same skill text and the same model. Their outputs were not re-judged; the
counts below come from string matching and from reading.

- G-A-001: 1 output, unchanged, no 「待确认」.
- G-L-010: 1 output, unchanged, with an item on 「以下」.
- G-T-101: 20 outputs (shard copies excluded). 17 keep both terms and ask about the pair, 2 keep both and raise no
  co-reference item, 1 replaces 「金丝雀发布」 with 「灰度发布」.
- G-A-003, G-R-009, G-R-011, G-P-005: 1 output each, matching this run's passing outputs.

## 5. Reading

- **The same construction is reported in review and passed over in rewrite.** G-P-005 (review) reports the omitted
  actor after 「通知各采集端，随后…」 in 2 of 3 runs; G-A-001 (rewrite) raises the actor after
  「上报调度器，随后…」 in 0 of 4. Decision 012 M8 says both are ambiguous. This is a failing case in the sense of
  `000-design.md` §20; no change to `SKILL.md` is proposed here.
- **The boundary words 「以上」「以下」 are raised about half the time.** CTC-L004 routes an ambiguous boundary
  expression to CTC-A005 without naming these words.
- **G-P-005's instability predates gr1.**

## 6. Limitations

- One model generates and judges. D001's caution applies.
- Three replicates per case. A 0/3 with a matching saved output is a stable signal; a 1/3 and a 2/3 are not rates.
- The judge sees `invariants`, `expected_issues` and `over_edit_trap` only (decision 012, G2), and a spurious
  「待确认」 item does not fail a case (G3). Several passing outputs carry extra items that were not assessed.
- The saved si6 outputs in §4 are not judged.
- The other 49 gold cases were not run. si6's 56/56 was measured before decision 012's amendments.
