"""Evaluación semántica. Reconstruye relaciones sin consultar el modelo ni sus matrices."""
from collections import Counter

from sensores.geometria import centro, cubre, enlace, orientacion_admisible, soportes_punto, termicamente_admisible
from sensores.instancia import TIPOS


def evaluar(instancia, instalacion, estricta, u_fijado=None):
    errores = []
    aberturas = {a.id: a for a in instancia.aberturas}
    posiciones_pan = {centro(celda) for celda, tipo in instancia.celdas.items() if tipo == "."}
    proteccion = {}
    coberturas = {}
    dispositivos_validos = []
    vistos = set()
    for d in instalacion:
        if d.id in vistos:
            errores.append(("DOM02", d.id))
            continue
        vistos.add(d.id)
        admisible = True
        if d.tipo == "MAG":
            abertura = aberturas.get(d.abertura)
            if (abertura is None or abertura.punto != d.punto or abertura.id in proteccion
                    or d.soportes != tuple(sorted(abertura.celdas))):
                errores.append(("DOM01", d.id))
                admisible = False
        elif d.tipo == "PAN":
            if d.punto not in posiciones_pan or d.soportes:
                errores.append(("DOM01", d.id))
                admisible = False
        elif d.tipo in ("PIR", "SIR"):
            if not d.soportes or d.soportes != soportes_punto(instancia, d.punto):
                errores.append(("DOM01", d.id))
                admisible = False
        else:
            errores.append(("DOM01", d.id))
            continue
        if (d.tipo != "MAG" and d.abertura is not None) or (d.tipo != "PIR" and d.orientacion is not None):
            errores.append(("DOM01", d.id))
            admisible = False
        if d.tipo == "PIR" and admisible:
            if not orientacion_admisible(instancia, d.punto, d.orientacion, d.soportes):
                errores.append(("DOM03", d.id))
                admisible = False
            elif not termicamente_admisible(instancia, d):
                errores.append(("DOM04", d.id))
                admisible = False
        if admisible:
            dispositivos_validos.append(d)
            if d.tipo == "MAG":
                proteccion[d.abertura] = d.id
            if d.tipo == "PIR":
                coberturas[d.id] = [celda for celda in instancia.objetivos if cubre(instancia, d, celda)]

    unidades = Counter(d.tipo for d in instalacion)
    paneles = [d for d in dispositivos_validos if d.tipo == "PAN"]
    perifericos = [d for d in dispositivos_validos if d.tipo != "PAN"]
    if unidades["PAN"] != 1:
        errores.append(("RES01", unidades["PAN"]))
    if unidades["SIR"] < 1:
        errores.append(("RES02", unidades["SIR"]))
    if unidades["MAG"] + unidades["PIR"] < 1:
        errores.append(("RES03", 0))
    enlaces = []
    if len(paneles) == 1 and unidades["PAN"] == 1:
        enlaces = [enlace(instancia, paneles[0], d) for d in perifericos]
        errores.extend(("RES04", e["dispositivo_id"]) for e in enlaces if not e["compatible"])
        if sum(unidades[k] for k in ("MAG", "PIR", "SIR")) > instancia.capacidad_pan:
            errores.append(("RES07", instancia.capacidad_pan))

    recursos = instancia.recursos
    coste = sum(instancia.costes[k] * unidades[k] for k in TIPOS)
    exceso = max(0, coste - recursos["ideal_centimos"])
    if coste > recursos["maximo_centimos"]:
        errores.append(("RES05", coste))
    for k in TIPOS:
        if unidades[k] > recursos["inventario"][k]:
            errores.append(("RES06", k))

    exteriores = [a.id for a in instancia.aberturas if a.clase == "exterior"]
    interiores = [a.id for a in instancia.aberturas if a.clase == "interior"]
    sin_proteger = [abertura for abertura in exteriores if abertura not in proteccion]
    u_ext = len(sin_proteger)
    if (estricta and u_ext) or (u_fijado is not None and u_ext != u_fijado):
        errores.append(("FLEX01", u_ext))

    n = Counter(celda for celdas in coberturas.values() for celda in celdas)
    cubiertas = len(n)
    redundantes = sum(conteo >= 2 for conteo in n.values())
    solape = sum(conteo - 1 for conteo in n.values())
    contribuciones = {}
    for dispositivo, celdas in coberturas.items():
        exclusiva = sum(n[celda] == 1 for celda in celdas)
        contribuciones[dispositivo] = {"celdas": [list(celda) for celda in celdas],
                                      "individual": len(celdas), "exclusiva": exclusiva,
                                      "compartida": len(celdas) - exclusiva}

    p_int = sum(abertura in proteccion for abertura in interiores)
    pesos = instancia.modelo["pesos"]
    terminos = {"cobertura": pesos["cobertura"] * cubiertas, "interiores": pesos["interiores"] * p_int,
                "coste": -pesos["coste"] * coste, "exceso": -pesos["exceso"] * exceso}
    return errores, {
        "C": cubiertas, "R": redundantes, "S": solape, "X": solape - redundantes,
        "P_ext": len(exteriores) - u_ext, "P_int": p_int, "U_ext": u_ext,
        "total_ext": len(exteriores), "total_int": len(interiores),
        "porcentaje_ext": 100 * (len(exteriores) - u_ext) / len(exteriores) if exteriores else None,
        "porcentaje_int": 100 * p_int / len(interiores) if interiores else None,
        "objetivos": len(instancia.objetivos),
        "superficie_m2": cubiertas * instancia.modelo["celda_m"] ** 2,
        "cobertura_pct": 100 * cubiertas / len(instancia.objetivos) if instancia.objetivos else None,
        "K": coste, "E": exceso, "margen_centimos": recursos["maximo_centimos"] - coste,
        "F": sum(terminos.values()), "contribuciones_objetivo": terminos,
        "n": [[n[r, c] if tipo in ".R" else None for c, tipo in enumerate(fila)]
              for r, fila in enumerate(instancia.plano)],
        "pir": contribuciones, "proteccion": {a.id: proteccion.get(a.id) for a in instancia.aberturas},
        "exteriores_desprotegidas": sin_proteger, "enlaces_rf": enlaces,
        "inventario": {k: {"usado": unidades[k], "disponible": recursos["inventario"][k]} for k in TIPOS},
        "capacidad_pan": instancia.capacidad_pan,
    }
