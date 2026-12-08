"""Gráficas de soluciones/comparacion/comparacion.csv para las diapositivas.

Uso, desde la raíz (después de scripts/comparar_algoritmos.py):  python scripts/graficas_comparacion.py
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

DIR = Path(__file__).resolve().parents[1] / "soluciones" / "comparacion"
ESTILO = {"cpsat": ("CP-SAT", "#0072B2", "o"), "voraz_proteccion": ("Voraz (protección primero)", "#E69F00", "s"),
          "voraz_cobertura": ("Voraz clásico (cobertura/€)", "#D55E00", "^")}
plt.rcParams.update({"font.size": 14})

filas = list(csv.DictReader(open(DIR / "comparacion.csv", encoding="utf-8")))

# 1. Estudio: aberturas exteriores protegidas según el presupuesto
fig, ax = plt.subplots(figsize=(9, 5))
for i, (metodo, (etiqueta, color, marca)) in enumerate(ESTILO.items()):
    puntos = [(int(r["presupuesto_eur"]), int(r["exteriores_protegidas"])) for r in filas
              if r["escenario"] == "estudio_40" and r["metodo"] == metodo and r["exteriores_protegidas"]]
    x, y = zip(*puntos)
    ax.step(x, [v + (i - 1) * 0.04 for v in y], where="post", color=color, marker=marca, label=etiqueta, lw=2)
ax.set(xlabel="Presupuesto máximo (€)", ylabel="Aberturas exteriores protegidas (de 3)",
       title="Estudio de 40 m²: protección según el presupuesto", yticks=[0, 1, 2, 3])
ax.axvspan(340, 390, color="#ccc", alpha=0.5)
ax.text(345, 2.6, "sin solución\n(demostrado)", fontsize=11)
ax.legend(loc="lower right")
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(DIR / "estudio_proteccion.png", dpi=200)

# 2. Viviendas de prueba: objetivo F del voraz respecto al óptimo de CP-SAT, mismo presupuesto
fig, axs = plt.subplots(1, 2, figsize=(12, 5))
for ax, escenario, titulo in zip(axs, ("prueba_piso_100", "prueba_casa_200"),
                                 ("Piso de prueba ~100 m²", "Casa de prueba ~200 m²")):
    for metodo, (etiqueta, color, marca) in ESTILO.items():
        datos = [r for r in filas if r["escenario"] == escenario and r["metodo"] == metodo]
        ax.plot([int(r["presupuesto_eur"]) for r in datos], [int(r["exteriores_protegidas"]) for r in datos],
                color=color, marker=marca, lw=2, label=etiqueta)
    total = next(r for r in filas if r["escenario"] == escenario)["exteriores_total"]
    ax.set(title=titulo, xlabel="Presupuesto máximo (€)", ylabel=f"Exteriores protegidas (de {total})")
    ax.grid(alpha=0.3)
axs[0].legend(loc="lower right", fontsize=11)
fig.tight_layout()
fig.savefig(DIR / "pruebas_proteccion.png", dpi=200)
print("Escritas", sorted(p.name for p in DIR.glob("*.png")))
