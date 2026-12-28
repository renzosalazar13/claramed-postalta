
import asyncio
import json
import sys
import time
from pathlib import Path

from ollama import chat

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from app.estado import obtener_estado
from app.seguridad import evaluar_seguimiento
from app.a2a_cliente import solicitar_revision

# Configuración
MODELO = "qwen3.5:0.8b"
ID_ALTA = "ALT-001"

# Cargar system prompt desde archivo externo
SYSTEM_PROMPT = (
    RAIZ / "config" / "prompt_seguimiento.md"
).read_text(encoding="utf-8")


def es_solicitud_reporte(pregunta: str) -> bool:
    """
    Identifica solicitudes explícitas de reportes
    mediante una regla determinista.
    """
    texto = pregunta.lower()

    palabras = [
        "reporte",
        "informe",
        "resumen del seguimiento",
    ]

    return any(palabra in texto for palabra in palabras)


def conversar(pregunta: str) -> str:
    """
    Responde consultas utilizando el LLM,
    la memoria y las reglas reflexivas.
    """
    inicio = time.perf_counter()

    # Sesión 10: validar estado del seguimiento.
    decision = evaluar_seguimiento(ID_ALTA)

    if decision["accion"] != "continuar":
        return f"No puedo continuar: {decision['motivo']}"

    # Sesión 9: recuperar memoria persistente.
    estado = obtener_estado(ID_ALTA)

    # Consulta al LLM con información contextual.
    respuesta = chat(
        model=MODELO,
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": (
                    "Datos autorizados del seguimiento:\n"
                    + json.dumps(
                        estado,
                        ensure_ascii=False
                    )
                    + "\n\nPregunta del usuario: "
                    + pregunta
                ),
            },
        ],
        think=False,
        options={
            "num_predict": 120,
            "temperature": 0.2,
            "num_ctx": 2048,
        },
        keep_alive="10m",
    )

    duracion = time.perf_counter() - inicio
    print(f"[Tiempo Agente 1: {duracion:.2f} s]")

    return respuesta.message.content or "Sin respuesta."


def ejecutar_solicitud(pregunta: str) -> None:
    """
    Dirige la solicitud hacia una respuesta
    conversacional o una colaboración A2A.
    """
    if es_solicitud_reporte(pregunta):
        print("\nClaraMed: Solicitando revisión por A2A...\n")

        # Comunicación con el Agente 2.
        asyncio.run(solicitar_revision())

    else:
        respuesta = conversar(pregunta)
        print("\nClaraMed:", respuesta)


if __name__ == "__main__":
    print("ClaraMed Post-Alta")
    print("Agente 1 — Seguimiento + colaboración A2A")
    print("Escribe 'salir' para terminar.\n")

    while True:
        pregunta = input("Usuario: ").strip()

        if pregunta.lower() == "salir":
            break

        if not pregunta:
            continue

        try:
            ejecutar_solicitud(pregunta)
            print()

        except Exception as error:
            print(
                f"\nError: {type(error).__name__}: {error}\n"
            )
