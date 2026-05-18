import json
from types import SimpleNamespace

import pytest
import index
from tinydb import TinyDB

from src import cli, model, storage




def test_run_query_adds_timestamp_to_response(monkeypatch):
    fake_response = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content='{"status":"ok","answer":"sí","confidence":"high","solved":true,"actions":["a"]}'))],
        usage=SimpleNamespace(prompt_tokens=10, completion_tokens=20),
    )

    fake_client = SimpleNamespace(
        chat=SimpleNamespace(
            completions=SimpleNamespace(
                create=lambda **kwargs: fake_response
            )
        )
    )

    monkeypatch.setattr(model, "OpenAI", lambda *args, **kwargs: fake_client)
    monkeypatch.setattr(model, "save_metrics", lambda metrics: None)

    result = model.run_query("sistema", "consulta")
    assert "timestamp" in result


def test_run_query_saves_metrics_before_exception(monkeypatch, tmp_path):
    temp_metrics_path = tmp_path / "metrics.json"
    monkeypatch.setattr(storage, "metrics", TinyDB(temp_metrics_path))

    fake_response = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content="{invalid json"))],
        usage=SimpleNamespace(prompt_tokens=5, completion_tokens=5),
    )

    fake_client = SimpleNamespace(
        chat=SimpleNamespace(
            completions=SimpleNamespace(
                create=lambda **kwargs: fake_response
            )
        )
    )

    monkeypatch.setattr(model, "OpenAI", lambda *args, **kwargs: fake_client)

    with pytest.raises(json.JSONDecodeError):
        model.run_query("sistema", "consulta")

    saved_metrics = storage.metrics.all()
    assert len(saved_metrics) == 1
    assert saved_metrics[0]["tokens_prompt"] == 5
    assert saved_metrics[0]["tokens_completion"] == 5
    assert saved_metrics[0]["total_tokens"] == 10


def test_main_catches_json_decode_error(monkeypatch, capsys):
    monkeypatch.setattr(cli, "load_prompt", lambda: "sistema")
    monkeypatch.setattr(cli, "run_query", lambda *args, **kwargs: (_ for _ in ()).throw(json.JSONDecodeError("msg", "doc", 0)))
    monkeypatch.setattr("builtins.input", lambda prompt="": "pregunta")

    index.main()

    captured = capsys.readouterr()
    assert "La respuesta del modelo no fue JSON válido" in captured.out


def test_main_catches_validation_error(monkeypatch, capsys):
    monkeypatch.setattr(cli, "load_prompt", lambda: "sistema")
    monkeypatch.setattr(cli, "run_query", lambda *args, **kwargs: (_ for _ in ()).throw(cli.ValidationError("bad")))
    monkeypatch.setattr("builtins.input", lambda prompt="": "pregunta")

    index.main()

    captured = capsys.readouterr()
    assert "La respuesta no cumple el esquema esperado" in captured.out
