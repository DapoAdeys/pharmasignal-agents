# PharmaSignal Agents
Turning free-text medical case reports into structured, evidence-backed drug safety signals.

## Problem
Warnings about drug harm are often buried in free text: a single sentence in a case report can describe liver injury, a seizure or a life-threatening reaction. Reading thousands of sentences by hand is slow, and a missed one can delay the recognition of a real risk.

PharmaSignal reads each sentence, identifies the drug and the harm, assesses how serious it could be, and quotes the words behind its judgement, so that a human reviewer can verify it quickly.

It supports review. It does not diagnose or replace a qualified reviewer.

## How it works
`case report sentence -> reader chain -> structured assessment`

Built with LangChain: a prompt, a chat model and a validated output schema.

| Field | Content |
|---|---|
| `is_adverse_event` | Whether a drug is said or suggested to have harmed a patient |
| `drug_names` | Drugs named in the sentence |
| `harmful_effects` | Harmful effects named in the sentence |
| `seriousness` | `serious`, `not_serious`, `unknown` or `not_applicable` |
| `evidence_quote` | Words that justify the assessment |

## Data
[ADE Corpus v2](https://huggingface.co/datasets/ade-benchmark-corpus/ade_corpus_v2), classification subset: sentences from medical case reports, labelled as related or unrelated to an adverse drug event.

Quality checks cover missing and blank text, repeated sentences and conflicting labels. The dataset licence is listed as unknown, so no data is included in this repository.

## Evaluation
| Sample | Sentences | Agreement with labels | False alarms | Misses |
|---|---|---|---|---|
| Development set (balanced) | 10 | 9 | 1 | 0 |
| Evaluation set (balanced, unseen) | 100 | 88 | 12 | 0 |

The reader caught all 50 adverse events and raised 12 false alarms. For safety screening, a miss costs more than a false alarm, so flagged cases are meant for human review. Seriousness and organ systems were not scored.

## Setup
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file with the variables listed in `.env.example`, then run the notebooks in order.