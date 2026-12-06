"""Backend SIMULADO: misma interfaz que tendrá el backend real, pero devuelve soluciones fijas de soluciones/.

Sirve para que el frontend trabaje sin modelo. Cuando el backend real esté listo, app.py cambia
`BACKEND = "simulado"` por `"real"` y nada más debería cambiar.

Interfaz (la que deben cumplir también sensores.resolver / sensores.voraz / sensores.experimentos):
  escenarios()                                  -> lista de ids de escenario disponibles
  resolver(escenario, presupuesto_eur, metodo)  -> dict que cumple datos/solucion.schema.json
  pareto(escenario)                             -> lista de dicts con las columnas de soluciones/pareto_<escenario>.csv

Para regenerar los ficheros de ejemplo: python scripts/generar_ejemplo.py
"""
from __future__ import annotations

import copy
import csv
import json
from functools import lru_cache

from sensores import carga

SOLUCIONES = carga.RAIZ / "soluciones"
METODOS = ("cpsat", "voraz")


@lru_cache
def _ejemplos() -> tuple[dict, ...]:
    sols = []
    for ruta in sorted(SOLUCIONES.glob("ejemplo_*.json")):
        with open(ruta, encoding="utf-8") as f:
            sol = json.load(f)
        carga.validar(sol, "solucion.schema.json")
        sols.append(sol)
    return tuple(sols)


def escenarios() -> list[str]:
    return sorted({s["escenario"] for s in _ejemplos()})


def resolver(escenario: str, presupuesto_eur: float | None = None, metodo: str = "cpsat") -> dict:
    """Devuelve la solución de ejemplo con el mayor presupuesto que no supere `presupuesto_eur`
    (o la de menor presupuesto si ninguna cabe). Con `presupuesto_eur=None` usa el del escenario.

    La solución se devuelve tal cual se generó (sus `parametros` dicen con qué presupuesto se calculó)
    y con `ilustrativo: true`. Devuelve siempre una copia: el llamante puede modificarla.
    """
    if metodo not in METODOS:
        raise ValueError(f"Método desconocido: {metodo}. Usa uno de {METODOS}")
    candidatas = [s for s in _ejemplos() if s["escenario"] == escenario and s["metodo"] == metodo]
    if not candidatas:
        raise LookupError(f"No hay solución simulada para escenario={escenario!r}, metodo={metodo!r}. "
                          f"Escenarios disponibles: {escenarios()}")
    if presupuesto_eur is None:
        presupuesto_eur = carga.escenario(escenario)["presupuesto_eur"]
    caben = [s for s in candidatas if s["parametros"]["presupuesto_eur"] <= presupuesto_eur]
    if caben:
        elegida = max(caben, key=lambda s: s["parametros"]["presupuesto_eur"])
    else:
        elegida = min(candidatas, key=lambda s: s["parametros"]["presupuesto_eur"])
    return copy.deepcopy(elegida)


def pareto(escenario: str) -> list[dict]:
    """Puntos del barrido de presupuesto (columnas: escenario, metodo, presupuesto_eur, coste_eur,
    cobertura_pct, accesos_protegidos, objetivo, tiempo_s, ilustrativo)."""
    ruta = SOLUCIONES / f"pareto_{escenario}.csv"
    if not ruta.exists():
        raise LookupError(f"No hay barrido simulado para {escenario!r}")
    numericas = {"presupuesto_eur", "coste_eur", "cobertura_pct", "objetivo", "tiempo_s"}
    with open(ruta, encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    for fila in filas:
        for k in numericas:
            fila[k] = float(fila[k])
        fila["accesos_protegidos"] = int(fila["accesos_protegidos"])
        fila["ilustrativo"] = fila["ilustrativo"] == "True"
    return filas


def ejemplos_ilustrativos(escenario, metodo):
    """Expone solo artefactos declarados ilustrativos para su vista de archivo."""
    return [copy.deepcopy(s) for s in _ejemplos()
            if s["escenario"] == escenario and s["metodo"] == metodo and s.get("ilustrativo") is True]
