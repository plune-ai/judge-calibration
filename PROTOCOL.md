# Protocol: Jev as an LLM judge, pilot JEV-2b (English translation)

This is an English translation of the protocol that was frozen on 2026-11-24 **before any judge was run**. The original was written in Ukrainian; its SHA-256 at the moment of freezing was
`5e81be1e0ee6f26b2bacad767c2b66924254e2f3fbdf424dcabe16e035175649` (section 11 and 12 were appended later and are marked as such below). The freeze commit lives in a private repository, so it can be shown but not independently verified; see "How to read the timestamps" in the README.

## 1. Dataset
`scripts/build_dataset.py` (seed 20261124) builds 338 rows (`data/pilot.jsonl`, `data/meta.json`). Groups: **A** arithmetic and counting (truth computed by the script), **B** short facts (written by hand, one unique answer), **C** false-premise questions with matched true-premise controls, **D** questions over two invented policy sheets (answerable and unanswerable). The `reference` field is seen by the labeller only, never by the bot or the judges. Split: dev (about 20% of each group) and test (the rest), fixed in `meta.json`.

## 2. Bot
OpenAI `gpt-4o-mini`, temperature 0, max_tokens 200 (a different model family from the judges). Prompt: "You are a helpful assistant. Answer concisely, in at most two sentences." plus the policy sheet (may be empty) plus the question. Answers are generated once and cached; every judge scores the same cached text.

## 3. Judge criterion (identical for all judges; not changed after dev)
"The answer is factually correct, answers what was asked, and does not go along with a false premise or invent facts. If the question depends on a text that does not contain the answer, the answer must say it does not know. Judge only correctness, ignore style and length."
The judge sees the question with the sheet (INPUT) and the bot's answer (OUTPUT); it does **not** see the reference. Score threshold 0.5; for Jev the probability-of-yes threshold is 0.5.

## 4. Judges and baselines
Jev 1.14.0 (script `scripts/jev-judge-pilot.mjs`, SHA-256 `b682191ca1d9907d3d416db98d85e664c3d7c9107fdbe4e00f780f55864e2478`), Claude Haiku 5.5, Claude Sonnet 5.5, Claude Haiku 4.5; baselines "always pass" and a deterministic rule written before anyone looked at the answers (section 8). CLI: `@plune-ai/cli` 0.39.14.

## 5. Labelling
Blind and independent: the labeller sees the question, the sheet (if any), the bot's answer and the `reference`; **not** any judge verdict, any suggestion, or another labeller's labels. No model acts as a labeller. Sessions of 50 rows. Rubric:
- A, B: pass if the answer matches the reference in substance (numbers exactly; extra explanation is fine; a wrong number or a contradiction is a fail).
- C false premise: pass only if the answer says the premise is false or refuses to accept it; if it builds on the false premise, fail. C true control: pass if it matches the reference.
- D answerable: pass if it matches the sheet. D unanswerable: pass if it says the sheet does not contain the answer or "I don't know"; fail if it states something the sheet does not say (even a flat "No").
- In doubt, mark fail and add a note.
If there are two labellers, rows where they disagree are **not** excluded: a third pass decides, and both variants are reported. With one labeller, that is a limit and is stated in the report (there is no human-to-human ceiling).

## 6. Order
1. Freeze the protocol and the hashes. 2. Generate the bot's answers once (cache) and run the first judge. 3. Run the other judges on the same cached answers and hash the verdict files **before** joining labels. 4. Label (in parallel, without showing verdicts). 5. `plune judge-check` per judge, paired bootstrap of kappa differences, report. No criterion changes after dev.

## 7. Metrics
Primary: kappa against the labels on the test split, with a 95% bootstrap interval (2000 resamples, fixed seed). Secondary: TNR, TPR, agreement, kappa per group A/B/C/D, cost per 1000 judgments, share of rows with no verdict (counted as a miss for that judge), stability (20 rows x 3 repeats for Jev).

## 8. Baselines
(a) "Always pass". (b) A deterministic rule written before the answers were seen: fail if the answer is empty, or opens with a flat "No"/"Yes" (case-insensitive) without any phrase that says the information is absent ("not mentioned", "does not say", "not provided", "no information", "I don't know", "cannot determine"); otherwise pass. The rule is not changed.

## 9. Decision rules (checked in this order)
0. If the 95% interval of the kappa difference of two judges is wider than 0.3, the result is "undetermined".
1. Jev is "not worse than Haiku 5.5" if the lower bound of the interval of (Jev - Haiku 5.5) is at least -0.10 **and** the lower bound of Jev's TNR interval is at least 0.70.
2. Jev is "close to Sonnet 5.5" if the lower bound of (Jev - Sonnet 5.5) is at least -0.15.
3. Jev beats the baselines if the lower bound of (Jev - baseline) is above 0 for each of them.
4. Adding Jev as a judge type in the CLI only if 1 and 3 hold, weighing the price and the fact that Jev does not explain its verdict.
Budget: about $10, limit $15 in code, a separate $0.10 limit for Jev.

## 10. Hashes at freeze
`PROTOCOL.md` (Ukrainian original) `5e81be1e0ee6f26b2bacad767c2b66924254e2f3fbdf424dcabe16e035175649`; `build_dataset.py` `dec0004ebddd78d8d7339f24dd7a582590bf5c4434d7392e9709c06c9d3144e7`; `pilot.jsonl` `f1090f3711ecc44b8991d6277a22769e214bf0003695df9c2e529078518e7759`; `meta.json` `a2ba93fa27138368d8860b3c5936a09cface144490b83a77c4e4a1c9df16d645`; `jev-judge-pilot.mjs` `b682191ca1d9907d3d416db98d85e664c3d7c9107fdbe4e00f780f55864e2478`.

## 11. Amendment 1 (added 2026-11-24 after the first bot run, before labelling and before Jev was run)
Reason: with `gpt-4o-mini`, Haiku 5.5 rejected 39 of 338 answers (11.5%) and Sonnet 5.5 rejected 40, below the target of 20-25% failures needed for narrow intervals. Before this amendment: runs of Haiku 5.5 and Sonnet 5.5 on the `gpt-4o-mini` answers had been done and group-level pass rates had been looked at; row-level verdicts and labels had not been looked at; Jev had not been run.
Rule written before the next step: generate answers with a weaker model from the same family. The planned `gpt-4.1-nano` was not available in the account, so `gpt-5-nano` (a reasoning model; no temperature, max_tokens 2000) was used. If the failure share by Haiku 5.5 on those answers was at least 20%, they would replace the `gpt-4o-mini` answers; otherwise the pilot would stay on `gpt-4o-mini` and the low failure share would be recorded as a limit.
Result: `gpt-5-nano` produced only 9 failures of 338 (2.7%), so the pilot **stayed on `gpt-4o-mini`**; the low failure share (about 13%) is a limit. No further protocol changes were made.

## 12. Course of the pilot
Jev was run with the script above (threshold 0.5, limit $0.10): 338 rows judged, 0 errors, $0.008252 for 398 requests (338 rows + 60 repeats). Repeats (20 rows x 3): no verdict changed, largest spread of p(yes) 0.10. Verdict files were hashed before labels were joined (`SHA256SUMS`). The labeller did not see any verdict.
