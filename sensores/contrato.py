"""Validación estructural y semántica de resultados v2, sin depender de CP-SAT."""
import math

from sensores.carga import validar
from sensores.evaluacion import evaluar
from sensores.instancia import Abertura, Dispositivo, Instancia, _plano_y_aberturas

CON_INCUMBENTE = {"OPTIMAL", "FEASIBLE"}


class ResultadoInvalido(ValueError):
    """El documento tiene relaciones o garantías incoherentes."""


def explicar_dispositivos(instalacion, evaluacion, costes):
    roles = {"MAG": "Protección directa por contacto", "PIR": "Cobertura volumétrica",
             "PAN": "Central de la red", "SIR": "Señalización"}
    enlaces = {e["dispositivo_id"]: e for e in evaluacion["enlaces_rf"]}
    return {
        d["id"]: {"rol": roles[d["tipo"]], "coste_centimos": costes[d["tipo"]],
                  "abertura": d["abertura"], "enlace_rf": enlaces.get(d["id"]),
                  "perifericos": len(enlaces) if d["tipo"] == "PAN" else None,
                  "capacidad": evaluacion["capacidad_pan"] if d["tipo"] == "PAN" else None,
                  "cobertura": evaluacion["pir"].get(d["id"])}
        for d in instalacion
    }


def _verificar(condicion, mensaje):
    if not condicion:
        raise ResultadoInvalido(mensaje)


def _verificar_etapas(resolucion, incidencias):
    etapas = resolucion["etapas"]
    e1, e2, e3 = etapas
    publicada = resolucion["publicada"]
    for etapa in etapas:
        primaria = etapa["etapa"] == "E2"
        _verificar((etapa["criterio"], etapa["sentido"]) == (
            ("U_ext", "minimizar") if primaria else ("F", "maximizar")
        ), "Criterio y sentido incompatibles con la etapa")
        alcance = etapa["alcance_fallo"]
        _verificar(bool(etapa["incidencias"]) == (alcance is not None), "Incidencia sin alcance de fallo")
        if etapa["estado"] == "MODEL_INVALID":
            _verificar(alcance in {"compartido", "indeterminado"}, "Modelo inválido sin retirada de confianza")
        if alcance == "aislado":
            _verificar(etapa["etapa"] == "E3" and etapa["estado"] is None
                       and all(i["codigo"] == "ERROR_PISTA_E3" for i in etapa["incidencias"]),
                       "Incidencia declarada aislada sin atribución a la pista de E3")
        incumbente = etapa["incumbente"]
        if incumbente is not None:
            _verificar(etapa["estado"] in CON_INCUMBENTE and etapa["validez"] == "valida"
                       and etapa["consistencia"] == "consistente", "Incumbente de etapa sin contraste válido")
            _verificar(etapa["valor"] == incumbente[etapa["criterio"]], "Valor de etapa incompatible con su incumbente")
        else:
            _verificar(etapa["valor"] is None, "Valor de etapa sin incumbente contrastado")
            _verificar(etapa["estado"] not in CON_INCUMBENTE or etapa["alcance_fallo"] is not None,
                       "Estado con solución sin incumbente ni fallo registrado")
        if etapa["estado"] is not None:
            _verificar(etapa["motivo_no_ejecutada"] is None, "Estado bruto de una etapa marcada como no ejecutada")
        cota, valor = etapa["cota"], etapa["valor"]
        if cota is None:
            _verificar(etapa["gap_abs"] is None and etapa["gap_pct"] is None, "Gap sin cota")
        else:
            _verificar(valor is not None and abs(cota) < 2**53 and abs(valor) < 2**53,
                       "Cota sin precisión suficiente")
            _verificar(cota <= valor if etapa["etapa"] == "E2" else cota >= valor,
                       "Cota con sentido incompatible")
            diferencia = abs(cota - valor)
            _verificar(etapa["gap_abs"] == diferencia and etapa["gap_pct"] == 100 * diferencia / max(1, abs(valor)),
                       "Gap incompatible con cota y objetivo")

    if e2["estado"] is not None or e2["alcance_fallo"] is not None:
        _verificar(e1["estado"] == "INFEASIBLE", "E2 sin E1 infactible")
    if e3["estado"] is not None or e3["alcance_fallo"] is not None:
        _verificar(e2["estado"] == "OPTIMAL" and e2["incumbente"] is not None
                   and e2["incumbente"]["U_ext"] > 0, "E3 sin óptimo primario válido")
    if e2["incumbente"] is not None and e2["incumbente"]["U_ext"] == 0:
        _verificar(e2["alcance_fallo"] == "compartido" and e2["seleccion"] == "descartada",
                   "Contradicción E1/E2 sin descartar")
    if e2["incumbente"] is not None and e3["incumbente"] is not None:
        _verificar(e2["incumbente"]["U_ext"] == e3["incumbente"]["U_ext"],
                   "E3 no conserva el óptimo primario")
    if e3["estado"] == "INFEASIBLE" or (e3["estado"] == "OPTIMAL" and e3["incumbente"] is not None
            and e3["incumbente"]["F"] < e2["incumbente"]["F"]):
        _verificar(e3["alcance_fallo"] == "indeterminado" and e3["seleccion"] == "descartada",
                   "Contradicción E3 sin descartar")

    comprometida = any(e["alcance_fallo"] in {"compartido", "indeterminado"} for e in etapas) or any(
        i["codigo"] == "VALIDACION_FINAL" for i in incidencias
    )
    estricta = not comprometida and e1["estado"] == "INFEASIBLE"
    flexible = estricta and e2["estado"] == "INFEASIBLE"
    _verificar(resolucion["infactibilidad_estricta"] == estricta
               and resolucion["infactibilidad_flexible"] == flexible, "Pruebas públicas de infactibilidad incoherentes")
    resultado_global = resolucion["resultado"]
    _verificar((resultado_global == "infactibilidad_demostrada") == flexible,
               "Resultado global incompatible con la prueba de infactibilidad")
    _verificar(not comprometida or resultado_global == "error_interno",
               "Conclusiones comprometidas sin error interno")
    if publicada is None:
        _verificar(comprometida or all(e["incumbente"] is None for e in etapas),
                   "Incumbente fiable sin decisión de publicación")
    publicadas = [etapa["etapa"] for etapa in etapas if etapa["seleccion"] == "publicada"]
    _verificar(publicadas == ([publicada] if publicada else []), "Etapa publicada incoherente")
    garantias = dict.fromkeys(resolucion["garantias"], False)
    if publicada is not None:
        etapa = {"E1": e1, "E2": e2, "E3": e3}[publicada]
        _verificar(not comprometida and etapa["incumbente"] is not None, "Publicación sin incumbente fiable")
        _verificar((publicada == "E1" and resolucion["modalidad"] == "estricta") or
                   (publicada != "E1" and resolucion["modalidad"] == "flexible" and estricta),
                   "Modalidad incompatible con la etapa publicada")
        if publicada == "E3":
            _verificar(etapa["incumbente"]["F"] >= e2["incumbente"]["F"], "E3 empeora la reserva E2")
        if publicada == "E2" and e3["incumbente"] is not None:
            _verificar(e3["estado"] != "OPTIMAL" and e3["incumbente"]["F"] <= etapa["incumbente"]["F"],
                       "Se publicó E2 pese a un mejor incumbente de E3")
        garantias.update(
            factibilidad=True,
            optimo_estricto=publicada == "E1" and etapa["estado"] == "OPTIMAL",
            optimo_primario=publicada in ("E2", "E3") and e2["estado"] == "OPTIMAL",
            optimo_secundario=publicada == "E3" and etapa["estado"] == "OPTIMAL",
            optimo_lexicografico=publicada == "E3" and etapa["estado"] == "OPTIMAL",
        )
    _verificar(garantias == resolucion["garantias"], "Garantías incompatibles con la evidencia de las etapas")


def _instancia_efectiva(resultado):
    config = resultado["configuracion"]
    _verificar(config["escenario"] == resultado["escenario"] and config["aberturas"] == resultado["aberturas"],
               "Configuración efectiva de otro escenario o con otras aberturas")
    _verificar(config["recursos"]["ideal_centimos"] <= config["recursos"]["maximo_centimos"],
               "Presupuestos efectivos incompatibles")
    _verificar(config["plano"] == config["referencias"]["plano"]["archivo"]
               and config["catalogo"] == config["referencias"]["catalogo"]["archivo"],
               "Referencias incompatibles con la configuración efectiva")
    aberturas = tuple(Abertura(
        a["id"], a["tipo"], a["clase"], tuple(tuple(map(int, celda)) for celda in a["celdas"]), a["lado"],
    ) for a in config["aberturas"])
    plano = tuple(resultado["plano"])
    errores = []
    _plano_y_aberturas(plano, aberturas, errores)
    _verificar(not errores, f"Plano o aberturas efectivos inválidos: {errores}")
    return Instancia(config, plano, aberturas, config["costes_centimos"], config["capacidad_pan"],
                     config["alcance_pir_m"], config["apertura_pir_deg"], config["referencias"])


def _finitos(valor):
    if isinstance(valor, float):
        return math.isfinite(valor)
    if isinstance(valor, dict):
        return all(_finitos(campo) for campo in valor.values())
    if isinstance(valor, (list, tuple)):
        return all(_finitos(campo) for campo in valor)
    return True


def validar_resultado(resultado):
    """Valida la forma, la evidencia D11 y las relaciones D12/D13 por separado."""
    _verificar(_finitos(resultado), "El resultado contiene números no finitos")
    validar(resultado, "solucion.v2.schema.json")
    resolucion = resultado["resolucion"]
    _verificar(resultado["configuracion"] is not None or all(
        e["estado"] is None and e["alcance_fallo"] is None for e in resolucion["etapas"]
    ), "Etapa registrada sin configuración efectiva")
    incidencias = resultado["incidencias"]
    estado = resolucion["resultado"]
    if estado == "entrada_invalida":
        _verificar(resultado["configuracion"] is None and any(i["codigo"] == "ENTRADA_INVALIDA"
                   for i in incidencias), "Entrada inválida sin evidencia coherente")
    if estado in {"inconcluyente", "error_interno"}:
        hay_incidencias = bool(incidencias) or any(etapa["incidencias"] for etapa in resolucion["etapas"])
        _verificar(hay_incidencias == (estado == "error_interno"), "Estado global incompatible con incidencias")
    _verificar_etapas(resolucion, incidencias)
    instancia = _instancia_efectiva(resultado) if resultado["configuracion"] is not None else None
    instalacion = resultado["instalacion"]
    if instalacion is None:
        return
    ids = {d["id"] for d in instalacion}
    _verificar(len(ids) == len(instalacion), "IDs de dispositivo duplicados")
    dispositivos = tuple(Dispositivo(
        d["tipo"], (int(d["u"]), int(d["v"])),
        None if d["orientacion_deg"] is None else int(d["orientacion_deg"]),
        d["abertura"], tuple(tuple(map(int, celda)) for celda in d["soportes"]),
    ) for d in instalacion)
    _verificar(all(d.id == registro["id"] for d, registro in zip(dispositivos, instalacion)),
               "Identidad de dispositivo incompatible con sus campos")
    publicada = next(e for e in resolucion["etapas"] if e["etapa"] == resolucion["publicada"])
    errores, esperado = evaluar(instancia, dispositivos, resolucion["modalidad"] == "estricta")
    _verificar(not errores, f"Instalación semánticamente inválida: {errores}")
    diferencias = [k for k, valor in esperado.items() if resultado["evaluacion"][k] != valor]
    _verificar(not diferencias, f"Métricas o referencias incompatibles: {', '.join(diferencias)}")
    _verificar(publicada["incumbente"] == {k: esperado[k] for k in ("F", "U_ext")},
               "La instalación no corresponde al incumbente publicado")
    explicacion = resultado["explicacion"]
    _verificar(explicacion["exteriores_desprotegidas"] == esperado["exteriores_desprotegidas"]
               and explicacion["dispositivos"] == explicar_dispositivos(instalacion, esperado, instancia.costes),
               "Referencias o evidencias de la explicación incompatibles")
