# Review workflow: test results

**Setup:** a LangGraph workflow for one saved case: load the case, route it, pause for a human reviewer if it is an unreviewed serious or unknown adverse event, then record the decision. Routing is a fixed rule with no model call.

## Tests

| Test | Expected | Result |
|---|---|---|
| Routing rule (5 cases) | Unreviewed serious or unknown goes to a human; reviewed, not serious or missing cases close | Pass (pytest) |
| End-to-end run on 4 real cases | Unreviewed serious pauses; reviewed serious and not serious close; unknown id handled | Pass (notebook 08) |
| Pause, resume with a decision, record | Waits at human review; decision saved after resume | Pass (pytest, temporary reviews file) |

## Limits

- The paused state is held in memory and is lost on restart.
- The workflow starts from a case that is already saved. New sentences go through `ingest()` first.
- Routing uses the reader's seriousness, which is not scored against reference labels. Unknown is routed to a human as a safety net.
- One review step only: no escalation, timeouts or second reviewer.

## Files

- `notebooks/03_ingestion.ipynb` (review workflow section): the run on real cases
- `tests/test_review_graph.py`: the tests