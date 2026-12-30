# Reader evaluation

The reader flags whether a sentence reports an adverse drug event, checked against the dataset's own labels. Samples are balanced (half adverse events, half not); the 100 evaluation rows are two batches of 50 drawn with different seeds.

**Agree:** reader and label match. **False alarm:** reader flags an event the label does not. **Miss:** reader fails to flag a labelled event (the costly error).

| Set | Sentences | Agree | False alarms | Misses |
|---|---|---|---|---|
| Development (used to write the rules) | 10 | 9 | 1 | 0 |
| Evaluation, two batches | 100 | 88 | 12 | 0 |
| New batch through ingestion | 50 | 44 | 5 | 1 |

**On the 150 unseen sentences:** agreement 88% (132/150); misses 1 of 75 real events (1.3%, plausibly up to ~7% at this sample size); false alarms 17 of 75 non-events (23%).

**Rule development** (10-sentence dev set, before any evaluation): organ systems as a fixed category list; seriousness definitions from the FDA categories; a line making seizures, allergic bronchospasm and serious blood disorders "serious", added after one dev sentence was rated "unknown" (dev set not re-run after).

**Data:** `data/samples/sample_a_b_100.csv` holds the 100 evaluated sentences (rows 1-50 batch A, 51-100 batch B, drawn after excluding the dev set and batch A, 25 per label, random_state=11). Results: `evals/results/reader/sample_a_b_100_result.csv`.

## Seriousness judge

A second model (gpt-6-sol, one tier above the reader's Luna; not Astra, too costly) rated the 62 adverse-event rows independently, as a chain with one call per row. Results: `evals/results/reader/sample_a_b_100_judged.csv`. A Luna comparison and a different vendor were considered and not run. The reader prompt was left unchanged; rule gap for future work: predictions and animal studies rated serious.

Agreement by reader rating: serious 24/29, unknown 26/29, not_serious 4/4; overall 54/62 (87%). The 8 disagreements: 5 reader serious / judge unknown, 2 reader unknown / judge serious, 1 reader unknown / judge not_serious.

## Limits
- The dataset labels general risk statements inconsistently. The reader counts them as adverse events, which causes most of the false alarms.
- Seriousness and organ systems have no reference labels, so they were not scored.

Raw answers: [`results/reader/`](../results/reader/)