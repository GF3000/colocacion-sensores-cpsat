"""Algoritmos voraces de referencia para comparar con CP-SAT.

Usan los mismos candidatos que el modelo (`geometria.preparar`) y se puntúan con el mismo evaluador
independiente (`evaluacion.evaluar`), así que la comparación es con la misma vara de medir.

Dos variantes:
  "cobertura"   El voraz clásico: tras el panel y la sirena, añade en cada paso el PIR con más celdas
                nuevas cubiertas por euro. Cuando ninguno añade cobertura, gasta lo que sobre en
                contactos MAG para las aberturas exteriores.
  "proteccion"  Voraz con la misma prioridad que CP-SAT: primero un MAG en cada abertura exterior que
                quepa, después el PIR que más sube el objetivo F mientras lo suba.

Las dos fijan el panel al principio (la posición con más periféricos compatibles) y no vuelven atrás:
esa es la diferencia con CP-SAT, que decide todo a la vez y demuestra que su solución es óptima.
"""
from __future__ import annotations

from collections import Counter
from time import perf_counter

from sensores.evaluacion import evaluar

VARIANTES = ("cobertura", "proteccion")


def _elegir_panel(relaciones, perifericos):
    """Panel con más periféricos compatibles, priorizando contactos, luego sirenas y luego PIR."""
    def puntuacion(pan):
        compatibles = Counter(d.tipo for d in perifericos if pan.id in relaciones.paneles[d.id])
        return compatibles["MAG"], compatibles["SIR"] > 0, compatibles["PIR"]
    paneles = [d for d in relaciones.candidatos if d.tipo == "PAN"]
    return max(paneles, key=puntuacion) if paneles else None


def voraz(instancia, relaciones, variante="proteccion"):
    """Devuelve (instalación, errores, evaluación, tiempo_s).

    La instalación es None si ni siquiera cabe lo obligatorio (panel y sirena compatibles).
    """
    if variante not in VARIANTES:
        raise ValueError(f"Variante desconocida: {variante}. Usa una de {VARIANTES}")
    inicio = perf_counter()
    costes, recursos = instancia.costes, instancia.recursos
    inventario, maximo, ideal = recursos["inventario"], recursos["maximo_centimos"], recursos["ideal_centimos"]
    pesos = instancia.modelo["pesos"]
    perifericos = [d for d in relaciones.candidatos if d.tipo != "PAN"]

    pan = _elegir_panel(relaciones, perifericos)
    if pan is None:
        return None, [("SIN_PANEL", None)], None, perf_counter() - inicio
    compatibles = [d for d in perifericos if pan.id in relaciones.paneles[d.id]]
    sirenas = [d for d in compatibles if d.tipo == "SIR"]
    if not sirenas or costes["PAN"] + costes["SIR"] > maximo:
        return None, [("SIN_BASE", pan.id)], None, perf_counter() - inicio

    elegidos = [pan, sirenas[0]]
    usados = Counter(d.tipo for d in elegidos)
    coste = sum(costes[d.tipo] for d in elegidos)
    cubiertas: set = set()

    def cabe(d):
        return (d not in elegidos and coste + costes[d.tipo] <= maximo
                and usados[d.tipo] + 1 <= inventario[d.tipo]
                and sum(usados[k] for k in ("MAG", "PIR", "SIR")) + 1 <= instancia.capacidad_pan)

    def anadir(d):
        nonlocal coste
        elegidos.append(d)
        usados[d.tipo] += 1
        coste += costes[d.tipo]
        cubiertas.update(relaciones.cobertura.get(d.id, ()))

    def nuevas(d):
        return len(set(relaciones.cobertura.get(d.id, ())) - cubiertas)

    def delta_f(d):
        exceso = max(0, coste + costes[d.tipo] - ideal) - max(0, coste - ideal)
        return pesos["cobertura"] * nuevas(d) - pesos["coste"] * costes[d.tipo] - pesos["exceso"] * exceso

    clase = {a.id: a.clase for a in instancia.aberturas}
    mags_exteriores = [d for d in compatibles if d.tipo == "MAG" and clase[d.abertura] == "exterior"]
    pirs = [d for d in compatibles if d.tipo == "PIR"]

    if variante == "proteccion":
        for d in mags_exteriores:
            if cabe(d):
                anadir(d)
        while True:
            opciones = [(delta_f(d), d) for d in pirs if cabe(d)]
            opciones = [o for o in opciones if o[0] > 0]
            if not opciones:
                break
            anadir(max(opciones, key=lambda o: o[0])[1])
    else:
        while True:
            opciones = [(nuevas(d) / costes[d.tipo], d) for d in pirs if cabe(d) and nuevas(d)]
            if not opciones:
                break
            anadir(max(opciones, key=lambda o: o[0])[1])
        for d in mags_exteriores:
            if cabe(d):
                anadir(d)

    if not any(d.tipo in ("MAG", "PIR") for d in elegidos):  # RES03: hace falta al menos un detector
        baratos = sorted((d for d in compatibles if d.tipo in ("MAG", "PIR") and cabe(d)),
                         key=lambda d: costes[d.tipo])
        if baratos:
            anadir(baratos[0])

    protegidas = {d.abertura for d in elegidos if d.tipo == "MAG"}
    sin_proteger = sum(1 for a in instancia.aberturas if a.clase == "exterior" and a.id not in protegidas)
    errores, evaluacion = evaluar(instancia, elegidos, estricta=sin_proteger == 0)
    return elegidos, errores, evaluacion, perf_counter() - inicio
