
import re

# Campos autorizados para intercambiar por A2A.
CAMPOS_PERMITIDOS = {
    "tipo",
    "id_alta",
    "estado_seguimiento",
    "tomas_confirmadas",
    "medicamentos_prescritos",
}


def validar_solicitud_a2a(solicitud: dict) -> dict:
    """
    Valida la estructura y los datos autorizados
    de una solicitud de revisión.
    """
    if not isinstance(solicitud, dict):
        raise ValueError("La solicitud debe ser un objeto JSON")

    if set(solicitud) != CAMPOS_PERMITIDOS:
        raise ValueError("Campos faltantes o no autorizados")

    if solicitud["tipo"] != "revision_seguimiento":
        raise ValueError("Tipo de solicitud no autorizado")

    if not isinstance(solicitud["id_alta"], str):
        raise ValueError("ID de alta inválido")

    if not re.fullmatch(
        r"ALT-[0-9]{3}",
        solicitud["id_alta"]
    ):
        raise ValueError("Formato de ID de alta inválido")

    if solicitud["estado_seguimiento"] != "activo":
        raise ValueError("Seguimiento no activo")

    for campo in (
        "tomas_confirmadas",
        "medicamentos_prescritos",
    ):
        valor = solicitud[campo]

        if type(valor) is not int or valor < 0:
            raise ValueError(
                f"Valor inválido en {campo}"
            )

    return solicitud
