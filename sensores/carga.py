"""Carga y validación de los datos de entrada (catálogo, restricciones, planos) y del contrato solucion.json.

Ningún valor numérico del problema se escribe en el código: todo sale de datos/ y planos/.
"""
from __future__ import annotations

import json
import math
from functools import lru_cache
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

RAIZ = Path(__file__).resolve().parents[1]
DATOS = RAIZ / "datos"

TIPOS_ACCESO = {"puerta", "ventana", "ventana_soleada"}


def _leer_json(ruta: Path) -> dict:
    with open(ruta, encoding="utf-8") as f:
        return json.load(f)


def validar(datos: dict, esquema: str) -> None:
    """Lanza jsonschema.ValidationError si `datos` no cumple datos/<esquema>."""
    schema = _leer_json(DATOS / esquema)
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(datos)


@lru_cache
def cargar_catalogo(nombre: str = "catalogo_ajax.json") -> dict:
    datos = _leer_json(DATOS / nombre)
    validar(datos, "catalogo.schema.json")
    return datos


@lru_cache
def cargar_restricciones(nombre: str = "restricciones.json") -> dict:
    datos = _leer_json(DATOS / nombre)
    validar(datos, "restricciones.schema.json")
    return datos


def dispositivos_por_id(catalogo: dict | None = None) -> dict[str, dict]:
    catalogo = catalogo or cargar_catalogo()
    return {d["id"]: d for d in catalogo["dispositivos"]}


def escenario(id_escenario: str, restricciones: dict | None = None) -> dict:
    restricciones = restricciones or cargar_restricciones()
    for e in restricciones["escenarios"]:
        if e["id"] == id_escenario:
            return e
    raise KeyError(f"Escenario desconocido: {id_escenario}")


def cargar_plano(ruta: str | Path, restricciones: dict | None = None) -> list[list[str]]:
    """Devuelve el plano como matriz [fila][columna] de tipos de celda ('muro', 'libre', 'puerta', ...)."""
    restricciones = restricciones or cargar_restricciones()
    codigos = restricciones["codigos_celda"]
    ruta = Path(ruta)
    if not ruta.is_absolute():
        ruta = RAIZ / ruta
    filas = [linea.rstrip("\n") for linea in open(ruta, encoding="utf-8") if linea.strip()]
    ancho = len(filas[0])
    plano = []
    for i, linea in enumerate(filas):
        if len(linea) != ancho:
            raise ValueError(f"{ruta.name}: la fila {i} mide {len(linea)} y la primera {ancho}")
        try:
            plano.append([codigos[c] for c in linea])
        except KeyError as e:
            raise ValueError(f"{ruta.name}: símbolo desconocido {e} en la fila {i}") from None
    return plano


def metros_a_celdas(metros: float, restricciones: dict | None = None) -> int:
    """Convierte una distancia en metros a celdas (redondeo hacia abajo, criterio conservador)."""
    restricciones = restricciones or cargar_restricciones()
    return math.floor(metros / restricciones["discretizacion"]["tamano_celda_m"] + 1e-9)


def accesos(plano: list[list[str]]) -> list[dict]:
    """Agrupa las celdas de puerta/ventana en accesos (componentes conexas en 4-vecindad del mismo tipo)."""
    vistos: set[tuple[int, int]] = set()
    resultado = []
    for f, fila in enumerate(plano):
        for c, tipo in enumerate(fila):
            if tipo not in TIPOS_ACCESO or (f, c) in vistos:
                continue
            pila, celdas = [(f, c)], []
            vistos.add((f, c))
            while pila:
                a, b = pila.pop()
                celdas.append({"fila": a, "columna": b})
                for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    na, nb = a + da, b + db
                    if 0 <= na < len(plano) and 0 <= nb < len(plano[0]) and (na, nb) not in vistos and plano[na][nb] == tipo:
                        vistos.add((na, nb))
                        pila.append((na, nb))
            celdas.sort(key=lambda x: (x["fila"], x["columna"]))
            resultado.append({"id": f"{tipo}_{len(resultado) + 1}", "tipo": tipo, "celdas": celdas})
    return resultado


def cargar_solucion(ruta: str | Path) -> dict:
    datos = _leer_json(Path(ruta))
    validar(datos, "solucion.schema.json")
    return datos
