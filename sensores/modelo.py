"""Construcción del modelo CP-SAT (rol backend, por implementar).

Variables x[i,j,k,φ] solo para combinaciones permitidas por R1 (RF-B1), restricciones R1-R8
con interruptor `activa` (RF-B2) y objetivo con pesos enteros (RF-B3).
"""


def construir_modelo(plano, catalogo, restricciones, escenario, cobertura, relajar_r4=False):
    """Devuelve (cp_model.CpModel, variables) listo para resolver."""
    raise NotImplementedError
