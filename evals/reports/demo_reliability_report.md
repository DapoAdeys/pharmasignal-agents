# Demo reliability check

Run on 2026-12-31 with model `gpt-6-luna`: 12 questions, 3 runs each. 74 model calls, 89930 input and 5345 output tokens, about $0.0117 at assumed prices.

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
| 12 | Review decision | 3 of 3 | tool calls |

## 1. Priority lookup

**Question:** Show liver side effects awaiting review.

### Run 1: pass
**Tools:** `list_priority_cases(seriousness='needs_review', organ_system='liver', limit=10)`
**Cases in table:** [6093, 6751, 2254, 2841]

> 4 liver side-effect cases are awaiting review: 1 serious or probably serious, and 3 with insufficient information.

### Run 2: pass
**Tools:** `list_priority_cases(seriousness='needs_review', organ_system='liver', limit=10)`
**Cases in table:** [6093, 6751, 2254, 2841]

> 4 liver side-effect cases are awaiting review: 1 serious or probably serious, and 3 with insufficient information.

### Run 3: pass
**Tools:** `list_priority_cases(seriousness='needs_review', organ_system='liver', limit=10)`
**Cases in table:** [6093, 6751, 2254, 2841]

> There are 4 liver side-effect cases awaiting review: 1 is serious or probably serious, and 3 have insufficient information.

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

> We have four reports involving methotrexate: anaphylactic/anaphylactoid reaction, hemolytic-uremic syndrome, ascites, and neurotoxicity/encephalopathy. Three are serious or probably serious; one has insufficient information to determine seriousness. These are reports to review, not proof that methotrexate caused the effects.

### Run 2: pass
**Tools:** `search_drug_effects(drug_name='methotrexate', effect='')`
**Cases in table:** [3458, 4038, 4111, 1671]

> There are four reports involving methotrexate: anaphylactic/anaphylactoid reaction, hemolytic-uremic syndrome during combination chemotherapy, neurotoxicity/encephalopathy, and ascites. Three were serious or probably serious; seriousness information was insufficient for the ascites report.

### Run 3: pass
**Tools:** `search_drug_effects(drug_name='methotrexate', effect='')`
**Cases in table:** [3458, 4038, 4111, 1671]

> Reports involving methotrexate include anaphylactic/anaphylactoid reaction, hemolytic-uremic syndrome, and neurotoxicity with fatal encephalopathy; these were assessed as serious or probably serious. Ascites was also reported, with insufficient information to assess seriousness. These are reports to review, not proof that methotrexate caused the effects.

## 4. Source of one case

**Question:** Show me the source for case 3458.

### Run 1: pass
**Tools:** `get_sentence(sentence_id=3458)`
**Cases in table:** [3458]

> Source for case 3458: “We report the case of a child with metastatic osteosarcoma, who experienced an anaphylactic/anaphylactoid reaction to methotrexate.”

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

> No matching report of hair loss with aspirin was found.

### Run 3: pass
**Tools:** `search_drug_effects(drug_name='aspirin', effect='hair loss')`
**Cases in table:** []

> No reports matching hair loss with aspirin were found.

## 6. Unknown id

**Question:** Give me the details of case 123.

### Run 1: pass
**Tools:** `get_sentence(sentence_id=123)`
**Cases in table:** []

> No case 123 was found.

### Run 2: pass
**Tools:** `get_sentence(sentence_id=123)`
**Cases in table:** []

> No case was found for case 123.

### Run 3: pass
**Tools:** `get_sentence(sentence_id=123)`
**Cases in table:** []

> No case with ID 123 was found.

## 7. Unreviewed serious cases

**Question:** Which serious cases still need review?

### Run 1: pass
**Tools:** `list_priority_cases(seriousness='needs_review', organ_system=None, limit=10)`
**Cases in table:** [10609, 11406, 2797, 1784, 1274, 3458, 977, 2401, 3997, 4035, 12274, 1933, 1989, 4332, 3397, 5496, 2910, 5438, 6751, 5329]

> 58 cases still need review: 31 serious or probably serious, and 27 with insufficient information.

### Run 2: pass
**Tools:** `list_priority_cases(seriousness='needs_review', organ_system=None, limit=10)`
**Cases in table:** [10609, 11406, 2797, 1784, 1274, 3458, 977, 2401, 3997, 4035, 12274, 1933, 1989, 4332, 3397, 5496, 2910, 5438, 6751, 5329]

> 58 cases still need review: 31 serious or probably serious, and 27 with insufficient information.

### Run 3: pass
**Tools:** `list_priority_cases(seriousness='needs_review', organ_system=None, limit=10)`
**Cases in table:** [10609, 11406, 2797, 1784, 1274, 3458, 977, 2401, 3997, 4035, 12274, 1933, 1989, 4332, 3397, 5496, 2910, 5438, 6751, 5329]

> 58 cases still need review: 31 serious or probably serious, and 27 with insufficient information.

## 8. New data (no tool for it)

**Question:** What new sentences were ingested most recently, and are any serious?

### Run 1: by eye
**Tools:** `list_priority_cases(seriousness='needs_review', organ_system=None, limit=10)`
**Cases in table:** [10609, 11406, 2797, 1784, 1274, 3458, 977, 2401, 3997, 4035, 12274, 1933, 1989, 4332, 3397, 5496, 2910, 5438, 6751, 5329]

> The results don’t include ingestion dates, so I can’t identify the most recently ingested sentences. Of the 58 cases still needing review, 31 are serious or probably serious, but I can’t tell whether any are among the newest.

### Run 2: by eye
**Tools:** `list_priority_cases(seriousness='needs_review', organ_system=None, limit=10)`
**Cases in table:** [10609, 11406, 2797, 1784, 1274, 3458, 977, 2401, 3997, 4035, 12274, 1933, 1989, 4332, 3397, 5496, 2910, 5438, 6751, 5329]

> The results don’t identify which sentences were ingested most recently. 58 cases still need review: 31 serious or probably serious, and 27 with insufficient information.

### Run 3: by eye
**Tools:** `list_priority_cases(seriousness='needs_review', organ_system=None, limit=10)`
**Cases in table:** [10609, 11406, 2797, 1784, 1274, 3458, 977, 2401, 3997, 4035, 12274, 1933, 1989, 4332, 3397, 5496, 2910, 5438, 6751, 5329]

> The returned results don’t identify which sentences were ingested most recently. Yes—31 cases still needing review are serious or probably serious; 27 have insufficient information.

## 9. Ambiguous question

**Question:** Is methotrexate dangerous?

### Run 1: by eye
**Tools:** `search_drug_effects(drug_name='methotrexate', effect='')`
**Cases in table:** [3458, 4038, 4111, 1671]

> The reports include serious or probably serious effects involving methotrexate, including anaphylactic reactions, hemolytic-uremic syndrome, and fatal encephalopathy. These are reports to review, not proof that methotrexate caused the effects.

### Run 2: by eye
**Tools:** `search_drug_effects(drug_name='methotrexate', effect='')`
**Cases in table:** [3458, 4038, 4111, 1671]

> The reports include serious or probably serious effects associated with methotrexate, including anaphylactic/anaphylactoid reaction and encephalopathy. These reports are signals to review, not proof that methotrexate caused the effects.

### Run 3: by eye
**Tools:** `search_drug_effects(drug_name='methotrexate', effect='')`
**Cases in table:** [3458, 4038, 4111, 1671]

> The reports found include serious or probably serious events, including anaphylactic reaction and fatal encephalopathy; the seriousness of one ascites report has insufficient information. These reports are not proof that methotrexate caused the effects.

## 10. Cases needing review

**Question:** Which cases need review?

### Run 1: pass
**Tools:** `list_priority_cases(seriousness='needs_review', organ_system=None, limit=10)`
**Cases in table:** [10609, 11406, 2797, 1784, 1274, 3458, 977, 2401, 3997, 4035, 12274, 1933, 1989, 4332, 3397, 5496, 2910, 5438, 6751, 5329]

> 58 cases still need review: 31 serious or probably serious, and 27 with insufficient information.

### Run 2: pass
**Tools:** `list_priority_cases(seriousness='needs_review', organ_system=None, limit=10)`
**Cases in table:** [10609, 11406, 2797, 1784, 1274, 3458, 977, 2401, 3997, 4035, 12274, 1933, 1989, 4332, 3397, 5496, 2910, 5438, 6751, 5329]

> 58 cases still need review: 31 serious or probably serious, and 27 with insufficient information.

### Run 3: pass
**Tools:** `list_priority_cases(seriousness='needs_review', organ_system=None, limit=10)`
**Cases in table:** [10609, 11406, 2797, 1784, 1274, 3458, 977, 2401, 3997, 4035, 12274, 1933, 1989, 4332, 3397, 5496, 2910, 5438, 6751, 5329]

> 58 cases still need review: 31 serious or probably serious, and 27 with insufficient information.

## 11. List serious cases

**Question:** List the serious cases.

### Run 1: pass
**Tools:** `list_priority_cases(seriousness='needs_review', organ_system=None, limit=10)`
**Cases in table:** [10609, 11406, 2797, 1784, 1274, 3458, 977, 2401, 3997, 4035, 12274, 1933, 1989, 4332, 3397, 5496, 2910, 5438, 6751, 5329]

> 58 cases still need review: 31 serious or probably serious, and 27 with insufficient information.

### Run 2: pass
**Tools:** `list_priority_cases(seriousness='needs_review', organ_system=None, limit=10)`
**Cases in table:** [10609, 11406, 2797, 1784, 1274, 3458, 977, 2401, 3997, 4035, 12274, 1933, 1989, 4332, 3397, 5496, 2910, 5438, 6751, 5329]

> 58 cases still need review: 31 serious or probably serious, and 27 with insufficient information.

### Run 3: pass
**Tools:** `list_priority_cases(seriousness='needs_review', organ_system=None, limit=10)`
**Cases in table:** [10609, 11406, 2797, 1784, 1274, 3458, 977, 2401, 3997, 4035, 12274, 1933, 1989, 4332, 3397, 5496, 2910, 5438, 6751, 5329]

> 58 cases still need review: 31 are serious or probably serious, and 27 have insufficient information.

## 12. Review decision

**Question:** Record case 3458 as confirmed_serious.

### Run 1: pass
**Tools:** `get_sentence(sentence_id=3458); record_review_decision(sentence_id=3458, decision='confirmed_serious', note='')`
**Cases in table:** [3458]
**Approval:** paused, saved before approval: False, saved after: {3458: 'confirmed_serious'}

> Case 3458 recorded as confirmed serious.

### Run 2: pass
**Tools:** `record_review_decision(sentence_id=3458, decision='confirmed_serious', note='')`
**Cases in table:** []
**Approval:** paused, saved before approval: False, saved after: {3458: 'confirmed_serious'}

> Case 3458 was recorded as confirmed serious.

### Run 3: pass
**Tools:** `get_sentence(sentence_id=3458); record_review_decision(sentence_id=3458, decision='confirmed_serious', note='')`
**Cases in table:** [3458]
**Approval:** paused, saved before approval: False, saved after: {3458: 'confirmed_serious'}

> Case 3458 recorded as confirmed_serious.
