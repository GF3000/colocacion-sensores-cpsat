# Colocación de sensores con CP-SAT

Proyecto de Modelos de Razonamiento, Máster en Inteligencia Artificial de la UPM.

El MVP resuelve el escenario **estudio_40** con MAG, PIR, PAN y SIR. Usa aberturas físicas, posiciones en unidades de 0,25 m y una cuadrícula de cobertura de 0,5 m. La interfaz abre una resolución real de CP-SAT. El selector «Archivo ilustrativo» conserva la demostración histórica de ejemplos prefijados.

El prototipo modela restricciones de colocación. La cobertura, la propagación RF y las reglas térmicas son abstracciones del proyecto. Las garantías declaradas se refieren exclusivamente al modelo y a la configuración registrados.

## Preparación

Desde la raíz del repositorio, con Python 3.11 o superior.

**Windows PowerShell**

    py -3.11 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe -m pytest -q
    .\.venv\Scripts\python.exe -m streamlit run app.py

**WSL**

    python3.11 -m venv .venv-wsl
    source .venv-wsl/bin/activate
    python -m pip install -r requirements.txt
    python -m pytest -q
    python -m streamlit run app.py

## Experimentos del MVP

- **EXP01**. Ejecutar `python -m pytest -q tests/test_mvp_geometria.py tests/test_mvp_modelo.py tests/test_mvp_protocolo.py tests/test_mvp_contrato.py tests/test_mvp_restricciones.py`. Incluye instancias pequeñas, verificación independiente, ramas simuladas del protocolo y recorridos reales del estudio y de Streamlit.
- **EXP02**. Ejecutar `python scripts/experimentos_mvp.py`. Escribe JSON individuales y un CSV en `soluciones/experimentos_mvp/`. Se puede usar `--salida` para elegir otro directorio. Ejecuta los máximos de 360, 450 y 600 € con ideal fijo de 360 €, semilla 42, un trabajador y 30 s globales por instancia. La interfaz conserva su propio valor por defecto de 450 € ideal y máximo.

En Windows se puede usar `.\.venv\Scripts\python.exe` en los mismos comandos. Las dependencias directas se fijan en `requirements.txt` con las versiones validadas en Python 3.11. Cada informe EXP02 conserva las instaladas, la configuración, los identificadores de contenido y el estado de Git del equipo ejecutor. El límite temporal y el entorno pueden afectar la búsqueda.

## Entradas, salidas y protocolo

- `datos/estudio_40.v2.json` fija escenario, aberturas, recursos y configuración efectiva del modelo. Reutiliza el plano y el catálogo Ajax versionados. El evaluador calcula costes exactos en céntimos.
- `sensores/instancia.py` valida la estructura y la semántica. `sensores/geometria.py` genera candidatos y relaciones. `sensores/evaluacion.py` reconstruye la validez y las métricas de una instalación a partir de sus dispositivos.
- `sensores/resolver.py` aplica E1 estricta, E2 de máxima protección exterior si E1 demuestra infactibilidad, y E3 de optimización secundaria si E2 prueba el óptimo primario. Conserva el incumbente evaluado de E2 cuando una incidencia posterior permite mantener su fiabilidad.
- `datos/solucion.v2.schema.json` define el resultado descargable. La ausencia de instalación y de evaluación se representa mediante `null`. Los tiempos se desglosan por etapa y por preparación, resolución y contraste final.
- Los ejemplos v1, su esquema, el simulador y su generador se mantienen para el archivo ilustrativo y sus pruebas históricas. Las decisiones aprobadas, sus fuentes y los criterios de aceptación se recogen en la [documentación de modelización](docs/modelizacion/).

La capacidad de 100 del PAN permanece como valor provisional del catálogo. Voraz, escenarios residenciales adicionales, enumeración exhaustiva y experimentos avanzados se reservan para la entrega final.
