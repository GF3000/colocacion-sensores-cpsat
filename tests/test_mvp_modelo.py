"""EXP01: semántica, contraste y CP-SAT real."""
from dataclasses import replace
from copy import deepcopy
from pathlib import Path

import pytest
from ortools.sat.python import cp_model

from sensores.evaluacion import evaluar
from sensores.geometria import preparar
from sensores.instancia import Abertura, Dispositivo
from sensores.modelo import construir_modelo
from sensores.resolver import resolver
from visor.plano2d import figura_v2


def _elegir(relaciones, tipo, punto=None):
    return next(d for d in relaciones.candidatos if d.tipo == tipo and (punto is None or d.punto == punto))


def _recursos(instancia, **cambios):
    config = deepcopy(instancia.configuracion)
    config["recursos"].update(cambios)
    return replace(instancia, configuracion=config)


def test_instalacion_manual_y_reservas(estudio, relaciones):
    pan = _elegir(relaciones, "PAN", (3, 3))
    sir = _elegir(relaciones, "SIR", (3, 2))
    mag = _elegir(relaciones, "MAG")
    instalacion = (pan, sir, mag)
    errores, m = evaluar(estudio, instalacion, False)
    assert not errores
    assert (m["K"], m["E"], m["F"], m["U_ext"], m["C"]) == (39080, 0, -78160, 2, 0)
    assert m["porcentaje_int"] is None
    assert m["proteccion"][mag.abertura] == mag.id
    assert evaluar(estudio, tuple(reversed(instalacion)), False)[1]["proteccion"] == m["proteccion"]
    assert ("FLEX01", 2) in evaluar(estudio, instalacion, True)[0]
    assert ("RES01", 0) in evaluar(estudio, (sir, mag), False)[0]
    assert ("RES01", 2) in evaluar(estudio, (pan, replace(pan, punto=(5, 3)), sir, mag), False)[0]
    assert ("RES02", 0) in evaluar(estudio, (pan, mag), False)[0]
    assert ("RES03", 0) in evaluar(estudio, (pan, sir), False)[0]
    assert ("DOM02", mag.id) in evaluar(estudio, (*instalacion, mag), False)[0]
    assert ("RES05", 39080) in evaluar(_recursos(estudio, maximo_centimos=39079), instalacion, False)[0]
    assert ("RES06", "MAG") in evaluar(_recursos(estudio, inventario={**estudio.recursos["inventario"], "MAG": 0}),
                                        instalacion, False)[0]
    assert ("RES07", 1) in evaluar(replace(estudio, capacidad_pan=1), instalacion, False)[0]
    assert ("RES04", mag.id) in evaluar(replace(estudio, configuracion={
        **estudio.configuracion, "modelo": {**estudio.modelo, "rf_m": 0.1},
    }), instalacion, False)[0]


def test_apertura_interior_multicelda(estudio, relaciones):
    i = replace(estudio, aberturas=tuple(replace(a, clase="interior") for a in estudio.aberturas))
    d = (_elegir(relaciones, "PAN", (3, 3)), _elegir(relaciones, "SIR", (3, 2)), _elegir(relaciones, "MAG"))
    errores, m = evaluar(i, d, True)
    assert not errores
    assert (m["P_int"], m["P_ext"], m["U_ext"], m["porcentaje_ext"], m["F"]) == (1, 0, 0, None, -70160)


def test_coexistencia_orientacion_y_redundancia(estudio):
    i = replace(_recursos(estudio, maximo_centimos=65000), plano=(
        "#########", "#.......#", "#.......#", "#.......#", "#########",
    ), aberturas=())
    r = preparar(i)
    pirs = [d for d in r.candidatos if d.tipo == "PIR" and d.punto == (8, 8) and d.orientacion in (45, 90)]
    assert len(pirs) == 2
    pan = _elegir(r, "PAN", (3, 3))
    sir = _elegir(r, "SIR", (8, 8))
    errores, m = evaluar(i, (pan, sir, *pirs), True)
    assert not errores
    assert m["R"] > 0 and m["S"] == m["R"] and m["X"] == 0
    assert sum(x["compartida"] for x in m["pir"].values()) == 2 * m["R"]
    assert all(x["exclusiva"] + x["compartida"] == x["individual"] for x in m["pir"].values())
    assert ("DOM03", replace(pirs[0], orientacion=3).id) in evaluar(
        i, (pan, sir, replace(pirs[0], orientacion=3)), True)[0]


def test_cpsat_exceso_exacto_con_peso_cero(estudio):
    i = replace(_recursos(estudio, ideal_centimos=36000, maximo_centimos=45000), plano=(
        "#####", "P...#", "#####",
    ), aberturas=(Abertura("P1", "puerta", "exterior", ((1, 0),), "este"),))
    i = replace(i, configuracion={**i.configuracion,
                "modelo": {**i.modelo, "pesos": {**i.modelo["pesos"], "exceso": 0}}})
    r = preparar(i)
    modelo = construir_modelo(i, r, "E1")
    s = cp_model.CpSolver()
    assert s.solve(modelo.cp) == cp_model.OPTIMAL
    assert s.value(modelo.K) == 39080
    assert s.value(modelo.E) == 3080
    assert all(s.value(var) == (s.value(modelo.n[celda]) > 0) for celda, var in modelo.cubiertas.items())


@pytest.fixture(scope="module")
def demo():
    return {presupuesto: resolver("estudio_40", 36000, presupuesto) for presupuesto in (36000, 45000, 60000)}


def test_e2e_estudio_y_resultados_sin_instalacion(demo):
    r360, r450, r600 = (demo[b] for b in (36000, 45000, 60000))
    assert [e["estado"] for e in r360["resolucion"]["etapas"]] == ["INFEASIBLE", "INFEASIBLE", None]
    assert r360["instalacion"] is r360["evaluacion"] is None
    assert r450["resolucion"]["etapas"][0]["estado"] == "INFEASIBLE"
    for r in (r450, r600):
        assert r["resolucion"]["resultado"] in {"instalacion_disponible", "inconcluyente", "infactibilidad_demostrada"}
        if r["instalacion"] is not None:
            assert r["validacion"] == {"validez": "valida", "consistencia": "consistente"}
            assert r["evaluacion"]["K"] <= r["configuracion"]["recursos"]["maximo_centimos"]
            assert r["evaluacion"]["porcentaje_int"] is None
            if r is r450:
                assert r["resolucion"]["modalidad"] == "flexible"
                assert r["evaluacion"]["exteriores_desprotegidas"]
        assert figura_v2(r).data
    assert figura_v2(r360).data


def test_frontend_streamlit():
    from streamlit.testing.v1 import AppTest
    raiz = Path(__file__).resolve().parents[1]
    interfaz = AppTest.from_file(raiz / "app.py", default_timeout=45).run()
    assert not interfaz.exception
    interfaz.button[0].click().run()
    assert not interfaz.exception
    assert any(elemento.label == "Coste verificado" for elemento in interfaz.metric)
    assert interfaz.get("plotly_chart") and interfaz.get("download_button")
    interfaz.radio[0].set_value("Archivo ilustrativo").run()
    assert not interfaz.exception
    assert any("ilustrativos" in aviso.value for aviso in interfaz.info)


def test_discrepancia_impide_publicar(monkeypatch, estudio):
    import sensores.resolver as backend
    i = replace(estudio, configuracion={**estudio.configuracion, "aberturas": []},
                plano=("#####", "#...#", "#...#", "#####"), aberturas=())
    monkeypatch.setattr(backend, "_contrastar", lambda *_: ["n", "F"])
    r = backend.resolver_instancia(i)
    assert r["resolucion"]["etapas"][0]["estado"] == "OPTIMAL"
    assert r["resolucion"]["etapas"][0]["consistencia"] == "inconsistente"
    assert r["resolucion"]["resultado"] == "error_interno"
    assert r["instalacion"] is r["evaluacion"] is None
