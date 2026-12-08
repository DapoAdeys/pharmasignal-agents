# Load API keys and initialize the model
import pandas as pd
from langchain.chat_models import init_chat_model
from langchain.tools import tool
from typing import Literal
from pydantic import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate
from triage.config import MODEL
model = init_chat_model(f"openai:{MODEL}", timeout=60, max_retries=3)

OrganSystem = Literal[
    "blood", "heart", "blood_vessels", "liver", "kidney_urinary", "skin", "nervous_system",
    "psychiatric", "digestive", "respiratory", "immune", "endocrine", "metabolism",
    "muscle_bone", "eye", "ear", "reproductive", "pregnancy", "infection", "cancer",
    "other", "unknown",
]

class AdverseEventAssessment(BaseModel):
    is_adverse_event: bool
    drug_names: list[str] = Field(description="Drugs named in the sentence")
    harmful_effects: list[str] = Field(description="Harmful effects named in the sentence")
    seriousness: Literal["serious", "not_serious", "unknown", "not_applicable"]
    evidence_quote: str = Field(description="Quote the words that justify the answer")
    organ_systems: list[OrganSystem] = Field(description="Body systems affected by the harmful effects")

READER_INSTRUCTIONS = """You read one sentence from a medical case report.
- is_adverse_event: true only if the sentence names a harmful effect AND links it to a drug or medicinal agent, even if the agent is not named. General statements about a drug's risk count.
- Devices and procedures, such as catheters or surgery, are not drugs.
- Recovery or monitoring advice without a named harm is false.- not_serious: clearly mild or passing, with none of the above.
- serious: death, life-threatening, hospitalization, disability, birth defect, or another important medical event.
- not_serious: clearly mild or passing, with none of the above.
- unknown: not enough information. not_applicable: no adverse event.
- Seizures, allergic bronchospasm and serious blood disorders are serious, even without hospitalization.
- Use only what the sentence says. Never add facts.
- organ_systems: systems affected by the harmful effects. Empty list if there is no adverse event."""
reader_prompt = ChatPromptTemplate.from_messages([("system", READER_INSTRUCTIONS), ("human", "{sentence}")])
reader_chain = reader_prompt | model.with_structured_output(AdverseEventAssessment)
