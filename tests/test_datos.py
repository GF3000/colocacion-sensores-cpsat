"""Comprueba que los datos y el contrato son coherentes. Ejecutar con: pytest"""
import json

import pytest

from sensores import carga


def test_catalogo_y_restricciones_validos():
    carga.cargar_catalogo()
    carga.cargar_restricciones()


def test_inventario_usa_ids_del_catalogo():
    ids = set(carga.dispositivos_por_id())
    for e in carga.cargar_restricciones()["escenarios"]:
        assert set(e["inventario_max"]) <= ids, e["id"]


@pytest.mark.parametrize("esc", [e for e in carga.cargar_restricciones()["escenarios"] if e["plano"]], ids=lambda e: e["id"])
def test_plano_cuadra_con_el_escenario(esc):
    plano = carga.cargar_plano(esc["plano"])
    ancho, alto = esc["grid_celdas"]
    assert (len(plano[0]), len(plano)) == (ancho, alto)


def test_accesos_del_estudio():
    plano = carga.cargar_plano(carga.escenario("estudio_40")["plano"])
    tipos = sorted(a["tipo"] for a in carga.accesos(plano))
    assert tipos == ["puerta", "ventana", "ventana_soleada"]


def test_metros_a_celdas():
    assert carga.metros_a_celdas(12) == 24
    assert carga.metros_a_celdas(8.9) == 17


def test_ejemplo_cumple_el_contrato():
    sol = carga.cargar_solucion(carga.RAIZ / "soluciones" / "ejemplo_estudio_40.json")
    plano = carga.cargar_plano(sol["plano"])
    assert len(sol["cobertura"]) == len(plano) and len(sol["cobertura"][0]) == len(plano[0])
