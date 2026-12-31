# ClaraMed Post-Alta

Proyecto académico de Agentes de IA — UTEC.

## Objetivo

Desarrollar un prototipo de agente de IA para el seguimiento
de pacientes después del alta médica, utilizando información
ficticia y herramientas Python.

El agente busca:
- Consultar indicaciones del alta.
- Registrar confirmaciones de tomas.
- Recuperar el historial del seguimiento.
- Aplicar reglas de seguimiento y seguridad.
- Facilitar la colaboración entre agentes especializados.

No diagnostica ni modifica prescripciones médicas.

## Arquitectura

- `app/`: orquestación, memoria y reglas del agente.
- `herramientas/`: funciones Python del sistema.
- `scripts/`: scripts de ejecución y experimentación (`agente_reflexivo_langchain.py`).
- `datos/`: información local de prueba y seguimiento.
- `config/`: configuración e instrucciones del agente.
- `tests/`: pruebas unitarias/offline (`test_agente_reflexivo_langchain.py`, `test_validaciones.py`) y prueba de integración A2A (`test_a2a_rechazo.py`).
- `requirements.txt`: lista declarativa de dependencias Python del proyecto para reproducir el entorno (`.venv`) en otra máquina, en CI o al entregar la práctica.

## Componentes implementados

- `leer_alta()`: consulta altas médicas ficticias.
- `registrar_toma()`: registra confirmaciones.
- `seguimientos.json`: almacena eventos de seguimiento.
- `scripts/agente_reflexivo_langchain.py`: agente reflexivo en LangChain con auditoría, `invocar_con_timeout` (cierre no bloqueante con `pool.shutdown(wait=False, cancel_futures=True)`) y modo fallback determinista (`--fallback`).

## Componentes en desarrollo

- `consultar_tomas()`: recuperación de memoria episódica.
- Agente colaborativo de revisión.
- Comunicación mediante archivos JSON.

## Tecnologías

- Python
- JSON
- Git y GitHub
- Ollama / LangChain (`qwen3.5:0.8b` en entorno local + fallback determinista)

## Configuración

1. Crear y activar un entorno virtual Python (`.venv`) desde la raíz del proyecto.
2. Instalar dependencias desde `requirements.txt` (si aún no están instaladas).
3. Copiar los archivos JSON de ejemplo a `datos/`.
4. Verificar que `tests/conftest.py` (o el uso de `python -m pytest`) incluya la raíz del repositorio en `sys.path`.

### Activar entorno

**macOS / Linux (`zsh` / `bash`):**

    source .venv/bin/activate

**Windows (PowerShell):**

    .venv\Scripts\Activate.ps1

**Windows (`cmd.exe`):**

    .venv\Scripts\activate.bat

### Instalar y actualizar `requirements.txt`

`requirements.txt` existe para fijar qué paquetes necesita el proyecto sin depender de lo que haya instalado globalmente en cada computadora.

**Instalar dependencias existentes (macOS / Linux y Windows PowerShell):**

    pip install -r requirements.txt

**Actualizar `requirements.txt` tras instalar o quitar paquetes (recomendado: mantener solo las dependencias directas del proyecto):**

    pip list --not-required --format=freeze > requirements.txt

**Alternativa para congelar exactamente el entorno activo (incluye transitivas, útil para reproducibilidad estricta):**

    pip freeze > requirements.txt

**Revisar y confirmar el cambio en Git (macOS / Linux y Windows PowerShell):**

    git diff requirements.txt

## Ejecución

### Herramientas base

**macOS / Linux:**

    python herramientas/altas.py
    python herramientas/seguimiento.py

**Windows (PowerShell):**

    python herramientas/altas.py
    python herramientas/seguimiento.py

### Agente reflexivo en LangChain (Sesión 10)

**macOS / Linux:**

    python -u scripts/agente_reflexivo_langchain.py --alta ALT-002 --ciclos 1 --fallback
    python -u scripts/agente_reflexivo_langchain.py --alta ALT-002 --ciclos 1 --timeout 5

**Windows (PowerShell):**

    python -u scripts/agente_reflexivo_langchain.py --alta ALT-002 --ciclos 1 --fallback
    python -u scripts/agente_reflexivo_langchain.py --alta ALT-002 --ciclos 1 --timeout 5

## Pruebas y validación

### 1. Pruebas unitarias y de resiliencia (offline, sin Ollama ni servidor A2A)

Incluye `tests/test_agente_reflexivo_langchain.py` (timeout no bloqueante, fallback determinista con `ALT-002` y auditoría) y `tests/test_validaciones.py`.

**macOS / Linux:**

    python -m pytest -q tests/test_agente_reflexivo_langchain.py tests/test_validaciones.py

**Windows (PowerShell):**

    python -m pytest -q tests/test_agente_reflexivo_langchain.py tests/test_validaciones.py

### 2. Ejecutar solo el test del script reflexivo

**macOS / Linux:**

    python -m pytest -q tests/test_agente_reflexivo_langchain.py

**Windows (PowerShell):**

    python -m pytest -q tests/test_agente_reflexivo_langchain.py

### 3. Prueba de integración A2A (requiere servidor activo en `127.0.0.1:9999`)

`tests/test_a2a_rechazo.py` es un script asíncrono de integración (`asyncio.run(probar_rechazo())`), por lo que se ejecuta aparte de `pytest`.

**macOS / Linux:**

    python tests/test_a2a_rechazo.py

**Windows (PowerShell):**

    python tests/test_a2a_rechazo.py

Nota de resiliencia: en pruebas locales con `qwen3.5:0.8b` (`100% GPU`, `1.9 GB`, contexto `4096`) se observaron cold starts altos (`124.95s`) y bloqueos intermitentes en cadenas multi-etapa; por ello el script separa la ejecución estándar con `--timeout` del modo `--fallback` determinista (`0.00s` en `ALT-002`).

## Relación con UTEC

- Sesión 9: Context Memory.
- Sesión 10: Reflex Agents.
- Sesión 11: Collaborative Agents y propuesta A2A.

## Seguridad

Prototipo exclusivamente educativo con datos sintéticos.
No debe utilizarse para decisiones clínicas reales.
Las alertas y acciones médicas requieren protocolos
validados y supervisión profesional.