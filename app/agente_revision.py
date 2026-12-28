
import json
import time
from pathlib import Path

from ollama import chat

# Configuración
MODELO = "qwen3.5:0.8b"

RAIZ = Path(__file__).resolve().parent.parent

# Cargar system prompt desde archivo externo
SYSTEM_PROMPT = (
    RAIZ / "config" / "prompt_revision.md"
).read_text(encoding="utf-8")


def generar_reporte(solicitud: dict) -> str:
    """
    Genera un reporte administrativo en Markdown
    a partir de información ficticia recibida.
    """
    inicio = time.perf_counter()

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
                    "Genera un reporte administrativo "
                    "utilizando únicamente estos datos:\n"
                    + json.dumps(
                        solicitud,
                        ensure_ascii=False
                    )
                ),
            },
        ],
        think=False,
        options={
            "num_predict": 180,
            "temperature": 0.1,
            "num_ctx": 2048,
        },
        keep_alive="10m",
    )

    duracion = time.perf_counter() - inicio
    print(f"[Tiempo Agente 2: {duracion:.2f} s]")

    return respuesta.message.content or "Sin reporte."


if __name__ == "__main__":
    # Datos ficticios para prueba independiente.
    solicitud_demo = {
        "id_alta": "ALT-001",
        "estado_seguimiento": "activo",
        "tomas_confirmadas": 1,
        "medicamentos_prescritos": 1,
    }

    reporte = generar_reporte(solicitud_demo)

    print("\nREPORTE DEL AGENTE 2\n")
    print(reporte)
