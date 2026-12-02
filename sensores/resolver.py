"""Resolución y escritura de solucion.json (rol backend, por implementar).

Uso previsto (RF-B6):
    python -m sensores.resolver --escenario piso_90 --presupuesto 800 --salida soluciones/

Debe: resolver con límite de tiempo y semilla fija (RNF-B1, RNF-B2), guardar las soluciones
intermedias en `historial` con un CpSolverSolutionCallback (RF-B8), relajar R4 y rellenar
`explicacion` si no hay solución (RF-B4), y validar la salida contra datos/solucion.schema.json.
"""


def resolver(id_escenario, presupuesto_eur=None, **parametros):
    """Devuelve un dict que cumple datos/solucion.schema.json."""
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("resolver.py todavía no está implementado")
