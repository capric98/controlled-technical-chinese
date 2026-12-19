"""The full runs of the gold corpus in si8, and the candidate text each was made with.

si8 has three. The first was made on candidate v6. The adversarial review of v6's final wordings then
returned `revise` on two of its six edits (review/adjudication.md §5) and the candidate became v9, on which
GPT and Gemini made a second full run. GPT's probe runs of v9 then showed a cost of one of the two changes,
the naturalness review of v9 came in, and the text became v10 (adjudication.md, "After the runs of v9"); the
third full run is the regression run of the text that is proposed. All three are kept.

  si8f-MODEL-FAMILY   candidate v6        merged verdicts: eval/reports/verdicts-si8-v6.yaml
  si8g-MODEL-FAMILY   candidate v9        GPT and Gemini only (Opus: 24 of 56 outputs, cut off by the usage
                                          limit). Gemini's outputs judged by Opus and, as a second reading,
                                          by GPT; GPT's not judged: eval/reports/verdicts-si8-v9.yaml
  si8h-MODEL-FAMILY   the proposed text   merged verdicts: eval/reports/verdicts-si8.yaml

The scripts beside this file read the label from the environment variable SI8_FULL (default: si8h).
"""
import os

FINAL = "v10"
FULL_RUNS = {"si8f": "v6", "si8g": "v9", "si8h": FINAL}
MERGED_NAME = {"si8f": "verdicts-si8-v6.yaml", "si8g": "verdicts-si8-v9.yaml", "si8h": "verdicts-si8.yaml"}
PFX = os.environ.get("SI8_FULL", "si8h")
assert PFX in FULL_RUNS, PFX
