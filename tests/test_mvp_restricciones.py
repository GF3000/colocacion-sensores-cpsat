"""Restricciones CP-SAT aisladas y contraste de valores con el evaluador."""
from copy import deepcopy
from dataclasses import replace

import pytest
from ortools.sat.python import cp_model

from sensores.evaluacion import evaluar
from sensores.geometria import Relaciones, enlace, preparar
from sensores.instancia import Abertura
from sensores.modelo import construir_modelo
from sensores.resolver import _contrastar


def _instancia(estudio, plano, aberturas=(), maximo=45000, inventario=None, capacidad=100):
    config = deepcopy(estudio.configuracion)
    config["recursos"].update(ideal_centimos=36000, maximo_centimos=maximo)
    config["recursos"]["inventario"].update(inventario or {})
    return replace(estudio, configuracion=config, plano=plano, aberturas=aberturas, capacidad_pan=capacidad)


def _dos_puertas(estudio, **kwargs):
    aberturas = tuple(Abertura(f"P{r}", "puerta", "exterior", ((r, 0),), "este") for r in (1, 2))
    return _instancia(estudio, ("#####", "P...#", "P...#", "#####"), aberturas, **kwargs)


def _solver(modelo):
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = 42
    assert not modelo.cp.validate()
    estado = solver.solve(modelo.cp)
    return solver, estado


@pytest.mark.parametrize("inventario,capacidad,maximo,estado", [
    (2, 3, 42580, cp_model.OPTIMAL),
    (1, 3, 42580, cp_model.INFEASIBLE),
    (2, 2, 42580, cp_model.INFEASIBLE),
    (2, 3, 42579, cp_model.INFEASIBLE),
])
def test_limites_duros_en_cpsat(estudio, inventario, capacidad, maximo, estado):
    i = _dos_puertas(estudio, maximo=maximo, capacidad=capacidad, inventario={"MAG": inventario})
    r = preparar(i)
    modelo = construir_modelo(i, r, "E1")
    solver, obtenido = _solver(modelo)
    assert obtenido == estado
    if estado == cp_model.OPTIMAL:
        assert solver.value(modelo.K) == 42580
        assert solver.value(modelo.U_ext) == 0
        assert sum(solver.value(modelo.x[d.id]) for d in r.candidatos if d.tipo == "MAG") == 2


@pytest.mark.parametrize("tipos", [("PAN",), ("SIR",), ("MAG", "PIR")])
def test_infraestructura_obligatoria_incluso_en_flexible(estudio, tipos):
    i = _dos_puertas(estudio)
    r = preparar(i)
    modelo = construir_modelo(i, r, "E2")
    assert _solver(modelo)[1] == cp_model.OPTIMAL
    modelo.cp.add(sum(modelo.x[d.id] for d in r.candidatos if d.tipo in tipos) == 0)
    assert _solver(modelo)[1] == cp_model.INFEASIBLE


def test_solo_flexible_admite_exterior_sin_proteger(estudio):
    i = _dos_puertas(estudio)
    r = preparar(i)
    for etapa, esperado in (("E1", cp_model.INFEASIBLE), ("E2", cp_model.OPTIMAL)):
        modelo = construir_modelo(i, r, etapa)
        modelo.cp.add(modelo.proteccion["P1"] == 0)
        solver, estado = _solver(modelo)
        assert estado == esperado
        if etapa == "E2":
            assert solver.value(modelo.U_ext) == 1
            assert solver.value(modelo.proteccion["P2"]) == 1


def test_cpsat_elige_panel_alternativo_por_compatibilidad_rf(estudio):
    i = _instancia(estudio, ("########", "#......#", "#......#", "########"))
    r = preparar(i)
    cercano = next(d for d in r.candidatos if (d.tipo, d.punto) == ("PAN", (3, 3)))
    alternativo = next(d for d in r.candidatos if (d.tipo, d.punto) == ("PAN", (9, 3)))
    pir = next(d for d in r.candidatos if (d.tipo, d.punto, d.orientacion) == ("PIR", (3, 2), 270))
    sir = next(d for d in r.candidatos if (d.tipo, d.punto) == ("SIR", (7, 2)))
    assert not enlace(i, cercano, pir)["compatible"]
    assert enlace(i, alternativo, pir)["compatible"]
    subconjunto = Relaciones(
        (cercano, alternativo, pir, sir), {pir.id: r.cobertura[pir.id]},
        {d.id: tuple(p.id for p in (cercano, alternativo) if p.id in r.paneles[d.id]) for d in (pir, sir)},
        0,
    )
    modelo = construir_modelo(i, subconjunto, "E1")
    solver, estado = _solver(modelo)
    assert estado == cp_model.OPTIMAL and solver.value(modelo.x[alternativo.id])
    assert not solver.value(modelo.x[cercano.id])
    modelo.cp.add(modelo.x[cercano.id] == 1)
    assert _solver(modelo)[1] == cp_model.INFEASIBLE


def test_cobertura_triple_registra_r_s_y_x(estudio):
    i = _instancia(estudio, ("#########", "#.......#", "#.......#", "#.......#", "#########"),
                   maximo=65000, inventario={"PIR": 3})
    r = preparar(i)
    pirs = tuple(d for d in r.candidatos if d.tipo == "PIR" and d.punto in ((6, 8), (8, 8), (10, 8))
                 and d.orientacion == 90)
    pan = next(d for d in r.candidatos if (d.tipo, d.punto) == ("PAN", (3, 3)))
    sir = next(d for d in r.candidatos if (d.tipo, d.punto) == ("SIR", (8, 8)))
    errores, m = evaluar(i, (pan, sir, *pirs), True)
    assert not errores and len(pirs) == 3
    # Los centros de la primera fila interior tienen distancia vertical de cinco cuartos.
    # Cada sector alcanza las dos columnas a cada lado de su eje en esa fila.
    assert m["n"][1][1:8] == [1, 2, 3, 3, 2, 1, 0]
    assert m["n"][2][1:8] == [0, 1, 2, 2, 1, 0, 0]
    assert (m["C"], m["R"], m["S"], m["X"]) == (10, 6, 8, 2)


@pytest.fixture
def contraste_real(estudio):
    i = _dos_puertas(estudio)
    r = preparar(i)
    modelo = construir_modelo(i, r, "E1")
    falsa = modelo.cp.new_bool_var("c_corrupta")
    modelo.cp.add(falsa == 1)
    solver, estado = _solver(modelo)
    assert estado == cp_model.OPTIMAL
    elegidos = tuple(d for d in r.candidatos if solver.value(modelo.x[d.id]))
    errores, m = evaluar(i, elegidos, True)
    assert not errores and _contrastar(solver, modelo, m) == []
    return solver, modelo, m, falsa


@pytest.mark.parametrize("campo", ["K", "E", "U_ext", "F", "n", "c", "proteccion"])
def test_contraste_detecta_cada_valor_incoherente(contraste_real, campo):
    solver, modelo, evaluacion, falsa = contraste_real
    m = deepcopy(evaluacion)
    if campo == "proteccion":
        m["proteccion"]["P1"] = None
    elif campo == "c":
        celda = next(celda for celda, var in modelo.cubiertas.items() if not solver.value(var))
        modelo = replace(modelo, cubiertas={**modelo.cubiertas, celda: falsa})
    elif campo == "n":
        fila, columna = next(iter(modelo.n))
        m["n"][fila][columna] = 1
    else:
        m[campo] += 1
    assert campo in _contrastar(solver, modelo, m)
