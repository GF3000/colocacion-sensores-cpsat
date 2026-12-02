"""El backend simulado cumple la interfaz y el contrato. Ejecutar con: pytest"""
import pytest

from sensores import carga, simulado


def test_escenarios():
    assert "estudio_40" in simulado.escenarios()


@pytest.mark.parametrize("presupuesto,estado", [(300, "RELAJADO"), (450, "RELAJADO"), (500, "OPTIMAL"), (1000, "OPTIMAL")])
def test_resolver_elige_por_presupuesto(presupuesto, estado):
    sol = simulado.resolver("estudio_40", presupuesto, "cpsat")
    carga.validar(sol, "solucion.schema.json")
    assert sol["estado"] == estado
    assert sol["ilustrativo"] is True


def test_resolver_devuelve_copia():
    a = simulado.resolver("estudio_40", 450)
    a["estado"] = "tocado"
    assert simulado.resolver("estudio_40", 450)["estado"] != "tocado"


@pytest.mark.parametrize("presupuesto", [450, 600])
def test_cpsat_no_peor_que_voraz(presupuesto):
    cp = simulado.resolver("estudio_40", presupuesto, "cpsat")
    vz = simulado.resolver("estudio_40", presupuesto, "voraz")
    assert vz["historial"] == []
    assert cp["metricas"]["objetivo"] >= vz["metricas"]["objetivo"]


def test_pir_en_diagonal():
    pirs = [d for d in simulado.resolver("estudio_40", 450)["dispositivos"] if d["id_tipo"] == "PIR"]
    assert pirs and all(d["orientacion_deg"] % 90 == 45 for d in pirs)


def test_historial_mejora():
    hist = simulado.resolver("estudio_40", 600)["historial"]
    objetivos = [h["objetivo"] for h in hist]
    assert len(hist) >= 2 and objetivos == sorted(objetivos)


def test_pareto():
    puntos = simulado.pareto("estudio_40")
    assert len(puntos) >= 5
    assert all(p["coste_eur"] <= p["presupuesto_eur"] for p in puntos)


def test_errores():
    with pytest.raises(LookupError):
        simulado.resolver("piso_90")
    with pytest.raises(ValueError):
        simulado.resolver("estudio_40", metodo="otro")
