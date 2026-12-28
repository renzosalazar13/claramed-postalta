
import asyncio
import json

import httpx

from a2a.client import ClientConfig, create_client
from a2a.helpers import new_text_message
from a2a.types import Role, SendMessageRequest, TaskState


async def probar_rechazo():

    solicitud_invalida = {
        "tipo": "revision_seguimiento",
        "id_alta": "ALT-001",
        "estado_seguimiento": "activo",
        "tomas_confirmadas": -1,
        "medicamentos_prescritos": 1
    }

    print("Enviando solicitud inválida mediante A2A...")

    async with httpx.AsyncClient(
        timeout=30.0
    ) as http_client:

        cliente = await create_client(
            "http://127.0.0.1:9999",
            client_config=ClientConfig(
                streaming=False,
                httpx_client=http_client
            )
        )

        try:
            mensaje = new_text_message(
                json.dumps(solicitud_invalida),
                role=Role.ROLE_USER
            )

            peticion = SendMessageRequest(message=mensaje)

            async for respuesta in cliente.send_message(peticion):

                if not respuesta.HasField("task"):
                    continue

                tarea = respuesta.task
                estado = tarea.status.state

                print("Estado recibido:", TaskState.Name(estado))

                if estado == TaskState.TASK_STATE_FAILED:
                    print("PRUEBA APROBADA: servidor rechazó la solicitud.")
                    return

                if estado == TaskState.TASK_STATE_COMPLETED:
                    raise AssertionError(
                        "ERROR: el servidor aceptó datos inválidos."
                    )

            raise AssertionError(
                "No se recibió un estado terminal esperado."
            )

        finally:
            await cliente.close()


if __name__ == "__main__":
    asyncio.run(probar_rechazo())
