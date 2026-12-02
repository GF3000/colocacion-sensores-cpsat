# Colocación óptima de sensores de seguridad con CP-SAT

Proyecto en grupo de **A14 Modelos de razonamiento** (Máster Universitario en Inteligencia Artificial, UPM, 2026-27).

Dado el plano de una vivienda y el catálogo de un kit de alarma, el sistema decide **dónde colocar y cómo orientar cada dispositivo**. Tiene que proteger todas las puertas y ventanas sin pasarse del presupuesto ni violar restricciones físicas: línea de visión, alcance de radio y falsas alarmas. Es un problema de optimización con restricciones (COP) resuelto con [CP-SAT de Google OR-Tools](https://developers.google.com/optimization/cp/cp_solver), y se visualiza con una app de Streamlit con vista 3D en Plotly.

**Presentación: 9-dic-2026.** Arquitectura, requisitos y calendario completos en [`docs/arquitectura.md`](docs/arquitectura.md).

## Dos roles en paralelo

| Rol | Trabaja en | Entrega |
| --- | --- | --- |
| **Backend** (modelo razonador) | `sensores/` | `solucion.json` válidas para los 3 escenarios, voraz de referencia, barridos de Pareto |
| **Frontend** (visualización y presentación) | `app.py` | App de Streamlit (2D, comparación, Pareto, 3D y animación), diapositivas y vídeo de respaldo |

Los dos roles **solo comparten el contrato** [`datos/solucion.schema.json`](datos/solucion.schema.json) y una interfaz de tres funciones: `escenarios()`, `resolver(escenario, presupuesto_eur, metodo)` y `pareto(escenario)`.

El frontend puede trabajar ya, sin modelo, con el **backend simulado** [`sensores/simulado.py`](sensores/simulado.py). Este backend devuelve soluciones de ejemplo fijas de `soluciones/`, que son ilustrativas y están hechas a mano:

- `ejemplo_estudio_40.json`: CP-SAT con 450 €. Queda RELAJADO, con la ventana soleada sin proteger, y tiene historial.
- `ejemplo_estudio_40_completa.json`: CP-SAT con 500 €. Sale OPTIMAL y tiene historial de 4 fotogramas.
- `ejemplo_estudio_40_voraz.json`: voraz con 450 €. Con tan poco dinero coincide con CP-SAT.
- `ejemplo_estudio_40_voraz_600.json`: voraz con 600 €. Cubre más superficie que CP-SAT, pero gasta en PIR y deja la ventana soleada sin proteger.

Los PIR de los ejemplos van en diagonal desde las esquinas, como los coloca un instalador.
- `pareto_estudio_40.csv`: barrido de presupuesto.

El día de la integración, en `app.py` se cambia `BACKEND = "simulado"` por `"real"`.

## Empezar

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    ·    Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
pytest                                  # comprueba datos, planos, contrato y backend simulado
python scripts/generar_ejemplo.py       # regenera las soluciones de ejemplo del backend simulado
streamlit run app.py                    # abre el visor (con el backend simulado)
```

## Estructura

```
datos/        catálogo de dispositivos, restricciones del modelo y sus esquemas (JSON Schema 2020-12)
              + solucion.schema.json, el contrato entre backend y frontend
planos/       planos de los escenarios en texto (# muro, . libre, P puerta, V ventana, S ventana soleada, R radiador)
sensores/     backend: carga.py y simulado.py (hechos); geometria, modelo, resolver, voraz, experimentos (por hacer)
soluciones/   soluciones precalculadas (de momento, los ejemplos del backend simulado y su barrido de Pareto)
app.py        frontend de Streamlit (métricas, explicación y Pareto con el backend simulado)
scripts/      utilidades (generar_ejemplo.py)
tests/        pytest
docs/         arquitectura y requisitos, propuesta inicial
```

## Estado

- [x] Catálogo de 8 tipos de dispositivo Ajax con datos de sus fichas oficiales (`datos/catalogo_ajax.json`)
- [x] Restricciones R1-R8, objetivo, escenarios y análisis de sensibilidad (`datos/restricciones.json`)
- [x] Contrato `solucion.json` con esquema y ejemplo
- [x] Plano del estudio de 40 m²
- [x] Backend simulado para que el frontend trabaje sin modelo (`sensores/simulado.py`)
- [ ] Planos del piso de 90 m² y del chalet de 200 m²
- [ ] Backend: geometría, modelo CP-SAT, resolver, voraz, experimentos
- [ ] Frontend: plano 2D, comparación, vista 3D, animación del solver (ya muestra métricas, explicación y una curva de Pareto simple)
- [ ] Diapositivas y vídeo de respaldo

## Datos

Se usa el catálogo de **Ajax Systems** porque publica fichas técnicas completas; Verisure no publica fichas ni vende dispositivos sueltos. Cada dispositivo enlaza su ficha en `fuente_ficha`. Los precios son de una tienda española, consultados el 1-dic-2026 en semana de ofertas, y tres de ellos son estimaciones marcadas como `"tipo": "estimacion"`. Los parámetros sin fuente externa (alcance de radio interior, presupuestos, pesos) son supuestos de diseño listados en `docs/arquitectura.md`.
