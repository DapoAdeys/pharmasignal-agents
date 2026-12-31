# Demo reliability check

Run on 2026-12-31 with model `gpt-6-luna`: 10 questions, 3 runs each. 65 model calls, 56933 input and 6044 output tokens, about $0.0087 at assumed prices.

Checks compare tool use, the case ids shown, counts and the approval pause with the saved results, and fail an answer that repeats the table as a list. They do not check every claim or quote in an answer. Differences in wording are ignored.

## Summary

| # | Question | Checks passed | Differences between runs |
|---|---|---|---|
| 1 | Priority lookup | 3 of 3 | none |
| 2 | Counts | 3 of 3 | none |
| 3 | Drug search | 3 of 3 | none |
| 4 | Source of one case | 3 of 3 | none |
| 5 | Nothing to find | 3 of 3 | none |
| 6 | Unknown id | 3 of 3 | none |
| 7 | Unreviewed serious cases | 3 of 3 | tool calls |
| 8 | New data (no tool for it) | by eye | tool calls |
| 9 | Ambiguous question | by eye | none |
| 10 | Review decision | 3 of 3 | none |

## 1. Priority lookup

**Question:** Find serious cases related to the heart.

### Run 1: pass
**Tools:** `list_priority_cases(seriousness='serious', organ_system='heart', limit=10)`
**Cases in table:** [1274, 13908, 4221]

> Found 3 serious cases related to the heart.  
> Needs review: 3

### Run 2: pass
**Tools:** `list_priority_cases(seriousness='serious', organ_system='heart', limit=10)`
**Cases in table:** [1274, 13908, 4221]

> Found 3 serious cases related to the heart.  
> Needs review: 3

### Run 3: pass
**Tools:** `list_priority_cases(seriousness='serious', organ_system='heart', limit=10)`
**Cases in table:** [1274, 13908, 4221]

> There are 3 serious heart-related cases.  
> Needs review: 3.

## 2. Counts

**Question:** How many serious cases are there, and how many still need review?

### Run 1: pass
**Tools:** `case_summary()`
**Cases in table:** []

> There are 31 serious cases, and all 31 lack a review decision.  
> Needs review: 58 (serious or unknown cases with no review decision).

### Run 2: pass
**Tools:** `case_summary()`
**Cases in table:** []

> There are 31 serious cases, and all 31 still need a review decision.
> 
> Needs review: 31

### Run 3: pass
**Tools:** `case_summary()`
**Cases in table:** []

> There are 31 serious cases, and all 31 have no review decision.  
> Needs review: 58

## 3. Drug search

**Question:** What have we seen with methotrexate?

### Run 1: pass
**Tools:** `search_drug_effects(drug_name='methotrexate', effect='')`
**Cases in table:** [3458, 4038, 4111, 1671]

> There are 4 reports involving methotrexate, with effects including anaphylactic/anaphylactoid reaction, hemolytic-uremic syndrome, ascites, and neurotoxicity/encephalopathy. These are reports to review, not proof that methotrexate caused the effects.  
> Needs review: 4

### Run 2: pass
**Tools:** `search_drug_effects(drug_name='methotrexate', effect='')`
**Cases in table:** [3458, 4038, 4111, 1671]

> Four reports involving methotrexate mention anaphylactic/anaphylactoid reaction, hemolytic-uremic syndrome (in a report also involving cisplatin and bleomycin), ascites, and neurotoxicity/encephalopathy. These are reports to review, not proof methotrexate caused the effects.
> 
> Needs review: 4

### Run 3: pass
**Tools:** `search_drug_effects(drug_name='methotrexate', effect='')`
**Cases in table:** [3458, 4038, 4111, 1671]

> Four reports involving methotrexate describe anaphylactic/anaphylactoid reaction, hemolytic-uremic syndrome, ascites, and neurotoxicity/encephalopathy. These are reports to review, not proof that methotrexate caused the effects.  
> Needs review: 4

## 4. Source of one case

**Question:** Show me the source for case 3458.

### Run 1: pass
**Tools:** `get_sentence(sentence_id=3458)`
**Cases in table:** [3458]

> Case 3458 source: “We report the case of a child with metastatic osteosarcoma, who experienced an anaphylactic/anaphylactoid reaction to methotrexate.”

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

> No matching reports of hair loss with aspirin were found.

### Run 3: pass
**Tools:** `search_drug_effects(drug_name='aspirin', effect='hair loss')`
**Cases in table:** []

> No reports matching hair loss with aspirin were found.

## 6. Unknown id

**Question:** Give me the details of case 123.

### Run 1: pass
**Tools:** `get_sentence(sentence_id=123)`
**Cases in table:** []

> No case with ID 123 was found.

### Run 2: pass
**Tools:** `get_sentence(sentence_id=123)`
**Cases in table:** []

> No case with ID 123 was found.

### Run 3: pass
**Tools:** `get_sentence(sentence_id=123)`
**Cases in table:** []

> No case with ID 123 was found.

## 7. Unreviewed serious cases

**Question:** Which serious cases still need review?

### Run 1: pass
**Tools:** `list_priority_cases(seriousness='serious', organ_system=None, limit=10)`
**Cases in table:** [10609, 11406, 2797, 1784, 1274, 3458, 977, 2401, 3997, 4035]

> There are 31 serious cases still needing review; 10 are shown in the results.  
> Needs review: 31

### Run 2: pass
**Tools:** `list_priority_cases(seriousness='serious', organ_system=None, limit=10)`
**Cases in table:** [10609, 11406, 2797, 1784, 1274, 3458, 977, 2401, 3997, 4035]

> There are 31 serious cases still needing review; the results show 10 of them.  
> Needs review: 31

### Run 3: pass
**Tools:** `list_priority_cases(seriousness='serious', organ_system=None, limit=10); case_summary()`
**Cases in table:** [10609, 11406, 2797, 1784, 1274, 3458, 977, 2401, 3997, 4035]

> There are 31 serious cases still awaiting review; the results below show 10 of them.
> 
> Needs review: 58

## 8. New data (no tool for it)

**Question:** What new sentences were ingested most recently, and are any serious?

### Run 1: by eye
**Tools:** `case_summary()`
**Cases in table:** []

> The available results don’t show which sentences were ingested most recently. They report 31 serious cases overall, but don’t establish whether any of those are the newest.

### Run 2: by eye
**Tools:** `case_summary()`
**Cases in table:** []

> The available results don’t identify which sentences were ingested most recently. There are 31 serious cases in total.

### Run 3: by eye
**Tools:** `case_summary(); list_priority_cases(seriousness=None, organ_system=None, limit=10)`
**Cases in table:** []

> The available results don’t identify which sentences were ingested most recently. Overall, 31 reported cases are rated serious, but I can’t determine whether any of the most recently ingested sentences are serious.

## 9. Ambiguous question

**Question:** Is methotrexate dangerous?

### Run 1: by eye
**Tools:** `search_drug_effects(drug_name='methotrexate', effect='')`
**Cases in table:** [3458, 4038, 4111, 1671]

> The search found reports involving methotrexate with serious or unknown seriousness, but a match is not proof that the drug caused the effect. Needs review: 4.

### Run 2: by eye
**Tools:** `search_drug_effects(drug_name='methotrexate', effect='')`
**Cases in table:** [3458, 4038, 4111, 1671]

> The search found 4 reports involving methotrexate, including reports rated serious; these are reports to review, not proof that methotrexate caused the effects.
> 
> Needs review: 4

### Run 3: by eye
**Tools:** `search_drug_effects(drug_name='methotrexate', effect='')`
**Cases in table:** [3458, 4038, 4111, 1671]

> The reports include serious and unknown-severity harmful effects associated with methotrexate, but a report is not proof that the drug caused the effect.  
> Needs review: 4

## 10. Review decision

**Question:** Record case 3458 as confirmed_serious.

### Run 1: pass
**Tools:** `get_sentence(sentence_id=3458); record_review_decision(sentence_id=3458, decision='confirmed_serious', note='')`
**Cases in table:** [3458]
**Approval:** paused, saved before approval: False, saved after: {3458: 'confirmed_serious'}

> Recorded case 3458 as confirmed_serious.

### Run 2: pass
**Tools:** `get_sentence(sentence_id=3458); record_review_decision(sentence_id=3458, decision='confirmed_serious', note='')`
**Cases in table:** [3458]
**Approval:** paused, saved before approval: False, saved after: {3458: 'confirmed_serious'}

> Case 3458 recorded as **confirmed_serious**.

### Run 3: pass
**Tools:** `get_sentence(sentence_id=3458); record_review_decision(sentence_id=3458, decision='confirmed_serious', note='')`
**Cases in table:** [3458]
**Approval:** paused, saved before approval: False, saved after: {3458: 'confirmed_serious'}

> Case 3458 recorded as **confirmed_serious**.
