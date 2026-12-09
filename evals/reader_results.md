# Reader evaluation

The reader flags whether a sentence reports an adverse drug event, and was checked against the dataset's own labels. Each sample is balanced: half adverse events, half not. The 100 evaluation rows are two batches of 50, drawn with different seeds.

| Set | Sentences | Agree | False alarms | Misses |
|---|---|---|---|---|
| Development (used to write the rules) | 10 | 9 | 1 | 0 |
| Evaluation, two batches | 100 | 88 | 12 | 0 |
| New batch through ingestion | 50 | 44 | 5 | 1 |

- **Agree:** the reader and the dataset label match.
- **False alarm:** the reader flags an adverse event that the dataset does not label as one.
- **Miss:** the reader fails to flag a labelled adverse event. This is the costly error.

## Results on the 150 unseen sentences
- **Agreement:** 88% (132/150).
- **Misses:** 1 of 75 real events (1.3%). With a sample this small, the true rate could plausibly be as high as about 7%.
- **False alarms:** 17 of 75 non-events (23%).

## Limits
- The dataset labels general risk statements inconsistently. The reader counts them as adverse events, which causes most of the false alarms.
- Seriousness and organ systems have no reference labels, so they were not scored.

Raw answers: [`results/`](results/)