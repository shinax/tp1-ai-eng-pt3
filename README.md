# M1PI | Proyecto: Asistente para agentes de soporte al cliente

Proyecto para el Trabajo Práctico N°1 del curso AI Engineering (pt3), abril 2026


## Requisitos

- Python 3.10+ (se usa un entorno virtual en `.venv`)
- Variables de entorno:
  - `OPENAI_API_KEY`
  - opcionalmente `OPENAI_MODEL`, `OPENAI_TEMPERATURE`, `OPENAI_MAX_TOKENS`, `OPENAI_COST_PROMPT_PER_1K_USD`, `OPENAI_COST_COMPLETION_PER_1K_USD`

## Instalación

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Uso

```bash
python index.py
```

Luego ingresa la pregunta del cliente cuando se solicite.

## Estructura general

  - `src/cli.py`: flujo del programa y manejo de entrada del usuario.
  - `src/model.py`: comunicación con OpenAI y validación de respuesta.
  - `src/metrics.py`: cálculo de métricas y estimación de costos.
  - `src/prompt.py`: carga del prompt de sistema.
  - `src/storage.py`: guardado de respuestas y métricas en TinyDB.
-- `data/outputs.json`: base de datos TinyDB con respuestas.
-- `data/metrics.json`: base de datos TinyDB con métricas de uso.

## Tests

```bash
python -m pytest
```
