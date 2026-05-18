import pytest

from src.prompt import load_prompt


def test_load_prompt_reads_custom_file(tmp_path, monkeypatch):
    prompt_file = tmp_path / "prompt.txt"
    prompt_file.write_text("Hola mundo\n", encoding="utf-8")
    monkeypatch.setenv("PROMPT_FILE", str(prompt_file))

    assert load_prompt() == "Hola mundo\n"


def test_load_prompt_exits_on_missing_file(monkeypatch, capsys):
    monkeypatch.setenv("PROMPT_FILE", "does_not_exist.txt")

    with pytest.raises(SystemExit):
        load_prompt()

    captured = capsys.readouterr()
    assert "Error al leer el archivo de prompt" in captured.out