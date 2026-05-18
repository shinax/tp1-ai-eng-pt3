import json

from dotenv import load_dotenv
from jsonschema import ValidationError

from src.model import run_query
from src.prompt import load_prompt
from src.storage import save_output


def main() -> None:
    load_dotenv()
    system_prompt = load_prompt()

    while not (query := input("Ingresa la pregunta del cliente: ").strip()):
        print("La pregunta no puede estar vacía. Por favor, ingresa una pregunta válida.")

    try:
        response_data = run_query(system_prompt, query)
        print("Respuesta JSON:")
        print(json.dumps(response_data, ensure_ascii=False, indent=2))
        save_output(response_data)
    except json.JSONDecodeError as exc:
        print(f"La respuesta del modelo no fue JSON válido: {exc}")
    except ValidationError as exc:
        print(f"La respuesta no cumple el esquema esperado: {exc.message}")
