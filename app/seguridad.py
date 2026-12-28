
import json

from app.estado import obtener_estado


def evaluar_seguimiento(id_alta: str) -> dict:
    """Evalúa el estado del seguimiento mediante reglas."""

    estado = obtener_estado(id_alta)

    # Regla 1: el alta debe existir.
    if not estado["encontrada"]:
        return {
            "accion": "bloquear",
            "motivo": "Alta no encontrada"
        }

    # Regla 2: el seguimiento debe estar activo.
    if estado["estado_seguimiento"] != "activo":
        return {
            "accion": "bloquear",
            "motivo": "Seguimiento no activo"
        }

    # Regla 3: permitir continuar.
    return {
        "accion": "continuar",
        "motivo": "Seguimiento activo",
        "tomas_confirmadas": estado["tomas_confirmadas"]
    }


if __name__ == "__main__":
    print("CASO 1: Alta existente")
    print(json.dumps(
        evaluar_seguimiento("ALT-001"),
        ensure_ascii=False,
        indent=2
    ))

    print("\nCASO 2: Alta inexistente")
    print(json.dumps(
        evaluar_seguimiento("ALT-999"),
        ensure_ascii=False,
        indent=2
    ))
