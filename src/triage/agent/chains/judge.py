import pandas as pd
from typing import Literal
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field
from triage.core.config import JUDGE_MODEL

JUDGE_INSTRUCTIONS = """You independently rate the seriousness of the adverse event in one sentence from a medical case report.
Judge only from the sentence. Never use outside knowledge about the drug.
- serious: death, life-threatening, hospitalization, disability, birth defect, or another important medical event.
- Seizures, allergic bronchospasm and serious blood disorders are serious, even without hospitalization.
- not_serious: clearly mild or passing, with none of the above.
- unknown: the sentence alone does not say enough.
- Severity words (mild, moderate, severe) do not decide seriousness; the stated outcome does.
- Life-threatening means at risk of death at the time of the event, not something that might have happened.
Give a one-sentence reason that names the outcome stated in the sentence."""

class Judgement(BaseModel):
    seriousness: Literal["serious", "not_serious", "unknown"]
    reason: str = Field(description="One sentence naming the outcome stated in the sentence")

prompt = ChatPromptTemplate.from_messages([("system", JUDGE_INSTRUCTIONS), ("human", "{sentence}")])
judge_chain = prompt | ChatOpenAI(model=JUDGE_MODEL).with_structured_output(Judgement)

def add_judgements(results: pd.DataFrame, text_col: str = "text") -> pd.DataFrame:
    events = results[results["is_adverse_event"]]
    ratings = judge_chain.batch([{"sentence": text} for text in events[text_col]])
    out = results.copy()
    out.loc[events.index, "judge_seriousness"] = [r.seriousness for r in ratings]
    out.loc[events.index, "judge_reason"] = [r.reason for r in ratings]
    out["seriousness_agrees"] = (out["judge_seriousness"] == out["seriousness"]).where(out["judge_seriousness"].notna())
    return out