# Colocación óptima de sensores de seguridad con CP-SAT

Proyecto en grupo de **A14 Modelos de razonamiento** (Máster Universitario en Inteligencia Artificial, UPM, 2026-27).

Dado el plano de una vivienda y el catálogo de un kit de alarma, el sistema decide **dónde colocar y cómo orientar cada dispositivo**. Tiene que proteger todas las puertas y ventanas sin pasarse del presupuesto ni violar restricciones físicas: línea de visión, alcance de radio y falsas alarmas. Es un problema de optimización con restricciones (COP) resuelto con [CP-SAT de Google OR-Tools](https://developers.google.com/optimization/cp/cp_solver), y se visualiza con una app de Streamlit con vista 3D en Plotly.

**Presentación: 9-dic-2026.** Arquitectura, requisitos y calendario completos en [`docs/arquitectura.md`](docs/arquitectura.md).

## Dos roles en paralelo

| Rol | Trabaja en | Entrega |
| --- | --- | --- |
| **Backend** (modelo razonador) | `sensores/` | `solucion.json` válidas para los 3 escenarios, voraz de referencia, barridos de Pareto |
| **Frontend** (visualización y presentación) | `app.py` | App de Streamlit (2D, comparación, Pareto, 3D y animación), diapositivas y vídeo de respaldo |

Los dos roles **solo comparten el contrato** [`datos/solucion.schema.json`](datos/solucion.schema.json). El frontend puede empezar ya con la solución de ejemplo [`soluciones/ejemplo_estudio_40.json`](soluciones/ejemplo_estudio_40.json), sin esperar al modelo. Esa solución es ilustrativa, hecha a mano.

## Empezar

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    ·    Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
pytest                                  # comprueba datos, planos y contrato
python scripts/generar_ejemplo.py       # regenera la solución de ejemplo
streamlit run app.py                    # abre el visor (esqueleto)
```

## Estructura

```
datos/        catálogo de dispositivos, restricciones del modelo y sus esquemas (JSON Schema 2020-12)
              + solucion.schema.json, el contrato entre backend y frontend
planos/       planos de los escenarios en texto (# muro, . libre, P puerta, V ventana, S ventana soleada, R radiador)
sensores/     backend: carga.py (hecho), geometria, modelo, resolver, voraz, experimentos (por hacer)
soluciones/   soluciones precalculadas (de momento, el ejemplo)
app.py        frontend de Streamlit (esqueleto)
scripts/      utilidades (generar_ejemplo.py)
tests/        pytest
docs/         arquitectura y requisitos, propuesta inicial
```

## Estado

- [x] Catálogo de 8 tipos de dispositivo Ajax con datos de sus fichas oficiales (`datos/catalogo_ajax.json`)
- [x] Restricciones R1-R8, objetivo, escenarios y análisis de sensibilidad (`datos/restricciones.json`)
- [x] Contrato `solucion.json` con esquema y ejemplo
- [x] Plano del estudio de 40 m²
- [ ] Planos del piso de 90 m² y del chalet de 200 m²
- [ ] Backend: geometría, modelo CP-SAT, resolver, voraz, experimentos
- [ ] Frontend: plano 2D, comparación, Pareto, vista 3D, animación del solver
- [ ] Diapositivas y vídeo de respaldo

## Datos

Se usa el catálogo de **Ajax Systems** porque publica fichas técnicas completas; Verisure no publica fichas ni vende dispositivos sueltos. Cada dispositivo enlaza su ficha en `fuente_ficha`. Los precios son de una tienda española, consultados el 1-dic-2026 en semana de ofertas, y tres de ellos son estimaciones marcadas como `"tipo": "estimacion"`. Los parámetros sin fuente externa (alcance de radio interior, presupuestos, pesos) son supuestos de diseño listados en `docs/arquitectura.md`.
