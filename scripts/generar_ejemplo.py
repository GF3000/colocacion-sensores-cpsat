"""Genera las soluciones ILUSTRATIVAS que usa el backend simulado (sensores/simulado.py), para que el
frontend pueda trabajar antes de que exista el modelo:

  soluciones/ejemplo_estudio_40.json           CP-SAT, 450 €: dos accesos sin cubrir (RELAJADO), con historial
  soluciones/ejemplo_estudio_40_completa.json  CP-SAT, 600 €: todos los accesos protegidos (OPTIMAL), con historial
  soluciones/ejemplo_estudio_40_voraz.json     voraz, 450 €: peor que CP-SAT con el mismo presupuesto
  soluciones/pareto_estudio_40.csv             barrido de presupuesto de 350 a 800 € (formato que usará experimentos.py)

No usa CP-SAT: las configuraciones están elegidas a mano y la cobertura se calcula con una geometría
aproximada (sector + línea de visión por Bresenham) que solo sirve para estos ejemplos. La geometría de
verdad es tarea de sensores/geometria.py.

Uso, desde la raíz del repositorio:  python scripts/generar_ejemplo.py
"""
import csv
import json
import math
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from sensores import carga  # noqa: E402

ESCENARIO = "estudio_40"
# Penalización por acceso sin proteger, como hará el modelo real al relajar R4 (RF-B4). Valor ilustrativo.
PEN_ACCESO = 500
SALIDA = RAIZ / "soluciones"

# Configuraciones elegidas a mano (id_tipo, fila, columna, orientacion_deg).
BASE = [("PAN", 1, 1, None), ("SIR", 1, 8, None)]
PIR_NORTE = ("PIR", 8, 1, 90)          # esquina inferior izquierda, mirando al norte
PIR_OESTE = ("PIR", 8, 14, 180)        # esquina inferior derecha, mirando al oeste
MAG_VENTANA = ("MAG", 0, 6, None)      # contacto en la ventana norte
MAG_SOLEADA = ("MAG", 7, 15, None)     # contacto en la ventana soleada
MAG_PUERTA = ("MAG", 5, 0, None)       # contacto en la puerta (redundancia)

VARIANTES = [
    # (fichero, método, presupuesto, fotogramas del historial (el último es la solución), tiempos)
    # 450 €: CP-SAT prefiere el PIR que protege la puerta y la ventana norte aunque cubra menos superficie.
    ("ejemplo_estudio_40.json", "cpsat", 450,
     [BASE + [PIR_OESTE], BASE + [PIR_NORTE]], [0.12, 0.48]),
    ("ejemplo_estudio_40_completa.json", "cpsat", 600,
     [BASE + [PIR_OESTE], BASE + [PIR_NORTE], BASE + [PIR_OESTE, MAG_VENTANA], BASE + [PIR_OESTE, MAG_VENTANA, MAG_SOLEADA]],
     [0.10, 0.35, 0.71, 1.24]),
    # El voraz va a por la cobertura por euro: elige el PIR que cubre más y deja dos accesos sin proteger.
    ("ejemplo_estudio_40_voraz.json", "voraz", 450,
     [BASE + [PIR_OESTE]], [0.01]),
]

# Candidatas para el barrido de Pareto: en cada presupuesto se queda la mejor que cabe.
CANDIDATAS_PARETO = [
    BASE,
    BASE + [PIR_NORTE],
    BASE + [PIR_OESTE],
    BASE + [PIR_OESTE, MAG_VENTANA],
    BASE + [PIR_OESTE, MAG_VENTANA, MAG_SOLEADA],
    BASE + [PIR_OESTE, MAG_VENTANA, MAG_SOLEADA, MAG_PUERTA],
    BASE + [PIR_OESTE, PIR_NORTE, MAG_VENTANA, MAG_SOLEADA, MAG_PUERTA],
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
    """Celdas que cubre un dispositivo con modelo 'sector' (geometría aproximada)."""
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


def protege(plano, disp, acceso, cat):
    """Un contacto (modelo 'puntual') protege el acceso en el que está; un sector, si cubre alguna de sus celdas."""
    celdas = {(x["fila"], x["columna"]) for x in acceso["celdas"]}
    if cat[disp[0]]["cobertura"]["modelo"] == "puntual":
        return (disp[1], disp[2]) in celdas
    return bool(celdas & cubre(plano, disp, cat))


def evaluar(plano, disps, cat, pesos, accs):
    n = [[0] * len(plano[0]) for _ in plano]
    for d in disps:
        for f, c in cubre(plano, d, cat):
            n[f][c] += 1
    libres = [(f, c) for f, fila in enumerate(plano) for c, t in enumerate(fila) if t == "libre"]
    cubiertas = sum(1 for f, c in libres if n[f][c] > 0)
    solape = sum(max(n[f][c] - 1, 0) for f, c in libres)
    coste = round(sum(cat[d[0]]["coste"]["eur"] for d in disps), 2)
    protegidos = [[i for i, d in enumerate(disps) if protege(plano, d, a, cat)] for a in accs]
    redundancia = sum(min(len(p), 2) for p in protegidos)
    sin_proteger = sum(1 for p in protegidos if not p)
    objetivo = (pesos["w_cobertura"] * cubiertas + pesos["w_redundancia"] * redundancia
                - pesos["w_coste"] * coste - pesos["w_solape"] * solape - PEN_ACCESO * sin_proteger)
    return n, coste, round(100 * cubiertas / len(libres), 1), round(objetivo, 2), protegidos


def a_dict(disps):
    return [{"id_tipo": a, "fila": b, "columna": c, "orientacion_deg": d} for a, b, c, d in disps]


def construir(ctx, metodo, presupuesto, fotogramas, tiempos):
    restr, esc, plano, cat, pesos, accs = ctx
    historial = []
    for disps, t in zip(fotogramas, tiempos):
        _, coste, pct, obj, _ = evaluar(plano, disps, cat, pesos, accs)
        historial.append({"t_s": t, "objetivo": obj, "coste_eur": coste, "cobertura_pct": pct, "dispositivos": a_dict(disps)})

    final = fotogramas[-1]
    n, coste, pct, obj, protegidos = evaluar(plano, final, cat, pesos, accs)
    accesos_out = [dict(a, protegido_por=p) for a, p in zip(accs, protegidos)]
    resto = presupuesto - coste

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
        "escenario": esc["id"],
        "metodo": metodo,
        "plano": esc["plano"],
        "ilustrativo": True,
        "parametros": {
            "presupuesto_eur": presupuesto,
            "alcance_interior_m": next(r for r in restr["restricciones_duras"] if r["id"] == "R6")["parametros"]["alcance_interior_m"],
            "pesos": pesos,
            "restricciones_activas": [r["id"] for r in restr["restricciones_duras"] if r["activa"]],
        },
        "estado": "RELAJADO" if explicacion else ("OPTIMAL" if metodo == "cpsat" else "FEASIBLE"),
        "dispositivos": a_dict(final),
        "cobertura": n,
        "accesos": accesos_out,
        "metricas": {"coste_eur": coste, "cobertura_pct": pct, "objetivo": obj, "cota_objetivo": None,
                     "tiempo_s": tiempos[-1], "ramas": None, "conflictos": None},
        "explicacion": explicacion,
        "historial": historial if metodo == "cpsat" else [],
    }
    carga.validar(sol, "solucion.schema.json")
    return sol


def main():
    restr = carga.cargar_restricciones()
    esc = carga.escenario(ESCENARIO)
    plano = carga.cargar_plano(esc["plano"])
    cat = carga.dispositivos_por_id()
    pesos = restr["objetivo"]["pesos"]
    ctx = (restr, esc, plano, cat, pesos, carga.accesos(plano))

    for fichero, metodo, presupuesto, fotogramas, tiempos in VARIANTES:
        sol = construir(ctx, metodo, presupuesto, fotogramas, tiempos)
        (SALIDA / fichero).write_text(json.dumps(sol, ensure_ascii=False, indent=1), encoding="utf-8")
        m = sol["metricas"]
        print(f"{fichero}: {sol['estado']}, coste {m['coste_eur']} EUR, cobertura {m['cobertura_pct']} %, objetivo {m['objetivo']}")

    filas = []
    for presupuesto in range(350, 801, 50):
        evaluadas = [(evaluar(plano, c, cat, pesos, ctx[5]), c) for c in CANDIDATAS_PARETO]
        caben = [(r, c) for r, c in evaluadas if r[1] <= presupuesto]
        if not caben:
            continue
        (_, coste, pct, obj, prot), _ = max(caben, key=lambda rc: rc[0][3])
        filas.append({"escenario": ESCENARIO, "metodo": "cpsat", "presupuesto_eur": presupuesto, "coste_eur": coste,
                      "cobertura_pct": pct, "accesos_protegidos": sum(1 for p in prot if p), "objetivo": obj,
                      "tiempo_s": round(0.2 + presupuesto / 1000, 2), "ilustrativo": True})
    with open(SALIDA / "pareto_estudio_40.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    print(f"pareto_estudio_40.csv: {len(filas)} puntos")


if __name__ == "__main__":
    main()
