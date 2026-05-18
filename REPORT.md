**Informe del proyecto — Asistente para agentes de soporte al cliente**

**Resumen ejecutivo**
Este proyecto implementa un asistente de soporte que consulta un modelo de OpenAI, valida la respuesta contra un esquema JSON y registra tanto la respuesta como métricas de uso.
Nota importante: dado a limitaciones personales de tiempo, pero queriendo hacer el TP y entregarlo, me basé fuertemente en [este otro TP](https://github.com/oriasmauro/henry-aem1) que encontré online. Mejoré varias cosas, cambié cosas a cómo prefiero hacerlo yo, y saqué el módulo de moderación porque no tuve tiempo de analizarlo con el detalle que quería.

**Arquitectura**
- **Estructura de paquetes**: El núcleo está en el paquete `src/`: [src/cli.py](src/cli.py) (entrada y flujo de interacción), [src/model.py](src/model.py) (llamada al modelo, parseo y validación), [src/metrics.py](src/metrics.py) (cálculo de métricas), [src/prompt.py](src/prompt.py) (carga del prompt), y [src/storage.py](src/storage.py) (persistencia en `data/`).
- **Persistencia**: se usa TinyDB para persistir `data/outputs.json` y `data/metrics.json` (ver [src/storage.py](src/storage.py)).
- **Flujo**: el CLI carga el prompt (desde `main_prompt.txt` o `PROMPT_FILE`), obtiene la consulta del usuario, invoca `run_query()` en `src/model.py`, guarda métricas inmediatamente, valida la respuesta contra un `RESPONSE_SCHEMA` y persiste la salida.

**Técnica de prompting**
- **Prompt de sistema**: Se usa un `system` prompt cargado desde [main_prompt.txt](main_prompt.txt) que describe el comportamiento deseado del asistente (tono, formato de salida y restricciones). Se usó few-shot prompting porque considero que el uso es lo suficientemente simple para aprovechar este método, que es muy simple y natural de implementar.
- **Forzado de formato (JSON Schema)**: En la petición al modelo se solicita un `response_format` del tipo `json_schema` y se proporciona `RESPONSE_SCHEMA` para forzar la salida estructurada. Esto reduce ambigüedad y simplifica el parseo y validación posterior.
- **Parámetros del modelo**: Se configuran variables de entorno para `OPENAI_MODEL`, `OPENAI_TEMPERATURE` y `OPENAI_MAX_TOKENS` permitiendo experimentar con temperatura y capacidad.

**Métricas de ejemplo**
- **Qué se captura**: `tokens_prompt`, `tokens_completion`, `total_tokens`, `latency_ms`, `timestamp`, `estimated_cost_usd`.
- **Ejemplo (registro típico)**:
  - **Timestamp**: 2026-05-17T17:23:15+00:00
  - **Tokens prompt**: 664
  - **Tokens completion**: 101
  - **Total tokens**: 765
  - **Latencia**: 4003.3 ms
  - **Costo estimado**: calculado con `OPENAI_COST_*` (en `src/metrics.py`).

**Trade-offs y decisiones de diseño**
- **PEP8**
  - Siempre sigo estas recomendaciones, en este caso las implementé con las configuraciones default de ruff.
- **Modelo**
  - Decidiendo qué usar, había elegido el 5.4 mini, pero encontré que el 4o se ajusta perfecto y es más eficiente en costos.
- **TinyDB vs json**
  - **Pros**: fácil de integrar, sin configuración, ideal para prototipos y tests rápidos.
  - **Contras**: se pidió json, pero preferí TinyDB ya que va un paso muy simple más allá y ya lo deja preparado para integrar otra BBDD.
- **Forzar JSON Schema en la respuesta**
  - **Pros**: robustez en el post-proceso, validación automática.
  - **Contras**: modelos pueden fallar en respetar estrictamente el esquema; requiere manejo de errores y mecanismos de reintento o fallback. Hay que tener cuidado con los tipos de datos que no son json-ificables.
  - Decidí activamente no usar el parámetro de additionalProperties dado que tener algo tan libre en una aplicación así parece un excelente punto de entrada para un exploit.
- **Guardar métricas antes de validar**
  - **Pros**: asegura contabilizar tokens/costos incluso si la respuesta es inválida o la validación falla.
  - **Contras**: puede registrar métricas para consultas sin resultado útil; más consumo de BBDD.

**Limitaciones conocidas**
- Dependencia de la disponibilidad de la API de OpenAI (manejo de errores de red y límites de tasa necesario para producción).
- La validación estricta puede producir rechazos frecuentes si el prompt no guía correctamente al modelo.
- TinyDB no es apto para producción.
- No implementé un módulo de moderación. Es algo que me interesa y estimo que debe ser muy complejo, no quería hacerlo por encima con lo obvio. En estos casos siempre es muy importante "no reinventar la rueda", son cosas sobde las cuales hay gente que sabe mucho más, y probablemente haya mucho código disponible que sea de mejor calidad de lo que yo pueda hacer. En cosas como seguridad, esto es importante de tener en cuenta.

**Recomendaciones**
- Añadir reintentos y backoff al invocar la API y capturar errores específicos (autenticación, rate limits, timeouts).
- Versionar y probar el `main_prompt.txt` (A/B testing de prompts) para mejorar adherence al `RESPONSE_SCHEMA`.
- Adaptar el código de alguna forma que si se olvida de configurar correctamente las variables de costo, nos alerte. La idea es que por un descuido no caigamos en costos altos. Una buena idea es que por default esos valores sean muy altos, implementar reglas estrictas en los permisos de uso a la API, y forzar que si alguien quiere probar algo, que pueda setear esas variables en 0 conscientemente.
- Permitir de alguna forma definir las funciones de costo como entrada, y no tenerla fija en el código.

**Uso de IA**
Soy programadora hace mucho, y soy reacia a usar IA "para todo". Evito que piense por mí, pero he descubierto que me es muy útil como herramienta que me ayuda a organizarme y mejorar (no a nivel funcional) las cosas que hago. Tengo TDAH así que mi cerebro va mucho más rápido que mis manos y mi paciencia. La utilicé para emprolijar código, darme ideas para el reporte, y hacer los esqueletos del README y los tests.
También he encontrado que me ayuda mucho a implementar refactors que tengo en la cabeza. Especialmente cuando involucran muchas palabras parecidas, me confundo mucho y pierdo el hilo. Lo uso para eso pero tengo que revisar MUCHO el resultado a nivel funcionamiento, porque suele estar mal y directamente no funcionar.