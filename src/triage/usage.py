def sum_usage(messages: list) -> dict:
    """Add up the tokens of the model calls made since the latest question."""
    last_question = max((i for i, m in enumerate(messages) if m.type == "human"), default=-1)
    usage = [m.usage_metadata for m in messages[last_question + 1:] if getattr(m, "usage_metadata", None)]
    return {
        "model_calls": len(usage),
        "input_tokens": sum(u["input_tokens"] for u in usage),
        "output_tokens": sum(u["output_tokens"] for u in usage),
    }

def token_usage(agent, config: dict) -> dict:
    """Return the token usage of the latest question in one conversation thread."""
    return sum_usage(agent.get_state(config).values.get("messages", []))

def add_cost(usage: dict, input_price: float, output_price: float) -> dict:
    """Add the cost in dollars to a usage dict; prices are per million tokens."""
    cost = (usage["input_tokens"] * input_price + usage["output_tokens"] * output_price) / 1_000_000
    return {**usage, "cost_usd": round(cost, 6)}