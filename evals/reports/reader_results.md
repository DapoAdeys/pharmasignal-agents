# Reader evaluation

The reader flags whether a sentence reports an adverse drug event, and was checked against the dataset's own labels. Each sample is balanced: half adverse events, half not. The 100 evaluation rows are two batches of 50, drawn with different seeds.

| Set | Sentences | Agree | False alarms | Misses |
|---|---|---|---|---|
| Development (used to write the rules) | 10 | 9 | 1 | 0 |
| Evaluation, two batches | 100 | 88 | 12 | 0 |
| New batch through ingestion | 50 | 44 | 5 | 1 |

## Development history

The rules were tuned on the 10-sentence development set before any evaluation:
- Organ systems were added as a fixed list of categories.
- Seriousness definitions were written from the FDA categories.
- A line stating that seizures, allergic bronchospasm and serious blood disorders count as serious was added after one dev sentence was rated "unknown". The dev set was not re-run after this change.
No rule or prompt changes were made after the evaluation started.

- **Agree:** the reader and the dataset label match.
- **False alarm:** the reader flags an adverse event that the dataset does not label as one.
- **Miss:** the reader fails to flag a labelled adverse event. This is the costly error.

## Results on the 150 unseen sentences
- **Agreement:** 88% (132/150).
- **Misses:** 1 of 75 real events (1.3%). With a sample this small, the true rate could plausibly be as high as about 7%.
- **False alarms:** 17 of 75 non-events (23%).

| Review status | Reviewed cases listed last with their decision | Pass (pytest; case 3458 on real data) |

`data/samples/sample_a_b_100.csv` holds the 100 evaluated sentences: rows 1-50 are batch A, rows 51-100 are batch B (drawn after excluding the dev set and batch A, 25 per label, random_state=11). Results are in `outputs/eval/sample_a_b_100_result.csv`.

## Limits
- The dataset labels general risk statements inconsistently. The reader counts them as adverse events, which causes most of the false alarms.
- Seriousness and organ systems have no reference labels, so they were not scored.

Raw answers: [`results/reader/`](../results/reader/)