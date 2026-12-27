
import json
from datetime import datetime
from pathlib import Path


# Ruta del archivo donde guardamos el historial
RUTA_SEGUIMIENTOS = (
    Path(__file__).resolve().parent.parent
    / "datos"
    / "seguimientos.json"
)


# ==========================================
# 1. REGISTRAR TOMA
# ==========================================

def registrar_toma(
    id_alta: str,
    id_medicamento: str,
    fecha_hora: str
) -> dict:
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


# ==========================================
# 2. CONSULTAR TOMAS
# ==========================================

def consultar_tomas(id_alta: str) -> list[dict]:
    """Recupera las tomas confirmadas de un alta médica."""

    with open(RUTA_SEGUIMIENTOS, "r", encoding="utf-8") as archivo:
        datos = json.load(archivo)

    tomas = []

    for evento in datos["seguimientos"]:
        if (
            evento["id_alta"] == id_alta
            and evento["tipo"] == "toma_confirmada"
        ):
            tomas.append(evento)

    return tomas


# ==========================================
# 3. PRUEBA LOCAL
# ==========================================

if __name__ == "__main__":

    # Consultamos las tomas ya registradas
    historial = consultar_tomas("ALT-001")

    print("Historial de tomas:")
    print(json.dumps(historial, ensure_ascii=False, indent=2))

    # Probamos una alta sin registros
    historial_vacio = consultar_tomas("ALT-999")

    print("\nHistorial de alta inexistente:")
    print(json.dumps(historial_vacio, ensure_ascii=False, indent=2))
