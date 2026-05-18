from types import SimpleNamespace

from src.metrics import build_metrics, aprox_usd_cost


def test_build_metrics_from_usage(monkeypatch):
    prompt_tokens = 12
    completion_tokens = 34
    usage = SimpleNamespace(prompt_tokens=prompt_tokens, completion_tokens=completion_tokens)
    metrics = build_metrics(timestamp="2026-05-17T00:00:00Z", usage=usage, latency_ms=123.456)

    assert metrics["tokens_prompt"] == prompt_tokens
    assert metrics["tokens_completion"] == completion_tokens
    assert metrics["total_tokens"] == prompt_tokens + completion_tokens
    assert metrics["latency_ms"] == 123.46
    assert metrics["estimated_cost_usd"] == 0.0
    assert metrics["estimated_cost_usd"] == aprox_usd_cost(prompt_tokens, completion_tokens)

def test_build_metrics_calculates_cost(monkeypatch):
    # The function doesn't divide by variables, so we we can skip a test looking for ZeroDivisionError
    monkeypatch.setenv("OPENAI_COST_PROMPT_PER_1K_USD", "0.02")
    monkeypatch.setenv("OPENAI_COST_COMPLETION_PER_1K_USD", "0.03")

    cost = aprox_usd_cost(tokens_prompt=500, tokens_completion=1500)
    expected_cost = (500 / 1000) * 0.02 + (1500 / 1000) * 0.03
    assert cost == round(expected_cost, 8)