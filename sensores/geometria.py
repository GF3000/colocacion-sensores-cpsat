"""Primitivas de montaje, visibilidad cerrada y RF del MVP."""
from collections import defaultdict
from dataclasses import dataclass
import math

from sensores.instancia import Celda, Dispositivo, Instancia, Punto

EPS = 1e-9
DIRECCIONES = ((1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1))


def centro(celda: Celda) -> Punto:
    fila, columna = celda
    return 2 * columna + 1, 2 * fila + 1


def puntos_murales(instancia: Instancia):
    soportes = defaultdict(set)
    for (r, c), tipo in instancia.celdas.items():
        if tipo != ".":
            continue
        u, v = centro((r, c))
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            muro = r + dr, c + dc
            if muro in instancia.muros:
                for paso in (-1, 0, 1):
                    soportes[u + dc + paso * dr, v + dr + paso * dc].add(muro)
    return {punto: tuple(sorted(muros)) for punto, muros in sorted(soportes.items())}


def _celdas_incidentes(u, v):
    def indices(eje):
        mitad = eje / 2
        borde = round(mitad)
        if abs(mitad - borde) <= EPS:
            return borde - 1, borde
        return (math.floor(mitad),)
    return ((r, c) for r in indices(v) for c in indices(u))


def _interior_muro(muros, u, v):
    return all(celda in muros for celda in _celdas_incidentes(u, v))


def _normales_murales(instancia, punto, muro):
    r, c = muro
    x, y = centro(muro)
    du, dv = punto[0] - x, punto[1] - y
    if abs(du) <= 1 and abs(dv) <= 1:
        for nx, ny in DIRECCIONES[::2]:
            if du * nx + dv * ny == 1 and instancia.celdas.get((r + ny, c + nx)) == ".":
                yield nx, ny


def soportes_punto(instancia, punto):
    return tuple(sorted(
        muro for muro in _celdas_incidentes(*punto)
        if muro in instancia.muros and any(_normales_murales(instancia, punto, muro))
    ))


def orientacion_admisible(instancia, punto, angulo, soportes):
    if angulo not in instancia.modelo["orientaciones_deg"]:
        return False
    du, dv = DIRECCIONES[angulo // 45]
    u, v = punto
    normal_valida = any(nx * du + ny * dv >= 0 for muro in soportes
                       for nx, ny in _normales_murales(instancia, punto, muro))
    return normal_valida and not _interior_muro(instancia.muros, u + du / 2, v + dv / 2)


def _contacto(origen, destino, celda):
    r, c = celda
    entrada, salida = 0.0, 1.0
    for a, b, minimo in zip(origen, destino, (2 * c, 2 * r)):
        maximo = minimo + 2
        if a == b:
            if not minimo <= a <= maximo:
                return None
        else:
            t1, t2 = (minimo - a) / (b - a), (maximo - a) / (b - a)
            entrada, salida = max(entrada, min(t1, t2)), min(salida, max(t1, t2))
            if entrada > salida:
                return None
    return entrada, salida


def visible(origen, destino, opacas, soporte_origen=(), soporte_destino=()):
    """Los contactos intermedios bloquean, incluso con bordes y esquinas."""
    for celda in opacas:
        contacto = _contacto(origen, destino, celda)
        if contacto is None:
            continue
        if contacto == (0, 0) and celda in soporte_origen:
            continue
        if contacto == (1, 1) and celda in soporte_destino:
            continue
        return False
    return True


def en_sector(origen, destino, angulo, unidad_m, alcance, apertura):
    dx, dy = destino[0] - origen[0], origen[1] - destino[1]
    if math.hypot(dx, dy) * unidad_m > alcance + EPS:
        return False
    if dx == dy == 0:
        return True
    diferencia = (math.degrees(math.atan2(dy, dx)) - angulo + 180) % 360 - 180
    return abs(diferencia) <= apertura / 2 + EPS


def fuentes(instancia):
    for celda, tipo in instancia.celdas.items():
        if tipo == "R":
            yield centro(celda), ()
    for abertura in instancia.aberturas:
        if abertura.tipo == "ventana_soleada":
            yield abertura.punto, abertura.celdas


def _sector(instancia, pir, punto):
    return en_sector(pir.punto, punto, pir.orientacion, instancia.modelo["unidad_m"],
                     instancia.alcance_pir, instancia.apertura_pir)


def termicamente_admisible(instancia, pir):
    return not any(
        pir.punto == punto or (
            _sector(instancia, pir, punto)
            and visible(pir.punto, punto, instancia.opacas, pir.soportes, superficie)
        ) for punto, superficie in fuentes(instancia)
    )


def cubre(instancia, pir, celda):
    punto = centro(celda)
    return _sector(instancia, pir, punto) and visible(pir.punto, punto, instancia.opacas, pir.soportes)


def tramos_muro(origen, destino, muros):
    """Cuenta intervalos de longitud positiva en el interior de la unión."""
    if origen == destino:
        return 0
    cortes = {0.0, 1.0}
    for a, b in zip(origen, destino):
        inferior, superior = sorted((a, b))
        cortes.update((borde - a) / (b - a) for borde in range(
            2 * (math.floor(inferior / 2) + 1), math.ceil(superior), 2
        ))
    cortes = sorted(cortes)

    def dentro(t):
        u, v = (a + (b - a) * t for a, b in zip(origen, destino))
        return _interior_muro(muros, u, v)

    tramos, previo = 0, False
    for a, b in zip(cortes, cortes[1:]):
        actual = dentro((a + b) / 2)
        if actual and (not previo or not dentro(a)):
            tramos += 1
        previo = actual
    return tramos


def enlace(instancia, pan, periferico):
    modelo = instancia.modelo
    distancia = math.dist(pan.punto, periferico.punto) * modelo["unidad_m"]
    tramos = tramos_muro(pan.punto, periferico.punto, instancia.muros)
    efectiva = distancia + modelo["perdida_m_por_tramo"] * tramos
    compatible = efectiva <= modelo["rf_m"] + EPS and (
        periferico.tipo != "PIR" or distancia >= modelo["distancia_minima_pir_pan_m"] - EPS
    )
    return {"pan_id": pan.id, "dispositivo_id": periferico.id, "distancia_m": distancia,
            "tramos_muro": tramos, "distancia_efectiva_m": efectiva, "compatible": compatible}


@dataclass(frozen=True)
class Relaciones:
    candidatos: tuple[Dispositivo, ...]
    cobertura: dict[str, tuple[Celda, ...]]
    paneles: dict[str, tuple[str, ...]]
    descartes_termicos: int


def preparar(instancia: Instancia) -> Relaciones:
    paneles = [Dispositivo("PAN", centro(celda)) for celda, tipo in instancia.celdas.items() if tipo == "."]
    perifericos = [Dispositivo("MAG", a.punto, abertura=a.id, soportes=tuple(sorted(a.celdas)))
                   for a in instancia.aberturas]
    descartes = 0
    for punto, soportes in puntos_murales(instancia).items():
        perifericos.append(Dispositivo("SIR", punto, soportes=soportes))
        for angulo in instancia.modelo["orientaciones_deg"]:
            if orientacion_admisible(instancia, punto, angulo, soportes):
                pir = Dispositivo("PIR", punto, angulo, soportes=soportes)
                if termicamente_admisible(instancia, pir):
                    perifericos.append(pir)
                else:
                    descartes += 1
    cobertura = {pir.id: tuple(celda for celda in instancia.objetivos if cubre(instancia, pir, celda))
                 for pir in perifericos if pir.tipo == "PIR"}
    compatibilidad = {}
    por_ubicacion = {}
    for dispositivo in perifericos:
        clave = dispositivo.punto, dispositivo.tipo == "PIR"
        if clave not in por_ubicacion:
            por_ubicacion[clave] = tuple(pan.id for pan in paneles if enlace(instancia, pan, dispositivo)["compatible"])
        compatibilidad[dispositivo.id] = por_ubicacion[clave]
    return Relaciones(tuple(paneles + perifericos), cobertura, compatibilidad, descartes)
