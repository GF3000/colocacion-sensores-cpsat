"""Regresión de garantías publicadas, contrato y mensajes D11–D13."""
from copy import deepcopy
from dataclasses import replace
from pathlib import Path

import pytest
from jsonschema import ValidationError

from sensores import resolver as backend
from sensores.contrato import ResultadoInvalido, validar_resultado
from sensores.evaluacion import evaluar
from sensores.instancia import Abertura, Dispositivo


@pytest.fixture
def escenario_minimo(estudio):
    aberturas = tuple(Abertura(f"P{r}", "puerta", "exterior", ((r, 0),), "este") for r in (1, 2))
    plano = ("#####", "P...#", "P...#", "#####")
    config = deepcopy(estudio.configuracion)
    config["aberturas"] = [{"id": a.id, "tipo": a.tipo, "clase": a.clase, "lado": a.lado,
                            "celdas": [list(c) for c in a.celdas]} for a in aberturas]
    config["recursos"].update(ideal_centimos=36000, maximo_centimos=45000)
    return replace(estudio, configuracion=config, plano=plano, aberturas=aberturas)


@pytest.fixture
def estricto(escenario_minimo):
    valor = backend.resolver_instancia(escenario_minimo)
    assert valor["resolucion"]["garantias"]["optimo_estricto"]
    return valor


def _instalacion_controlada(instancia, completa):
    magn = tuple(Dispositivo("MAG", a.punto, abertura=a.id, soportes=a.celdas)
                 for a in instancia.aberturas[:2 if completa else 1])
    dispositivos = (Dispositivo("PAN", (3, 3)), Dispositivo("SIR", (3, 2), soportes=((0, 1),)), *magn)
    errores, valores = evaluar(instancia, dispositivos, False)
    assert not errores
    return dispositivos, valores


def _inyectar(monkeypatch, caso):
    def etapa(instancia, relaciones, registro, limite, u_fijado=None, pista=()):
        nombre = registro["etapa"]
        registro["motivo_no_ejecutada"] = None
        if nombre == "E1":
            registro["estado"] = "UNKNOWN" if caso == "inconcluyente" else "INFEASIBLE"
            return None, False
        if nombre == "E2":
            if caso == "infactible":
                registro["estado"] = "INFEASIBLE"
                return None, False
            dispositivos, valores = _instalacion_controlada(instancia, caso == "contradiccion_e1_e2")
            registro.update(estado="OPTIMAL", validez="valida", consistencia="consistente",
                            incumbente={k: valores[k] for k in ("F", "U_ext")}, valor=valores["U_ext"])
            return (dispositivos, valores), False
        if caso == "aislado":
            backend._error_etapa(registro, "ERROR_PISTA_E3", "Pista de E3 fallida", alcance="aislado")
            return None, False
        if caso == "agotado":
            registro.update(estado="UNKNOWN")
            return None, False
        if caso == "contradiccion_e3":
            registro.update(estado="INFEASIBLE")
            return None, False
        if caso == "compartido":
            registro.update(estado="OPTIMAL", validez="valida", consistencia="inconsistente")
            backend._error_etapa(registro, "METRICAS_INCONSISTENTES", "Inconsistencia compartida", alcance="compartido")
            return None, True
        assert False, nombre

    monkeypatch.setattr(backend, "ejecutar_etapa", etapa)


@pytest.mark.parametrize("caso,estado,publicada,prueba,etapas", [
    ("contradiccion_e1_e2", "error_interno", None, False, ["INFEASIBLE", "OPTIMAL", None]),
    ("contradiccion_e3", "error_interno", None, False, ["INFEASIBLE", "OPTIMAL", "INFEASIBLE"]),
    ("compartido", "error_interno", None, False, ["INFEASIBLE", "OPTIMAL", "OPTIMAL"]),
    ("aislado", "instalacion_disponible", "E2", True, ["INFEASIBLE", "OPTIMAL", None]),
    ("agotado", "instalacion_disponible", "E2", True, ["INFEASIBLE", "OPTIMAL", "UNKNOWN"]),
])
def test_garantias_publicas_d11(monkeypatch, escenario_minimo, caso, estado, publicada, prueba, etapas):
    _inyectar(monkeypatch, caso)
    resultado = backend.resolver_instancia(escenario_minimo)
    validar_resultado(resultado)
    r = resultado["resolucion"]
    assert [e["estado"] for e in r["etapas"]] == etapas
    assert (r["resultado"], r["publicada"], r["infactibilidad_estricta"]) == (estado, publicada, prueba)
    assert not r["infactibilidad_flexible"]
    assert r["garantias"] == {
        "factibilidad": bool(publicada), "optimo_estricto": False, "optimo_primario": bool(publicada),
        "optimo_secundario": False, "optimo_lexicografico": False,
    }
    assert bool(resultado["instalacion"]) == bool(publicada)
    if caso == "contradiccion_e1_e2":
        assert r["etapas"][2]["motivo_no_ejecutada"] == "contradiccion_e1_e2"
        assert r["etapas"][1]["incidencias"][0]["codigo"] == "CONTRADICCION_E1_E2"
    if publicada:
        assert resultado["incidencias"][0]["codigo"] == "RECUPERACION_E2"


@pytest.mark.parametrize("mutar", [
    lambda r: r.update(configuracion={}),
    lambda r: r["configuracion"].pop("costes_centimos"),
    lambda r: r["configuracion"]["recursos"].pop("inventario"),
    lambda r: r["validacion"].update(validez=None),
    lambda r: r["validacion"].update(consistencia="inconsistente"),
    lambda r: r["resolucion"]["garantias"].update(factibilidad=False),
    lambda r: r.update(procedencia="ilustrativa"),
])
def test_contrato_rechaza_mutaciones_estructurales(estricto, mutar):
    mutar(estricto)
    with pytest.raises(ValidationError):
        validar_resultado(estricto)


@pytest.mark.parametrize("mutar,mensaje", [
    (lambda r: r["instalacion"].append({**r["instalacion"][0], "u": r["instalacion"][0]["u"] + 1}), "duplicados"),
    (lambda r: r["evaluacion"]["proteccion"].update(P1="MAG:ausente"), "referencias"),
    (lambda r: r["evaluacion"]["proteccion"].update(P1=r["evaluacion"]["proteccion"]["P2"]), "referencias"),
    (lambda r: r["evaluacion"]["enlaces_rf"][0].update(pan_id="PAN:ausente"), "referencias"),
    (lambda r: r["explicacion"]["dispositivos"].update(huérfano={"rol": "falso", "coste_centimos": 0,
        "abertura": None, "enlace_rf": None, "perifericos": None, "capacidad": None, "cobertura": None}), "evidencias"),
    (lambda r: r["resolucion"].update(modalidad="flexible"), "Modalidad"),
    (lambda r: r["resolucion"]["garantias"].update(optimo_lexicografico=True), "Garantías"),
    (lambda r: r["resolucion"]["etapas"][0].update(estado="UNKNOWN"), "Incumbente"),
    (lambda r: r["resolucion"]["etapas"][0].update(alcance_fallo="aislado"), "Incidencia"),
    (lambda r: r["resolucion"]["etapas"][2].update(estado="MODEL_INVALID", motivo_no_ejecutada=None), "Modelo inválido"),
    (lambda r: r["resolucion"].update(infactibilidad_estricta=True), "infactibilidad"),
    (lambda r: r["configuracion"].update(escenario="otro"), "escenario"),
    (lambda r: r["evaluacion"].update(F=1), "Métricas"),
])
def test_contrato_rechaza_mutaciones_semanticas(estricto, mutar, mensaje):
    mutar(estricto)
    with pytest.raises(ResultadoInvalido, match=mensaje):
        validar_resultado(estricto)


@pytest.mark.parametrize("caso,encabezado,estricta", [
    ("inconcluyente", "Inconcluyente", False),
    ("infactible", "Infactibilidad demostrada", True),
    ("contradiccion_e1_e2", "Error interno", False),
    ("contradiccion_e3", "Error interno", False),
    ("compartido", "Error interno", False),
    ("aislado", "Instalacion disponible", True),
])
def test_streamlit_estados_y_contradicciones(monkeypatch, escenario_minimo, caso, encabezado, estricta):
    from streamlit.testing.v1 import AppTest

    _inyectar(monkeypatch, caso)
    resultado = backend.resolver_instancia(escenario_minimo)
    monkeypatch.setattr(backend, "resolver", lambda *_: resultado)
    raiz = Path(__file__).resolve().parents[1]
    app = AppTest.from_file(raiz / "app.py", default_timeout=15).run()
    app.button[0].click().run()
    assert not app.exception
    assert app.subheader[0].value == encabezado
    assert any("Infactibilidad estricta demostrada" in a.value for a in app.info) is estricta
    if encabezado == "Error interno":
        assert app.error and not app.metric
        assert any("conclusiones comprometidas" in a.value for a in app.warning)
    if caso == "aislado":
        assert any(m.label == "Coste verificado" for m in app.metric)
        assert any("Máxima protección exterior" in c.value for c in app.caption)
        assert not any("Óptimo lexicográfico" in c.value for c in app.caption)


def test_contrato_rechaza_entrada_invalida_con_configuracion(monkeypatch, escenario_minimo):
    _inyectar(monkeypatch, "inconcluyente")
    resultado = backend.resolver_instancia(escenario_minimo)
    assert resultado["resolucion"]["resultado"] == "inconcluyente"
    resultado["resolucion"]["resultado"] = "entrada_invalida"
    resultado["incidencias"].append(backend._incidencia("ENTRADA_INVALIDA", "Entrada", "entrada"))
    with pytest.raises(ResultadoInvalido, match="Entrada inválida"):
        validar_resultado(resultado)
