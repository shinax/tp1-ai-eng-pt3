import os


def aprox_usd_cost(tokens_prompt: int, tokens_completion: int) -> float:
    prompt_per_1k = float(os.getenv("OPENAI_COST_PROMPT_PER_1K_USD", "0"))
    completion_per_1k = float(os.getenv("OPENAI_COST_COMPLETION_PER_1K_USD", "0"))
    cost = ((tokens_prompt / 1000) * prompt_per_1k) + ((tokens_completion / 1000) * completion_per_1k)
    return round(cost, 8)


def build_metrics(timestamp: str, usage, latency_ms: float) -> dict:
    prompt_tokens = int(getattr(usage, "prompt_tokens", 0) or 0)
    completion_tokens = int(getattr(usage, "completion_tokens", 0) or 0)
    total_tokens = prompt_tokens + completion_tokens
    return {
        "timestamp": timestamp,
        "tokens_prompt": prompt_tokens,
        "tokens_completion": completion_tokens,
        "total_tokens": total_tokens,
        "latency_ms": round(latency_ms, 2),
        "estimated_cost_usd": aprox_usd_cost(prompt_tokens, completion_tokens),
    }
