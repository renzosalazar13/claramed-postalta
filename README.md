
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

- app/: orquestación, memoria y reglas del agente.
- herramientas/: funciones Python del sistema.
- datos/: información local de prueba y seguimiento.
- config/: configuración e instrucciones del agente.
- tests/: pruebas de funcionamiento.

## Componentes implementados

- leer_alta(): consulta altas médicas ficticias.
- registrar_toma(): registra confirmaciones.
- seguimientos.json: almacena eventos de seguimiento.

## Componentes en desarrollo

- consultar_tomas(): recuperación de memoria episódica.
- Estado interno y reglas reflexivas.
- Agente colaborativo de revisión.
- Comunicación mediante archivos JSON.

## Tecnologías

- Python
- JSON
- Git y GitHub
- Ollama / LangChain (integración prevista)

## Configuración

1. Crear un entorno Python.
2. Copiar los archivos JSON de ejemplo a datos/.
3. Ejecutar las herramientas desde la raíz del proyecto.

## Ejecución

```powershell
python herramientas/altas.py
python herramientas/seguimiento.py
```

## Relación con UTEC

- Sesión 9: Context Memory.
- Sesión 10: Reflex Agents.
- Sesión 11: Collaborative Agents y propuesta A2A.

## Seguridad

Prototipo exclusivamente educativo con datos sintéticos.
No debe utilizarse para decisiones clínicas reales.
Las alertas y acciones médicas requieren protocolos
validados y supervisión profesional.
