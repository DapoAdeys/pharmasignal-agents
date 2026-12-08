# Load API keys and initialize the model
import pandas as pd
from dotenv import load_dotenv, find_dotenv
from langchain.chat_models import init_chat_model
from langchain.tools import tool
from typing import Literal
from pydantic import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate
load_dotenv(find_dotenv())
MODEL = "gpt-6-luna"
model = init_chat_model(f"openai:{MODEL}")

class AdverseEventAssessment(BaseModel):
    is_adverse_event: bool
    drug_names: list[str] = Field(description="Drugs named in the sentence")
    harmful_effects: list[str] = Field(description="Harmful effects named in the sentence")
    seriousness: Literal["serious", "not_serious", "unknown", "not_applicable"]
    evidence_quote: str = Field(description="Quote the words that justify the answer")

READER_INSTRUCTIONS = """You read one sentence from a medical case report.
- is_adverse_event: true only if the sentence names a harmful effect AND links it to a drug or medicinal agent, even if the agent is not named. General statements about a drug's risk count.
- Devices and procedures, such as catheters or surgery, are not drugs.
- Recovery or monitoring advice without a named harm is false.- not_serious: clearly mild or passing, with none of the above.
- unknown: not enough information. not_applicable: no adverse event.
- Use only what the sentence says. Never add facts."""
reader_prompt = ChatPromptTemplate.from_messages([("system", READER_INSTRUCTIONS), ("human", "{sentence}")])
reader_chain = reader_prompt | model.with_structured_output(AdverseEventAssessment)
