# PharmaSignal Agents
Turning free-text medical case reports into structured, evidence-backed drug safety signals.

## Problem
Warnings about drug harm are often buried in free text: a single sentence in a case report can describe liver injury, a seizure or a life-threatening reaction. Reading thousands of sentences by hand is slow, and a missed one can delay the recognition of a real risk.

PharmaSignal reads each sentence, identifies the drug and the harm, assesses how serious it could be, and quotes the words behind its judgement, so that a human reviewer can verify it quickly.

It supports review. It does not diagnose or replace a qualified reviewer.

Cost: one simple question cost about $0.001 at list prices (see [Agent tests](evals/reports/agent_results.md)); the agent is capped at 5 model calls and 5 tool calls per run.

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

Quality checks cover missing and blank text, repeated sentences and conflicting labels. The dataset licence is listed as unknown. The full dataset is not included (the code downloads it from Hugging Face), but the repository does contain the small samples of sentences used for evaluation, in `data/samples/` and `evals/results/`.

## Evaluation
| Sample | Sentences | Agreement with labels | False alarms | Misses |
|---|---|---|---|---|
| Development set (balanced) | 10 | 9 | 1 | 0 |
| Evaluation set (balanced, unseen) | 100 | 88 | 12 | 0 |

The reader caught all 50 adverse events and raised 12 false alarms. For safety screening, a miss costs more than a false alarm, so flagged cases are meant for human review. Seriousness and organ systems were not scored.

## Agent

An analyst agent answers a reviewer's questions about the processed cases. It reads the saved results through five tools, so answers come from stored data, not model memory.

| Tool | Job |
|---|---|
| `get_sentence` | Show the source sentence for a case id |
| `search_drug_effects` | Find cases by drug, effect, or both |
| `list_priority_cases` | List cases by seriousness, organ system, or both |
| `case_summary` | Count cases and unreviewed cases by seriousness |
| `record_review_decision` | Save a human reviewer's decision |

Guardrails: limits on model and tool calls per question, and human approval before any review decision is saved.

Checked on a set of reviewer questions: each called the expected tool, every cited case id exists in the data, and a save request paused until approved. Each question was run once, and rejecting a save was not tested.

Limits: the agent can only be as accurate as the reader's results, so a false alarm is repeated as a finding. Its ranking of "urgent" cases is the model's own reading. Results cover only the processed sentences.

## Observability

![Langfuse trace of one analyst agent run](docs/langfuse_trace.png)

When the Langfuse keys are set, agent runs through the API are traced: the question, each model and tool call, tokens, latency and cost per model call.

## Results

The reader was checked against the dataset's labels on balanced samples of sentences it had not seen during development.

| Stage | Sentences | Agree | False alarms | Missed events |
|---|---|---|---|---|
| Dev set | 10 | 9 | 1 | 0 |
| Evaluation (two batches of 50) | 100 | 88 | 12 | 0 |
| New-data ingestion | 50 | 44 | 5 | 1 |
| **Combined** | **150** | **132 (88%)** | **17** | **1** |

A **missed event** (a real adverse event the reader did not flag) is the costly error. Overall: 1 miss in 75 events, 17 false alarms in 75 non-events. The dataset labels general-risk statements inconsistently, so the prompt was not tuned on the evaluation data. Seriousness and organ systems are not scored against reference labels.

The analyst agent was tested on tool choice, id validity, the approval pause before saving a review, and questions about newly ingested rows. One real finding (`get_sentence` returned too little) was fixed and re-tested.

The review workflow (LangGraph) sends unreviewed serious or unknown adverse events to a human reviewer, pauses until a decision is given, and records it. It was tested on the routing rule, on four real cases, and on a pause-and-record run.

**Details**
- [Reader evaluation](evals/reports/reader_results.md): method, samples, pass marks, results and limits of the adverse-event reader
- [Agent tests](evals/reports/agent_results.md): tool choice, id validity, review approval, questions on new rows, and the `get_sentence` fix
- [Review workflow tests](evals/reports/workflow_results.md): routing rule, end-to-end runs, pause and recorded decision
- [Seriousness rules](docs/seriousness_rules.md): what "serious" means for the reader, based on FDA categories
- [Raw results](evals/results/): the saved answers behind the numbers

## API
Start it from the project root:
```bash
uvicorn triage.api:app
```
Then open http://127.0.0.1:8000/docs to try each route in the browser.

| Route | Job | Calls a paid model |
|---|---|---|
| `GET /cases/{case_id}` | One case | No |
| `GET /cases` | List by seriousness or organ system | No |
| `GET /search` | Search by drug or effect | No |
| `GET /summary` | Case counts | No |
| `POST /ask` | Ask the agent a question | Yes |
| `POST /resume` | Approve or reject a pending review decision | Yes |

`OPENAI_API_KEY` must be set for the API to start, even for the routes that call no model. The API has no login, so do not expose it publicly with your key.

## Demo page
A Streamlit page shows case counts, a chat with the agent, approval buttons for saving a review, and a case lookup.

`Streamlit page -> FastAPI -> agent -> saved results`

Start the API in one terminal and the page in another, both from the project root:
```bash
uvicorn triage.api:app
```
```bash
streamlit run app.py
```
The page opens at http://localhost:8501. Asking the agent a question calls a paid model with your key.

## Processing new sentences
`run_pipeline(texts)` in `src/triage/pipeline.py` takes new sentences through every step: drop blanks, skip sentences already processed, read, judge, save. New cases go to `outputs/pipeline/`, so the published results above never change. It calls paid models, so it is run by hand and has no API route. It has been tested with fake models only.

## Setup
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pip install -e .
```

The last command makes the `triage` package in `src/` importable from the notebooks and tests.

Create a `.env` file with the variables listed in `.env.example`, then run the notebooks in order.

The tools, agent and API read the committed results in `evals/results/reader/`. To use another results file, set `RESULTS_PATH` in `.env`; a relative path is read from the project root.