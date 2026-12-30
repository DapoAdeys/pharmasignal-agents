# Seriousness rules

The reader rates each adverse event as `serious`, `not_serious`, `unknown`, or `not_applicable` (no event). The exact wording sent to the model is `READER_INSTRUCTIONS` in `src/triage/agent/chains/reader.py`. This page explains the reasoning.

Source: FDA categories of a serious adverse event: https://www.fda.gov/safety/reporting-serious-problems-fda/what-serious-adverse-event

- **serious:** death, life-threatening, hospitalization, disability, birth defect, or another important medical event (for example seizures, allergic bronchospasm, serious blood disorders).
- **not_serious:** clearly mild or passing, with none of the above.
- **unknown:** the sentence alone does not say enough. These cases go to human review.
- A general statement of risk about a drug counts as an adverse event. The dataset labels such sentences inconsistently, which causes most false alarms.
- Severity (mild, moderate) is not the same as seriousness, so "moderate" is not used.

The dataset has no seriousness labels. The unknown cases in the first 100 sentences were reviewed by hand.