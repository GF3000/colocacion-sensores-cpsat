"""Frontend de Streamlit (rol frontend, esqueleto mínimo).

Arranque: streamlit run app.py
Lee soluciones/*.json (contrato datos/solucion.schema.json) y las muestra. Todo lo que falta
(plano 2D, comparación con el voraz, Pareto, vista 3D con Plotly, animación del historial)
está descrito en docs/arquitectura.md, sección "Rol 2".
"""
from pathlib import Path

import streamlit as st

from sensores import carga

st.set_page_config(page_title="Colocación de sensores", layout="wide")
st.title("Colocación óptima de sensores con CP-SAT")

ficheros = sorted((carga.RAIZ / "soluciones").glob("*.json"))
if not ficheros:
    st.warning("No hay soluciones en soluciones/. Genera el ejemplo con: python scripts/generar_ejemplo.py")
    st.stop()

ruta = st.selectbox("Solución", ficheros, format_func=lambda p: Path(p).name)
sol = carga.cargar_solucion(ruta)
if sol.get("ilustrativo"):
    st.info("Solución ilustrativa hecha a mano, no generada por el solver.")

m = sol["metricas"]
c1, c2, c3, c4 = st.columns(4)
c1.metric("Estado", sol["estado"])
c2.metric("Coste", f"{m['coste_eur']:.2f} €")
c3.metric("Cobertura", f"{m['cobertura_pct']:.1f} %")
c4.metric("Tiempo", f"{m['tiempo_s']:.2f} s")

# TODO (RF-F1, RF-F2): dibujar el plano con carga.cargar_plano(sol["plano"]), los dispositivos y la cobertura.
# TODO (RF-F6, RF-F7): pestaña 3D con Plotly y animación a partir de sol["historial"].
if sol["explicacion"]:
    st.subheader("Por qué no hay solución completa")
    for e in sol["explicacion"]:
        st.write(f"**{e['acceso']}** ({e['restriccion']}): {e['motivo']}")

with st.expander("solucion.json"):
    st.json(sol)
