import os
from langfuse.langchain import CallbackHandler

def traced(config: dict) -> dict:
    if not os.getenv("LANGFUSE_PUBLIC_KEY"):
        return config
    from langfuse.langchain import CallbackHandler
    thread = config.get("configurable", {}).get("thread_id")
    return {
        **config,
        "callbacks": [CallbackHandler()],
        "run_name": "pharmasignal-analyst",
        "metadata": {"langfuse_session_id": thread, "langfuse_tags": ["pharmasignal"]},
    }