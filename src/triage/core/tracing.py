import os

def flush_traces():
    """Send queued traces now, because Cloud Run slows the container between requests."""
    if os.getenv("LANGFUSE_PUBLIC_KEY"):
        from langfuse import get_client
        get_client().flush()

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