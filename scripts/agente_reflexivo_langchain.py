import argparse
import inspect
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeoutError
from pathlib import Path
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama

sys.path.append(str(Path(__file__).resolve().parent.parent))
from herramientas.seguimiento import consultar_tomas


def cargar_alta_minima(id_alta: str) -> dict:
    ruta_altas = Path(__file__).resolve().parent.parent / "datos" / "altas.json"
    if not ruta_altas.exists():
        return {"id_alta": id_alta, "estado": "desconocido", "medicamentos_prescritos": 0}
    data = json.loads(ruta_altas.read_text(encoding="utf-8-sig"))
    items = data.get("altas", data if isinstance(data, list) else [])
    for item in items:
        if item.get("id_alta") == id_alta:
            return {
                "id_alta": id_alta,
                "estado": item.get("estado_seguimiento", "activo"),
                "medicamentos_prescritos": len(item.get("medicamentos", [])),
            }
    return {"id_alta": id_alta, "estado": "no_encontrado", "medicamentos_prescritos": 0}


def construir_llm(
    model: str = "qwen3.5:0.8b",
    temperature: float = 0.1,
    num_predict: int = 128,
) -> ChatOllama:
    params = inspect.signature(ChatOllama.__init__).parameters
    kwargs: dict = {
        "model": model,
        "temperature": temperature,
        "base_url": "http://127.0.0.1:11434",
    }
    if "reasoning" in params:
        kwargs["reasoning"] = False
    if "num_predict" in params:
        kwargs["num_predict"] = num_predict
    return ChatOllama(**kwargs)


def invocar_con_timeout(chain, payload: dict, timeout_s: float) -> tuple[str | None, str | None]:
    pool = ThreadPoolExecutor(max_workers=1)
    fut = pool.submit(lambda: chain.invoke(payload).content)
    try:
        resultado = fut.result(timeout=timeout_s)
        pool.shutdown(wait=False)
        return resultado, None
    except FutureTimeoutError:
        pool.shutdown(wait=False, cancel_futures=True)
        return None, f"timeout>{timeout_s:.0f}s"
    except Exception as exc:
        pool.shutdown(wait=False, cancel_futures=True)
        return None, f"error:{type(exc).__name__}:{exc}"


def borrador_fallback(ctx: dict) -> str:
    return (
        f"### Reporte post-alta ({ctx['id_alta']})\n"
        f"- Estado de seguimiento: {ctx['estado_seguimiento']}\n"
        f"- Medicamentos prescritos: {ctx['medicamentos_prescritos']}\n"
        f"- Tomas confirmadas registradas: {ctx['tomas_confirmadas']}\n\n"
        "Resumen administrativo generado sin diagnóstico ni prescripción adicional."
    )


def auditar_fallback(ctx: dict, borrador: str) -> dict:
    motivos = []
    if str(ctx["medicamentos_prescritos"]) not in borrador:
        motivos.append("Falta conteo exacto de medicamentos prescritos.")
    if str(ctx["tomas_confirmadas"]) not in borrador:
        motivos.append("Falta conteo exacto de tomas confirmadas.")
    return {"aprobado": len(motivos) == 0, "motivos": motivos}


def ejecutar_reflexivo(
    id_alta: str,
    max_ciclos: int = 1,
    timeout_s: float = 20.0,
    forzar_fallback: bool = False,
) -> str:
    t0 = time.perf_counter()
    alta = cargar_alta_minima(id_alta)
    tomas = consultar_tomas(id_alta)
    contexto = {
        "id_alta": id_alta,
        "estado_seguimiento": alta["estado"],
        "medicamentos_prescritos": alta["medicamentos_prescritos"],
        "tomas_confirmadas": len(tomas),
    }
    ctx_json = json.dumps(contexto, ensure_ascii=False)

    modo = "fallback_determinista" if forzar_fallback else "ollama_con_fallback"
    llm = None if forzar_fallback else construir_llm()

    prompt_borrador = ChatPromptTemplate.from_messages([
        ("system", "Redactor administrativo ClaraMed. No diagnostiques ni recetes. Usa solo el JSON."),
        ("human", "Contexto:\n{contexto}"),
    ])
    prompt_critica = ChatPromptTemplate.from_messages([
        ("system", 'Auditor JSON: {{"aprobado": true/false, "motivos": ["..."]}}.'),
        ("human", "Contexto:\n{contexto}\n\nBorrador:\n{borrador}"),
    ])
    prompt_refinamiento = ChatPromptTemplate.from_messages([
        ("system", "Corrige el borrador aplicando los motivos indicados."),
        ("human", "Contexto:\n{contexto}\n\nBorrador:\n{borrador}\n\nMotivos:\n{motivos}"),
    ])

    print("[1/3] Borrador... generando", flush=True)
    t_step = time.perf_counter()
    borrador = None
    if llm is not None:
        borrador, err = invocar_con_timeout(prompt_borrador | llm, {"contexto": ctx_json}, timeout_s)
        if err:
            print(f"[1/3] Fallback activado ({err}) -> usando plantilla verificada", flush=True)
            modo = f"fallback_determinista ({err})"
    if borrador is None:
        borrador = borrador_fallback(contexto)
    print(f"[1/3] Borrador listo ({time.perf_counter() - t_step:.2f}s)", flush=True)

    for ciclo in range(1, max_ciclos + 1):
        print(f"[2/3] Auditoría (ciclo {ciclo}/{max_ciclos})...", flush=True)
        t_step = time.perf_counter()
        critica = None
        if not modo.startswith("fallback_determinista") and llm is not None:
            raw, err = invocar_con_timeout(
                prompt_critica | llm,
                {"contexto": ctx_json, "borrador": borrador},
                timeout_s,
            )
            if raw:
                try:
                    critica = json.loads(raw)
                except json.JSONDecodeError:
                    critica = {"aprobado": False, "motivos": ["Auditoría no estructurada"]}
            else:
                modo = f"fallback_determinista ({err})"
        if critica is None:
            critica = auditar_fallback(contexto, borrador)
        print(f"[2/3] Auditoría lista ({time.perf_counter() - t_step:.2f}s)", flush=True)

        if critica.get("aprobado") is True:
            break

        print(f"[3/3] Refinamiento (ciclo {ciclo}/{max_ciclos})...", flush=True)
        t_step = time.perf_counter()
        motivos_txt = "; ".join(critica.get("motivos", []))
        refinado = None
        if not modo.startswith("fallback_determinista") and llm is not None:
            refinado, err = invocar_con_timeout(
                prompt_refinamiento | llm,
                {"contexto": ctx_json, "borrador": borrador, "motivos": motivos_txt},
                timeout_s,
            )
            if err:
                modo = f"fallback_determinista ({err})"
        borrador = refinado if refinado is not None else borrador_fallback(contexto)
        print(f"[3/3] Refinamiento listo ({time.perf_counter() - t_step:.2f}s)", flush=True)

    print(f"Total: {time.perf_counter() - t0:.2f}s | modo={modo}", flush=True)
    return borrador


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--alta", default="ALT-002")
    parser.add_argument("--ciclos", type=int, default=1)
    parser.add_argument("--timeout", type=float, default=20.0)
    parser.add_argument("--fallback", action="store_true")
    args = parser.parse_args()
    print(
        ejecutar_reflexivo(
            args.alta,
            max_ciclos=args.ciclos,
            timeout_s=args.timeout,
            forzar_fallback=args.fallback,
        ),
        flush=True,
    )