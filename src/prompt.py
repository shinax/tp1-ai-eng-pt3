import os
import sys
from pathlib import Path


def load_prompt() -> str:
    prompt_file = Path(os.getenv("PROMPT_FILE", "main_prompt.txt"))
    try:
        return prompt_file.read_text(encoding="utf-8")
    except Exception as exc:
        print(f"Error al leer el archivo de prompt '{prompt_file}': {exc}")
        sys.exit(1)
