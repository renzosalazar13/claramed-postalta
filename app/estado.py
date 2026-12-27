
from pathlib import Path
import sys
import json

# Permite importar las herramientas desde la carpeta raíz
RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from herramientas.altas import leer_alta
from herramientas.seguimiento import consultar_tomas


def obtener_estado(id_alta: str) -> dict:
    """Construye el estado interno de un seguimiento."""

    resultado = leer_alta(id_alta)

    if not resultado["encontrada"]:
        return {
            "id_alta": id_alta,
            "encontrada": False,
            "estado": "alta_no_encontrada"
        }

    alta = resultado["alta"]
    tomas = consultar_tomas(id_alta)

    return {
        "id_alta": id_alta,
        "encontrada": True,
        "estado_seguimiento": alta["estado_seguimiento"],
        "tomas_confirmadas": len(tomas),
        "medicamentos_prescritos": len(alta["medicamentos"]),
        "historial": tomas
    }


if __name__ == "__main__":
    estado = obtener_estado("ALT-001")
    print(json.dumps(estado, ensure_ascii=False, indent=2))
