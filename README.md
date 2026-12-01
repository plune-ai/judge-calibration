# judge-calibration

How far can you trust an LLM judge? This repository holds a small, pre-registered pilot that measured how well four judges agree with a human labeller on 338 questions, with the protocol, data, labels, verdicts and scripts needed to repeat it.

**Headline (test split, 271 rows, 39 failures):** Claude Haiku 5.5 kappa 0.94, Jev 1.14.0 kappa 0.92, Claude Sonnet 5.5 kappa 0.91, Claude Haiku 4.5 kappa 0.47, always-pass 0.00. Jev was within noise of Haiku 5.5 and Sonnet 5.5 on questions with a checkable truth, at roughly 1/80 of Sonnet's cost. One labeller, 13% failures: read `REPORT.md` for the limits.

## What is here
| Path | What |
|---|---|
| `PROTOCOL.md` | The protocol frozen before any judge ran, plus the one logged amendment |
| `REPORT.md` | The results, group by group, with limits |
| `data/pilot.jsonl`, `data/meta.json` | The 338 questions (reference answers included) and their group and split |
| `labels/labels-labeller-A.jsonl` | The labeller's pass/fail for every answer, blind |
| `runs/` | Each judge's verdicts on the same cached answers (`plune run` JSON) |
| `configs/` | The `plune.yaml` files and Jev's criterion |
| `scripts/` | Dataset builder, analysis, and the Jev pilot script |
| `SHA256SUMS` | Hashes of every file |

## Reproduce
```bash
python3 scripts/analyze.py     # run from the repository root; rebuilds the tables in REPORT.md
```
To re-judge, run `plune run -c configs/plune-haiku55.yaml` (needs provider keys; the bot's answers are included in `runs/` for inspection) and compare with `plune judge-check labels/labels-labeller-A.jsonl --run <your run>.json` (CLI 0.39.14).

## How to read the timestamps
The protocol was frozen and committed before any judge was run, and the verdict files were hashed before the labels were joined. That history sits in a private repository, so it can be shown but not independently verified. The SHA-256 of the original frozen protocol is in `PROTOCOL.md`. For the next, larger experiment we will publish the protocol before running anything.

## Limits in one breath
One human labeller, so no human-to-human ceiling; 39 failures in the test split, so intervals are still wide; a factual, checkable-truth question set, so ambiguous questions are not covered; one bot model; judges did not see the reference answer.

## Who did this
The Plune team ran the pilot. Parts of the preparation and analysis were done with an AI assistant; no model labelled any row. Jev is a judge model served through the TypeSafe API and was evaluated like the others.

## Licence
Code: MIT (`LICENSE`). Data, labels and verdicts: CC BY 4.0 (`LICENSE-DATA`).
