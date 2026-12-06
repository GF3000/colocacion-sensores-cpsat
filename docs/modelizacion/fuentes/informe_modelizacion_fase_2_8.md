# Informe de modelización — fase 2.8

**Proyecto:** Colocación de sensores mediante CP-SAT. **Decisión:** D14. **Fecha:** 6 de diciembre de 2026.

Estado: 48 acuerdos aprobados; consolidación pendiente de ratificación. Este documento define el protocolo, no acredita implementación ni resultados experimentales. Hito MVP: 9 de diciembre.

## 1. D14.1 — Objetivos e hipótesis (7 acuerdos)

- a. CP-SAT es el método principal y único obligatorio para el MVP.
- b. Voraz y comparación entre métodos se aplazan a la entrega final.
- c. Adoptar PI1–PI7 y sus prioridades.
- d. Adoptar H1–H6, distinguiendo corrección, propiedades matemáticas e hipótesis empíricas.
- e. Evaluar instalaciones mediante el evaluador independiente D08.
- f. Comunicar resultados negativos, tiempos agotados e hipótesis no confirmadas.
- g. Implementar y validar CP-SAT antes de experimentos avanzados.

| PI | Pregunta | Prioridad |
|---|---|---|
| PI1 | ¿Las instalaciones satisfacen las restricciones? | MVP |
| PI2 | ¿Cómo influye el presupuesto en cobertura, protección y coste? | MVP |
| PI3 | ¿Cómo responde el sistema a instancias infactibles? | MVP |
| PI4 | ¿Qué calidad obtiene dentro del límite temporal? | MVP |
| PI5 | ¿Cómo afecta la complejidad al rendimiento? | Final |
| PI6 | ¿Qué ventajas ofrece CP-SAT frente al voraz? | Final |
| PI7 | ¿Cómo influyen pesos y parámetros? | Final |

H1: las instalaciones publicadas satisfacen las restricciones de su modalidad (requisito de corrección). H2: aumentar el máximo manteniendo fija la función objetivo y las demás condiciones no reduce el óptimo de F en un mismo conjunto de restricciones anidadas, cuando existe óptimo en ambos (propiedad matemática; en E3 debe mantenerse también fijo U_ext). H3: la flexibilización recupera soluciones en determinadas instancias estrictamente infactibles. H4: CP-SAT obtiene instalaciones válidas dentro del límite en escenarios factibles de referencia. H5: mayor complejidad combinatoria tiende a dificultar la prueba de optimalidad. H6: CP-SAT obtiene generalmente mayor calidad que el voraz a cambio de mayor coste computacional. H3–H6 son hipótesis por comprobar; no son garantías. Mayor presupuesto no implica necesariamente mayor cobertura observada.

## 2. D14.2 — Voraz (7 acuerdos; entrega final)

- a. Método secundario exclusivamente comparativo.
- b. Construcción incremental priorizando requisitos obligatorios.
- c. Selección adicional por beneficio marginal ΔF = F(I ∪ {d}) − F(I), subordinado a las prioridades de modalidad.
- d. Compartir instancias, candidatos, restricciones, objetivos y evaluador.
- e. No atribuir optimalidad ni infactibilidad por fracaso de búsqueda.
- f. Selección y desempates deterministas.
- g. Aplazar diseño definitivo e implementación hasta validar CP-SAT.

Esbozo: candidatos válidos; infraestructura PAN/SIR considerando viabilidad posterior; protección exterior y requisitos obligatorios; dispositivos adicionales; evaluación. La ubicación del PAN puede comprometer RF; reparación, retroceso y desempates concretos quedan pendientes. Fracaso estricto del voraz no autoriza afirmar necesidad matemática de flexibilización.

## 3. D14.3 — Instancias (8 acuerdos, alcance reducido aprobado)

- a. Distinguir instancias sintéticas, residenciales y escalabilidad.
- b. estudio_40 único escenario residencial obligatorio MVP.
- c. IS01–IS09 obligatorios como comprobaciones, agrupables y reutilizables; enumeración exhaustiva IS10 aplazada.
- d. Resultados esperados independientes mediante razonamiento o cálculo manual; no exigir enumerador ahora.
- e. Máximos de prueba 360, 450 y 600 EUR.
- f. Versionar instancias y configuraciones.
- g. piso_80, chalet_150 y escalabilidad para entrega final.
- h. Codex concreta planos y organización eficiente de pruebas sin duplicidades.

| Caso | Comprobación |
|---|---|
| IS01 | Cobertura y orientación PIR |
| IS02 | Oclusión por muro |
| IS03 | Restricción térmica |
| IS04 | MAG y clasificación interior/exterior |
| IS05 | RF y muros |
| IS06 | Presupuesto insuficiente |
| IS07 | Inventario insuficiente |
| IS08 | Flexibilización con resto viable |
| IS09 | Cobertura compartida y redundancia |
| IS10 | Optimalidad por enumeración exhaustiva (final); pruebas sencillas de objetivo y garantías siguen en MVP |

Complementan D08, D11 y D12; no sustituyen sus pruebas. estudio_40: 16×10, 112 objetivos, 3 aberturas exteriores, 0 interiores. Las sintéticas deben cubrir protección interior. Catálogo: PAN 289,90; SIR 65,90; MAG 35; PIR 70,90 EUR. PAN+SIR=355,80; con MAG=390,80; con tres MAG=460,80. Cotas económicas: 360 implica infactibilidad estricta y flexible; 450 implica infactibilidad estricta, flexible por comprobar; 600 estricta por comprobar. Condicionado a catálogo y requisitos aprobados. No son resultados ejecutados.

## 4. D14.4 — Diseño experimental (6 acuerdos)

- a. EXP01 verificación sintética/unitaria y EXP02 presupuesto en estudio_40 son los únicos experimentos obligatorios MVP.
- b. Máximos 360/450/600 EUR, ideal fijo 360 EUR, resto constante.
- c. Configuración D11.
- d. Registrar todas las ejecuciones, incluidos errores e inconcluyentes.
- e. EXP03–EXP08 aplazados.
- f. Script sencillo reproducible, sin plataforma específica.

| EXP02 | Ideal (EUR) | Máximo (EUR) | Límite global (s) | Semilla | Trabajadores |
|---|---:|---:|---:|---:|---:|
| 1 | 360 | 360 | 30 | 42 | 1 |
| 2 | 360 | 450 | 30 | 42 | 1 |
| 3 | 360 | 600 | 30 | 42 | 1 |

Ideal 360 es exclusivo del experimento, no valor por defecto de aplicación. F = 1000C + 8000P_int − 2K − E con K y E en céntimos y E=max(0,K−B_ideal). Mantener demás parámetros efectivos constantes. EXP03 comparación métodos; EXP04 escalabilidad; EXP05 pesos; EXP06 geometría/RF; EXP07 límite temporal; EXP08 presupuesto ideal: todos final.

## 5. D14.5 — Ejecución y reproducibilidad (7 acuerdos)

- a. Cargar, validar entrada, resolver D11, evaluar instalación, almacenar D12, resumir métricas.
- b. Registrar revisión Git, dependencias (Python, OR-Tools, etc.), SO, CPU, memoria, instancia y configuración efectiva.
- c. Semilla 42, un trabajador, 30 s globales conforme D11; no 30 s por etapa.
- d. Una ejecución por configuración MVP; repeticiones estadísticas final.
- e. JSON completo y CSV resumen, también fallos e inconcluyentes.
- f. Ejecutable sin frontend.
- g. Codex organiza scripts y archivos sin infraestructura innecesaria.

No se exige Docker, base de datos ni plataforma experimental. Semilla y trabajador fijo favorecen reproducibilidad, no garantizan igualdad entre equipos bajo límite temporal. Mantener tiempos diferenciados de D11.

## 6. D14.6 — Métricas (7 acuerdos)

- a. Reutilizar métricas aprobadas, sin nuevos objetivos.
- b. Evaluador independiente para instalación; solver/orquestador para estadísticas.
- c. Analizar factibilidad, cobertura, protección, coste y garantías en tres presupuestos.
- d. Comparación jerárquica respetando modalidad y prioridades lexicográficas.
- e. No convertir ausencia en cero ni excluir fallos.
- f. Distinguir observación, propiedad matemática y conclusión empírica.
- g. Comparación de métodos y estadística aplazadas.

Registrar resultado global, modalidad, validación, cobertura (celdas, área, porcentaje), R/S/X, protección interior/exterior, coste/exceso/margen, unidades por tipo, F, U_ext, cotas/gaps/garantías, tiempos de resolución y total. Comparar primero validez, modalidad, U_ext, después F cuando comparable; tiempo como dimensión separada, no objetivo agregado. No comparar F aislado entre modalidades o diferentes U_ext. No inferir optimalidad de factibilidad.

## 7. D14.7 — Presentación (6 acuerdos)

- a. Tabla comparativa de tres presupuestos.
- b. Reutilizar frontend D12/D13; sin panel experimental específico.
- c. Resultados computacionales registrados y evaluados como fuente de tablas y visualizaciones experimentales.
- d. Diferenciar no aplicable, instalación ausente y cero real.
- e. Interpretación descriptiva, garantías y limitaciones.
- f. Gráficas comparativas, estadísticas y sensibilidad para final.

| Métrica | 360 EUR | 450 EUR | 600 EUR |
|---|---|---|---|
| Resultado global | Pendiente | Pendiente | Pendiente |
| Modalidad | — | — | — |
| Coste real | — | — | — |
| Cobertura (%) | — | — | — |
| Aberturas exteriores protegidas | — | — | — |
| Número de dispositivos | — | — | — |
| F | — | — | — |
| Garantías | — | — | — |
| Tiempo resolución | — | — | — |

Plantilla sin resultados. MVP conserva plano, dispositivos, cobertura espacial, protección e indicadores. JSON/CSV conservan restantes métricas. No generar gráficas experimentales específicas ahora.

## 8. Coherencia y precisiones de cierre propuestas

1. La prioridad D14 prevalece en alcance temporal: voraz y pruebas que requieren su ejecución (incluida T27.12) pasan a final; contratos comunes y extensibilidad se mantienen. No mostrar un método no implementado como operativo.
2. H2 requiere función objetivo fija y conjuntos factibles anidados; en E3, U_ext fijo. No garantiza monotonicidad de F entre óptimos lexicográficos con distinta protección exterior ni de incumbentes limitados por tiempo.
3. Cotas económicas son diagnósticos teóricos, no sustituyen protocolo D11 ni estados originales. No exigir que 450 o 600 produzcan una instalación si no se ha demostrado factibilidad; documentar resultado real.
4. Una ejecución por configuración no permite inferencia estadística ni generalización. Las pruebas esenciales de fases previas siguen obligatorias, salvo aplazamientos explícitos; no reducir rigor para cumplir plazo.

Estas precisiones se someten a ratificación. No cambian modelo, geometría, objetivo ni protocolo. La capacidad PAN de 100 sigue pendiente de verificación documental. No se ha certificado completitud de candidatos ni seguridad física.

## 9. Transferencia a Codex y continuidad

MVP: motor CP-SAT real, generación de candidatos, evaluador independiente, protocolo D11, contratos v2, integración Streamlit, explicabilidad básica, pruebas esenciales y EXP01/EXP02. Final: voraz, comparación, escenarios adicionales, enumeración exhaustiva, sensibilidad, escalabilidad, repeticiones y gráficas avanzadas. La viabilidad temporal del MVP no está demostrada.

Preparar después de ratificación: especificación normativa consolidada D01–D14, plan incremental, criterios de aceptación y prompt maestro. Codex puede reestructurar ampliamente el repositorio, preservando semántica aprobada y trabajo útil; revisar HEAD y cambios del compañero. No se han modificado archivos del repositorio ni ejecutado pruebas en esta fase.

48 acuerdos aprobados (7+7+8+6+7+7+6). Tras ratificación: 14/14 decisiones y 8/8 fases de modelización; no equivale a software terminado.

Fuentes: conversaciones y aprobaciones de fase 2.8; informe de fase 2.7 y decisiones previas referidas en las conversaciones.
