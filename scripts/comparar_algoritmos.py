"""Compara CP-SAT con dos voraces de referencia en varios presupuestos y tamaños de vivienda.

Los tres métodos usan los mismos candidatos (`geometria.preparar`, calculados una vez por plano) y se
puntúan con el mismo evaluador independiente. Criterio de comparación, el mismo que el protocolo de
CP-SAT: primero menos aberturas exteriores sin proteger, después mayor objetivo F.

Escenarios: el estudio de 40 m² (real) y dos PLANOS DE PRUEBA (~100 y ~200 m²) dibujados para medir
escalabilidad, no aprobados como escenarios del proyecto. En todos, presupuesto ideal = máximo.

Uso, desde la raíz:  python scripts/comparar_algoritmos.py
Escribe soluciones/comparacion/comparacion.csv y preparacion.csv.
"""
import csv
import sys
from pathlib import Path
from time import perf_counter

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from sensores import geometria, resolver as resolver_mod  # noqa: E402
from sensores.instancia import cargar_instancia  # noqa: E402
from sensores.voraz import voraz  # noqa: E402

SALIDA = RAIZ / "soluciones" / "comparacion"
ESCENARIOS = [
    # (id, fichero de entrada, presupuestos en euros, es plano de prueba)
    ("estudio_40", "datos/estudio_40.v2.json", list(range(350, 801, 25)), False),
    ("prueba_piso_100", "datos/pruebas/prueba_piso_100.v2.json", list(range(700, 1301, 100)), True),
    ("prueba_casa_200", "datos/pruebas/prueba_casa_200.v2.json", list(range(1100, 1701, 150)), True),
]


def fila(escenario, prueba, presupuesto, metodo, evaluacion, resultado, tiempo_s, garantia=""):
    e = evaluacion or {}
    return {
        "escenario": escenario, "plano_de_prueba": prueba, "presupuesto_eur": presupuesto, "metodo": metodo,
        "resultado": resultado, "exteriores_protegidas": e.get("P_ext"), "exteriores_total": e.get("total_ext"),
        "objetivo_F": e.get("F"), "coste_eur": None if not e else e["K"] / 100,
        "cobertura_pct": None if not e else round(e["cobertura_pct"], 1), "tiempo_s": round(tiempo_s, 3),
        "garantia": garantia,
    }


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    filas, preparacion = [], []
    for escenario, ruta, presupuestos, prueba in ESCENARIOS:
        base = cargar_instancia(escenario, ruta=ruta)
        t0 = perf_counter()
        relaciones = geometria.preparar(base)
        t_prep = perf_counter() - t0
        candidatos = len(relaciones.candidatos)
        preparacion.append({"escenario": escenario, "plano_de_prueba": prueba,
                            "celdas_objetivo": len(base.objetivos), "candidatos": candidatos,
                            "preparacion_s": round(t_prep, 2)})
        print(f"{escenario}: {len(base.objetivos)} celdas, {candidatos} candidatos, preparación {t_prep:.1f} s")
        # Los candidatos no dependen del presupuesto: CP-SAT reutiliza los ya calculados.
        resolver_mod.preparar = lambda instancia, _r=relaciones: _r
        for presupuesto in presupuestos:
            centimos = presupuesto * 100
            inst = cargar_instancia(escenario, centimos, centimos, ruta=ruta)

            r = resolver_mod.resolver_instancia(inst)
            res = r["resolucion"]
            g = res["garantias"]
            garantia = ("óptimo" if g["optimo_estricto"] else "óptimo lexicográfico" if g["optimo_lexicografico"]
                        else "máx. protección" if g["optimo_primario"] else
                        "infactibilidad demostrada" if res["resultado"] == "infactibilidad_demostrada" else
                        "factible" if g["factibilidad"] else "")
            filas.append(fila(escenario, prueba, presupuesto, "cpsat", r["evaluacion"], res["resultado"],
                              res["tiempos_s"]["resolucion"], garantia))

            for variante in ("proteccion", "cobertura"):
                instalacion, errores, evaluacion, t = voraz(inst, relaciones, variante)
                valida = instalacion is not None and not errores
                filas.append(fila(escenario, prueba, presupuesto, f"voraz_{variante}",
                                  evaluacion if valida else None,
                                  "instalacion_disponible" if valida else "sin_instalacion", t))
            c, vp, vc = filas[-3:]
            print(f"  {presupuesto:>5} €  cpsat {c['exteriores_protegidas']}/{c['exteriores_total']} F={c['objetivo_F']}"
                  f" ({c['tiempo_s']} s) | voraz_proteccion {vp['exteriores_protegidas']} F={vp['objetivo_F']}"
                  f" | voraz_cobertura {vc['exteriores_protegidas']} F={vc['objetivo_F']}")
    for nombre, datos in (("comparacion.csv", filas), ("preparacion.csv", preparacion)):
        with open(SALIDA / nombre, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(datos[0]))
            w.writeheader()
            w.writerows(datos)
    print(f"Escrito {SALIDA}")


if __name__ == "__main__":
    main()
