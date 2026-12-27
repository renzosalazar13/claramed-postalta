
import json
from pathlib import Path


RUTA_ALTAS = Path(__file__).resolve().parent.parent / "datos" / "altas.json"


def leer_alta(id_alta: str) -> dict:
    """Consulta un alta médica ficticia por su identificador."""

    with open(RUTA_ALTAS, "r", encoding="utf-8") as archivo:
        datos = json.load(archivo)

    for alta in datos["altas"]:
        if alta["id_alta"] == id_alta:
            return {
                "encontrada": True,
                "alta": alta
            }

    return {
        "encontrada": False,
        "alta": None
    }


if __name__ == "__main__":
    resultado = leer_alta("ALT-001")
    print(json.dumps(resultado, indent=2, ensure_ascii=False))
