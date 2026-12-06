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



def figura_v2(resultado: dict) -> go.Figure:
    """Dibuja coordenadas v2 y el resultado del evaluador sin reconstruir el modelo."""
    plano = resultado["plano"]
    config = resultado["configuracion"]
    evaluacion = resultado["evaluacion"]
    t = config["modelo"]["celda_m"]
    unidad = config["modelo"]["unidad_m"]
    simbolos = {"#": "muro", ".": "libre", "P": "puerta", "V": "ventana",
                "S": "ventana_soleada", "R": "radiador"}
    filas, columnas = len(plano), len(plano[0])
    matriz = evaluacion["n"] if evaluacion else [[None] * columnas for _ in plano]
    z = [[_capa(simbolos[tipo], matriz[r][c] or 0) for c, tipo in enumerate(fila)]
         for r, fila in enumerate(plano)]
    textos = [[f"{simbolos[tipo]} · fila {r}, columna {c}"
               + (f"<br>PIR: {matriz[r][c]}" if matriz[r][c] is not None else "")
               for c, tipo in enumerate(fila)] for r, fila in enumerate(plano)]
    fig = go.Figure(go.Heatmap(
        z=z, x=[(c + 0.5) * t for c in range(columnas)], y=[(r + 0.5) * t for r in range(filas)],
        zmin=-0.5, zmax=len(CAPAS)-0.5, colorscale=_escala_discreta(), showscale=False,
        text=textos, hovertemplate="%{text}<extra></extra>", xgap=1, ygap=1,
    ))
    for indice, (etiqueta, color) in enumerate(CAPAS):
        if evaluacion is None and indice in (2, 3):
            continue
        if evaluacion is None and indice == 1:
            etiqueta = "Libre · sin evaluación"
        fig.add_scatter(x=[None], y=[None], name=etiqueta, mode="markers",
                        marker={"symbol": "square", "color": color})
    if evaluacion:
        for abertura in resultado["aberturas"]:
            protegido = evaluacion["proteccion"][abertura["id"]] is not None
            color = "#007A59" if protegido else COLOR_SIN_PROTEGER
            for r, c in abertura["celdas"]:
                fig.add_shape(type="rect", x0=c*t, x1=(c+1)*t, y0=r*t, y1=(r+1)*t,
                              line={"color": color, "width": 3, "dash": "solid" if protegido else "dot"})
        for nombre, color in (("Abertura protegida por MAG", "#007A59"),
                              ("Abertura sin protección directa", COLOR_SIN_PROTEGER)):
            fig.add_scatter(x=[None], y=[None], name=nombre, mode="markers",
                            marker={"symbol": "square-open", "color": color})
    grupos = {}
    for dispositivo in resultado["instalacion"] or []:
        grupos.setdefault((dispositivo["u"], dispositivo["v"]), []).append(dispositivo)
    por_tipo = set()
    for (u, v), dispositivos in grupos.items():
        x, y = u * unidad, v * unidad
        for indice, d in enumerate(dispositivos):
            tipo = d["tipo"]
            color, simbolo = ESTILO_DISPOSITIVO[tipo]
            # Los desplazamientos de marcador son visuales; flecha y datos conservan el anclaje real.
            angulo_marcador = indice * 2 * math.pi / len(dispositivos)
            radio = 0.11 if len(dispositivos) > 1 else 0
            x_visual = x + radio * math.cos(angulo_marcador)
            y_visual = y + radio * math.sin(angulo_marcador)
            texto = f"{tipo} · {d['id']}<br>Posición real: ({x:.2f}, {y:.2f}) m"
            if d["abertura"] is not None:
                texto += f"<br>Abertura: {d['abertura']}"
            if d["orientacion_deg"] is not None:
                angulo = math.radians(d["orientacion_deg"])
                texto += f"<br>Orientación: {d['orientacion_deg']}°"
                fig.add_annotation(x=x + 0.7 * math.cos(angulo), y=y - 0.7 * math.sin(angulo),
                                   ax=x, ay=y, xref="x", yref="y", axref="x", ayref="y",
                                   arrowcolor=color, showarrow=True, arrowhead=3, text="")
            fig.add_scatter(x=[x_visual], y=[y_visual], mode="markers", name=tipo, legendgroup=tipo,
                            showlegend=tipo not in por_tipo, text=[texto], hovertemplate="%{text}<extra></extra>",
                            marker={"color": color, "symbol": simbolo, "size": 15, "line": {"color": "white", "width": 1}})
            por_tipo.add(tipo)
    fig.update_xaxes(range=[0, columnas*t], ticksuffix=" m", constrain="domain")
    fig.update_yaxes(range=[filas*t, 0], ticksuffix=" m", scaleanchor="x", constrain="domain")
    fig.update_layout(height=600, legend={"orientation": "h", "y": -0.08},
                      margin={"l": 10, "r": 10, "t": 15, "b": 35})
    return fig
