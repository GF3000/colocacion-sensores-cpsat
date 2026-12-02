"""El plano 2D se dibuja para cualquier solución del backend simulado. Ejecutar con: pytest"""
import pytest

from sensores import simulado
from visor.plano2d import ESTILO_DISPOSITIVO, figura_plano


@pytest.mark.parametrize("presupuesto,metodo", [(450, "cpsat"), (600, "cpsat"), (450, "voraz")])
def test_figura_plano(presupuesto, metodo):
    sol = simulado.resolver("estudio_40", presupuesto, metodo)
    fig = figura_plano(sol)
    celdas_sin_proteger = sum(len(a["celdas"]) for a in sol["accesos"] if not a["protegido_por"])
    assert len(fig.layout.shapes) == celdas_sin_proteger
    tipos = {d["id_tipo"] for d in sol["dispositivos"]}
    nombres = {t.name.split(" ")[0] for t in fig.data if t.name}
    assert tipos <= nombres


def test_todos_los_tipos_tienen_estilo():
    from sensores import carga
    assert set(carga.dispositivos_por_id()) == set(ESTILO_DISPOSITIVO)
