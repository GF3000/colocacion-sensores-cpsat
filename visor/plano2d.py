"""Plano 2D de una solución (RF-F1, RF-F2, RF-F5) con Plotly.

Solo usa lo que trae `solucion.json` y el plano (vía `sensores.carga`); nunca el modelo ni la geometría.
Los colores son de presentación (paleta Okabe-Ito, apta para daltónicos), no datos del problema.
"""
from __future__ import annotations

import math

import plotly.graph_objects as go

from sensores import carga

# Capa de celdas: índice -> (etiqueta de la leyenda, color)
CAPAS = [
    ("Muro", "#3A3A3A"),
    ("Libre sin cubrir", "#F4F4F4"),
    ("Cubierta por 1", "#BFE3D3"),
    ("Cubierta por 2 o más (solape)", "#5BB592"),
    ("Puerta", "#8B5A2B"),
    ("Ventana", "#9ECAE1"),
    ("Ventana soleada", "#F0E442"),
    ("Radiador", "#B2182B"),
]
_INDICE_TIPO = {"muro": 0, "puerta": 4, "ventana": 5, "ventana_soleada": 6, "radiador": 7}

# Dispositivos: id_tipo -> (color, símbolo de Plotly)
ESTILO_DISPOSITIVO = {
    "PIR": ("#0072B2", "circle"),
    "CAM": ("#56B4E9", "triangle-up"),
    "MAG": ("#D55E00", "square"),
    "MAG_PLUS": ("#E69F00", "square"),
    "GLASS": ("#009E73", "hexagon"),
    "CURTAIN": ("#CC79A7", "diamond-tall"),
    "PAN": ("#000000", "square-x"),
    "SIR": ("#7F3C8D", "star"),
}
COLOR_SIN_PROTEGER = "#D7191C"
FUENTE_PX = 16  # RNF-F2: legible proyectado


def _capa(tipo: str, n: int) -> int:
    if tipo == "libre":
        return 1 if n == 0 else (2 if n == 1 else 3)
    return _INDICE_TIPO[tipo]


def _escala_discreta() -> list:
    k = len(CAPAS)
    escala = []
    for i, (_, color) in enumerate(CAPAS):
        escala += [[i / k, color], [(i + 1) / k, color]]
    return escala


def figura_plano(sol: dict, plano: list[list[str]] | None = None, catalogo: dict | None = None,
                 titulo: str | None = None) -> go.Figure:
    """Figura de Plotly con el plano, la cobertura, los accesos sin proteger y los dispositivos."""
    restr = carga.cargar_restricciones()
    t = restr["discretizacion"]["tamano_celda_m"]
    plano = plano or carga.cargar_plano(sol["plano"], restr)
    cat = carga.dispositivos_por_id(catalogo)
    cob = sol["cobertura"]
    filas, cols = len(plano), len(plano[0])

    z = [[_capa(plano[f][c], cob[f][c]) for c in range(cols)] for f in range(filas)]
    texto = [[f"fila {f}, columna {c}<br>{plano[f][c]}"
              + (f"<br>cubierta por {cob[f][c]}" if plano[f][c] == "libre" else "")
              for c in range(cols)] for f in range(filas)]

    fig = go.Figure(go.Heatmap(
        z=z, x=[(c + 0.5) * t for c in range(cols)], y=[(f + 0.5) * t for f in range(filas)],
        zmin=-0.5, zmax=len(CAPAS) - 0.5, colorscale=_escala_discreta(), showscale=False,
        text=texto, hovertemplate="%{text}<extra></extra>", xgap=1, ygap=1,
    ))

    # Leyenda de las celdas (trazas vacías, solo para que aparezcan en la leyenda)
    for etiqueta, color in CAPAS:
        fig.add_trace(go.Scatter(x=[None], y=[None], mode="markers", name=etiqueta, legendgroup="plano",
                                 marker=dict(symbol="square", size=14, color=color,
                                                                            line=dict(color="#888", width=1))))

    # Accesos sin proteger: contorno rojo discontinuo celda a celda
    sin_proteger = [a for a in sol["accesos"] if not a["protegido_por"]]
    for a in sin_proteger:
        for celda in a["celdas"]:
            f, c = celda["fila"], celda["columna"]
            fig.add_shape(type="rect", x0=c * t, x1=(c + 1) * t, y0=f * t, y1=(f + 1) * t,
                          line=dict(color=COLOR_SIN_PROTEGER, width=4, dash="dot"))
    if sin_proteger:
        fig.add_trace(go.Scatter(x=[None], y=[None], mode="markers", name="Acceso sin proteger",
                                 legendgroup="plano", marker=dict(symbol="square-open", size=14,
                                                                  color=COLOR_SIN_PROTEGER, line=dict(width=3))))

    # Dispositivos: una traza por tipo (color y símbolo fijos) y una flecha de orientación
    por_tipo: dict[str, list[dict]] = {}
    for d in sol["dispositivos"]:
        por_tipo.setdefault(d["id_tipo"], []).append(d)
    for id_tipo in ESTILO_DISPOSITIVO:
        if id_tipo not in por_tipo:
            continue
        color, simbolo = ESTILO_DISPOSITIVO[id_tipo]
        ds = por_tipo[id_tipo]
        info = cat[id_tipo]
        hover = [f"<b>{id_tipo}</b> · {info['nombre_comercial']}<br>fila {d['fila']}, columna {d['columna']}"
                 + (f"<br>orientación {d['orientacion_deg']}°" if d["orientacion_deg"] is not None else "")
                 + f"<br>{info['coste']['eur']:.2f} €" for d in ds]
        fig.add_trace(go.Scatter(
            x=[(d["columna"] + 0.5) * t for d in ds], y=[(d["fila"] + 0.5) * t for d in ds],
            mode="markers", name=f"{id_tipo} ({len(ds)})", legendgroup="disp",
            marker=dict(symbol=simbolo, size=20, color=color, line=dict(color="white", width=2)),
            text=hover, hovertemplate="%{text}<extra></extra>",
        ))
        for d in ds:
            if d["orientacion_deg"] is None:
                continue
            x0, y0 = (d["columna"] + 0.5) * t, (d["fila"] + 0.5) * t
            ang = math.radians(d["orientacion_deg"])
            largo = 3 * t
            # 90° = norte = hacia arriba en el plano; el eje y está invertido (las filas crecen hacia abajo)
            fig.add_annotation(x=x0 + largo * math.cos(ang), y=y0 - largo * math.sin(ang), ax=x0, ay=y0,
                               xref="x", yref="y", axref="x", ayref="y", showarrow=True,
                               arrowhead=3, arrowsize=1.2, arrowwidth=3, arrowcolor=color, text="")

    ancho_m, alto_m = cols * t, filas * t
    fig.update_xaxes(range=[0, ancho_m], ticksuffix=" m", automargin=True, ticks="outside", dtick=1, showgrid=False, zeroline=False, constrain="domain")
    fig.update_yaxes(range=[alto_m, 0], ticksuffix=" m", automargin=True, ticks="outside", dtick=1, showgrid=False, zeroline=False,
                     scaleanchor="x", scaleratio=1, constrain="domain")
    fig.update_layout(
        title=titulo, font=dict(size=FUENTE_PX), plot_bgcolor="white", paper_bgcolor="white",
        font_color="#222", margin=dict(l=10, r=10, t=50 if titulo else 10, b=20),
        # Leyenda debajo del plano: así el plano conserva el ancho también en pantallas estrechas
        legend=dict(traceorder="normal", itemsizing="constant", orientation="h",
                    yanchor="top", y=-0.08, x=0, xanchor="left"),
        height=640,
    )
    return fig


# RF-F5: el botón de la cámara de la barra de Plotly descarga el PNG a 3x, válido para diapositivas y memoria.
CONFIG_PNG = {"toImageButtonOptions": {"format": "png", "filename": "plano", "scale": 3}, "displaylogo": False}
