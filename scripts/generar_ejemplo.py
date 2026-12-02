"""Genera soluciones/ejemplo_estudio_40.json: una solución ILUSTRATIVA, elegida a mano, para que el
frontend pueda trabajar antes de que el modelo exista.

No usa CP-SAT. La cobertura se calcula con una geometría aproximada (sector + línea de visión por
Bresenham) que solo sirve para este ejemplo; la geometría de verdad es tarea de sensores/geometria.py.

Uso, desde la raíz del repositorio:  python scripts/generar_ejemplo.py
"""
import json
import math
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from sensores import carga  # noqa: E402

ESCENARIO = "estudio_40"
# Elección a mano: central, sirena y un PIR (primero mirando al norte, luego al oeste desde la esquina opuesta). El presupuesto (450 €) no da para
# proteger la ventana soleada, así que la solución sale RELAJADA y con explicación.
FOTOGRAMAS = [
    [("PAN", 1, 1, None), ("SIR", 1, 8, None), ("PIR", 8, 1, 90)],
    [("PAN", 1, 1, None), ("SIR", 1, 8, None), ("PIR", 8, 14, 180)],
]


def linea(f0, c0, f1, c1):
    """Celdas estrictamente entre (f0,c0) y (f1,c1) según Bresenham."""
    celdas, df, dc = [], abs(f1 - f0), abs(c1 - c0)
    sf, sc = (1 if f1 > f0 else -1), (1 if c1 > c0 else -1)
    err, f, c = dc - df, f0, c0
    while (f, c) != (f1, c1):
        e2 = 2 * err
        if e2 > -df:
            err -= df
            c += sc
        if e2 < dc:
            err += dc
            f += sf
        if (f, c) != (f1, c1):
            celdas.append((f, c))
    return celdas


def cubre(plano, disp, cat):
    id_tipo, f0, c0, ori = disp
    cob = cat[id_tipo]["cobertura"]
    if cob["modelo"] != "sector":
        return set()
    alcance = carga.metros_a_celdas(cob["alcance_m"])
    medio = cob["apertura_h_deg"] / 2
    resultado = set()
    for f, fila in enumerate(plano):
        for c, tipo in enumerate(fila):
            if tipo == "muro" or (f, c) == (f0, c0):
                continue
            dx, dy = c - c0, -(f - f0)
            if math.hypot(dx, dy) > alcance:
                continue
            ang = math.degrees(math.atan2(dy, dx))
            if abs((ang - ori + 180) % 360 - 180) > medio:
                continue
            if any(plano[a][b] == "muro" for a, b in linea(f0, c0, f, c)):
                continue
            resultado.add((f, c))
    return resultado


def evaluar(plano, disps, cat, pesos, accs):
    n = [[0] * len(plano[0]) for _ in plano]
    for d in disps:
        for f, c in cubre(plano, d, cat):
            n[f][c] += 1
    libres = [(f, c) for f, fila in enumerate(plano) for c, t in enumerate(fila) if t == "libre"]
    cubiertas = sum(1 for f, c in libres if n[f][c] > 0)
    solape = sum(max(n[f][c] - 1, 0) for f, c in libres)
    coste = round(sum(cat[d[0]]["coste"]["eur"] for d in disps), 2)
    protegidos = []
    for a in accs:
        por = [i for i, d in enumerate(disps) if any((x["fila"], x["columna"]) in cubre(plano, d, cat) for x in a["celdas"])]
        protegidos.append(por)
    redundancia = sum(min(len(p), 2) for p in protegidos)
    objetivo = pesos["w_cobertura"] * cubiertas + pesos["w_redundancia"] * redundancia - pesos["w_coste"] * coste - pesos["w_solape"] * solape
    return n, coste, round(100 * cubiertas / len(libres), 1), round(objetivo, 2), protegidos


def main():
    restr = carga.cargar_restricciones()
    esc = carga.escenario(ESCENARIO)
    plano = carga.cargar_plano(esc["plano"])
    cat = carga.dispositivos_por_id()
    pesos = restr["objetivo"]["pesos"]
    accs = carga.accesos(plano)

    historial, t = [], [0.12, 0.48]
    for k, disps in enumerate(FOTOGRAMAS):
        _, coste, pct, obj, _ = evaluar(plano, disps, cat, pesos, accs)
        historial.append({"t_s": t[k], "objetivo": obj, "coste_eur": coste, "cobertura_pct": pct,
                          "dispositivos": [{"id_tipo": a, "fila": b, "columna": c, "orientacion_deg": d} for a, b, c, d in disps]})

    final = FOTOGRAMAS[-1]
    n, coste, pct, obj, protegidos = evaluar(plano, final, cat, pesos, accs)
    accesos_out = [dict(a, protegido_por=p) for a, p in zip(accs, protegidos)]
    resto = esc["presupuesto_eur"] - coste

    def mas_barato(tipo_acceso):
        tipo = "ventana" if tipo_acceso == "ventana_soleada" else tipo_acceso
        d = min((d for d in cat.values() if tipo in d["protege"]), key=lambda d: d["coste"]["eur"])
        return f"{d['id']} ({d['coste']['eur']:.2f} €)"

    explicacion = [
        {"acceso": a["id"], "restriccion": "R8",
         "motivo": f"Con el presupuesto restante ({resto:.2f} €) no cabe ningún dispositivo que lo proteja; el más barato es {mas_barato(a['tipo'])}."}
        for a in accesos_out if not a["protegido_por"]
    ]
    sol = {
        "version": "1",
        "escenario": ESCENARIO,
        "metodo": "cpsat",
        "plano": esc["plano"],
        "ilustrativo": True,
        "parametros": {
            "presupuesto_eur": esc["presupuesto_eur"],
            "alcance_interior_m": next(r for r in restr["restricciones_duras"] if r["id"] == "R6")["parametros"]["alcance_interior_m"],
            "pesos": pesos,
            "restricciones_activas": [r["id"] for r in restr["restricciones_duras"] if r["activa"]],
        },
        "estado": "RELAJADO" if explicacion else "OPTIMAL",
        "dispositivos": historial[-1]["dispositivos"],
        "cobertura": n,
        "accesos": accesos_out,
        "metricas": {"coste_eur": coste, "cobertura_pct": pct, "objetivo": obj, "cota_objetivo": None,
                     "tiempo_s": t[-1], "ramas": None, "conflictos": None},
        "explicacion": explicacion,
        "historial": historial,
    }
    carga.validar(sol, "solucion.schema.json")
    salida = RAIZ / "soluciones" / f"ejemplo_{ESCENARIO}.json"
    salida.write_text(json.dumps(sol, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Escrito {salida.relative_to(RAIZ)}: estado {sol['estado']}, coste {coste} €, cobertura {pct} %")


if __name__ == "__main__":
    main()
