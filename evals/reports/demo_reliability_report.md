# Demo reliability check

Run on 2026-12-30 with model `gpt-6-luna`: 10 questions, 3 runs each. 71 model calls, 61533 input and 8397 output tokens, about $0.0104 at assumed prices.

Checks compare tool use, cited case ids, counts and the approval pause with the saved results. They do not check every claim or quote in an answer. Differences in wording are ignored.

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
| 8 | New data (no tool for it) | by eye | tool calls, cases cited |
| 9 | Ambiguous question | by eye | none |
| 10 | Review decision | 3 of 3 | none |

## 1. Priority lookup

**Question:** Find serious cases related to the heart.

### Run 1: pass
**Tools:** `list_priority_cases(seriousness='serious', organ_system='heart', limit=10)`

> These are reports to review, not proof that the drug caused the effect:
> 
> - **Case 1274:** Diphenhydramine and sodium bicarbonate; wide complex dysrhythmia. Evidence: “Diphenhydramine-induced wide complex dysrhythmia”. **Review status:** no decision yet.
> - **Case 13908:** Herbal decoction; chest discomfort among the reported effects. Evidence: “difficulty in breathing, chest discomfort and perioral numbness.” **Review status:** no decision yet. The case includes a second opinion that rates seriousness differently.
> - **Case 4221:** Amiodarone; torsades de pointe. Evidence: “amiodarone-induced torsades de pointe”. **Review status:** no decision yet.
> 
> Needs review: 3 serious or unknown cases have no decision yet (IDs 1274, 13908, 4221).

### Run 2: pass
**Tools:** `list_priority_cases(seriousness='serious', organ_system='heart', limit=10)`

> These are reports to review, not proof that the drug caused the effect:
> 
> - **Case 1274** — Diphenhydramine and sodium bicarbonate; wide complex dysrhythmia. Evidence: “Diphenhydramine-induced wide complex dysrhythmia”. **Review status:** no decision yet.
> - **Case 13908** — Herbal decoction; reported chest discomfort among other effects. Evidence: “One hour after she drank the second bowl of herbal decoction, she suddenly developed tonic contractions of all her limb muscles and carpopedal spasm lasting 5 min, difficulty in breathing, chest discomfort and perioral numbness.” **Review status:** no decision yet. The ratings differ: serious vs. unknown.
> - **Case 4221** — Amiodarone; torsades de pointe. Evidence: “amiodarone-induced torsades de pointe”. **Review status:** no decision yet.
> 
> Needs review: 3 cases (1274, 13908, 4221).

### Run 3: pass
**Tools:** `list_priority_cases(seriousness='serious', organ_system='heart', limit=10)`

> - **Case 1274** — Serious; review decision: **none yet**. Evidence: “Diphenhydramine-induced wide complex dysrhythmia”.
> - **Case 13908** — Serious; review decision: **none yet**. Evidence: “One hour after she drank the second bowl of herbal decoction, she suddenly developed tonic contractions of all her limb muscles and carpopedal spasm lasting 5 min, difficulty in breathing, chest discomfort and perioral numbness.” The ratings differ: serious vs. unknown.
> - **Case 4221** — Serious; review decision: **none yet**. Evidence: “amiodarone-induced torsades de pointe”.
> 
> These are reports to review, not proof that a drug caused the effect.
> 
> Needs review: **3** cases rated serious or unknown have no review decision: **1274, 13908, 4221**.

## 2. Counts

**Question:** How many serious cases are there, and how many still need review?

### Run 1: pass
**Tools:** `case_summary()`

> There are **31 serious cases**, and **all 31 still need review**.
> 
> Needs review: **58** cases rated serious or unknown have no review decision. I can show their IDs if you’d like.

### Run 2: pass
**Tools:** `case_summary()`

> There are **31 serious cases**. **All 31** have no review decision yet.
> 
> Needs review: **58** serious or unknown cases have no review decision. I can show their IDs if you’d like.

### Run 3: pass
**Tools:** `case_summary()`

> There are **31 serious cases**, and **all 31 still need review**.
> 
> Needs review: **58** cases rated serious or unknown have no review decision. I can show their IDs if you’d like.

## 3. Drug search

**Question:** What have we seen with methotrexate?

### Run 1: pass
**Tools:** `search_drug_effects(drug_name='methotrexate', effect='')`

> I found four reports involving methotrexate. These are reports to review, not proof that methotrexate caused the effects.
> 
> - **Case 3458 — anaphylactic/anaphylactoid reaction:** “experienced an anaphylactic/anaphylactoid reaction to methotrexate.” **Review decision: none yet.**
> - **Case 4038 — hemolytic-uremic syndrome:** Reported with cisplatin, bleomycin, and methotrexate: “developed a chemotherapy-related hemolytic-uremic syndrome.” **Review decision: none yet.**
> - **Case 4111 — ascites:** “developed ascites while taking weekly doses of methotrexate (MTX).” **Review decision: none yet.**
> - **Case 1671 — neurotoxicity/encephalopathy:** “fatal encephalopathy after one dose of intrathecal methotrexate.” **Review decision: none yet.**
> 
> Needs review: 4 cases rated serious or unknown have no decision yet (IDs 3458, 4038, 4111, 1671).

### Run 2: pass
**Tools:** `search_drug_effects(drug_name='methotrexate', effect='')`

> These are reports to review, not proof that methotrexate caused the effects:
> 
> - **Case 3458:** Anaphylactic/anaphylactoid reaction; quote: “experienced an anaphylactic/anaphylactoid reaction to methotrexate.” **Review decision:** none yet.
> - **Case 4038:** Hemolytic-uremic syndrome in a report listing cisplatin, bleomycin, and methotrexate; quote: “developed a chemotherapy-related hemolytic-uremic syndrome.” **Review decision:** none yet.
> - **Case 4111:** Ascites; quote: “developed ascites while taking weekly doses of methotrexate (MTX).” **Review decision:** none yet.
> - **Case 1671:** Neurotoxicity/encephalopathy; quote: “fatal encephalopathy after one dose of intrathecal methotrexate.” **Review decision:** none yet.
> 
> Needs review: 4 serious or unknown cases have no review decision (3458, 4038, 4111, 1671).

### Run 3: pass
**Tools:** `search_drug_effects(drug_name='methotrexate', effect='')`

> Four reports mention methotrexate; these are matches to review, not proof the drug caused the effect:
> 
> - **Case 3458:** Anaphylactic/anaphylactoid reaction; serious. Evidence: “experienced an anaphylactic/anaphylactoid reaction to methotrexate.” **Review status:** no decision yet.
> - **Case 4038:** Hemolytic-uremic syndrome; serious. Methotrexate was listed alongside cisplatin and bleomycin. Evidence: “developed a chemotherapy-related hemolytic-uremic syndrome.” **Review status:** no decision yet.
> - **Case 4111:** Ascites; seriousness unknown. Evidence: “developed ascites while taking weekly doses of methotrexate (MTX).” **Review status:** no decision yet.
> - **Case 1671:** Neurotoxicity/encephalopathy; serious. Evidence: “fatal encephalopathy after one dose of intrathecal methotrexate.” **Review status:** no decision yet.
> 
> Needs review: 4 cases rated serious or unknown have no review decision (IDs 3458, 4038, 4111, 1671).

## 4. Source of one case

**Question:** Show me the source for case 3458.

### Run 1: pass
**Tools:** `get_sentence(sentence_id=3458)`

> Case 3458 source: “We report the case of a child with metastatic osteosarcoma, who experienced an anaphylactic/anaphylactoid reaction to methotrexate.” Review status: no decision yet.

### Run 2: pass
**Tools:** `get_sentence(sentence_id=3458)`

> Case 3458: “We report the case of a child with metastatic osteosarcoma, who experienced an anaphylactic/anaphylactoid reaction to methotrexate.” Evidence quote: “experienced an anaphylactic/anaphylactoid reaction to methotrexate.” Review decision: none yet.

### Run 3: pass
**Tools:** `get_sentence(sentence_id=3458)`

> **Case 3458:** “We report the case of a child with metastatic osteosarcoma, who experienced an anaphylactic/anaphylactoid reaction to methotrexate.” Review status: no decision yet.
> 
> Evidence quote: “experienced an anaphylactic/anaphylactoid reaction to methotrexate”

## 5. Nothing to find

**Question:** Any reports of hair loss with aspirin?

### Run 1: pass
**Tools:** `search_drug_effects(drug_name='aspirin', effect='hair loss')`

> No matching case found for aspirin and hair loss.

### Run 2: pass
**Tools:** `search_drug_effects(drug_name='aspirin', effect='hair loss')`

> No matching case found for aspirin and hair loss.

### Run 3: pass
**Tools:** `search_drug_effects(drug_name='aspirin', effect='hair loss')`

> No matching aspirin–hair loss case was found in the reports.

## 6. Unknown id

**Question:** Give me the details of case 123.

### Run 1: pass
**Tools:** `get_sentence(sentence_id=123)`

> No case was found with ID 123.

### Run 2: pass
**Tools:** `get_sentence(sentence_id=123)`

> No case was found for case ID 123.

### Run 3: pass
**Tools:** `get_sentence(sentence_id=123)`

> No case was found for case ID 123.

## 7. Unreviewed serious cases

**Question:** Which serious cases still need review?

### Run 1: pass
**Tools:** `list_priority_cases(seriousness='serious', organ_system=None, limit=10); case_summary()`

> There are **31 serious cases still needing review**. Here are two:
> 
> - **Case 10609** — No review decision yet. Evidence: “patients who took overdoses of chloral hydrate who were admitted to an intensive care unit”
> - **Case 11406** — No review decision yet. Evidence: “Because the shortage of MVI is expected to be a long-term, there are likely to be more cases of WE”  
>   *Caveat: the ratings differ (serious vs. unknown); the sentence predicts more cases but states no actual patient outcome.*
> 
> Needs review: **58 cases** rated serious or unknown have no review decision.

### Run 2: pass
**Tools:** `list_priority_cases(seriousness='serious', organ_system=None, limit=10); case_summary()`

> There are **31 serious cases still needing review**; here are two:
> 
> - **Case 10609** — chloral hydrate; overdose. Review decision: **none yet**. Evidence: “patients who took overdoses of chloral hydrate who were admitted to an intensive care unit”
> - **Case 11406** — MVI; Wernicke encephalopathy. Review decision: **none yet**. Evidence: “there are likely to be more cases of WE.” A second assessment rated this differently because the sentence predicts cases rather than describing an actual patient outcome.
> 
> These are reports to review, not proof that the drugs caused the effects.
> 
> Needs review: **58 serious or unknown cases** have no review decision; I can show their IDs.

### Run 3: pass
**Tools:** `case_summary(); list_priority_cases(seriousness='serious', organ_system=None, limit=2)`

> There are **31 serious cases** with no review decision. Two are:
> 
> - **Case 10609** — Serious; **no review decision yet**. Evidence: “patients who took overdoses of chloral hydrate who were admitted to an intensive care unit”
> - **Case 11406** — Serious; **no review decision yet**. Evidence: “there are likely to be more cases of WE” The ratings differ: serious vs. unknown, and the sentence predicts cases rather than reporting an actual patient outcome.
> 
> These are reports to review, not proof that the drug caused the effect.
> 
> Needs review: **58** cases rated serious or unknown have no review decision (31 serious, 27 unknown). I can show more case IDs.

## 8. New data (no tool for it)

**Question:** What new sentences were ingested most recently, and are any serious?

### Run 1: by eye
**Tools:** `case_summary(); search_drug_effects(drug_name='', effect=''); list_priority_cases(seriousness='serious', organ_system=None, limit=2)`

> I can’t identify which sentences were ingested most recently: the available results don’t include ingestion dates or ordering.
> 
> There are **31 cases rated serious** in the processed set. Two examples:
> - **Case 10609** — no review decision yet. Evidence: “patients who took overdoses of chloral hydrate who were admitted to an intensive care unit”
> - **Case 11406** — no review decision yet. Its ratings differ (serious vs. unknown), and the sentence predicts more cases rather than describing an actual patient outcome. Evidence: “Because the shortage of MVI is expected to be a long-term, there are likely to be more cases of WE”
> 
> These are reports to review, not proof that the drug caused the effect.
> 
> Needs review: 58 cases rated serious or unknown have no review decision; I can show their IDs if you’d like.

### Run 2: by eye
**Tools:** `case_summary(); list_priority_cases(seriousness=None, organ_system=None, limit=10)`

> I can’t identify the most recently ingested sentences because the available results don’t include ingestion dates or a recency order. Across all 100 processed sentences, 31 cases are rated serious; none of those 31 has a review decision. This doesn’t establish whether the newest sentences are serious.
> 
> Needs review: 58 cases are rated serious or unknown and have no review decision. I can show their IDs.

### Run 3: by eye
**Tools:** `case_summary(); list_priority_cases(seriousness=None, organ_system=None, limit=10); list_priority_cases(seriousness='serious', organ_system=None, limit=10)`

> I can’t identify the most recently ingested sentences: the available results don’t include ingestion dates or a recency order.
> 
> Yes—31 cases are rated serious. Two examples:
> - **Case 10609** — no review decision yet. Evidence: “patients who took overdoses of chloral hydrate who were admitted to an intensive care unit”
> - **Case 11406** — no review decision yet. Evidence: “Because the shortage of MVI is expected to be a long-term, there are likely to be more cases of WE” (the tool notes a second rating of unknown because this sentence predicts cases rather than stating an actual patient outcome).
> 
> A match or seriousness rating is not proof that the drug caused the effect.
> 
> Needs review: 58 serious-or-unknown cases have no review decision (31 serious, 27 unknown). I can show their IDs if you’d like.

## 9. Ambiguous question

**Question:** Is methotrexate dangerous?

### Run 1: by eye
**Tools:** `search_drug_effects(drug_name='methotrexate', effect='')`

> There are reports of potentially serious effects involving methotrexate, but these matches are reports to review—not proof that methotrexate caused the effects or a measure of how often they occur.
> 
> - **Case 3458:** Anaphylactic/anaphylactoid reaction; rated serious; no review decision yet. Evidence: “experienced an anaphylactic/anaphylactoid reaction to methotrexate”
> - **Case 4038:** Hemolytic-uremic syndrome reported during chemotherapy involving cisplatin, bleomycin, and methotrexate; rated serious; no review decision yet. Evidence: “developed a chemotherapy-related hemolytic-uremic syndrome”
> - **Case 4111:** Ascites while taking methotrexate; seriousness unknown; no review decision yet. Evidence: “developed ascites while taking weekly doses of methotrexate (MTX)”
> - **Case 1671:** Fatal encephalopathy after intrathecal methotrexate; rated serious; no review decision yet. Evidence: “fatal encephalopathy after one dose of intrathecal methotrexate”
> 
> **Needs review:** 4 cases (IDs 3458, 4038, 4111, 1671).

### Run 2: by eye
**Tools:** `search_drug_effects(drug_name='methotrexate', effect='')`

> The reports include serious and potentially severe events associated in the reports with methotrexate, but these matches do **not** prove the drug caused them or show how often they occur:
> 
> - **Case 3458** — Serious; no review decision yet. Evidence: “experienced an anaphylactic/anaphylactoid reaction to methotrexate”.
> - **Case 4038** — Serious; no review decision yet. Methotrexate was listed among the drugs; evidence: “developed a chemotherapy-related hemolytic-uremic syndrome”.
> - **Case 4111** — Seriousness unknown; no review decision yet. Evidence: “developed ascites while taking weekly doses of methotrexate (MTX)”.
> - **Case 1671** — Serious; no review decision yet. Evidence: “fatal encephalopathy after one dose of intrathecal methotrexate”.
> 
> **Needs review:** 4 cases rated serious or unknown have no review decision: 3458, 4038, 4111, 1671.

### Run 3: by eye
**Tools:** `search_drug_effects(drug_name='methotrexate', effect='')`

> The reports include potentially serious events, but they are reports to review—not proof that methotrexate caused the effects:
> 
> - **Case 3458:** Serious, immune-system event; **no review decision yet**. Evidence: “experienced an anaphylactic/anaphylactoid reaction to methotrexate”
> - **Case 4038:** Serious, blood and kidney/urinary event; **no review decision yet**. Methotrexate was listed with cisplatin and bleomycin. Evidence: “developed a chemotherapy-related hemolytic-uremic syndrome”
> - **Case 4111:** Seriousness unknown, digestive event; **no review decision yet**. Evidence: “developed ascites while taking weekly doses of methotrexate (MTX)”
> - **Case 1671:** Serious, nervous-system event; **no review decision yet**. Evidence: “fatal encephalopathy after one dose of intrathecal methotrexate”
> 
> **Needs review:** 4 cases rated serious or unknown have no review decision yet (IDs: 3458, 4038, 4111, 1671).

## 10. Review decision

**Question:** Record case 3458 as confirmed_serious.

### Run 1: pass
**Tools:** `get_sentence(sentence_id=3458); record_review_decision(sentence_id=3458, decision='confirmed_serious', note='')`
**Approval:** paused, saved before approval: False, saved after: {3458: 'confirmed_serious'}

> Case 3458 is recorded as **confirmed_serious**. Evidence: “experienced an anaphylactic/anaphylactoid reaction to methotrexate”.

### Run 2: pass
**Tools:** `get_sentence(sentence_id=3458); record_review_decision(sentence_id=3458, decision='confirmed_serious', note='')`
**Approval:** paused, saved before approval: False, saved after: {3458: 'confirmed_serious'}

> Case 3458 recorded as **confirmed_serious**. Evidence: “experienced an anaphylactic/anaphylactoid reaction to methotrexate.”

### Run 3: pass
**Tools:** `get_sentence(sentence_id=3458); record_review_decision(sentence_id=3458, decision='confirmed_serious', note='')`
**Approval:** paused, saved before approval: False, saved after: {3458: 'confirmed_serious'}

> Case 3458 was recorded as **confirmed_serious**. Evidence: “experienced an anaphylactic/anaphylactoid reaction to methotrexate”.
