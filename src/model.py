import json
import os
import time
from datetime import datetime, timezone

from jsonschema import validate
from openai import OpenAI

from .metrics import build_metrics
from .storage import save_metrics

RESPONSE_SCHEMA = {
    "type": "object",
    "properties": {
        "status": {"enum": ["ok", "incomplete", "refused", "error"]},
        "answer": {"type": "string"},
        "confidence": {"enum": ["low", "medium", "high"]},
        "solved": {"type": "boolean"},
        "actions": {"type": "array", "items": {"type": "string"}},
        "timestamp": {"type": "string", "format": "date-time"},
    },
    "required": ["status", "answer", "confidence", "solved", "actions", "timestamp"],
    "additionalProperties": False,
}


def run_query(system_prompt: str, query: str) -> dict:
    client = OpenAI()
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    temperature = float(os.getenv("OPENAI_TEMPERATURE", "0.2"))
    max_tokens = int(os.getenv("OPENAI_MAX_TOKENS", "600"))

    started = time.perf_counter()
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": query},
        ],
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "support_assistant_response",
                "strict": True,
                "schema": RESPONSE_SCHEMA,
            },
        },
        temperature=temperature,
        max_tokens=max_tokens,
    )

    latency_ms = (time.perf_counter() - started) * 1000
    timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    usage = response.usage
    metrics = build_metrics(timestamp=timestamp, usage=usage, latency_ms=latency_ms)
    save_metrics(metrics)

    content = response.choices[0].message.content or "{}"
    response_data = json.loads(content)
    response_data["timestamp"] = timestamp
    validate(instance=response_data, schema=RESPONSE_SCHEMA)
    return response_data
