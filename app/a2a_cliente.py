
import asyncio
import json
import sys
import time
from pathlib import Path

import httpx

from a2a.client import ClientConfig, create_client
from a2a.helpers import new_text_message, get_artifact_text
from a2a.types import Role, SendMessageRequest, TaskState

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from app.estado import obtener_estado
from app.seguridad import evaluar_seguimiento
from app.validaciones import validar_solicitud_a2a

URL_AGENTE_REVISION = "http://127.0.0.1:9999"
ID_ALTA = "ALT-001"


async def solicitar_revision():
    inicio = time.perf_counter()

    # 1. Validar las reglas reflexivas de S10.
    decision = evaluar_seguimiento(ID_ALTA)

    if decision["accion"] != "continuar":
        print("Solicitud bloqueada:", decision["motivo"])
        return

    # 2. Recuperar la memoria persistente de S9.
    estado = obtener_estado(ID_ALTA)

    solicitud = {
        "tipo": "revision_seguimiento",
        "id_alta": ID_ALTA,
        "estado_seguimiento": estado["estado_seguimiento"],
        "tomas_confirmadas": estado["tomas_confirmadas"],
        "medicamentos_prescritos": estado["medicamentos_prescritos"],
    }

    # 3. Validación de salida: antes de enviar por A2A.
    solicitud = validar_solicitud_a2a(solicitud)

    print("1. Memoria recuperada y solicitud validada.")

    # 4. Cliente HTTP con tiempo de espera ampliado.
    async with httpx.AsyncClient(
        timeout=httpx.Timeout(180.0, connect=10.0)
    ) as http_client:

        cliente = await create_client(
            URL_AGENTE_REVISION,
            client_config=ClientConfig(
                streaming=False,
                httpx_client=http_client,
            ),
        )

        print("2. Agente de revisión descubierto mediante A2A.")

        try:
            # 5. Construir mensaje A2A.
            mensaje = new_text_message(
                json.dumps(solicitud, ensure_ascii=False),
                role=Role.ROLE_USER,
            )

            peticion = SendMessageRequest(message=mensaje)

            print("3. Enviando solicitud por A2A...")

            reporte_recibido = False

            # 6. Enviar solicitud y procesar respuesta.
            async for respuesta in cliente.send_message(peticion):

                if not respuesta.HasField("task"):
                    continue

                tarea = respuesta.task

                estado_tarea = TaskState.Name(
                    tarea.status.state
                )

                print("4. Estado A2A:", estado_tarea)

                if tarea.status.state == TaskState.TASK_STATE_FAILED:
                    print("El Agente 2 rechazó o no pudo procesar la solicitud.")
                    break

                if tarea.status.state != TaskState.TASK_STATE_COMPLETED:
                    continue

                for artefacto in tarea.artifacts:
                    reporte = get_artifact_text(artefacto)

                    if not reporte:
                        continue

                    print("\nREPORTE RECIBIDO POR A2A\n")
                    print(reporte)

                    # 7. Guardar el reporte local.
                    ruta = (
                        RAIZ
                        / "datos"
                        / "colaboracion"
                        / "reporte.md"
                    )

                    ruta.parent.mkdir(
                        parents=True,
                        exist_ok=True,
                    )

                    ruta.write_text(
                        reporte,
                        encoding="utf-8",
                    )

                    print("\nReporte guardado en:", ruta)
                    reporte_recibido = True

            if not reporte_recibido:
                print("No se recibió un reporte completado.")

        finally:
            await cliente.close()

    print(
        f"\n[Tiempo total A2A: "
        f"{time.perf_counter() - inicio:.2f} s]"
    )


if __name__ == "__main__":
    try:
        asyncio.run(solicitar_revision())

    except httpx.TimeoutException:
        print("Error: tiempo de espera HTTP agotado.")

    except Exception as error:
        print(f"Error A2A: {type(error).__name__}: {error}")
