"""Formulación CP-SAT del MVP. Los resultados se contrastan fuera de este módulo."""
from dataclasses import dataclass

from ortools.sat.python import cp_model

from sensores.instancia import TIPOS


@dataclass
class Modelo:
    cp: cp_model.CpModel
    x: dict
    n: dict
    cubiertas: dict
    proteccion: dict
    K: object
    E: object
    U_ext: object
    F: object


def construir_modelo(instancia, relaciones, etapa, u_fijado=None):
    cp = cp_model.CpModel()
    x = {d.id: cp.new_bool_var(d.id) for d in relaciones.candidatos}
    por_tipo = {k: [x[d.id] for d in relaciones.candidatos if d.tipo == k] for k in TIPOS}
    recursos = instancia.recursos
    cp.add(sum(por_tipo["PAN"]) == 1)
    cp.add(sum(por_tipo["SIR"]) >= 1)
    cp.add(sum(por_tipo["MAG"] + por_tipo["PIR"]) >= 1)
    cp.add(sum(por_tipo["MAG"] + por_tipo["PIR"] + por_tipo["SIR"]) <= instancia.capacidad_pan)
    for tipo, variables in por_tipo.items():
        cp.add(sum(variables) <= recursos["inventario"][tipo])
    for periferico, paneles in relaciones.paneles.items():
        cp.add(x[periferico] <= sum(x[pan] for pan in paneles))

    detectores = {celda: [] for celda in instancia.objetivos}
    for pir, celdas in relaciones.cobertura.items():
        for celda in celdas:
            detectores[celda].append(x[pir])
    n, cubiertas = {}, {}
    for celda, variables in detectores.items():
        maximo = min(recursos["inventario"]["PIR"], len(variables))
        n[celda] = cp.new_int_var(0, maximo, f"n:{celda}")
        cubiertas[celda] = cp.new_bool_var(f"c:{celda}")
        cp.add(n[celda] == sum(variables))
        cp.add(n[celda] >= cubiertas[celda])
        cp.add(n[celda] <= maximo * cubiertas[celda])

    mag = {d.abertura: x[d.id] for d in relaciones.candidatos if d.tipo == "MAG"}
    proteccion = {a.id: mag.get(a.id, 0) for a in instancia.aberturas}
    exteriores = [proteccion[a.id] for a in instancia.aberturas if a.clase == "exterior"]
    interiores = [proteccion[a.id] for a in instancia.aberturas if a.clase == "interior"]
    U_ext = cp.new_int_var(0, len(exteriores), "U_ext")
    cp.add(U_ext == len(exteriores) - sum(exteriores))
    if etapa == "E1":
        cp.add(U_ext == 0)
    if etapa == "E3":
        cp.add(U_ext == u_fijado)

    ideal, maximo = recursos["ideal_centimos"], recursos["maximo_centimos"]
    K = cp.new_int_var(0, maximo, "K")
    cp.add(K == sum(instancia.costes[k] * sum(v) for k, v in por_tipo.items()))
    E = cp.new_int_var(0, maximo - ideal, "E")
    cp.add_max_equality(E, [0, K - ideal])
    pesos = instancia.modelo["pesos"]
    F = cp.new_int_var(-pesos["coste"] * maximo - pesos["exceso"] * (maximo - ideal),
                       pesos["cobertura"] * len(cubiertas) + pesos["interiores"] * len(interiores), "F")
    cp.add(F == pesos["cobertura"] * sum(cubiertas.values()) + pesos["interiores"] * sum(interiores)
           - pesos["coste"] * K - pesos["exceso"] * E)
    if etapa == "E2":
        cp.minimize(U_ext)
    else:
        cp.maximize(F)
    return Modelo(cp, x, n, cubiertas, proteccion, K, E, U_ext, F)
