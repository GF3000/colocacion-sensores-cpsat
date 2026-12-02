"""Frontend de Streamlit (rol frontend, esqueleto).

Arranque: streamlit run app.py

Habla con el backend solo a través de tres funciones (ver sensores/simulado.py):
escenarios(), resolver(escenario, presupuesto_eur, metodo) y pareto(escenario).
Mientras no exista el modelo se usa el backend simulado; el día de la integración basta con
cambiar BACKEND a "real".

Lo que falta (plano 2D, comparación con el voraz, Pareto, vista 3D con Plotly, animación del
historial) está descrito en docs/arquitectura.md, sección "Rol 2".
"""
import streamlit as st

from visor.plano2d import CONFIG_PNG, figura_plano

BACKEND = "simulado"  # "simulado" | "real"

if BACKEND == "simulado":
    from sensores import simulado as backend
else:  # el adaptador real (sensores/real.py) se crea al integrar
    from sensores import real as backend

st.set_page_config(page_title="Colocación de sensores", layout="wide")
st.title("Colocación óptima de sensores con CP-SAT")
if BACKEND == "simulado":
    st.caption("Backend SIMULADO: las soluciones son ejemplos fijos, no salen del solver.")

with st.sidebar:
    escenario = st.selectbox("Escenario", backend.escenarios())
    presupuesto = st.slider("Presupuesto (€)", 300, 1000, 450, step=50)
    metodo = st.radio("Método", ["cpsat", "voraz"], horizontal=True)

sol = backend.resolver(escenario, presupuesto, metodo)

m = sol["metricas"]
# Contenedor horizontal: las métricas pasan a la línea siguiente si no caben (no se cortan)
with st.container(horizontal=True, gap="large"):
    st.metric("Estado", sol["estado"], width="content")
    st.metric("Coste", f"{m['coste_eur']:.2f} €", width="content")
    st.metric("Cobertura", f"{m['cobertura_pct']:.1f} %", width="content")
    st.metric("Tiempo", f"{m['tiempo_s']:.2f} s", width="content")

# RF-F1, RF-F2, RF-F5: plano 2D (el PNG se descarga con el botón de la cámara)
st.plotly_chart(figura_plano(sol), use_container_width=True, config=CONFIG_PNG, theme=None)

# TODO (RF-F6, RF-F7): pestaña 3D con Plotly y animación a partir de sol["historial"].

if sol["explicacion"]:
    st.subheader("Por qué no hay solución completa")
    for e in sol["explicacion"]:
        st.write(f"**{e['acceso']}** ({e['restriccion']}): {e['motivo']}")

st.subheader("Frontera de Pareto (coste frente a cobertura)")
puntos = backend.pareto(escenario)
st.line_chart({"coste_eur": [p["coste_eur"] for p in puntos], "cobertura_pct": [p["cobertura_pct"] for p in puntos]},
              x="coste_eur", y="cobertura_pct")

with st.expander("solucion.json"):
    st.json(sol)
