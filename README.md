# PharmaSignal Agents
Turning free-text medical case reports into structured, evidence-backed drug safety signals.

## Problem
Warnings about drug harm are often buried in free text: a single sentence in a case report can describe liver injury, a seizure or a life-threatening reaction. Reading thousands of sentences by hand is slow, and a missed one can delay the recognition of a real risk.

PharmaSignal reads each sentence, identifies the drug and the harm, assesses how serious it could be, and quotes the words behind its judgement, so that a human reviewer can verify it quickly.

It supports review. It does not diagnose or replace a qualified reviewer.

**[Try the live demo](https://pharma-signal-agent-267719973556.europe-west1.run.app)** (the first visit after a quiet spell takes longer to load).

Cost: one simple question cost about $0.001 at list prices (see [Earlier agent tests](evals/reports/agent_results.md)); the agent is capped at 5 model calls and 5 tool calls per run.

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

A second chain, the judge, rates seriousness again. The page combines the two ratings:

| Shown as | Meaning |
|---|---|
| Serious | Both rated it serious |
| Probably serious | One rated it serious; treat as serious until a reviewer confirms |
| Insufficient information | Neither rated it serious, and at least one could not tell from the sentence |
| Not serious | Rated as not serious |

## Data
[ADE Corpus v2](https://huggingface.co/datasets/ade-benchmark-corpus/ade_corpus_v2), classification subset: sentences from medical case reports, labelled as related or unrelated to an adverse drug event.

Quality checks cover missing and blank text, repeated sentences and conflicting labels. The dataset licence is listed as unknown. The full dataset is not included (the code downloads it from Hugging Face), but the repository does contain the small samples of sentences used for evaluation, in `data/samples/` and `evals/results/`.

## Agent

An analyst agent answers a reviewer's questions about the processed cases. It reads the saved results through five tools, so answers come from stored data, not model memory.

| Tool | Job |
|---|---|
| `get_sentence` | Show the source sentence for a case id |
| `search_drug_effects` | Find cases by drug, effect, or both |
| `list_priority_cases` | List cases by seriousness, organ system, or both, including all cases that need review |
| `case_summary` | Count cases and unreviewed cases by seriousness |
| `record_review_decision` | Save a human reviewer's decision |

Guardrails: limits on model and tool calls per question, and human approval before any review decision is saved.

Limits: the agent can only be as accurate as the reader's results, so a false alarm is repeated as a finding. Its ranking of "urgent" cases is the model's own reading. Results cover only the processed sentences.

## Observability

![Langfuse trace of one analyst agent run](docs/langfuse_trace.png)

When the Langfuse keys are set, agent runs through the API are traced: the question, each model and tool call, tokens, latency and cost per model call.

## Results

**Reader**, checked against the dataset's labels on balanced samples of sentences:

| Sample | Sentences | Agree | False alarms | Missed events |
|---|---|---|---|---|
| Development | 10 | 9 | 1 | 0 |
| Evaluation (two batches of 50) | 100 | 88 | 12 | 0 |
| New-data ingestion | 50 | 44 | 5 | 1 |
| **Evaluation and ingestion** | **150** | **132 (88%)** | **17** | **1** |

A **missed event** (a real adverse event the reader did not flag) is the costly error, so flagged cases are meant for human review. Across evaluation and ingestion there was 1 miss in 75 events and 17 false alarms in 75 non-events. The dataset labels general-risk statements inconsistently, so the prompt was not tuned on the evaluation data. Seriousness and organ systems are not scored against reference labels.

**Agent**: 12 questions, asked 3 times each. All 10 automatically checked questions passed every run: the expected tool, the right cases and counts, and a save that waited for approval. The other 2 are judged by reading the answers. Rejecting a save was not part of this run.

**Review workflow** (LangGraph): sends unreviewed serious or unknown adverse events to a human reviewer, pauses until a decision is given, and records it. It was tested on the routing rule, on four real cases, and on a pause-and-record run.

**Details**
- [Reader evaluation](evals/reports/reader_results.md): method, samples, pass marks, results and limits of the adverse-event reader
- [Reliability check](evals/reports/demo_reliability_report.md): every question, tool call and answer from the repeated runs
- [Earlier agent tests](evals/reports/agent_results.md): questions on newly ingested rows, and a `get_sentence` fix they led to
- [Review workflow tests](evals/reports/workflow_results.md): routing rule, end-to-end runs, pause and recorded decision
- [Seriousness rules](docs/seriousness_rules.md): what "serious" means for the reader, based on FDA categories
- [Raw results](evals/results/): the saved answers behind the numbers

## Run it yourself
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pip install -e .
```
Create a `.env` file with the variables listed in `.env.example`. `OPENAI_API_KEY` is required; the Langfuse keys are optional.

Then start the API and the page in two terminals:
```bash
uvicorn triage.api:app
```
```bash
streamlit run app.py
```
The page opens at http://localhost:8501. It shows case counts, a chat with the agent, a table of the cases found, approval buttons for saving a review, the reviewed cases, and a case lookup. Asking the agent a question calls a paid model with your key.

`Streamlit page -> FastAPI -> agent -> saved results`

`python -m pytest` runs the tests with fake models, so they cost nothing. The notebooks call paid models; run them in order.

The tools, agent and API read the committed results in `evals/results/reader/`. To use another results file, set `RESULTS_PATH` in `.env`; a relative path is read from the project root.

## API
http://127.0.0.1:8000/docs lists each route and lets you try it.

| Route | Job | Calls a paid model |
|---|---|---|
| `GET /cases/{case_id}` | One case | No |
| `GET /cases` | List by seriousness or organ system | No |
| `GET /search` | Search by drug or effect | No |
| `GET /summary` | Case counts | No |
| `GET /reviews` | Latest decision for each reviewed case | No |
| `POST /ask` | Ask the agent a question | Yes |
| `POST /resume` | Approve or reject a pending review decision | Yes |

## Deployment
The `Dockerfile` and `deploy/start.sh` run the page and the API in one container on Cloud Run; only the page is public. There is no login, so anyone with the link can use the model key and approve reviews, and saved reviews are lost when the container restarts. It is a demo setup, not a production one.

## Processing new sentences
`run_pipeline(texts)` in `src/triage/pipeline.py` takes new sentences through every step: drop blanks, skip sentences already processed, read, judge, save. New cases go to `outputs/pipeline/`, so the published results above never change. It calls paid models, so it is run by hand and has no API route. It has been tested with fake models only. The agent and page do not read these new cases yet: they work on the fixed, evaluated sample.

