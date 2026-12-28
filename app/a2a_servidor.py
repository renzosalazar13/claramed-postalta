
import asyncio
import json
import sys
from pathlib import Path

import uvicorn
from starlette.applications import Starlette

from a2a.helpers import (
    get_message_text,
    new_task_from_user_message,
    new_text_part,
)
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import (
    create_agent_card_routes,
    create_jsonrpc_routes,
)
from a2a.server.tasks import InMemoryTaskStore, TaskUpdater
from a2a.types import (
    AgentCapabilities,
    AgentCard,
    AgentInterface,
    AgentSkill,
    TaskState,
)

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from app.agente_revision import generar_reporte
from app.validaciones import validar_solicitud_a2a


class ClaraMedRevisionExecutor(AgentExecutor):

    async def execute(
        self,
        context: RequestContext,
        event_queue: EventQueue,
    ) -> None:

        # 1. Recuperar o crear la tarea A2A.
        task = context.current_task

        if task is None:
            task = new_task_from_user_message(context.message)
            await event_queue.enqueue_event(task)

        updater = TaskUpdater(
            event_queue=event_queue,
            task_id=task.id,
            context_id=task.context_id,
        )

        await updater.update_status(
            state=TaskState.TASK_STATE_WORKING
        )

        try:
            # 2. Obtener el mensaje enviado por el Agente 1.
            texto = get_message_text(context.message)

            if len(texto) > 10000:
                raise ValueError("Solicitud demasiado extensa")

            solicitud = json.loads(texto)

            # 3. Validación de entrada del Agente 2.
            solicitud = validar_solicitud_a2a(solicitud)

            # 4. Ejecutar el LLM sin bloquear el servidor.
            reporte = await asyncio.to_thread(
                generar_reporte,
                solicitud,
            )

            # 5. Entregar el reporte como artefacto A2A.
            await updater.add_artifact(
                parts=[
                    new_text_part(
                        text=reporte,
                        media_type="text/markdown",
                    )
                ]
            )

            await updater.update_status(
                state=TaskState.TASK_STATE_COMPLETED
            )

        except ValueError as error:
            print(f"Solicitud A2A rechazada: {error}")

            await updater.update_status(
                state=TaskState.TASK_STATE_FAILED
            )

        except Exception as error:
            print(f"Error interno del Agente 2: {error}")

            await updater.update_status(
                state=TaskState.TASK_STATE_FAILED
            )

    async def cancel(
        self,
        context: RequestContext,
        event_queue: EventQueue,
    ) -> None:
        raise NotImplementedError(
            "Cancelación no implementada"
        )


def crear_aplicacion():

    habilidad = AgentSkill(
        id="revision_postalta",
        name="Revisión de seguimiento post-alta",
        description=(
            "Genera reportes Markdown de seguimientos "
            "post-alta con datos ficticios."
        ),
        tags=["seguimiento", "reporte"],
        examples=["Generar reporte del alta ALT-001"],
    )

    agent_card = AgentCard(
        name="ClaraMed Revisión",
        description=(
            "Agente académico de revisión "
            "de seguimiento post-alta."
        ),
        version="0.1.0",
        default_input_modes=["text/plain"],
        default_output_modes=["text/markdown"],
        capabilities=AgentCapabilities(
            streaming=False
        ),
        supported_interfaces=[
            AgentInterface(
                protocol_binding="JSONRPC",
                url="http://127.0.0.1:9999/",
            )
        ],
        skills=[habilidad],
    )

    handler = DefaultRequestHandler(
        agent_executor=ClaraMedRevisionExecutor(),
        task_store=InMemoryTaskStore(),
        agent_card=agent_card,
    )

    routes = []
    routes.extend(
        create_agent_card_routes(agent_card)
    )
    routes.extend(
        create_jsonrpc_routes(handler, "/")
    )

    return Starlette(routes=routes)


if __name__ == "__main__":
    aplicacion = crear_aplicacion()

    uvicorn.run(
        aplicacion,
        host="127.0.0.1",
        port=9999,
    )
