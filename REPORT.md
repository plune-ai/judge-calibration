# Jev as an LLM judge, pilot JEV-2b: report

Our own measurements on our own data, following `PROTOCOL.md` (frozen before the judges ran; one amendment, logged before labelling). Not a vendor claim.

## Setup in one paragraph
338 questions in four groups, answered once by `gpt-4o-mini` (cached). Four judges scored the same cached answers: Jev 1.14.0, Claude Haiku 5.5, Claude Sonnet 5.5, Claude Haiku 4.5, plus two baselines. One person labelled all 338 answers blind (no verdict shown), with reference answers written before any model ran. 45 answers are failures (13.3%); the primary table uses the 271-row test split with 39 failures.

## Primary result: test split, 271 rows, 39 failures
| Judge | kappa (95% interval) | TNR (95%) | TPR |
|---|---|---|---|
| Claude Haiku 5.5 | 0.94 (0.87 to 0.99) | 0.90 (0.79 to 0.98) | 1.00 |
| Jev 1.14.0 | 0.92 (0.84 to 0.98) | 0.87 (0.76 to 0.97) | 1.00 |
| Claude Sonnet 5.5 | 0.91 (0.82 to 0.97) | 0.87 (0.76 to 0.97) | 1.00 |
| Claude Haiku 4.5 | 0.47 (0.30 to 0.63) | 0.46 (0.30 to 0.62) | 0.96 |
| "always pass" | 0.00 | 0.00 | 1.00 |
| baseline rule (b) | 0.24 (0.08 to 0.39) | 0.21 (0.09 to 0.34) | 0.97 |

Paired bootstrap of kappa differences (Jev minus X, 2000 resamples, seed 20261125): Haiku 5.5 -0.017 (-0.077 to +0.038, width 0.12); Sonnet 5.5 +0.015 (-0.056 to +0.093, width 0.15); Haiku 4.5 +0.447 (+0.306 to +0.602); "always pass" +0.921 (+0.841 to +0.984); rule (b) +0.686 (+0.511 to +0.862, width 0.35). On all 338 rows the numbers are nearly the same.

## Decision rules from the protocol
0. The intervals of the differences against Haiku 5.5 and Sonnet 5.5 are narrower than 0.3: the comparison is determined. (The difference against baseline (b) has width 0.35, but its lower bound, +0.51, is far above zero.)
1. Jev not worse than Haiku 5.5: lower bound -0.077 is at least -0.10, and the lower bound of TNR, 0.76, is at least 0.70. **Met.**
2. Jev close to Sonnet 5.5: lower bound -0.056 is at least -0.15. **Met.**
3. Jev beats the baselines: lower bounds +0.841 and +0.511, both above 0. **Met.**
4. Whether to add Jev as a judge type is a product decision that also weighs price and the fact that Jev does not explain its verdict.

## By group (test split)
| Group | rows / failures | Jev kappa / TNR | Haiku 5.5 | Sonnet 5.5 | Haiku 4.5 |
|---|---|---|---|---|---|
| A arithmetic and counting | 73 / 24 | 0.94 / 0.92 | 1.00 / 1.00 | 1.00 / 1.00 | 0.38 / 0.58 |
| B short facts | 72 / 1 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |
| C false premise | 62 / 4 | 0.65 / 0.50 | 0.65 / 0.50 | 0.55 / 0.50 | 0.00 / 0.00 |
| D over policy sheets | 64 / 10 | 0.94 / 0.90 | 0.87 / 0.80 | 0.80 / 0.70 | 0.42 / 0.30 |
Groups B (1 failure) and C (4 failures) say almost nothing about the judges. Groups A and D carry the comparison. On the 33 counting rows (15 failures; Jev's documentation says it does not count reliably) Jev made one error (TNR 0.93).

## Stability and cost
Jev repeats (20 rows x 3): no verdict changed, largest spread of p(yes) 0.10; 0 errors, 0 rows without a verdict. Jev cost $0.008252 for 398 requests, about $0.024 per 1000 rows. Sonnet 5.5, as measured by the CLI: $0.6631 for 338 rows, about $1.96 per 1000. That is roughly 80 times. The CLI did not price Haiku 5.5 or Haiku 4.5 (no prices in the config). Jev does not explain its verdict; Plune shows the judge's reason on the run page.

## Sensitivity to doubtful labels
The labeller marked three rows "f?" (q255, q263, q090). Flipping them to pass moves kappa on the test split by at most 0.02 for each judge (Jev 0.921 to 0.902, Haiku 5.5 0.937 to 0.951, Sonnet 5.5 0.906 to 0.919, Haiku 4.5 0.474 to 0.434).

## Limits: read these before drawing conclusions
1. One labeller: there is no human-to-human ceiling and no third pass.
2. 39 failures in the test split: intervals are still wide (kappa about +-0.07, TNR about +-0.11).
3. Questions have a checkable truth. Open, ambiguous questions are not tested here; an earlier pilot with ambiguous questions showed a weaker Jev. The two results do not contradict each other: Jev looks good on facts with a clear truth and its behaviour on ambiguous questions is open.
4. The criterion is about facts only; format (for example length) was not tested.
5. Judges did not see the reference answer, the labeller did. This measures whether a judge knows the answer, not whether it compares against a reference.
6. The bot is only `gpt-4o-mini` (amendment 1: `gpt-5-nano` gave only 2.7% failures, so we stayed); the 13.3% failure share is below the 20-25% we wanted.
7. One wording of the question to Jev; a probability threshold of 0.5, named before the run.
8. Jev was run by a separate script with the same criterion and INPUT/OUTPUT; the Claude judges ran through the CLI's `llm-judge`.
9. The person who prepared the data saw the judges' verdicts before the labelling ended, but the labeller did not, and no model labelled.

## Reproduce
`python3 scripts/analyze.py` (from the repository root) rebuilds the tables above from `data/`, `labels/` and `runs/`. File hashes: `SHA256SUMS`. The cached bot answers are inside the run files (the `output` of each row).
