"""Protocolo E1/E2/E3 y publicación de instalaciones evaluadas."""
import json
import math
from time import monotonic

from ortools.sat.python import cp_model

from sensores.contrato import CON_INCUMBENTE, explicar_dispositivos, validar_resultado
from sensores.evaluacion import evaluar
from sensores.geometria import preparar
from sensores.instancia import TIPOS, EntradaInvalida, cargar_instancia
from sensores.modelo import construir_modelo

ETAPAS = ("E1", "E2", "E3")


def _incidencia(codigo, mensaje, categoria="tecnica", evidencia=None):
    return {"codigo": codigo, "categoria": categoria, "mensaje": mensaje, "evidencia": evidencia}


def _etapa(nombre):
    return {
        "etapa": nombre, "criterio": "U_ext" if nombre == "E2" else "F",
        "sentido": "minimizar" if nombre == "E2" else "maximizar", "estado": None,
        "motivo_no_ejecutada": "no_requerida", "valor": None, "cota": None, "gap_abs": None,
        "gap_pct": None, "tiempo_solver_s": None, "limite_solver_s": None, "validez": None, "consistencia": None,
        "seleccion": None, "incumbente": None, "alcance_fallo": None, "incidencias": [],
    }


def _error_etapa(registro, codigo, mensaje, evidencia=None, *, alcance="indeterminado"):
    registro["alcance_fallo"] = alcance
    registro["incidencias"].append(_incidencia(codigo, mensaje, evidencia=evidencia))


def _contrastar(solver, modelo, evaluacion):
    n = {celda: evaluacion["n"][celda[0]][celda[1]] for celda in modelo.n}
    comprobaciones = {
        campo: solver.value(getattr(modelo, campo)) == evaluacion[campo]
        for campo in ("K", "E", "U_ext", "F")
    }
    comprobaciones["n"] = all(solver.value(var) == n[celda] for celda, var in modelo.n.items())
    comprobaciones["c"] = all(solver.value(var) == (n[celda] > 0) for celda, var in modelo.cubiertas.items())
    comprobaciones["proteccion"] = all(
        solver.value(var) == (evaluacion["proteccion"][abertura] is not None)
        for abertura, var in modelo.proteccion.items()
    )
    return [clave for clave, coincide in comprobaciones.items() if not coincide]


def _cota(registro, cota):
    valor = registro["valor"]
    if not math.isfinite(cota) or abs(cota) >= 2**53 or abs(valor) >= 2**53:
        return
    if (registro["sentido"] == "minimizar" and cota > valor
            or registro["sentido"] == "maximizar" and cota < valor):
        return
    diferencia = abs(cota - valor)
    registro.update(cota=cota, gap_abs=diferencia, gap_pct=100 * diferencia / max(1, abs(valor)))


def ejecutar_etapa(instancia, relaciones, registro, limite, u_fijado=None, pista=()):
    """Devuelve el incumbente contrastado y si el fallo puede afectar a otros resultados."""
    nombre = registro["etapa"]
    if limite <= monotonic():
        registro["motivo_no_ejecutada"] = "tiempo_agotado"
        return None, False
    registro["motivo_no_ejecutada"] = None
    try:
        modelo = construir_modelo(instancia, relaciones, nombre, u_fijado)
        error = modelo.cp.validate()
        if error:
            _error_etapa(registro, "MODELO_INVALIDO", error)
            return None, True
        if pista:
            try:
                ids = {d.id for d in pista}
                for id_, variable in modelo.x.items():
                    modelo.cp.add_hint(variable, int(id_ in ids))
            except Exception as error:
                _error_etapa(registro, "ERROR_PISTA_E3", str(error), alcance="aislado")
                return None, False
        solver = cp_model.CpSolver()
        restante = limite - monotonic()
        if restante <= 0:
            registro["motivo_no_ejecutada"] = "tiempo_agotado_tras_construccion"
            return None, False
        registro["limite_solver_s"] = restante
        solver.parameters.max_time_in_seconds = restante
        solver.parameters.random_seed = instancia.resolucion["semilla"]
        solver.parameters.num_search_workers = instancia.resolucion["trabajadores"]
        solver.parameters.absolute_gap_limit = 0
        solver.parameters.relative_gap_limit = 0
        estado = solver.solve(modelo.cp)
        registro["estado"] = solver.status_name(estado)
        registro["tiempo_solver_s"] = solver.wall_time
    except Exception as error:
        _error_etapa(registro, "ERROR_SOLVER", str(error))
        return None, True
    if registro["estado"] not in CON_INCUMBENTE:
        if registro["estado"] == "MODEL_INVALID":
            _error_etapa(registro, "MODELO_INVALIDO", solver.response_stats())
            return None, True
        return None, False
    try:
        instalacion = tuple(d for d in relaciones.candidatos if solver.value(modelo.x[d.id]))
        errores, metricas = evaluar(instancia, instalacion, nombre == "E1", u_fijado)
        registro["validez"] = "invalida" if errores else "valida"
        if errores:
            _error_etapa(registro, "INSTALACION_INVALIDA", "Incumbente rechazado por el evaluador", errores, alcance="compartido")
            return None, True
        diferencias = _contrastar(solver, modelo, metricas)
        registro["consistencia"] = "inconsistente" if diferencias else "consistente"
        if diferencias:
            _error_etapa(registro, "METRICAS_INCONSISTENTES", "El solver y el evaluador discrepan", diferencias, alcance="compartido")
            return None, True
        registro["incumbente"] = {k: metricas[k] for k in ("F", "U_ext")}
        registro["valor"] = metricas[registro["criterio"]]
        _cota(registro, solver.best_objective_bound)
        return (instalacion, metricas), False
    except Exception as error:
        _error_etapa(registro, "ERROR_EVALUADOR", str(error))
        return None, True


def _diagnosticos(instancia, relaciones):
    costes = instancia.costes
    base = costes["PAN"] + costes["SIR"]
    exteriores = sum(a.clase == "exterior" for a in instancia.aberturas)
    maximo = instancia.recursos["maximo_centimos"]
    minimo = base + min(costes["MAG"], costes["PIR"])
    estricto = base + exteriores * costes["MAG"] if exteriores else minimo
    diagnosticos = []
    for codigo, cota, modalidad in (
        ("COSTE_MINIMO_GENERAL", minimo, "ambas"), ("COSTE_MINIMO_ESTRICTO", estricto, "estricta"),
    ):
        if cota > maximo:
            diagnosticos.append(_incidencia(codigo, "La cota inferior de coste supera el máximo",
                                            "causa_suficiente", {"modalidad": modalidad, "cota": cota, "maximo": maximo}))
    tipos = {d.tipo for d in relaciones.candidatos}
    inventario = instancia.recursos["inventario"]
    for tipo in ("PAN", "SIR"):
        if tipo not in tipos or not inventario[tipo]:
            diagnosticos.append(_incidencia("INFRAESTRUCTURA_NO_DISPONIBLE", f"Falta {tipo}",
                                            "causa_suficiente", {"tipo": tipo, "modalidad": "ambas"}))
    if exteriores > inventario["MAG"]:
        diagnosticos.append(_incidencia("INVENTARIO_MAG_ESTRICTO", "El inventario MAG no cubre todas las exteriores",
                                        "causa_suficiente", {"modalidad": "estricta", "exteriores": exteriores,
                                                             "inventario_mag": inventario["MAG"]}))
    mag_disponibles = {d.abertura for d in relaciones.candidatos if d.tipo == "MAG"}
    faltan = [a.id for a in instancia.aberturas if a.clase == "exterior" and a.id not in mag_disponibles]
    if faltan:
        diagnosticos.append(_incidencia("EXTERIORES_SIN_MAG_ADMISIBLE", "Aberturas exteriores sin candidato MAG",
                                        "causa_suficiente", {"modalidad": "estricta", "aberturas": faltan}))
    if relaciones.descartes_termicos:
        diagnosticos.append(_incidencia("DESCARTES_TERMICOS", "Candidatos PIR descartados por la regla térmica",
                                        "factor_limitante", relaciones.descartes_termicos))
    return diagnosticos


def _respuesta(escenario):
    return {
        "version": "2", "escenario": escenario, "metodo": "cpsat", "procedencia": "computacional",
        "configuracion": None, "plano": None, "aberturas": None, "instalacion": None, "evaluacion": None,
        "validacion": {"validez": None, "consistencia": None},
        "resolucion": {
            "resultado": "inconcluyente", "modalidad": None, "publicada": None,
            "infactibilidad_estricta": False, "infactibilidad_flexible": False,
            "garantias": {"factibilidad": False, "optimo_estricto": False,
                          "optimo_primario": False, "optimo_secundario": False, "optimo_lexicografico": False},
            "tiempos_s": None, "etapas": [_etapa(nombre) for nombre in ETAPAS],
        },
        "explicacion": {"resumen": None, "diagnosticos": [], "exteriores_desprotegidas": None, "dispositivos": None},
        "incidencias": [],
    }


def _retirar_pruebas(resolucion):
    resolucion.update(infactibilidad_estricta=False, infactibilidad_flexible=False)


def _protocolo(instancia, relaciones, resultado, limite):
    resolucion = resultado["resolucion"]
    e1, e2, e3 = resolucion["etapas"]
    candidato, _ = ejecutar_etapa(instancia, relaciones, e1, limite)
    if candidato is not None:
        return "E1", candidato
    if e1["estado"] != "INFEASIBLE":
        return None, None
    resolucion["infactibilidad_estricta"] = True
    reserva, comprometido = ejecutar_etapa(instancia, relaciones, e2, limite)
    if comprometido:
        _retirar_pruebas(resolucion)
        return None, None
    if e2["estado"] == "INFEASIBLE":
        resolucion.update(infactibilidad_flexible=True, resultado="infactibilidad_demostrada")
    if reserva is None:
        return None, None
    if reserva[1]["U_ext"] == 0:
        _error_etapa(e2, "CONTRADICCION_E1_E2",
                     "E2 encontró una instalación que cumple la condición estricta", alcance="compartido")
        _retirar_pruebas(resolucion)
        e2["seleccion"] = "descartada"
        e3["motivo_no_ejecutada"] = "contradiccion_e1_e2"
        return None, None
    if e2["estado"] != "OPTIMAL":
        return "E2", reserva

    candidato, comprometido = ejecutar_etapa(instancia, relaciones, e3, limite, reserva[1]["U_ext"], reserva[0])
    if e3["estado"] == "INFEASIBLE" or (candidato is not None and
            e3["estado"] == "OPTIMAL" and candidato[1]["F"] < reserva[1]["F"]):
        _error_etapa(e3, "CONTRADICCION_E3", "El resultado de E3 contradice el incumbente validado de E2")
        comprometido = True
    if comprometido:
        _retirar_pruebas(resolucion)
        e2["seleccion"] = e3["seleccion"] = "descartada"
        return None, None
    if candidato is not None and (e3["estado"] == "OPTIMAL" or candidato[1]["F"] > reserva[1]["F"]):
        e2["seleccion"] = "superada"
        return "E3", candidato
    if candidato is not None:
        e3["seleccion"] = "descartada"
    else:
        resultado["incidencias"].append(_incidencia(
            "RECUPERACION_E2", "Se conserva el incumbente verificado de E2 y su garantía primaria",
            "recuperacion", {"estado_e3": e3["estado"], "motivo": e3["motivo_no_ejecutada"],
                             "alcance_fallo": e3["alcance_fallo"]},
        ))
    return "E2", reserva


def resolver_instancia(instancia, inicio=None):
    inicio = monotonic() if inicio is None else inicio
    config = instancia.configuracion
    resultado = _respuesta(config["escenario"])
    resultado["configuracion"] = {**config, "referencias": instancia.referencias, "costes_centimos": instancia.costes,
                                   "capacidad_pan": instancia.capacidad_pan, "alcance_pir_m": instancia.alcance_pir,
                                   "apertura_pir_deg": instancia.apertura_pir,
                                   "absolute_gap_limit": 0, "relative_gap_limit": 0}
    resultado["plano"] = list(instancia.plano)
    resultado["aberturas"] = config["aberturas"]
    relaciones = preparar(instancia)
    resultado["configuracion"]["candidatos_por_tipo"] = {
        tipo: sum(d.tipo == tipo for d in relaciones.candidatos) for tipo in TIPOS
    }
    resultado["explicacion"]["diagnosticos"] = _diagnosticos(instancia, relaciones)
    inicio_resolucion = monotonic()
    etapa, candidato = _protocolo(instancia, relaciones, resultado, inicio_resolucion + instancia.resolucion["limite_s"])
    fin_resolucion = monotonic()
    resolucion = resultado["resolucion"]
    e1, e2, e3 = resolucion["etapas"]
    if candidato is not None:
        instalada, evaluacion = candidato
        try:
            errores, nueva = evaluar(instancia, instalada, etapa == "E1")
        except Exception as error:
            errores, nueva = [("ERROR_EVALUADOR", str(error))], None
        if errores or nueva != evaluacion:
            _retirar_pruebas(resolucion)
            {"E1": e1, "E2": e2, "E3": e3}[etapa]["seleccion"] = "descartada"
            resultado["incidencias"].append(_incidencia("VALIDACION_FINAL", "La evaluación final no confirmó el resultado",
                                                       evidencia=errores))
        else:
            finales = {"E1": e1, "E2": e2, "E3": e3}
            finales[etapa]["seleccion"] = "publicada"
            estricto = etapa == "E1"
            secundario = etapa == "E3" and e3["estado"] == "OPTIMAL"
            resolucion.update(resultado="instalacion_disponible", publicada=etapa,
                              modalidad="estricta" if estricto else "flexible")
            resolucion["garantias"].update(
                factibilidad=True, optimo_estricto=estricto and e1["estado"] == "OPTIMAL",
                optimo_primario=not estricto and e2["estado"] == "OPTIMAL",
                optimo_secundario=secundario, optimo_lexicografico=secundario,
            )
            resultado.update(instalacion=[d.registro() for d in instalada], evaluacion=evaluacion,
                             validacion={"validez": "valida", "consistencia": "consistente"})
            resultado["explicacion"]["exteriores_desprotegidas"] = evaluacion["exteriores_desprotegidas"]
            resultado["explicacion"]["dispositivos"] = explicar_dispositivos(resultado["instalacion"], evaluacion, instancia.costes)
    if resultado["instalacion"] is None and (resultado["incidencias"] or any(
        registro["incidencias"] for registro in resolucion["etapas"]
    )):
        resolucion["resultado"] = "error_interno"
    resultado["explicacion"]["resumen"] = {
        "instalacion_disponible": "Instalación evaluada. Solo la protección exterior puede flexibilizarse.",
        "infactibilidad_demostrada": "CP-SAT demostró infactibilidad en las modalidades estricta y flexible.",
        "inconcluyente": "La búsqueda terminó sin una instalación publicable ni prueba de infactibilidad global.",
        "error_interno": "Se detectó una incidencia técnica o una inconsistencia.",
    }[resolucion["resultado"]]
    fin_total = monotonic()
    resolucion["tiempos_s"] = {"preparacion": inicio_resolucion - inicio,
                               "resolucion": fin_resolucion - inicio_resolucion,
                               "validacion_final": fin_total - fin_resolucion, "total": fin_total - inicio}
    validar_resultado(resultado)
    fin_validacion = monotonic()
    resolucion["tiempos_s"].update(
        validacion_final=fin_validacion - fin_resolucion, total=fin_validacion - inicio,
    )
    return resultado


def resolver(id_escenario="estudio_40", ideal_centimos=None, maximo_centimos=None):
    inicio = monotonic()
    try:
        instancia = cargar_instancia(id_escenario, ideal_centimos, maximo_centimos)
        return resolver_instancia(instancia, inicio)
    except (EntradaInvalida, json.JSONDecodeError) as error:
        estado, codigo, categoria = "entrada_invalida", "ENTRADA_INVALIDA", "entrada"
        detalles = getattr(error, "errores", [str(error)])
    except Exception as error:
        estado, codigo, categoria = "error_interno", "ERROR_RESOLUCION", "tecnica"
        detalles = [str(error)]
    resultado = _respuesta(id_escenario if isinstance(id_escenario, str) else repr(id_escenario))
    resultado["resolucion"]["resultado"] = estado
    resultado["explicacion"]["resumen"] = detalles[0]
    resultado["incidencias"].append(_incidencia(codigo, detalles[0], categoria, detalles))
    validar_resultado(resultado)
    return resultado
