"""Ramas del protocolo D11 sin depender del comportamiento temporal de CP-SAT."""
from time import monotonic

import pytest

from sensores import resolver as backend


@pytest.mark.parametrize("eventos,publicada,global_,prueba_flexible", [
    ([("OPTIMAL", (0, 10))], "E1", "inconcluyente", False),
    ([("FEASIBLE", (0, 10))], "E1", "inconcluyente", False),
    ([("UNKNOWN", None)], None, "inconcluyente", False),
    ([("MODEL_INVALID", None)], None, "inconcluyente", False),
    ([("OPTIMAL", "compartido")], None, "inconcluyente", False),
    ([("INFEASIBLE", None), ("INFEASIBLE", None)], None, "infactibilidad_demostrada", True),
    ([("INFEASIBLE", None), ("UNKNOWN", None)], None, "inconcluyente", False),
    ([("INFEASIBLE", None), ("MODEL_INVALID", None)], None, "inconcluyente", False),
    ([("INFEASIBLE", None), ("FEASIBLE", (1, -6))], "E2", "inconcluyente", False),
    ([("INFEASIBLE", None), ("OPTIMAL", (0, -6))], None, "inconcluyente", False),
    ([("INFEASIBLE", None), ("FEASIBLE", (0, -6))], None, "inconcluyente", False),
    ([("INFEASIBLE", None), ("OPTIMAL", (1, -6)), ("OPTIMAL", (1, -4))], "E3", "inconcluyente", False),
    ([("INFEASIBLE", None), ("OPTIMAL", (1, -6)), ("OPTIMAL", (1, -6))], "E3", "inconcluyente", False),
    ([("INFEASIBLE", None), ("OPTIMAL", (1, -6)), ("FEASIBLE", (1, -4))], "E3", "inconcluyente", False),
    ([("INFEASIBLE", None), ("OPTIMAL", (1, -6)), ("FEASIBLE", (1, -6))], "E2", "inconcluyente", False),
    ([("INFEASIBLE", None), ("OPTIMAL", (1, -6)), ("FEASIBLE", (1, -9))], "E2", "inconcluyente", False),
    ([("INFEASIBLE", None), ("OPTIMAL", (1, -6)), ("OPTIMAL", (1, -9))], None, "inconcluyente", False),
    ([("INFEASIBLE", None), ("OPTIMAL", (1, -6)), ("INFEASIBLE", None)], None, "inconcluyente", False),
    ([("INFEASIBLE", None), ("OPTIMAL", (1, -6)), ("UNKNOWN", None)], "E2", "inconcluyente", False),
    ([("INFEASIBLE", None), ("OPTIMAL", (1, -6)), ("MODEL_INVALID", None)], None, "inconcluyente", False),
    ([("INFEASIBLE", None), ("OPTIMAL", (1, -6)), (None, None)], "E2", "inconcluyente", False),
    ([("INFEASIBLE", None), ("OPTIMAL", (1, -6)), ("FEASIBLE", "compartido")], None, "inconcluyente", False),
])
def test_ramas_d11(monkeypatch, eventos, publicada, global_, prueba_flexible):
    resultados = iter(eventos)
    limite_global = monotonic() + 10
    invocadas = []

    def etapa(instancia, relaciones, registro, limite, u_fijado=None, pista=()):
        nombre = registro["etapa"]
        invocadas.append(nombre)
        assert limite == limite_global
        if nombre == "E3":
            assert u_fijado == 1 and pista == ("incumbente",)
        estado, valores = next(resultados)
        registro["estado"] = estado
        if valores == "compartido" or estado == "MODEL_INVALID":
            return None, True
        if valores is None:
            return None, False
        return (("incumbente",), {"U_ext": valores[0], "F": valores[1]}), False

    monkeypatch.setattr(backend, "ejecutar_etapa", etapa)
    resultado = backend._respuesta("prueba")
    elegida, candidato = backend._protocolo(object(), object(), resultado, limite_global)
    assert elegida == publicada
    assert len(invocadas) == len(eventos)
    assert bool(candidato) == (elegida is not None)
    assert resultado["resolucion"]["infactibilidad_flexible"] is prueba_flexible
    assert resultado["resolucion"]["resultado"] == global_


def test_no_inicia_etapa_sin_tiempo():
    registro = backend._etapa("E3")
    assert backend.ejecutar_etapa(None, None, registro, monotonic() - 1) == (None, False)
    assert registro["estado"] is None
    assert registro["motivo_no_ejecutada"] == "tiempo_agotado"


def test_rechaza_cotas_de_sentido_o_precision_incompatible():
    registro = backend._etapa("E1")
    registro["valor"] = -100
    backend._cota(registro, -101)
    assert registro["cota"] is None
    backend._cota(registro, float("inf"))
    assert registro["cota"] is None
    backend._cota(registro, 2**53)
    assert registro["cota"] is None
    backend._cota(registro, -90)
    assert registro["gap_abs"] == 10 and registro["gap_pct"] == 10


def test_entrada_invalida_se_publica_sin_instalacion():
    r = backend.resolver("estudio_40", 60000, 45000)
    assert r["resolucion"]["resultado"] == "entrada_invalida"
    assert r["instalacion"] is r["evaluacion"] is None
    assert all(e["estado"] is None for e in r["resolucion"]["etapas"])



@pytest.mark.parametrize("validacion,pista,codigo,alcance,comprometido", [
    ("Restricción inválida", (), "MODELO_INVALIDO", "indeterminado", True),
    ("", ("reserva",), "ERROR_PISTA_E3", "aislado", False),
])
def test_ejecutar_etapa_distingue_modelo_y_pista(monkeypatch, validacion, pista, codigo, alcance, comprometido):
    from types import SimpleNamespace

    class ModeloSimulado:
        def validate(self):
            return validacion

        def add_hint(self, variable, valor):
            raise RuntimeError("pista no aceptada")

    modelo = SimpleNamespace(cp=ModeloSimulado(), x={"reserva": object()})
    monkeypatch.setattr(backend, "construir_modelo", lambda *_: modelo)
    registro = backend._etapa("E3")
    pista = tuple(SimpleNamespace(id=id_) for id_ in pista)
    assert backend.ejecutar_etapa(None, None, registro, monotonic() + 10, 1, pista) == (None, comprometido)
    assert registro["estado"] is None
    assert registro["alcance_fallo"] == alcance
    assert registro["incidencias"][0]["codigo"] == codigo
