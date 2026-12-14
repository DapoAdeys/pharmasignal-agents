# Analyst agent: test results

**Setup:** one agent with four tools (`get_sentence`, `search_drug_effects`, `list_priority_cases`, `record_review_decision`). Limits of 5 model calls and 5 tool calls per question, and human approval before a review is saved. Answers come only from the tools, with the case id and the evidence quote.

## Tests

| Test | Expected | Result |
|---|---|---|
| Tool choice | The right tool for each question | Pass |
| Case ids in answers | Only ids that exist in the data | Pass (0 invalid ids) |
| Review approval | Pause before saving; saved after approval | Pass (case 3458) |
| New rows: search by drug | The one matching case | Pass |
| New rows: list serious cases | Correct total (16) | Total correct; stated "100 processed sentences" instead of 50 |
| New rows: unknown id (123) | "No sentence found" | Pass |
| New rows: case lookup | Seriousness, drugs and effects | Fail, then fixed (below) |
| Review status | Reviewed cases listed last with their decision | Pass (pytest) |

## Findings and changes

- **`get_sentence` returned too little.** It gave only the id and text, so the agent reported no seriousness rating for a case the table rates serious. It now returns the full record. For case 10609 the answer matched the table: chloral hydrate, overdose, serious, organ system unknown.
- **Review status.** The tools now return each case's latest review decision and list unreviewed cases first, so reviewed cases are not presented as pending.
- **Instructions refined after the first test run:** the "Needs review" line now gives a count instead of every id. Not yet re-tested with the agent.

## Tracing findings

Results above were produced with four tools, before `case_summary` was added.

- A count question ("How many cases are in the data?") needed at least 3 tool calls, including one rejected for empty arguments, about 5k tokens and 10.2 s, because no tool returned counts.
- Added `case_summary`. The same question now takes 1 tool call, about 2k tokens and 5.6 s. The agent instructions were not changed.
- Separately, an earlier trace showed the agent passing `limit=100` to `list_priority_cases`, overriding the default of 10. The cap is now enforced in code (`MAX_CASES`) and covered by a test. That trace is not pictured.

Before: the agent improvises with search and list calls.

![Before the fix](../../docs/langfuse_trace_before_fix.png)

After: one `case_summary` call.

![After the fix](../../docs/langfuse_trace.png)

## Limits

- Each question was run once, so consistency across runs is not measured.
- The reject path of the review step and a search with no results were not tested.
- The agent's instructions state the table size when the agent is loaded, so they can be out of date if the data changes after that.
- Conversation memory is in-process and is lost on restart.

## Files

- results/agent/agent_tests.md: raw answers from the main agent tests
- results/ingestion/agent_test_ingested_rows.md: raw answers on the new rows, before the fix

Cost: a simple count question ("How many cases are in the data?") used 6,129 input and 772 output tokens, which is $0.000999 at gpt-6-luna list prices ($0.10 / $0.50 per million tokens).

List cap: `list_priority_cases` returns the first 10 cases plus the totals. For "List the serious cases.", input tokens fell from 3,664 to 2,043 (cost $0.000648 to $0.000416), and the answer still gave the total and the unreviewed count.