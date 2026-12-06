# Colocación óptima de sensores con CP-SAT (A14 Modelos de razonamiento, MUIA UPM)

Proyecto en grupo. Un COP decide dónde colocar y orientar los dispositivos de un kit de alarma en el plano de una vivienda. El MVP usa CP-SAT (OR-Tools) y presenta el resultado en Streamlit con un plano 2D en Plotly. **Presentación con demo: 9-dic-2026.** La memoria (artículo de congreso de 8 páginas) tiene fecha por confirmar.

La normativa de implementación está en `docs/implementation/especificacion_tecnica_consolidada.md` y los criterios A01–A12 están en `docs/implementation/criterios_aceptacion.md`. El alcance de D14 es el del MVP.

## Flujo vigente

- `datos/estudio_40.v2.json` registra las aberturas, los recursos y la configuración efectiva. `sensores/instancia.py` valida la entrada y carga el plano y el catálogo.
- `sensores/geometria.py` prepara candidatos y relaciones. `sensores/modelo.py` construye CP-SAT. `sensores/evaluacion.py` reconstruye las métricas y restricciones de una instalación sin importar OR-Tools ni usar matrices precalculadas.
- `sensores/resolver.py` expone `resolver(id_escenario="estudio_40", ideal_centimos=None, maximo_centimos=None)` y aplica E1/E2/E3. Solo una prueba válida de infactibilidad estricta habilita E2. Un resultado compartido o de alcance indeterminado puede comprometer garantías previas.
- `sensores/contrato.py` valida la estructura del resultado v2 y sus relaciones y garantías. `app.py` llama al resolver y usa `visor/plano2d.py` para renderizarlo.
- La vista «Archivo ilustrativo» consume v1 mediante `sensores/simulado.py`. El generador histórico y sus ejemplos se conservan para esa vista y sus pruebas. Los rótulos históricos de método no representan ejecuciones reales.
- Voraz, comparación entre métodos, escenarios adicionales, enumeración exhaustiva IS10 y experimentación avanzada están fuera del MVP.

## Convenciones

- Coordenadas canónicas `u, v` en unidades de 0,25 m, con origen superior izquierdo. La cuadrícula del plano es de 0,5 m. Orientaciones en grados, con 0° este y 90° norte.
- Presupuestos, costes y exceso en céntimos enteros. La cobertura se cuenta por celda objetivo y la protección directa por abertura física.
- La salida sin instalación usa valores nulos para instalación y evaluación. Cada etapa conserva su estado bruto y el alcance de sus incidencias. Las garantías se publican junto al incumbente que las respalda.
- El prototipo evalúa un modelo de restricciones y carece de certificación física. Capacidad PAN 100 provisional.

## Comandos

Desde la raíz, con Python 3.11 o superior y el entorno de `README.md`.

- `python -m pytest -q` ejecuta la suite completa.
- `python -m pytest -q tests/test_mvp_geometria.py tests/test_mvp_modelo.py tests/test_mvp_protocolo.py tests/test_mvp_contrato.py tests/test_mvp_restricciones.py` ejecuta EXP01.
- `python scripts/experimentos_mvp.py` regenera los artefactos de EXP02.
- `python -m streamlit run app.py` abre la app.
- `python scripts/generar_ejemplo.py` regenera exclusivamente los ejemplos ilustrativos v1.

`docs/arquitectura.md` distingue el flujo actual de la propuesta histórica. Para el trabajo experimental, reproducir la configuración efectiva y registrar la revisión y las versiones instaladas.
