"""Figuras del plano para las diapositivas (matplotlib, sin dependencias de navegador).

Usa la salida real de `sensores.resolver.resolver` y la paleta de `visor.plano2d`.
Uso, desde la raíz del repositorio:  python presentacion/figuras.py
"""
import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Patch, Rectangle  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from sensores.resolver import resolver  # noqa: E402
from visor.plano2d import CAPAS, COLOR_SIN_PROTEGER, ESTILO_DISPOSITIVO  # noqa: E402

SALIDA = Path(__file__).resolve().parent / "figuras"
COLOR = dict(CAPAS)
TIPO_CELDA = {"#": "Muro", "P": "Puerta", "V": "Ventana", "S": "Ventana soleada", "R": "Radiador"}
MARCADOR = {"PAN": "s", "MAG": "s", "PIR": "o", "SIR": "*"}
NOMBRE = {"PAN": "Panel", "MAG": "Contacto MAG", "PIR": "Detector PIR", "SIR": "Sirena"}
VERDE = "#007A59"
plt.rcParams.update({"font.size": 13, "font.family": "DejaVu Sans"})


def dibujar(resultado, ruta, leyenda=True):
    plano = resultado["plano"]
    t = resultado["configuracion"]["modelo"]["celda_m"]
    unidad = resultado["configuracion"]["modelo"]["unidad_m"]
    evaluacion = resultado["evaluacion"]
    n = evaluacion["n"] if evaluacion else None
    filas, columnas = len(plano), len(plano[0])
    fig, ax = plt.subplots(figsize=(8, 5.6))
    for r, fila in enumerate(plano):
        for c, tipo in enumerate(fila):
            if tipo == ".":
                k = 0 if n is None else n[r][c] or 0
                color = COLOR["Libre sin cubrir"] if k == 0 else (
                    COLOR["Cubierta por 1"] if k == 1 else COLOR["Cubierta por 2 o más (solape)"])
            else:
                color = COLOR[TIPO_CELDA[tipo]]
            ax.add_patch(Rectangle((c * t, r * t), t, t, facecolor=color, edgecolor="white", linewidth=0.6))
    if evaluacion:
        for abertura in resultado["aberturas"]:
            protegida = evaluacion["proteccion"][abertura["id"]] is not None
            for r, c in abertura["celdas"]:
                ax.add_patch(Rectangle((c * t, r * t), t, t, fill=False, linewidth=2.5,
                                       edgecolor=VERDE if protegida else COLOR_SIN_PROTEGER,
                                       linestyle="-" if protegida else ":"))
    for d in resultado["instalacion"] or []:
        x, y = d["u"] * unidad, d["v"] * unidad
        color = ESTILO_DISPOSITIVO[d["tipo"]][0]
        if d["orientacion_deg"] is not None:
            a = math.radians(d["orientacion_deg"])
            ax.annotate("", xy=(x + 0.8 * math.cos(a), y - 0.8 * math.sin(a)), xytext=(x, y),
                        arrowprops={"arrowstyle": "-|>", "color": color, "lw": 2})
        ax.plot(x, y, MARCADOR[d["tipo"]], color=color, markersize=16 if d["tipo"] == "SIR" else 12,
                markeredgecolor="white", markeredgewidth=1.2, zorder=5)
    ax.set_xlim(0, columnas * t)
    ax.set_ylim(filas * t, 0)
    ax.set_aspect("equal")
    ax.set_xticks(range(0, int(columnas * t) + 1))
    ax.set_yticks(range(0, int(filas * t) + 1))
    ax.set_xticklabels([f"{v} m" for v in range(0, int(columnas * t) + 1)])
    ax.set_yticklabels([f"{v} m" for v in range(0, int(filas * t) + 1)])
    ax.tick_params(length=0, labelsize=11, colors="#555555")
    for lado in ax.spines.values():
        lado.set_visible(False)
    if leyenda:
        elementos = [Patch(color=COLOR[k], label=k) for k in ("Muro", "Puerta", "Ventana", "Ventana soleada", "Radiador")]
        if evaluacion:
            elementos.append(Patch(color=COLOR["Cubierta por 1"], label="Cubierta por un PIR"))
        tipos = sorted({d["tipo"] for d in resultado["instalacion"] or []}, key=list(NOMBRE).index)
        elementos += [Line2D([], [], marker=MARCADOR[k], linestyle="", color=ESTILO_DISPOSITIVO[k][0],
                             markersize=11, label=NOMBRE[k]) for k in tipos]
        if evaluacion and evaluacion["exteriores_desprotegidas"]:
            elementos.append(Patch(fill=False, edgecolor=COLOR_SIN_PROTEGER, linestyle=":", linewidth=2,
                                   label="Abertura sin proteger"))
        ax.legend(handles=elementos, loc="upper center", bbox_to_anchor=(0.5, -0.06), ncol=4,
                  frameon=False, fontsize=11, handlelength=1.2, columnspacing=1.2)
    fig.tight_layout()
    fig.savefig(ruta, dpi=200, bbox_inches="tight")
    plt.close(fig)


def main():
    SALIDA.mkdir(exist_ok=True)
    vacio = resolver("estudio_40", 36000, 36000)  # infactible: sin instalación ni evaluación
    dibujar(vacio, SALIDA / "plano_vacio.png")
    for euros in (450, 600):
        r = resolver("estudio_40", euros * 100, euros * 100)
        dibujar(r, SALIDA / f"solucion_{euros}.png")
        e = r["evaluacion"]
        print(euros, "€:", e["P_ext"], "/", e["total_ext"], "aberturas,", round(e["cobertura_pct"], 1), "% cubierto,",
              e["K"] / 100, "€")
    print("Escrito", SALIDA)


if __name__ == "__main__":
    main()
