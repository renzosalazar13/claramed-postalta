import time
from types import SimpleNamespace

from scripts.agente_reflexivo_langchain import (
    auditar_fallback,
    ejecutar_reflexivo,
    invocar_con_timeout,
)


class _ChainLento:
    def invoke(self, payload):
        time.sleep(5)
        return SimpleNamespace(content="tarde")


def test_invocar_con_timeout_no_retiene_hilo():
    t0 = time.perf_counter()
    res, err = invocar_con_timeout(_ChainLento(), {}, timeout_s=0.2)
    elapsed = time.perf_counter() - t0

    assert res is None
    assert err is not None and "timeout" in err
    assert elapsed < 1.5


def test_ejecutar_reflexivo_fallback_alt_002():
    reporte = ejecutar_reflexivo("ALT-002", max_ciclos=1, forzar_fallback=True)

    assert "Reporte post-alta (ALT-002)" in reporte
    assert "Estado de seguimiento: activo" in reporte
    assert "Medicamentos prescritos: 1" in reporte
    assert "Tomas confirmadas registradas: 2" in reporte


def test_auditar_fallback_detecta_faltantes():
    ctx = {"medicamentos_prescritos": 1, "tomas_confirmadas": 2}
    res = auditar_fallback(ctx, "Resumen sin cifras")

    assert res["aprobado"] is False
    assert len(res["motivos"]) == 2