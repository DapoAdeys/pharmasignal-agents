# Reader evaluation

No dataset sentences are stored here. Raw results stay in the ignored outputs folder.

| Set | Sentences | Agree | False alarms | Misses |
|---|---|---|---|---|
| Development (prompt tuning) | 10 | 9 | 1 | 0 |
| Evaluation, two batches | 100 | 88 | 12 | 0 |
| New batch through ingestion | 50 | 44 | 5 | 1 |

Across the 150 unseen sentences: 88% agreement (132/150), 1 miss in 75 real events (1.3%, and the true rate could plausibly be up to about 7%), and 17 false alarms in 75 non-events (23%).

The reader and its rules were unchanged across the runs. Known limit: the dataset labels general risk statements inconsistently, so the reader's rule (general risk counts) causes most false alarms. Seriousness and organ systems have no reference labels.