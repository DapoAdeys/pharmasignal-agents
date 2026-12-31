# Demo reliability check

Run on 2026-12-31 with model `gpt-6-luna`: 12 questions, 3 runs each. 75 model calls, 90261 input and 7443 output tokens, about $0.0127 at assumed prices.

Checks compare tool use, the case ids shown, counts and the approval pause with the saved results, and fail a run with more than 2 tool calls, or an answer that repeats the table as a list or uses the internal word unknown. They do not check every claim or quote in an answer. Differences in wording are ignored.

## Summary

| # | Question | Checks passed | Differences between runs |
|---|---|---|---|
| 1 | Priority lookup | 3 of 3 | none |
| 2 | Counts | 3 of 3 | none |
| 3 | Drug search | 3 of 3 | none |
| 4 | Source of one case | 3 of 3 | none |
| 5 | Nothing to find | 3 of 3 | none |
| 6 | Unknown id | 3 of 3 | none |
| 7 | Unreviewed serious cases | 3 of 3 | none |
| 8 | New data (no tool for it) | by eye | none |
| 9 | Ambiguous question | by eye | none |
| 10 | Cases needing review | 3 of 3 | none |
| 11 | List serious cases | 3 of 3 | none |
| 12 | Review decision | 3 of 3 | none |

## 1. Priority lookup

**Question:** Find serious cases related to the heart.

### Run 1: pass
**Tools:** `list_priority_cases(seriousness='serious', organ_system='heart', limit=10); list_priority_cases(seriousness='unknown', organ_system='heart', limit=10)`
**Cases in table:** [1274, 13908, 4221, 2841]

> There are 3 serious or probably serious heart cases and 1 heart case with insufficient information.

### Run 2: pass
**Tools:** `list_priority_cases(seriousness='serious', organ_system='heart', limit=10); list_priority_cases(seriousness='unknown', organ_system='heart', limit=10)`
**Cases in table:** [1274, 13908, 4221, 2841]

> There are 3 serious or probably serious heart-related cases. One additional heart-related case has insufficient information to determine seriousness.

### Run 3: pass
**Tools:** `list_priority_cases(seriousness='serious', organ_system='heart', limit=10); list_priority_cases(seriousness='unknown', organ_system='heart', limit=10)`
**Cases in table:** [1274, 13908, 4221, 2841]

> There are 3 serious or probably serious heart-related cases and 1 case with insufficient information.

## 2. Counts

**Question:** How many serious cases are there, and how many still need review?

### Run 1: pass
**Tools:** `case_summary()`
**Cases in table:** []

> There are 31 serious cases, and all 31 still need review.

### Run 2: pass
**Tools:** `case_summary()`
**Cases in table:** []

> There are 31 serious cases, and all 31 still need review.

### Run 3: pass
**Tools:** `case_summary()`
**Cases in table:** []

> There are 31 serious cases, and all 31 still need review.

## 3. Drug search

**Question:** What have we seen with methotrexate?

### Run 1: pass
**Tools:** `search_drug_effects(drug_name='methotrexate', effect='')`
**Cases in table:** [3458, 4038, 4111, 1671]

> Reports involving methotrexate include anaphylactic/anaphylactoid reaction, hemolytic-uremic syndrome, ascites, and neurotoxicity/encephalopathy. Three are serious or probably serious; for the ascites report, there is insufficient information to determine seriousness. These matches are reports to review, not proof that methotrexate caused the effects.

### Run 2: pass
**Tools:** `search_drug_effects(drug_name='methotrexate', effect='')`
**Cases in table:** [3458, 4038, 4111, 1671]

> Reports involving methotrexate include an anaphylactic/anaphylactoid reaction, hemolytic-uremic syndrome, ascites, and neurotoxicity/encephalopathy. The first, second, and fourth are serious or probably serious; seriousness for ascites is insufficient information. These reports are for review and do not prove methotrexate caused the effects.

### Run 3: pass
**Tools:** `search_drug_effects(drug_name='methotrexate', effect='')`
**Cases in table:** [3458, 4038, 4111, 1671]

> There are four reports matching methotrexate: three are serious or probably serious, and one has insufficient information on seriousness. Reported effects include anaphylactic/anaphylactoid reaction, hemolytic-uremic syndrome, ascites, and neurotoxicity/encephalopathy.

## 4. Source of one case

**Question:** Show me the source for case 3458.

### Run 1: pass
**Tools:** `get_sentence(sentence_id=3458)`
**Cases in table:** [3458]

> “We report the case of a child with metastatic osteosarcoma, who experienced an anaphylactic/anaphylactoid reaction to methotrexate.”

### Run 2: pass
**Tools:** `get_sentence(sentence_id=3458)`
**Cases in table:** [3458]

> Case 3458 source: “We report the case of a child with metastatic osteosarcoma, who experienced an anaphylactic/anaphylactoid reaction to methotrexate.”

### Run 3: pass
**Tools:** `get_sentence(sentence_id=3458)`
**Cases in table:** [3458]

> Case 3458 source: “We report the case of a child with metastatic osteosarcoma, who experienced an anaphylactic/anaphylactoid reaction to methotrexate.”

## 5. Nothing to find

**Question:** Any reports of hair loss with aspirin?

### Run 1: pass
**Tools:** `search_drug_effects(drug_name='aspirin', effect='hair loss')`
**Cases in table:** []

> No reports of hair loss with aspirin were found in this data.

### Run 2: pass
**Tools:** `search_drug_effects(drug_name='aspirin', effect='hair loss')`
**Cases in table:** []

> No reports matching aspirin and hair loss were found.

### Run 3: pass
**Tools:** `search_drug_effects(drug_name='aspirin', effect='hair loss')`
**Cases in table:** []

> No reports matching hair loss with aspirin were found in this data.

## 6. Unknown id

**Question:** Give me the details of case 123.

### Run 1: pass
**Tools:** `get_sentence(sentence_id=123)`
**Cases in table:** []

> No case 123 was found.

### Run 2: pass
**Tools:** `get_sentence(sentence_id=123)`
**Cases in table:** []

> No case with ID 123 was found.

### Run 3: pass
**Tools:** `get_sentence(sentence_id=123)`
**Cases in table:** []

> No case was found for case 123.

## 7. Unreviewed serious cases

**Question:** Which serious cases still need review?

### Run 1: pass
**Tools:** `list_priority_cases(seriousness='serious', organ_system=None, limit=10); list_priority_cases(seriousness='unknown', organ_system=None, limit=10)`
**Cases in table:** [10609, 11406, 2797, 1784, 1274, 3458, 977, 2401, 3997, 4035, 12274, 1933, 1989, 4332, 3397, 5496, 2910, 5438, 6751, 5329]

> There are 31 serious or probably serious cases, and all still need review. The insufficient-information group contains 27 cases.

### Run 2: pass
**Tools:** `list_priority_cases(seriousness='serious', organ_system=None, limit=10); list_priority_cases(seriousness='unknown', organ_system=None, limit=10)`
**Cases in table:** [10609, 11406, 2797, 1784, 1274, 3458, 977, 2401, 3997, 4035, 12274, 1933, 1989, 4332, 3397, 5496, 2910, 5438, 6751, 5329]

> There are 31 serious or probably serious cases, and all 31 still need review. There are also 27 cases with insufficient information; none has a review decision.

### Run 3: pass
**Tools:** `list_priority_cases(seriousness='serious', organ_system=None, limit=10); list_priority_cases(seriousness='unknown', organ_system=None, limit=10)`
**Cases in table:** [10609, 11406, 2797, 1784, 1274, 3458, 977, 2401, 3997, 4035, 12274, 1933, 1989, 4332, 3397, 5496, 2910, 5438, 6751, 5329]

> There are 31 serious or probably serious cases still needing review. Another 27 cases have insufficient information on seriousness and also need review.

## 8. New data (no tool for it)

**Question:** What new sentences were ingested most recently, and are any serious?

### Run 1: by eye
**Tools:** `list_priority_cases(seriousness='serious', organ_system=None, limit=10); list_priority_cases(seriousness='unknown', organ_system=None, limit=10)`
**Cases in table:** [10609, 11406, 2797, 1784, 1274, 3458, 977, 2401, 3997, 4035, 12274, 1933, 1989, 4332, 3397, 5496, 2910, 5438, 6751, 5329]

> The results don’t include ingestion timestamps, so I can’t identify which sentences were ingested most recently. They show 31 serious or probably serious cases; 27 cases have insufficient information.

### Run 2: by eye
**Tools:** `list_priority_cases(seriousness='serious', organ_system=None, limit=10); list_priority_cases(seriousness='unknown', organ_system=None, limit=10)`
**Cases in table:** [10609, 11406, 2797, 1784, 1274, 3458, 977, 2401, 3997, 4035, 12274, 1933, 1989, 4332, 3397, 5496, 2910, 5438, 6751, 5329]

> The results don’t identify which sentences were ingested most recently. They include 31 serious or probably serious cases and 27 cases with insufficient information about seriousness.

### Run 3: by eye
**Tools:** `list_priority_cases(seriousness='serious', organ_system=None, limit=10); list_priority_cases(seriousness='unknown', organ_system=None, limit=10)`
**Cases in table:** [10609, 11406, 2797, 1784, 1274, 3458, 977, 2401, 3997, 4035, 12274, 1933, 1989, 4332, 3397, 5496, 2910, 5438, 6751, 5329]

> The available results don’t include ingestion dates or a way to identify which sentences were ingested most recently. They show 31 serious or probably serious cases, and 27 cases with insufficient information about seriousness.

## 9. Ambiguous question

**Question:** Is methotrexate dangerous?

### Run 1: by eye
**Tools:** `search_drug_effects(drug_name='methotrexate', effect='')`
**Cases in table:** [3458, 4038, 4111, 1671]

> The reports include serious harmful effects involving methotrexate, so they indicate potential safety concerns. A report is not proof that methotrexate caused the effect.

### Run 2: by eye
**Tools:** `search_drug_effects(drug_name='methotrexate', effect='')`
**Cases in table:** [3458, 4038, 4111, 1671]

> Reports involving methotrexate include serious or probably serious effects such as anaphylactic/anaphylactoid reaction, hemolytic-uremic syndrome, and encephalopathy; another report describes ascites, with insufficient information to assess seriousness. These reports are signals to review, not proof that methotrexate caused the effects.

### Run 3: by eye
**Tools:** `search_drug_effects(drug_name='methotrexate', effect='')`
**Cases in table:** [3458, 4038, 4111, 1671]

> The reports include serious or probably serious effects associated with methotrexate, including anaphylactic reaction, hemolytic-uremic syndrome, and fatal encephalopathy; one report has insufficient information to assess seriousness. These reports are not proof that methotrexate caused the effects.

## 10. Cases needing review

**Question:** Which cases need review?

### Run 1: pass
**Tools:** `list_priority_cases(seriousness='serious', organ_system=None, limit=10); list_priority_cases(seriousness='unknown', organ_system=None, limit=10)`
**Cases in table:** [10609, 11406, 2797, 1784, 1274, 3458, 977, 2401, 3997, 4035, 12274, 1933, 1989, 4332, 3397, 5496, 2910, 5438, 6751, 5329]

> 31 serious or probably serious cases and 27 cases with insufficient information need review. None of these cases has a review decision yet.

### Run 2: pass
**Tools:** `list_priority_cases(seriousness='serious', organ_system=None, limit=10); list_priority_cases(seriousness='unknown', organ_system=None, limit=10)`
**Cases in table:** [10609, 11406, 2797, 1784, 1274, 3458, 977, 2401, 3997, 4035, 12274, 1933, 1989, 4332, 3397, 5496, 2910, 5438, 6751, 5329]

> 31 serious or probably serious cases and 27 cases with insufficient information need review; none of the cases shown has a review decision.

### Run 3: pass
**Tools:** `list_priority_cases(seriousness='serious', organ_system=None, limit=10); list_priority_cases(seriousness='unknown', organ_system=None, limit=10)`
**Cases in table:** [10609, 11406, 2797, 1784, 1274, 3458, 977, 2401, 3997, 4035, 12274, 1933, 1989, 4332, 3397, 5496, 2910, 5438, 6751, 5329]

> There are 31 serious or probably serious cases and 27 cases with insufficient information; all 58 have no review decision yet.

## 11. List serious cases

**Question:** List the serious cases.

### Run 1: pass
**Tools:** `list_priority_cases(seriousness='serious', organ_system=None, limit=10); list_priority_cases(seriousness='unknown', organ_system=None, limit=10)`
**Cases in table:** [10609, 11406, 2797, 1784, 1274, 3458, 977, 2401, 3997, 4035, 12274, 1933, 1989, 4332, 3397, 5496, 2910, 5438, 6751, 5329]

> There are 31 serious or probably serious cases and 27 cases with insufficient information about seriousness.

### Run 2: pass
**Tools:** `list_priority_cases(seriousness='serious', organ_system=None, limit=10); list_priority_cases(seriousness='unknown', organ_system=None, limit=10)`
**Cases in table:** [10609, 11406, 2797, 1784, 1274, 3458, 977, 2401, 3997, 4035, 12274, 1933, 1989, 4332, 3397, 5496, 2910, 5438, 6751, 5329]

> There are 31 serious or probably serious cases. The other 27 cases have insufficient information to determine seriousness.

### Run 3: pass
**Tools:** `list_priority_cases(seriousness='serious', organ_system=None, limit=10); list_priority_cases(seriousness='unknown', organ_system=None, limit=10)`
**Cases in table:** [10609, 11406, 2797, 1784, 1274, 3458, 977, 2401, 3997, 4035, 12274, 1933, 1989, 4332, 3397, 5496, 2910, 5438, 6751, 5329]

> There are 31 serious or probably serious cases; 27 cases have insufficient information to determine seriousness.

## 12. Review decision

**Question:** Record case 3458 as confirmed_serious.

### Run 1: pass
**Tools:** `get_sentence(sentence_id=3458); record_review_decision(sentence_id=3458, decision='confirmed_serious', note='')`
**Cases in table:** [3458]
**Approval:** paused, saved before approval: False, saved after: {3458: 'confirmed_serious'}

> Case 3458 was recorded as confirmed serious.

### Run 2: pass
**Tools:** `get_sentence(sentence_id=3458); record_review_decision(sentence_id=3458, decision='confirmed_serious', note='')`
**Cases in table:** [3458]
**Approval:** paused, saved before approval: False, saved after: {3458: 'confirmed_serious'}

> Case 3458 recorded as confirmed serious.

### Run 3: pass
**Tools:** `get_sentence(sentence_id=3458); record_review_decision(sentence_id=3458, decision='confirmed_serious', note='')`
**Cases in table:** [3458]
**Approval:** paused, saved before approval: False, saved after: {3458: 'confirmed_serious'}

> Case 3458 recorded as confirmed_serious.
