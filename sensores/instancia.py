"""Entrada v2 y validación de la instancia del MVP."""
from dataclasses import dataclass
from decimal import Decimal
from functools import cached_property
from hashlib import sha256
import json
import math

from jsonschema import Draft202012Validator, ValidationError

from sensores.carga import RAIZ, validar

TIPOS = ("MAG", "PIR", "PAN", "SIR")
SIMBOLOS = {"puerta": "P", "ventana": "V", "ventana_soleada": "S"}
LADOS = {"norte": (-1, 0), "sur": (1, 0), "este": (0, 1), "oeste": (0, -1)}
LIMITE_ENTERO = (1 << 62) - 1
ARCHIVO = "datos/estudio_40.v2.json"
Celda = tuple[int, int]
Punto = tuple[int, int]


class EntradaInvalida(ValueError):
    def __init__(self, errores):
        self.errores = list(errores)
        super().__init__("\n".join(self.errores))


@dataclass(frozen=True)
class Abertura:
    id: str
    tipo: str
    clase: str
    celdas: tuple[Celda, ...]
    lado: str

    @cached_property
    def punto(self) -> Punto:
        filas, columnas = zip(*self.celdas)
        dr, dc = LADOS[self.lado]
        return min(columnas) + max(columnas) + 1 + dc, min(filas) + max(filas) + 1 + dr


@dataclass(frozen=True)
class Dispositivo:
    tipo: str
    punto: Punto
    orientacion: int | None = None
    abertura: str | None = None
    soportes: tuple[Celda, ...] = ()

    @property
    def id(self):
        u, v = self.punto
        sufijo = self.abertura if self.tipo == "MAG" else self.orientacion
        base = f"{self.tipo}:{u}:{v}"
        return base if sufijo is None else f"{base}:{sufijo}"

    def registro(self):
        return {
            "id": self.id, "tipo": self.tipo, "u": self.punto[0], "v": self.punto[1],
            "orientacion_deg": self.orientacion, "abertura": self.abertura,
            "soportes": [list(celda) for celda in self.soportes],
        }


@dataclass(frozen=True)
class Instancia:
    configuracion: dict
    plano: tuple[str, ...]
    aberturas: tuple[Abertura, ...]
    costes: dict[str, int]
    capacidad_pan: int
    alcance_pir: float
    apertura_pir: float
    referencias: dict

    @cached_property
    def celdas(self):
        return {(r, c): t for r, fila in enumerate(self.plano) for c, t in enumerate(fila)}

    @cached_property
    def objetivos(self):
        return tuple(celda for celda, tipo in self.celdas.items() if tipo in ".R")

    @cached_property
    def muros(self):
        return frozenset(celda for celda, tipo in self.celdas.items() if tipo == "#")

    @cached_property
    def opacas(self):
        return tuple(celda for celda, tipo in self.celdas.items() if tipo in "#PVS")

    @property
    def recursos(self):
        return self.configuracion["recursos"]

    @property
    def modelo(self):
        return self.configuracion["modelo"]

    @property
    def resolucion(self):
        return self.configuracion["resolucion"]


def _leer(ruta):
    contenido = (RAIZ / ruta).read_bytes()
    return contenido.decode("utf-8"), sha256(contenido).hexdigest()


def centimos(valor):
    importe = Decimal(str(valor))
    if not importe.is_finite() or not 0 < importe <= LIMITE_ENTERO:
        raise ValueError("el precio debe ser positivo, finito y estar dentro del dominio")
    numerador, denominador = importe.as_integer_ratio()
    entero, resto = divmod(numerador * 100, denominador)
    if resto:
        raise ValueError("el precio debe ser exacto en céntimos")
    if entero > LIMITE_ENTERO:
        raise ValueError("el precio desborda el dominio entero")
    return entero


def _finito(valor):
    try:
        return math.isfinite(valor)
    except OverflowError:
        return False


def _estructura(configuracion):
    esquema, _ = _leer("datos/instancia.v2.schema.json")
    errores = Draft202012Validator(json.loads(esquema)).iter_errors(configuracion)
    return [f"{error.json_path}: {error.message}" for error in errores]


def _plano_y_aberturas(plano, aberturas, errores):
    if not plano or not plano[0] or any(len(fila) != len(plano[0]) for fila in plano):
        errores.append("El plano debe ser rectangular y no vacío")
    mapa = {(r, c): t for r, fila in enumerate(plano) for c, t in enumerate(fila)}
    if set(mapa.values()) - set("#.PVSR"):
        errores.append("El plano contiene símbolos desconocidos")
    usadas = set()
    ids = set()
    for abertura in aberturas:
        dr, dc = LADOS[abertura.lado]
        filas, cols = zip(*abertura.celdas)
        recta = len(set(filas if dr else cols)) == 1
        eje = cols if dr else filas
        if not recta or max(eje) - min(eje) + 1 != len(eje):
            errores.append(f"{abertura.id}: abertura no recta o discontinua")
        if abertura.id in ids or usadas.intersection(abertura.celdas):
            errores.append(f"{abertura.id}: identificador o celdas repetidos")
        ids.add(abertura.id)
        usadas.update(abertura.celdas)
        for r, c in abertura.celdas:
            if mapa.get((r, c)) != SIMBOLOS[abertura.tipo] or mapa.get((r + dr, c + dc)) not in (".", "R"):
                errores.append(f"{abertura.id}: celda o lado de montaje incompatible en {(r, c)}")
    if usadas != {celda for celda, tipo in mapa.items() if tipo in "PVS"}:
        errores.append("Las aberturas deben declarar exactamente las celdas P, V y S")


def cargar_instancia(escenario="estudio_40", ideal_centimos=None, maximo_centimos=None, *, ruta=ARCHIVO):
    contenido, hash_instancia = _leer(ruta)
    config = json.loads(contenido)
    errores = _estructura(config)
    if errores:
        raise EntradaInvalida(errores)
    if escenario != config["escenario"]:
        raise EntradaInvalida([f"Escenario no disponible: {escenario!r}"])
    recursos = config["recursos"]
    if ideal_centimos is not None:
        recursos["ideal_centimos"] = ideal_centimos
    if maximo_centimos is not None:
        recursos["maximo_centimos"] = maximo_centimos
    errores = _estructura(config)
    if errores:
        raise EntradaInvalida(errores)
    modelo, resolucion = config["modelo"], config["resolucion"]
    if not all(_finito(valor) for valor in (
        modelo["rf_m"], modelo["perdida_m_por_tramo"], resolucion["limite_s"],
    )):
        errores.append("Los parámetros físicos y temporales deben ser finitos")
    ideal, maximo = (recursos[campo] for campo in ("ideal_centimos", "maximo_centimos"))
    if ideal > maximo:
        errores.append("El presupuesto ideal supera el máximo")
    for campo in ("ideal_centimos", "maximo_centimos"):
        recursos[campo] = int(recursos[campo])
    for tipo in TIPOS:
        recursos["inventario"][tipo] = int(recursos["inventario"][tipo])
    for campo in modelo["pesos"]:
        modelo["pesos"][campo] = int(modelo["pesos"][campo])
    resolucion["semilla"] = int(resolucion["semilla"])
    resolucion["trabajadores"] = int(resolucion["trabajadores"])

    texto, hash_plano = _leer(config["plano"])
    plano = tuple(texto.splitlines())
    aberturas = tuple(Abertura(
        dato["id"], dato["tipo"], dato["clase"],
        tuple(tuple(map(int, celda)) for celda in dato["celdas"]), dato["lado"],
    ) for dato in config["aberturas"])
    _plano_y_aberturas(plano, aberturas, errores)

    texto, hash_catalogo = _leer(config["catalogo"])
    catalogo = json.loads(texto, parse_float=Decimal)
    try:
        validar(catalogo, "catalogo.schema.json")
    except ValidationError as error:
        raise EntradaInvalida([*errores, f"Catálogo: {error.message}"]) from error
    tipos = {dato["id"]: dato for dato in catalogo["dispositivos"]}
    if len(tipos) != len(catalogo["dispositivos"]) or set(TIPOS) - tipos.keys():
        raise EntradaInvalida([*errores, "Catálogo sin los cuatro tipos MVP o con identificadores repetidos"])
    costes = {}
    montajes = {"MAG": ("en_hueco", "puntual"), "PIR": ("pared", "sector"),
                "PAN": ("cualquiera", "ninguna"), "SIR": ("pared", "ninguna")}
    for tipo in TIPOS:
        dato = tipos[tipo]
        if (dato["montaje"], dato["cobertura"]["modelo"]) != montajes[tipo] or dato["orientable"] != (tipo == "PIR"):
            errores.append(f"{tipo}: semántica de montaje, cobertura u orientación incompatible")
        try:
            costes[tipo] = centimos(dato["coste"]["eur"])
        except (ValueError, ArithmeticError) as error:
            errores.append(f"{tipo}: {error}")
    pir = tipos["PIR"]["cobertura"]
    alcance, apertura = pir.get("alcance_m"), pir.get("apertura_h_deg")
    if alcance is None or not _finito(alcance) or alcance <= 0:
        errores.append("El alcance PIR debe ser positivo y finito")
    if apertura is None or not _finito(apertura) or not 0 < apertura <= 360:
        errores.append("La apertura PIR debe estar en (0, 360]")
    if set(tipos["PIR"].get("incompatible_con", [])) != {"radiador", "ventana_soleada"}:
        errores.append("El PIR debe declarar las dos incompatibilidades del MVP")
    capacidad = tipos["PAN"].get("max_dispositivos")
    if capacidad is None or not 0 <= capacidad <= LIMITE_ENTERO:
        errores.append("Capacidad PAN entera no negativa fuera del dominio o ausente")
    pesos = modelo["pesos"]
    cota = (pesos["cobertura"] * sum(fila.count(".") + fila.count("R") for fila in plano)
            + pesos["interiores"] * len(aberturas) + (pesos["coste"] + pesos["exceso"]) * (maximo + 1))
    # Acotar también expresiones de dominios brutos, antes de generar candidatos.
    libres = sum(fila.count(".") for fila in plano)
    cota_coeficientes = maximo + libres * (
        costes.get("PAN", 0) + 12 * costes.get("SIR", 0) + 96 * costes.get("PIR", 0)
    ) + len(aberturas) * costes.get("MAG", 0)
    cota_objetivo_modelo = 2 * cota + pesos["exceso"] * ideal
    if max(ideal, maximo, *recursos["inventario"].values(), *pesos.values(),
           cota_coeficientes, cota_objetivo_modelo) > LIMITE_ENTERO:
        errores.append("Recursos u objetivo desbordan el dominio entero del modelo")
    if errores:
        raise EntradaInvalida(errores)
    referencias = {
        "instancia": {"archivo": str(ruta), "sha256": hash_instancia},
        "plano": {"archivo": config["plano"], "sha256": hash_plano},
        "catalogo": {"archivo": config["catalogo"], "sha256": hash_catalogo},
    }
    return Instancia(config, plano, aberturas, costes, int(capacidad), float(alcance), float(apertura), referencias)
