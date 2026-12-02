"""Precálculo geométrico (rol backend, por implementar).

Para cada celda libre, tipo de dispositivo y orientación, calcula qué celdas cubre
(sector, rayo o sector acústico, con línea de visión por Bresenham que no atraviesa muros)
y qué elementos incompatibles (ventana soleada, radiador) quedan dentro de su campo (R5, R7).
Ver docs/arquitectura.md, módulo geometria.py.
"""


def matriz_cobertura(plano, catalogo, restricciones):
    """Devuelve {(fila, columna, id_tipo, orientacion_deg): set((fila, columna), ...)}."""
    raise NotImplementedError
