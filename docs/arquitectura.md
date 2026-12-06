# Arquitectura y requisitos: colocación óptima de sensores (CP-SAT)

## Arquitectura vigente del MVP

El escenario ejecutable es `estudio_40` con MAG, PIR, PAN y SIR. La fuente normativa es la especificación D01–D14 en `docs/implementation/`. Los comandos vigentes están en `README.md`.

| Componente | Responsabilidad |
| --- | --- |
| `datos/estudio_40.v2.json` y `sensores/instancia.py` | Entrada v2, plano, catálogo, aberturas, presupuestos en céntimos y validación estructural y semántica. |
| `sensores/geometria.py` | Candidatos con coordenadas de 0,25 m, cobertura sectorial, visibilidad, incompatibilidad térmica y enlaces RF. |
| `sensores/modelo.py` | Formulación CP-SAT con restricciones duras y prioridad de protección exterior. |
| `sensores/evaluacion.py` | Reconstrucción independiente de relaciones, requisitos y métricas de los dispositivos seleccionados. |
| `sensores/resolver.py` y `sensores/contrato.py` | Protocolo E1/E2/E3 y validación de la evidencia y referencias del resultado v2. |
| `app.py` y `visor/plano2d.py` | Formulario, mapa 2D y evidencias. La vista «Archivo ilustrativo» consume v1 en un recorrido separado. |
| `scripts/experimentos_mvp.py` | Ejecuta EXP02 con los tres presupuestos aprobados y guarda JSON y CSV. |

La interfaz vigente es `resolver(id_escenario, ideal_centimos=None, maximo_centimos=None)`. E1 maximiza F de forma estricta. E2 se inicia solo tras una prueba estricta de infactibilidad y minimiza aberturas exteriores desprotegidas. E3 se inicia únicamente con un óptimo primario verificado y optimiza F con ese óptimo fijado. Las etapas comparten el límite temporal y conservan sus estados originales. La recuperación de E2 distingue interrupciones o fallos de E3 aislados de incidencias que comprometen la evidencia previa.

El esquema de salida v2 comprueba forma, dominios y condiciones estructurales de publicación. La validación en Python comprueba identidades, referencias, coherencia entre etapas y garantías, y reconstruye la evaluación a partir de la instalación. El visor utiliza las métricas publicadas. Una respuesta sin instalación contiene instalación y evaluación nulas.

## Diseño histórico del 2 de diciembre

Las secciones siguientes conservan la propuesta original y su contexto. Las referencias a `real.py`, `BACKEND`, el contrato v1, los interruptores R1–R8, voraz, Pareto y visualizaciones ampliadas pertenecen a ese diseño. Los comandos y contratos del MVP están en la sección vigente anterior y en `README.md`.


Versión del 2-dic-2026. Fuente original: el documento compartido del grupo. Este fichero es la copia de trabajo del repositorio.

## Contexto y objetivo

El sistema decide dónde colocar y cómo orientar los dispositivos de un kit de alarma en el plano de una vivienda. Lo hace con un modelo de restricciones resuelto por CP-SAT y muestra el resultado en una aplicación interactiva. Es el proyecto en grupo de **A14 Modelos de razonamiento** (MUIA, UPM), de tipo orientado a aplicación.

| Entregable | Fecha | Peso en la nota |
| --- | --- | --- |
| Presentación en clase con demo | 9-dic-2026 | 40 % |
| Memoria con formato de artículo de congreso, 8 páginas | Por confirmar | 40 % |
| Asistencia y participación | Todo el curso | 20 % |

El trabajo se reparte en dos roles con un contrato entre ellos: **backend** (el modelo razonador) y **frontend** (la visualización y la presentación). Cada rol puede avanzar por su cuenta porque el formato de `solucion.json` ya está fijado.

## Arquitectura general

Los datos pasan por el backend, que escribe `solucion.json`; el frontend solo lee ese fichero. Así cada rol puede trabajar y probarse por separado.

```mermaid
flowchart TB
    D["Datos de entrada (datos/, planos/)<br/>catalogo_ajax.json · restricciones.json · planos/*.txt<br/>validados con JSON Schema"]
    subgraph B["Rol 1 · Backend: modelo razonador (Python + OR-Tools CP-SAT)"]
        direction LR
        C1["carga.py<br/>lee y valida JSON<br/>metros → celdas"] --> C2["geometria.py<br/>línea de visión<br/>matriz de cobertura"] --> C3["modelo.py<br/>variables x[i,j,k,φ]<br/>R1-R8 + objetivo"] --> C4["resolver.py<br/>CP-SAT, estadísticas<br/>y explicación"]
        V["voraz.py<br/>referencia: más cobertura nueva por euro"]
        E["experimentos.py<br/>barridos de presupuesto y sensibilidad"]
    end
    S[["solucion.json (contrato)<br/>validada con datos/solucion.schema.json<br/>precalculadas en soluciones/"]]
    subgraph F["Rol 2 · Frontend: app de Streamlit (lee solucion.json)"]
        direction LR
        P1["Resolver<br/>plano + deslizadores"]
        P2["CP-SAT vs voraz<br/>lado a lado"]
        P3["Pareto<br/>coste vs cobertura"]
        P4["Sin solución<br/>accesos en rojo"]
        P5["Vista 3D y animación<br/>(Plotly)"]
    end
    PR["Presentación del 9-dic<br/>diapositivas + demo + vídeo de respaldo"]
    D --> B --> S --> F --> PR
```

El backend se usa como librería desde la app o desde la línea de comandos. Las soluciones precalculadas en `soluciones/` son el plan B de la demo.

```
datos/          JSON de entrada y esquemas (también el contrato solucion.schema.json)
planos/         un .txt por escenario
sensores/       backend: carga, geometria, modelo, resolver, voraz, experimentos
soluciones/     solucion.json precalculadas + CSV de experimentos
app.py          frontend de Streamlit
tests/          pytest
docs/           este documento y la propuesta
```

## Datos de entrada

Todos los datos son JSON con su esquema (JSON Schema 2020-12). Ningún valor numérico se escribe en el código: todo sale de estos ficheros.

| Fichero | Contenido | Estado |
| --- | --- | --- |
| `datos/catalogo.schema.json` | Plantilla del catálogo: campos obligatorios, unidades del SI en el nombre (`_m`, `_deg`, `_eur`) y vocabulario EN 50131 | Hecho |
| `datos/catalogo_ajax.json` | 8 tipos de dispositivo Ajax (MAG, MAG_PLUS, GLASS, CURTAIN, PIR, CAM, PAN, SIR) con valores de sus fichas oficiales y la URL de cada una | Hecho; 3 precios estimados por verificar |
| `datos/restricciones.schema.json` | Plantilla de los parámetros del modelo | Hecho |
| `datos/restricciones.json` | Celda de 0,5 m, 8 orientaciones, códigos de celda, restricciones R1-R8, pesos del objetivo, 3 escenarios y análisis de sensibilidad | Hecho |
| `planos/*.txt` | Un plano por escenario como texto: `#` muro, `.` libre, `P` puerta, `V` ventana, `S` ventana soleada, `R` radiador | `estudio_40.txt` hecho; faltan `piso_90` y `chalet_200` |
| `datos/solucion.schema.json` | Contrato entre los dos roles | Hecho (v1) |

Se usa Ajax porque Verisure no publica fichas técnicas ni vende dispositivos sueltos. Los precios son de PcComponentes, consultados el 1-dic-2026, en plena semana de ofertas.

### Convenciones del plano

- `fila` crece hacia abajo y `columna` hacia la derecha, empezando en 0. La celda mide `tamano_celda_m` (0,5 m).
- `orientacion_deg`: 0° = este (+columna), 90° = norte (−fila), en sentido antihorario.
- Un **acceso** es una componente conexa de celdas `P`, `V` o `S` (por ejemplo, una ventana de 1 m ocupa 2 celdas). Un contacto MAG en cualquiera de sus celdas protege el acceso entero. *(Propuesta pendiente de confirmar por el backend.)*

## Rol 1: backend, el modelo razonador

El backend es una librería Python (3.11 o superior, con `ortools` y `jsonschema`) que recibe un escenario y unos parámetros y devuelve una `solucion.json` válida. No sabe nada de la interfaz.

### Módulos

| Módulo | Responsabilidad |
| --- | --- |
| `carga.py` | Leer y validar contra su esquema el catálogo, las restricciones y el plano; convertir metros a celdas (**ya implementado**) |
| `geometria.py` | Precalcular, para cada celda libre, tipo y orientación, qué celdas cubre (línea de visión con Bresenham, sector, rayo o sector acústico) y qué elementos incompatibles ve |
| `modelo.py` | Construir el modelo de CP-SAT: variables, restricciones R1-R8 y objetivo |
| `resolver.py` | Resolver con límite de tiempo, leer las estadísticas del solver y escribir `solucion.json`; si no hay solución, explicar qué accesos quedan sin cubrir |
| `voraz.py` | Algoritmo voraz de referencia: añadir en cada paso el dispositivo con más cobertura nueva por euro hasta agotar el presupuesto |
| `experimentos.py` | Barridos del análisis de sensibilidad y de la frontera de Pareto; guardar CSV y soluciones |
| `simulado.py` | Backend simulado para el frontend (**ya implementado**). Expone la misma interfaz que el real, pero devuelve las soluciones de ejemplo de `soluciones/` |
| `real.py` | Adaptador que se crea al integrar. Expone la interfaz sobre `resolver`, `voraz` y `experimentos` |

### Requisitos funcionales

1. **RF-B1** Variables booleanas x[i,j,k,φ] solo para combinaciones permitidas por R1. Así el modelo no crea variables imposibles.
2. **RF-B2** Implementar R1-R8 tal como están en `restricciones.json`, con un interruptor `activa` por restricción para poder enseñar su efecto.
3. **RF-B3** Objetivo multiobjetivo con pesos enteros: cobertura (10), redundancia en accesos (20), coste (−1) y solapamiento (−2).
4. **RF-B4** Modo explicación: si el modelo estricto no tiene solución, volver a resolver con R4 como restricción blanda (variable de holgura muy penalizada) e indicar qué accesos y qué restricción impiden cubrirlos.
5. **RF-B5** El voraz devuelve el mismo formato de solución, para compararlo con CP-SAT en el mismo plano.
6. **RF-B6** Interfaz de línea de comandos: `python -m sensores.resolver --escenario piso_90 --presupuesto 800 --salida soluciones/`.
7. **RF-B7** Barrido de presupuesto de 300 a 1.800 € en pasos de 100 por escenario, con una solución por punto, para la frontera de Pareto.
8. **RF-B8** Guardar las soluciones intermedias con un `CpSolverSolutionCallback`: cada vez que CP-SAT encuentra una solución mejor se añade a `historial[]` el tiempo, el objetivo, el coste, la cobertura y los dispositivos. Alimenta la animación del frontend.

### Requisitos no funcionales

- **RNF-B1** Cada escenario se resuelve en 30 s como máximo, con `max_time_in_seconds` configurable. Si se corta por tiempo, se marca como solución factible, no óptima.
- **RNF-B2** Reproducible: semilla fija (`random_seed`) y versiones mínimas en `requirements.txt`.
- **RNF-B3** Pruebas con `pytest` sobre un plano de 6×6: una puerta sin proteger debe hacer el modelo insatisfactible; un PIR no debe ver a través de un muro.

### Criterios de aceptación

- [ ] Los 3 escenarios devuelven una `solucion.json` válida contra su esquema.
- [ ] CP-SAT iguala o supera al voraz en el valor del objetivo en los 3 escenarios.
- [ ] Con un presupuesto insuficiente, la solución explica qué accesos quedan sin cubrir.
- [ ] El barrido de Pareto del piso de 90 m² termina en menos de 10 minutos.

## Contrato entre roles: solucion.json

El backend escribe y el frontend solo lee este fichero; es lo único que comparten. El esquema está en `datos/solucion.schema.json` y en `soluciones/` hay ejemplos para que el frontend trabaje antes de que el modelo funcione. **Cualquier cambio en el esquema se acuerda entre los dos roles.**

| Campo | Tipo | Para qué lo usa el frontend |
| --- | --- | --- |
| `escenario`, `metodo` | texto (`cpsat` o `voraz`) | Título y comparación lado a lado |
| `plano` | ruta del plano usado | Dibujar muros, puertas, ventanas y radiadores |
| `parametros` | objeto (presupuesto, alcance de radio, pesos, restricciones activas) | Mostrar con qué se resolvió |
| `estado` | `OPTIMAL`, `FEASIBLE`, `INFEASIBLE` o `RELAJADO` | Color del estado y aviso si no es óptima |
| `dispositivos[]` | `{id_tipo, fila, columna, orientacion_deg}` | Dibujar cada icono con su orientación |
| `cobertura[][]` | matriz de enteros: cuántos dispositivos cubren cada celda | Sombrear lo cubierto y los solapes |
| `accesos[]` | `{id, celdas, tipo, protegido_por[]}` | Marcar los accesos protegidos y los que no |
| `metricas` | coste en euros, % de superficie cubierta, valor del objetivo, tiempo en s, ramas, conflictos | Panel de métricas y gráficas |
| `explicacion[]` | `{acceso, motivo, restriccion}` (vacía si todo se cumple) | Mostrar por qué no hay solución completa |
| `historial[]` | `{t_s, objetivo, coste_eur, cobertura_pct, dispositivos[]}`, una por solución intermedia | Fotogramas de la animación del solver (RF-F7) |

### Interfaz del backend (la que llama `app.py`)

| Función | Devuelve |
| --- | --- |
| `escenarios()` | Lista de ids de escenario disponibles |
| `resolver(escenario, presupuesto_eur, metodo)` | Un dict que cumple `solucion.schema.json`. `metodo` es `cpsat` o `voraz` |
| `pareto(escenario)` | Filas del barrido con las columnas `escenario, metodo, presupuesto_eur, coste_eur, cobertura_pct, accesos_protegidos, objetivo, tiempo_s, ilustrativo` |

Hay dos implementaciones:

- **`sensores/simulado.py` (ya existe).** Devuelve el ejemplo con el mayor presupuesto que no supere el pedido y lee `soluciones/pareto_<escenario>.csv`.
- **`sensores/real.py` (se crea al integrar).** Llama al solver o lee las soluciones y el CSV que escribe `experimentos.py`.

`app.py` elige entre las dos con `BACKEND = "simulado"` o `"real"`.

## Rol 2: frontend y presentación

El frontend es una app de Streamlit que llama al backend o carga soluciones ya calculadas y las dibuja; además, este rol prepara las diapositivas y la demo del 9-dic. Se elige Streamlit porque es Python, igual que el backend, y no obliga a aprender JavaScript con el poco margen que hay.

### Pantallas

| Pantalla | Qué muestra | Interacción |
| --- | --- | --- |
| Resolver | El plano con muros, puertas, ventanas y radiadores; cada dispositivo como icono con su abanico de cobertura sombreado | Elegir escenario; deslizadores de presupuesto, alcance de radio y pesos; casillas para activar o desactivar R1-R8; botón Resolver |
| CP-SAT frente a voraz | Los dos planos lado a lado, con coste, cobertura y tiempo de cada uno | Elegir escenario y presupuesto |
| Pareto | Curva de coste frente a % de cobertura del barrido | Pulsar un punto para ver su plano |
| Por qué no hay solución | Accesos sin cubrir en rojo y la restricción que lo impide, con el texto de `explicacion` | Bajar el presupuesto hasta que ocurra |
| Vista 3D | La casa con muros de 2,5 m, sensores a 2,4 m con sus conos de detección semitransparentes y el suelo coloreado según cuántos sensores lo cubren | Girar y hacer zoom con el ratón; mostrar u ocultar conos por tipo |
| El solver razonando | Animación de las soluciones intermedias de CP-SAT: la casa se va cubriendo mientras sube el objetivo y baja el coste | Reproducir, pausar y avanzar fotograma a fotograma |

### Requisitos funcionales

1. **RF-F1** Dibujar cualquier `solucion.json` válida a partir del plano, sin tocar el modelo (matplotlib o Plotly dentro de Streamlit).
2. **RF-F2** Leyenda fija: un color y un icono por tipo de dispositivo, y sombreado más oscuro donde hay solape.
3. **RF-F3** Panel de métricas: estado del solver, coste, % de cobertura, tiempo, ramas y conflictos.
4. **RF-F4** Modo sin conexión: si se activa `usar_precalculadas`, la app carga las soluciones de `soluciones/` en lugar de resolver.
5. **RF-F5** Exportar el plano en PNG para las diapositivas y la memoria.

### Vista 3D y animación del solver (Plotly)

Se usa **Plotly 3D** dentro de Streamlit (`st.plotly_chart`): todo en Python, se puede girar en directo y admite animación por fotogramas. Va como pestaña aparte del visor 2D, que sigue siendo la base de la demo.

| Requisito | Qué | Prioridad |
| --- | --- | --- |
| RF-F6 | Vista 3D: muros como un único bloque 3D (`Mesh3d`) de 2,5 m de alto, suelo coloreado según la cobertura, iconos de dispositivo a su altura de instalación y conos o abanicos de detección semitransparentes que no atraviesan muros (salen de la misma matriz de cobertura del backend) | Alta, si el 2D ya funciona |
| RF-F7 | Animación del solver a partir de `historial[]` de `solucion.json`: un fotograma por solución intermedia, con el valor del objetivo, el coste y el tiempo transcurrido | Alta: muestra el razonamiento, no solo el resultado |
| RF-F8 | Intruso simulado: un punto recorre un camino fijo por la casa y se pone rojo al entrar en la zona de un sensor | Baja: es lo primero que se recorta |

Para aceptarla, la vista 3D del chalet tiene que girar con fluidez en el portátil y el proyector de la presentación, y la animación tiene que estar en el vídeo de respaldo.

### Requisitos no funcionales

- **RNF-F1** Responder en menos de 2 s con soluciones precalculadas, y avisar con un indicador de progreso si se resuelve en vivo.
- **RNF-F2** Legible proyectado: texto de 16 px como mínimo y colores que se distingan también para daltónicos.
- **RNF-F3** Arranca con un solo comando: `streamlit run app.py`.

### Presentación del 9-dic

- Diapositivas con la estructura del profesor: introducción, descripción, trabajo relacionado, discusión y conclusiones.
- Demo de unos 3 minutos con un guion fijo: estudio resuelto, cambio de presupuesto, CP-SAT frente a voraz y el caso sin solución.
- Plan B: soluciones precalculadas y un vídeo de la demo grabado el 8-dic.

### Criterios de aceptación

- [ ] La app dibuja las soluciones de los 3 escenarios y del voraz.
- [ ] La demo completa funciona sin conexión a internet.
- [ ] El vídeo de respaldo está grabado y probado en el portátil de la presentación.

## Calendario y riesgos

El contrato `solucion.json` está fijado, así que backend y frontend pueden trabajar en paralelo; el 8-dic queda para diapositivas, ensayo y vídeo de respaldo.

```mermaid
gantt
    dateFormat YYYY-MM-DD
    axisFormat %d-%b
    section Grupo
    Reparto de roles y fecha de memoria :2026-12-02, 2d
    Contrato solucion.json y planos     :2026-12-03, 2d
    Diapositivas, ensayo y vídeo        :2026-12-08, 1d
    Presentación en clase               :milestone, 2026-12-09, 0d
    section Backend
    Modelo R1-R8 y voraz                :2026-12-05, 2d
    Experimentos y Pareto               :2026-12-07, 1d
    section Frontend
    Visor con solución de ejemplo       :2026-12-04, 3d
    Integración (2D, luego 3D)          :2026-12-07, 2d
```

El frontend puede empezar el visor con el backend simulado (`sensores/simulado.py`) sin esperar al modelo. La integración del 7-dic consiste en crear `sensores/real.py` con la misma interfaz y cambiar `BACKEND` a `"real"` en `app.py`. La vista 3D y la animación del solver se hacen el 7 y el 8 de diciembre, solo si el visor 2D ya funciona; si no, la demo va en 2D sin perder nada esencial.

| Riesgo | Plan de respuesta |
| --- | --- |
| El chalet de 200 m² no se resuelve en 30 s | Celda de 1 m o 4 orientaciones en ese escenario; se presenta como solución factible con su gap |
| La línea de visión da coberturas raras | Pruebas en el plano de 6×6 y revisión visual en el visor antes del 7-dic |
| La demo falla en clase | Soluciones precalculadas en modo sin conexión y vídeo grabado el 8-dic |
| El 7 y el 8 de diciembre son festivos y cuesta coordinarse | Contrato fijado; cada rol avanza solo con su lista de criterios de aceptación |
| La vista 3D va lenta en el portátil o el proyector | Muros en un solo Mesh3d, conos solo de los tipos seleccionados; probarlo el 8-dic en el equipo de la presentación y, si falla, usar la vista 2D y el vídeo |

## Supuestos y decisiones abiertas

Estos valores son decisiones de diseño sin fuente externa: se justifican en la memoria y se prueban en el análisis de sensibilidad.

| Supuesto | Valor | Por qué |
| --- | --- | --- |
| Alcance de radio dentro de casa | 15 m | El fabricante da de 1.000 a 2.000 m en campo abierto, y con eso R6 no limitaría nunca |
| Tamaño de celda | 0,5 m | Equilibrio entre detalle y número de variables |
| Orientaciones | 8 (cada 45°) | Suficientes para la apertura de 88,5° del PIR |
| Presupuestos | 450 / 800 / 1.400 € | Obligan a elegir: en el estudio, la central y la sirena ya se llevan 356 € |
| Pesos del objetivo | 10 / 20 / 1 / 2 | Primero los accesos y la cobertura; luego el coste |
| Unidades máximas por tipo | Ver `restricciones.json` | Aproximación; se podrían calcular a partir del plano |

**Por decidir:**

- [ ] Fecha de entrega de la memoria.
- [ ] Quién hace cada rol y quién presenta.
- [ ] Verificar los precios estimados de MAG, GLASS y CURTAIN.
- [ ] Si las unidades máximas se calculan a partir del plano (huecos y estancias) o se dejan fijas.
- [ ] Confirmar que un acceso es una componente conexa de celdas `P`/`V`/`S`.
