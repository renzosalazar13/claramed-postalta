
import json
from datetime import datetime
from pathlib import Path

RUTA_SEGUIMIENTOS = (
    Path(__file__).resolve().parent.parent
    / "datos"
    / "seguimientos.json"
)


def registrar_toma(id_alta: str, id_medicamento: str, fecha_hora: str) -> dict:
    """Registra una toma ficticia confirmada por el paciente."""

    with open(RUTA_SEGUIMIENTOS, "r", encoding="utf-8") as archivo:
        datos = json.load(archivo)

    evento = {
        "tipo": "toma_confirmada",
        "id_alta": id_alta,
        "id_medicamento": id_medicamento,
        "fecha_hora": fecha_hora,
        "registrado_en": datetime.now().isoformat(timespec="seconds")
    }

    datos["seguimientos"].append(evento)

    with open(RUTA_SEGUIMIENTOS, "w", encoding="utf-8") as archivo:
        json.dump(datos, archivo, ensure_ascii=False, indent=2)

    return {
        "registrado": True,
        "evento": evento
    }


if __name__ == "__main__":
    resultado = registrar_toma(
        id_alta="ALT-001",
        id_medicamento="MED-001",
        fecha_hora="2026-12-18T08:00:00"
    )

    print(json.dumps(resultado, ensure_ascii=False, indent=2))
