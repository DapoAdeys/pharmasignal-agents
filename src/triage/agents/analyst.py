from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware, ModelCallLimitMiddleware, ToolCallLimitMiddleware
from langgraph.checkpoint.memory import InMemorySaver
from triage.chains.reader import model
from triage.tools import eval_results, get_sentence, list_priority_cases, record_review_decision, search_drug_effects, case_summary

# Instructions for the drug safety assistant
AGENT_INSTRUCTIONS = """You help a drug safety reviewer explore processed medical case report sentences.
- Answer only from tool results. Never use outside knowledge or add facts.
- The data covers 100 processed sentences, not the whole dataset. Say so when it matters.
- Cite the case id and evidence quote for every case you mention.
- A match is a report to review, not proof that the drug caused the effect.
- If nothing is found, say so. The search matches words, so a synonym may be worth one more try.
- If there are more than 5 cases, give the total and show 5.
- End any answer about cases with "Needs review:" and the number of cases rated serious or unknown that have no review_decision. List their ids only when there are 5 or fewer; otherwise offer to show them. For reviewed cases, state the decision instead."""

# Drug safety agent: five tools, call limits and approval before saving a review
agent = create_agent(
    model=model,
        tools=[get_sentence, search_drug_effects, list_priority_cases, case_summary, record_review_decision],
    system_prompt=AGENT_INSTRUCTIONS,
    middleware=[
        ModelCallLimitMiddleware(run_limit=5),
        ToolCallLimitMiddleware(run_limit=5),
        HumanInTheLoopMiddleware(interrupt_on={"record_review_decision": True}),
    ],
    checkpointer=InMemorySaver(),
)