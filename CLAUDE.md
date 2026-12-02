# Colocación óptima de sensores con CP-SAT (A14 Modelos de razonamiento, MUIA UPM)

Proyecto en grupo. Un COP decide dónde colocar y orientar los dispositivos de un kit de alarma en el plano de una vivienda; se resuelve con CP-SAT (OR-Tools) y se muestra en una app de Streamlit con vista 3D en Plotly. **Presentación con demo: 9-dic-2026.** La memoria (artículo de congreso de 8 páginas) tiene fecha por confirmar.

Antes de cambiar algo, lee `docs/arquitectura.md`: módulos, requisitos (RF-B*, RF-F*), criterios de aceptación, calendario y supuestos.

## Roles y fronteras
- **Backend** (`sensores/`): carga → geometría (línea de visión, matriz de cobertura) → modelo CP-SAT (R1-R8 + objetivo) → resolver (escribe `solucion.json`, con `historial` y `explicacion`) + voraz + experimentos.
- **Frontend** (`app.py`): solo **lee** `solucion.json` y el plano. Nunca importa `modelo.py` ni `geometria.py` para dibujar; si necesita algo que no está en la solución, se añade al contrato.
- **Interfaz del backend** (la usa `app.py`):
  - `escenarios()`
  - `resolver(escenario, presupuesto_eur, metodo)`, que devuelve un dict válido según el contrato
  - `pareto(escenario)`, que devuelve filas con las columnas `escenario, metodo, presupuesto_eur, coste_eur, cobertura_pct, accesos_protegidos, objetivo, tiempo_s, ilustrativo`

  `sensores/simulado.py` la cumple con los ejemplos de `soluciones/`. El backend real la expondrá en `sensores/real.py` (adaptador sobre `resolver`, `voraz` y `experimentos`), y `app.py` solo cambia `BACKEND = "simulado"` por `"real"`.
- **Contrato** = `datos/solucion.schema.json`. Cambiarlo es una decisión de los dos roles: se actualiza el esquema, `scripts/generar_ejemplo.py`, los ejemplos de `soluciones/` y la tabla del contrato en `docs/arquitectura.md`, todo en el mismo commit.

## Convenciones
- Todo en castellano: código (nombres), comentarios, documentos y mensajes de commit.
- **Ningún número del problema en el código**: alcances, ángulos, costes, presupuestos y pesos salen de `datos/*.json`. Las unidades van en el nombre del campo (`_m`, `_deg`, `_eur`, `_s`).
- Todo JSON se valida contra su esquema (`sensores/carga.py: validar`). Los esquemas son JSON Schema 2020-12.
- Coordenadas: `fila` hacia abajo, `columna` hacia la derecha, desde 0. Celda de `tamano_celda_m` (0,5 m). `orientacion_deg`: 0 = este, 90 = norte, sentido antihorario. Metros a celdas con `carga.metros_a_celdas` (redondea hacia abajo).
- Un **acceso** es una componente conexa de celdas `P`/`V`/`S` (`carga.accesos`). Es una propuesta pendiente de confirmar.
- CP-SAT solo admite coeficientes enteros: los costes en euros se escalan (por ejemplo, a céntimos) dentro del modelo, no en los datos.
- Las soluciones de ejemplo hechas a mano llevan `"ilustrativo": true`; las del solver, no. Los ejemplos usan una geometría aproximada y una penalización de 500 por acceso sin proteger (`PEN_ACCESO` en `scripts/generar_ejemplo.py`). Ambas solo sirven para los ejemplos: no son el modelo.

## Comandos
- `pip install -r requirements.txt` (Python 3.11 o superior)
- `pytest`: valida datos, planos, contrato y backend simulado. Tiene que pasar antes de cada commit.
- `python scripts/generar_ejemplo.py`: regenera los 3 ejemplos y `pareto_estudio_40.csv` de `soluciones/`.
- `streamlit run app.py`: visor (con `BACKEND = "simulado"` no necesita el modelo).
- Previsto: `python -m sensores.resolver --escenario piso_90 --presupuesto 800 --salida soluciones/`.

## Datos
- `datos/catalogo_ajax.json`: 8 tipos (MAG, MAG_PLUS, GLASS, CURTAIN, PIR, CAM, PAN, SIR) con valores de las fichas oficiales de Ajax (URL en `fuente_ficha`). Los precios de MAG, GLASS y CURTAIN son estimaciones por verificar.
- `datos/restricciones.json`: discretización, códigos de celda, R1-R8, pesos (10/20/1/2), escenarios `estudio_40` (con plano), `piso_90` y `chalet_200` (planos pendientes), análisis de sensibilidad.
- Supuestos sin fuente (alcance de radio interior de 15 m, presupuestos, pesos, inventario): ver la tabla de supuestos en `docs/arquitectura.md`. Si se cambian, se actualiza esa tabla.

## Estado (2-dic-2026)
Hecho: datos, esquemas, contrato, plano del estudio, `carga.py`, backend simulado (`simulado.py` con 3 ejemplos y barrido de Pareto), `app.py` básico (métricas, explicación y Pareto), 16 tests y esqueletos del resto de módulos.
Pendiente: planos de 90 y 200 m², geometría, modelo, resolver, voraz, experimentos, `sensores/real.py` y el frontend avanzado (plano 2D, comparación, 3D y animación).
