"""EXP02: tres ejecuciones, con salida estructurada también ante fallos."""
import argparse
import csv
import json
import os
import platform
import subprocess
import sys
from hashlib import sha256
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from sensores.resolver import resolver


def memoria_bytes():
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes

        class Memoria(ctypes.Structure):
            _fields_ = [("longitud", wintypes.DWORD), ("carga", wintypes.DWORD)] + [
                (nombre, ctypes.c_ulonglong) for nombre in (
                    "fisica", "disponible", "pagina", "pagina_disponible",
                    "virtual", "virtual_disponible", "extendida",
                )
            ]

        datos = Memoria()
        datos.longitud = ctypes.sizeof(datos)
        return datos.fisica if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(datos)) else None
    try:
        return os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE")
    except (AttributeError, OSError, ValueError):
        return None


def entorno():
    def git(*args):
        try:
            return subprocess.check_output(["git", "--no-optional-locks", *args], cwd=RAIZ, text=True).strip()
        except (OSError, subprocess.CalledProcessError):
            return None

    versiones = {}
    for paquete in ("ortools", "jsonschema", "streamlit", "plotly", "pytest"):
        try:
            versiones[paquete] = version(paquete)
        except PackageNotFoundError:
            versiones[paquete] = None
    estado = git("status", "--porcelain")
    codigo = [RAIZ / "requirements.txt", Path(__file__).resolve(), *sorted((RAIZ / "sensores").glob("*.py")),
              *sorted((RAIZ / "datos").glob("*.v2.schema.json"))]
    huellas = {path.relative_to(RAIZ).as_posix(): sha256(path.read_bytes()).hexdigest() for path in codigo}
    return {
        "revision_git": git("rev-parse", "HEAD"), "estado_arbol_git": estado, "sha256_codigo": huellas,
        "python": platform.python_version(), "dependencias": versiones,
        "so": platform.platform(), "procesador": os.environ.get("PROCESSOR_IDENTIFIER", platform.processor()),
        "cpu_logicas": os.cpu_count(), "memoria_bytes": memoria_bytes(),
    }


def fila_resultado(maximo, resultado):
    resolucion = resultado["resolucion"]
    metricas = resultado["evaluacion"] or {}
    fila = {"ideal_centimos": 36000, "maximo_centimos": maximo, "resultado": resolucion["resultado"],
            "modalidad": resolucion["modalidad"], "publicada": resolucion["publicada"],
            "validacion": resultado["validacion"]["validez"], "consistencia": resultado["validacion"]["consistencia"]}
    fila.update({k: metricas.get(k) for k in ("K", "E", "margen_centimos", "C", "superficie_m2", "cobertura_pct",
                                              "R", "S", "X", "P_int", "P_ext", "U_ext", "F")})
    fila.update({tipo: uso["usado"] for tipo, uso in metricas.get("inventario", {}).items()})
    for tipo in ("MAG", "PIR", "PAN", "SIR"):
        fila.setdefault(tipo, None)
    fila.update(resolucion["garantias"])
    for etapa in resolucion["etapas"]:
        nombre = etapa["etapa"]
        fila.update({f"{nombre}_{k}": etapa[k] for k in ("estado", "valor", "cota", "gap_abs", "gap_pct", "tiempo_solver_s")})
    for tiempo in ("preparacion", "resolucion", "validacion_final", "total"):
        fila[f"{tiempo}_s"] = (resolucion["tiempos_s"] or {}).get(tiempo)
    return fila


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, default=RAIZ / "soluciones" / "experimentos_mvp")
    argumentos = parser.parse_args()
    argumentos.salida.mkdir(parents=True, exist_ok=True)
    metadata = entorno()
    filas = []
    for maximo in (36000, 45000, 60000):
        resultado = resolver("estudio_40", 36000, maximo)
        artefacto = {"experimento": "EXP02", "entorno": metadata, "resultado": resultado}
        (argumentos.salida / f"EXP02_{maximo // 100}.json").write_text(
            json.dumps(artefacto, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8"
        )
        fila = fila_resultado(maximo, resultado)
        filas.append(fila)
        print(f"{maximo // 100} EUR: {fila['resultado']} ({fila['modalidad']}), F={fila['F']}")
    with (argumentos.salida / "EXP02.csv").open("w", encoding="utf-8", newline="") as archivo:
        salida = csv.DictWriter(archivo, fieldnames=list(filas[0]))
        salida.writeheader()
        salida.writerows(filas)


if __name__ == "__main__":
    main()
