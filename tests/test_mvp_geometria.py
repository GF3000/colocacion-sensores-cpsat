"""EXP01: geometría, relaciones y validación de la instancia."""
from dataclasses import replace
import json

import pytest

from sensores.geometria import (
    cubre, en_sector, enlace, puntos_murales, preparar, soportes_punto, termicamente_admisible, tramos_muro, visible,
)
from sensores.instancia import Abertura, Dispositivo, EntradaInvalida, cargar_instancia, centimos


def test_estudio_migrado(estudio, relaciones):
    assert (len(estudio.plano), len(estudio.plano[0])) == (10, 16)
    assert len(estudio.objetivos) == 112
    assert {a.clase for a in estudio.aberturas} == {"exterior"}
    assert {a.id: a.punto for a in estudio.aberturas} == {
        "ventana_1": (14, 2), "puerta_2": (2, 12), "ventana_soleada_3": (30, 16)
    }
    ids = {d.id for d in relaciones.candidatos}
    assert len(ids) == len(relaciones.candidatos)
    assert sum(d.tipo == "PAN" for d in relaciones.candidatos) == 111
    assert sum(d.tipo == "MAG" for d in relaciones.candidatos) == 3
    assert any(d.tipo == "SIR" and d.orientacion is None for d in relaciones.candidatos)
    puntos = puntos_murales(estudio)
    assert any(len(s) > 1 for s in puntos.values())
    assert all(soportes_punto(estudio, punto) == soportes for punto, soportes in puntos.items())
    assert all((3, 14) not in celdas for celdas in relaciones.cobertura.values())


@pytest.mark.parametrize("origen,destino,muro,esperado", [
    ((0, 0), (4, 4), (0, 1), False),
    ((0, 2), (6, 2), (0, 1), False),
    ((1, 1), (5, 1), (0, 1), False),
    ((1, 3), (5, 3), (0, 1), True),
])
def test_los_conservadora_simetrica(origen, destino, muro, esperado):
    assert visible(origen, destino, [muro]) is esperado
    assert visible(destino, origen, [muro]) is esperado


def test_los_extremo_soporte_y_superficie_opaca():
    muro = (0, 0)
    assert visible((2, 1), (5, 1), [muro], [muro])
    assert visible((5, 1), (2, 1), [muro], soporte_destino=[muro])
    assert not visible((2, 1), (0, 1), [muro], [muro])
    assert not visible((2, 1), (2, 4), [muro], [muro])
    assert not visible((5, 1), (2, 1), [muro])
    assert not visible((5, 1), (2, 1), [muro, (0, 1)], soporte_destino=[muro])


def test_sector_incluye_limites_y_cruza_cero():
    assert en_sector((0, 0), (48, 0), 0, 0.25, 12, 88.5)
    assert not en_sector((0, 0), (49, 0), 0, 0.25, 12, 88.5)
    assert en_sector((0, 0), (10, 10), 350, 0.25, 12, 88.5)
    assert not en_sector((0, 0), (10, 10), 0, 0.25, 12, 88.5)
    import math
    angulo = math.radians(44.25)
    assert en_sector((0, 0), (math.cos(angulo), -math.sin(angulo)), 0, 1, 12, 88.5)


def test_termica_y_oclusiones(estudio):
    pir = Dispositivo("PIR", (1, 1), 0)
    vista = replace(estudio, plano=(".R",), aberturas=())
    assert not termicamente_admisible(vista, pir)
    assert termicamente_admisible(vista, replace(pir, orientacion=180))
    assert not termicamente_admisible(vista, replace(pir, punto=(3, 1)))
    ocluida = replace(vista, plano=(".#R",))
    assert termicamente_admisible(ocluida, pir)
    assert not cubre(ocluida, pir, (0, 2))
    soleada = replace(vista, plano=(".S",), aberturas=(Abertura("S", "ventana_soleada", "exterior", ((0, 1),), "oeste"),))
    assert not termicamente_admisible(soleada, pir)


@pytest.mark.parametrize("origen,destino,muros,esperado", [
    ((-1, 1), (5, 1), {(0, 0), (0, 1)}, 1),
    ((-1, 1), (7, 1), {(0, 0), (0, 2)}, 2),
    ((-1, 2), (5, 2), {(0, 0), (0, 1)}, 0),
    ((-1, 2), (5, 2), {(0, 0), (0, 1), (1, 0), (1, 1)}, 1),
    ((-1, -1), (5, 5), {(0, 0), (1, 1)}, 2),
    ((0, 4), (4, 0), {(0, 0)}, 0),
])
def test_rf_penetracion_union(origen, destino, muros, esperado):
    assert tramos_muro(origen, destino, muros) == tramos_muro(destino, origen, muros) == esperado


def test_rf_limites_y_panel_alternativo(estudio):
    i = replace(estudio, plano=("." * 33,))
    pan = Dispositivo("PAN", (1, 1))
    pir = Dispositivo("PIR", (5, 1), 0)
    assert enlace(i, pan, pir)["compatible"]
    assert enlace(i, pan, replace(pir, punto=(61, 1)))["compatible"]
    assert not enlace(i, pan, replace(pir, punto=(62, 1)))["compatible"]
    assert not enlace(i, pan, replace(pir, punto=(4.96, 1)))["compatible"]
    assert enlace(i, replace(pan, punto=(9, 1)), pir)["compatible"]


@pytest.mark.parametrize("valor,esperado", [("70.90", 7090), (35, 3500), ("0.01", 1)])
def test_centimos_exactos(valor, esperado):
    assert centimos(valor) == esperado


@pytest.mark.parametrize("valor", ["0.001", "0", "NaN", "Infinity", "35.000000000000000000000000000001"])
def test_centimos_invalidos(valor):
    with pytest.raises(ValueError):
        centimos(valor)


@pytest.mark.parametrize("modificar", [
    lambda d: d["aberturas"][0].pop("clase"),
    lambda d: d["aberturas"][0].update(lado="norte"),
    lambda d: d["recursos"]["inventario"].update(PAN=-1),
    lambda d: d["recursos"]["inventario"].update(PIR=0.5),
    lambda d: d["recursos"]["inventario"].update(CAM=1),
    lambda d: d["recursos"].update(ideal_centimos=45001),
    lambda d: d["recursos"].update(maximo_centimos=10**100),
    lambda d: d["modelo"].update(rf_m=float("inf")),
    lambda d: d["modelo"]["pesos"].update(cobertura=10**30),
])
def test_entrada_invalida(tmp_path, estudio, modificar):
    datos = json.loads(json.dumps(estudio.configuracion))
    modificar(datos)
    ruta = tmp_path / "instancia.json"
    ruta.write_text(json.dumps(datos), encoding="utf-8")
    with pytest.raises(EntradaInvalida):
        cargar_instancia(ruta=ruta)


def test_plano_irregular(tmp_path, estudio):
    datos = json.loads(json.dumps(estudio.configuracion))
    plano = tmp_path / "plano.txt"
    plano.write_text("##\n#\n", encoding="utf-8")
    datos["plano"] = str(plano)
    ruta = tmp_path / "instancia.json"
    ruta.write_text(json.dumps(datos), encoding="utf-8")
    with pytest.raises(EntradaInvalida, match="rectangular"):
        cargar_instancia(ruta=ruta)



def test_candidatos_completos_en_habitacion_de_una_celda(estudio):
    i = replace(estudio, plano=("###", "#.#", "###"), aberturas=())
    r = preparar(i)
    esperados = {
        (2, 2): {0, 270, 315}, (3, 2): {0, 180, 225, 270, 315}, (4, 2): {180, 225, 270},
        (2, 3): {0, 45, 90, 270, 315},                           (4, 3): {90, 135, 180, 225, 270},
        (2, 4): {0, 45, 90}, (3, 4): {0, 45, 90, 135, 180},     (4, 4): {90, 135, 180},
    }
    assert {d.punto for d in r.candidatos if d.tipo == "PAN"} == {(3, 3)}
    assert {d.punto for d in r.candidatos if d.tipo == "SIR"} == set(esperados)
    assert {(d.punto, d.orientacion) for d in r.candidatos if d.tipo == "PIR"} == {
        (p, angulo) for p, orientaciones in esperados.items() for angulo in orientaciones
    }
    assert puntos_murales(i)[(2, 2)] == ((0, 1), (1, 0))


def test_los_soportes_multiples_y_esquina_sin_permiso():
    origen, destino = (2, 2), (3, 3)
    soportes = ((0, 1), (1, 0))
    assert visible(origen, destino, soportes, soporte_origen=soportes)
    assert visible(destino, origen, soportes, soporte_destino=soportes)
    opacas = (*soportes, (0, 0))
    assert not visible(origen, destino, opacas, soporte_origen=soportes)
    assert not visible(destino, origen, opacas, soporte_destino=soportes)
    esquina_intermedia = (0, 1)
    assert not visible((1, 1), (3, 3), [esquina_intermedia], soporte_origen=[esquina_intermedia])
    assert not visible((3, 3), (1, 1), [esquina_intermedia], soporte_destino=[esquina_intermedia])
