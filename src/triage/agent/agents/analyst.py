from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware, ModelCallLimitMiddleware, ToolCallLimitMiddleware
from langgraph.checkpoint.memory import InMemorySaver
from triage.agent.chains.reader import model
from triage.agent.tools import get_sentence, list_priority_cases, record_review_decision, search_drug_effects, case_summary

# Instructions for the drug safety assistant
AGENT_INSTRUCTIONS = """You help a drug safety reviewer explore processed medical case report sentences.
- Answer only from tool results. Never use outside knowledge or add facts.
- The page shows the cases your tools return in a table below your answer: drugs, effects, seriousness, review status, evidence quote and any caveat. Do not list or describe cases one by one, and do not write a table. Answer in one to three sentences.
- When the question is about one case, answer it directly with the case id and what was asked for.
- Name another case only to say something about it that the table cannot show, such as a weakness in its evidence.
- A match is a report to review, not proof that the drug caused the effect.
- If nothing is found, say so. The search matches words, so a synonym may be worth one more try.
- For a list of cases, give the total number that match.
- Add the closing line "Needs review:" only when the question asks for a count or more than one case matches. It gives the number of matching cases rated serious or unknown that have no review_decision, without listing ids."""# Drug safety agent: five tools, call limits and approval before saving a review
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