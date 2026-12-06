"""Interfaz local del MVP y archivo de ejemplos ilustrativos."""
import json
from decimal import Decimal

import streamlit as st

from sensores import simulado
from sensores.instancia import EntradaInvalida, cargar_instancia, centimos
from sensores.resolver import resolver
from visor.plano2d import CONFIG_PNG, figura_plano, figura_v2


def mostrar_resultado(resultado):
    resolucion = resultado["resolucion"]
    evaluacion = resultado["evaluacion"]
    configuracion = resultado["configuracion"]
    explicacion = resultado["explicacion"]
    st.subheader(resolucion["resultado"].replace("_", " ").capitalize())
    if resolucion["resultado"] in {"error_interno", "entrada_invalida"}:
        st.error(explicacion["resumen"])
    elif resolucion["resultado"] == "inconcluyente":
        st.warning(explicacion["resumen"])
    else:
        st.write(explicacion["resumen"])
    if configuracion:
        recursos = configuracion["recursos"]
        st.caption(f"Presupuestos del resultado · Ideal {recursos['ideal_centimos'] / 100:.2f} € · "
                   f"Máximo {recursos['maximo_centimos'] / 100:.2f} €")
    if any(e["alcance_fallo"] in {"compartido", "indeterminado"} for e in resolucion["etapas"]):
        st.warning("Las etapas se conservan como trazabilidad. Sus conclusiones comprometidas se han retirado.")
    if resolucion["infactibilidad_estricta"]:
        st.info("Infactibilidad estricta demostrada por CP-SAT.")
    if evaluacion is not None:
        columnas = st.columns(4)
        columnas[0].metric("Coste verificado", f"{evaluacion['K'] / 100:.2f} €")
        cobertura = evaluacion["cobertura_pct"]
        columnas[1].metric("Cobertura", "—" if cobertura is None else f"{cobertura:.1f} %")
        columnas[2].metric("Exteriores protegidas", f"{evaluacion['P_ext']} / {evaluacion['total_ext']}")
        columnas[3].metric("Objetivo F", evaluacion["F"])
        st.write(f"Modalidad: {resolucion['modalidad']} · Etapa publicada: {resolucion['publicada']}")
        garantias = {
            "optimo_estricto": "Óptimo estricto", "optimo_primario": "Máxima protección exterior",
            "optimo_secundario": "Óptimo secundario condicionado",
            "optimo_lexicografico": "Óptimo lexicográfico",
        }
        demostradas = [texto for clave, texto in garantias.items() if resolucion["garantias"][clave]]
        st.caption(" · ".join(demostradas) if demostradas else "Factibilidad verificada")
        if explicacion["exteriores_desprotegidas"]:
            st.write("Exteriores sin protección directa: " + ", ".join(explicacion["exteriores_desprotegidas"]))
        with st.expander("Evidencias por dispositivo"):
            for id_, evidencia in explicacion["dispositivos"].items():
                st.write(f"{id_} · {evidencia['rol']} · {evidencia['coste_centimos'] / 100:.2f} €")
                if evidencia["abertura"] is not None:
                    st.caption(f"Abertura: {evidencia['abertura']}")
                if evidencia["perifericos"] is not None:
                    st.caption(f"Periféricos: {evidencia['perifericos']} de {evidencia['capacidad']}")
                enlace = evidencia["enlace_rf"]
                if enlace is not None:
                    st.caption(f"RF: {enlace['distancia_m']:.2f} m · {enlace['tramos_muro']} tramos de muro · "
                               f"{enlace['distancia_efectiva_m']:.2f} m efectivos")
                cobertura_pir = evidencia["cobertura"]
                if cobertura_pir is not None:
                    st.caption(f"Celdas cubiertas: {cobertura_pir['individual']} · Exclusivas: "
                               f"{cobertura_pir['exclusiva']} · Compartidas: {cobertura_pir['compartida']}")
    if resultado["plano"]:
        st.plotly_chart(figura_v2(resultado), config=CONFIG_PNG, theme=None)
    st.dataframe([
        {"Etapa": e["etapa"], "Estado": e["estado"] or e["motivo_no_ejecutada"],
         "Criterio": e["criterio"], "Valor": e["valor"], "Cota": e["cota"],
         "Tiempo (s)": e["tiempo_solver_s"], "Alcance del fallo": e["alcance_fallo"]}
        for e in resolucion["etapas"]
    ], hide_index=True)
    for incidencia in resultado["incidencias"] + explicacion["diagnosticos"] + [
        i for etapa in resolucion["etapas"] for i in etapa["incidencias"]
    ]:
        st.write(f"{incidencia['categoria']} · {incidencia['mensaje']}")
    st.download_button("Descargar resultado JSON", json.dumps(resultado, ensure_ascii=False, indent=2),
                       "solucion.v2.json", "application/json")


def mostrar_archivo():
    st.info("Ejemplos ilustrativos de archivo. Carecen de garantías de CP-SAT.")
    escenario = st.selectbox("Escenario ilustrativo", simulado.escenarios())
    metodo = st.selectbox("Etiqueta histórica", simulado.METODOS)
    ejemplos = {s["parametros"]["presupuesto_eur"]: s for s in simulado.ejemplos_ilustrativos(escenario, metodo)}
    if not ejemplos:
        st.warning("No hay ejemplos de archivo para esta combinación.")
        return
    presupuesto = st.selectbox("Presupuesto del ejemplo (€)", sorted(ejemplos))
    resultado = ejemplos[presupuesto]
    st.plotly_chart(figura_plano(resultado), config=CONFIG_PNG, theme=None)
    with st.expander("JSON ilustrativo v1"):
        st.json(resultado)


def main():
    st.set_page_config(page_title="Colocación de sensores", layout="wide")
    st.title("Colocación de sensores con CP-SAT")
    vista = st.sidebar.radio("Vista", ["Resolución real", "Archivo ilustrativo"])
    if vista == "Archivo ilustrativo":
        mostrar_archivo()
        return
    try:
        instancia = cargar_instancia()
    except (EntradaInvalida, OSError, ValueError) as error:
        st.error(f"No se pudo cargar la instancia: {error}")
        return
    st.caption("Estudio de 40 m² · Prototipo de modelización")
    with st.form("resolver"):
        izquierda, derecha = st.columns(2)
        ideal = izquierda.number_input("Presupuesto ideal (€)", min_value=0.0, step=1.0, format="%.2f",
                                       value=instancia.recursos["ideal_centimos"] / 100)
        maximo = derecha.number_input("Presupuesto máximo (€)", min_value=0.0, step=1.0, format="%.2f",
                                        value=instancia.recursos["maximo_centimos"] / 100)
        enviar = st.form_submit_button("Resolver con CP-SAT")
    if enviar:
        try:
            importes = [centimos(Decimal(str(valor))) if valor else 0 for valor in (ideal, maximo)]
        except (ValueError, ArithmeticError):
            st.session_state.pop("resultado", None)
            st.error("Introduce importes en euros con un máximo de dos decimales.")
        else:
            with st.spinner("Resolviendo y contrastando la instalación…"):
                st.session_state["resultado"] = resolver(instancia.configuracion["escenario"], *importes)
    if "resultado" in st.session_state:
        mostrar_resultado(st.session_state["resultado"])


if __name__ == "__main__":
    main()
