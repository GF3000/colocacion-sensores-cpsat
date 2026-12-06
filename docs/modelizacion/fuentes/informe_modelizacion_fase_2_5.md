# Informe de decisiones de modelización — fase 2.5

**Proyecto:** Colocación de sensores mediante CP-SAT · Modelos de Razonamiento, Máster en IA, UPM  
**Fecha:** 6 de diciembre de 2026 · **Estado:** D03 consolidada a nivel conceptual; implementación y validación pendientes.

## 1. Propósito y alcance

Complementa `informe_modelizacion_fases_2_1_a_2_3.md` e `informe_modelizacion_fase_2_4.md`. Mantiene las restricciones y la semántica aprobadas en D02. Sustituye el objetivo histórico 10C+20D-K-2S-500U, que no estaba aprobado. Etiquetas: [D] acuerdo aprobado; [H] evidencia; [I] inferencia; [R] recomendación; [P] pendiente.

El MVP prioriza una formulación implementable para la presentación del 9 de diciembre. Los pesos son preferencias provisionales, no estimaciones de seguridad real. No se modificó ni se verificó de nuevo el repositorio en esta fase.

## 2. Registro de acuerdos D03

### 2.5.1 — Estrategia de optimización (D03.1)

[D] Optimización híbrida: prioridad lexicográfica de protección exterior en el modelo flexibilizado y suma ponderada para criterios secundarios. En el estricto todas las aberturas exteriores son obligatorias. Se descarta la jerarquía lexicográfica completa por su rigidez y necesidad de más resoluciones; una suma ponderada que permitiera sacrificar protección exterior contradiría D02.

Protocolo heredado: resolver estricto maximizando F. Solo INFEASIBLE demostrado activa flexibilización. Minimizar U_ext en flexible; si OPTIMAL, fijar ese valor y maximizar F. Si solo FEASIBLE en la primera etapa flexible, devolver incumbente validado sin afirmar máxima protección. UNKNOWN y MODEL_INVALID no justifican flexibilizar. Gestión detallada de estados, incumbentes y tiempos en D11. No se relajan otras restricciones.

### 2.5.2 — Cobertura volumétrica (D03.2 / OBJ01)

[D] a–d: maximizar celdas únicas cubiertas, importancia uniforme, cobertura múltiple separada y superficie/porcentaje informativos. Con T conjunto de objetivos, Q_PIR candidatos, a_qt matriz binaria y x_q selección:

$$n_t=\sum_{q\in Q_{PIR}}a_{qt}x_q,\qquad c_t\le n_t\le M_t c_t,\qquad C=\sum_{t\in T}c_t.$$

c_t binaria; M_t cota válida. Contribución w_C C. Superficie 0,25C m²; porcentaje 100C/|T| cuando T no vacío. No mínimo de cobertura. Se descarta cobertura acumulada porque recompensa multiplicidad; la normalización por escenario cambiaría la utilidad marginal por m² al variar tamaño. La cuadrícula fija permite comparar unidades de superficie. Ponderación espacial por riesgo aplazada.

[H] Plano estudio_40 aportado en conversación: 16 columnas × 10 filas, 0,5 m por celda, 111 libres ordinarias y un radiador, 112 objetivos (28 m²). [I] Bajo la regla térmica D02 el radiador no es cubrible; techo 111/112 = 99,107 %, no necesariamente alcanzable. No cambiar el denominador para obtener 100 % artificialmente.

### 2.5.3 — Protección directa (D03.3 / OBJ02)

[D] a–e: excluir exteriores de F; recompensar linealmente interiores con peso uniforme configurable; métricas independientes; porcentaje no aplicable si la categoría está vacía.

$$P_{ext}=\sum_{a\in A_{ext}}b_a,\quad P_{int}=\sum_{a\in A_{int}}b_a,\quad U_{ext}=|A_{ext}|-P_{ext}.$$

b_a indicador de MAG de abertura física única, según D02. PIR no sustituye MAG. Contribución w_P P_int. Exteriores constantes en estricto y tras fijar óptimo primario flexible. No imponer protección interior ni prioridad lexicográfica interior. En estudio_40 hay tres exteriores y ninguna interior, por lo que P_int=0 y no puede calibrarse w_P con ese escenario solo.

### 2.5.4 — Redundancia y solapamiento (D03.4 / OBJ05)

[D] Propuesta revisada a–e: neutralidad en el objetivo base, conservar métricas, mantener coexistencia D02, estudiar posteriormente recompensa/penalización y diversidad espacial. Definir:

$$r_t=\mathbf{1}[n_t\ge2],\quad R=\sum_t r_t,\quad S=\sum_t(n_t-c_t),\quad X=S-R.$$

R cuenta celdas con al menos dos PIR; S coberturas adicionales a la primera; X adicionales a la segunda. Para M_t>=2, reificación exacta mediante n_t>=2r_t y n_t<=1+(M_t-1)r_t; si M_t<=1, r_t=0. Las métricas pueden calcularse también a partir de la solución sin introducir variables adicionales en el objetivo.

Se revisó la propuesta inicial de premiar segunda cobertura y penalizar posteriores. El usuario señaló el incentivo a concentrar PIR. D02 prohíbe duplicados idénticos pero permite posiciones próximas o distintas orientaciones en el mismo punto. Incluso w_R<w_C no garantiza preferencia global por mayor extensión: con w_C=10 y w_R=3, C=80,R=80 puntúa 1040 frente a C=90,R=20 que puntúa 960, a igual coste. La redundancia geométrica no demuestra fiabilidad ni independencia de fallos. Penalizar todo solapamiento también podría perjudicar configuraciones válidas. El coste positivo desincentiva dispositivos opcionales sin utilidad adicional, si su retirada conserva factibilidad. No imponer distancia mínima arbitraria entre PIR.

### 2.5.5 — Economía (D03.5 / OBJ03 y OBJ04)

[D] a–f: penalizar coste y exceso linealmente, w_K>0 y w_E>=0, exceso exacto incluso con peso cero, pesos configurables, costes de adquisición exclusivamente.

$$K=\sum_{q\in Q}k_qx_q,\quad E=\max(0,K-B_{ideal}),\quad 0\le B_{ideal}\le B_{max},\quad K\le B_{max}.$$

Importes en céntimos enteros. AddMaxEquality(E,[0,K-B_ideal]) representa exceso exacto. Penalización marginal w_K bajo ideal y w_K+w_E sobre ideal. No penalizar solo exceso (no incentivaría ahorro bajo ideal), ni solo coste (ignoraría preferencia ideal), ni introducir penalización cuadrática sin necesidad. B_ideal=B_max implica E=0; B_ideal=0 implica E=K. No introducir costes de instalación o mantenimiento sin datos.

### 2.5.6 — Pesos y escalado (D03.6)

[D] Equivalencias marginales interpretables, sin normalización por escenario; coeficientes enteros configurables y validación de dominios y límites numéricos. Calibración exhaustiva aplazada. Propuesta inicial (500,5000,1,1) revisada tras la petición del usuario de estudiar cobertura máxima/marginal, competencia MAG/PIR y proporcionalidad económica.

[H] Precios de referencia heredados del catálogo: PIR 70,90 EUR; MAG 35 EUR (estimado); PAN 289,90 EUR; SIR 65,90 EUR. No son precios comerciales verificados nuevamente.

[I] Sector ideal sin obstáculos: área pi·12²·88,5/360 = 111,21 m², equivalente por superficie a unas 445 celdas; no es máximo discreto exacto. En estudio el techo global es 111 celdas. La simulación geométrica presentada durante la conversación no dispone de ejecución reproducible verificable: se retiran sus cifras de candidatos, máximos, distribuciones y parejas como evidencia. No se ha comprobado RF ni factibilidad geométrica de las configuraciones.

[D] Preferencias provisionales MVP: 5 EUR equivalentes por celda (20 por m²), 40 por abertura interior, penalización base 1 por euro y adicional 0,5 por euro de exceso. Son hipótesis de utilidad, no valor monetario real de seguridad. Multiplicar la expresión en euros por 200 produce coeficientes enteros:

$$F=1000C+8000P_{int}-2K-E.$$

| Comparación marginal | Bajo ideal | Sobre ideal |
|---|---:|---:|
| PIR: celdas nuevas para mejora estricta | 15 | 22 |
| MAG interior: utilidad neta equivalente en EUR | +5 | -12,50 |
| PIR frente a un MAG interior: celdas para preferencia estricta | 16 | 19 |

Los umbrales suponen que cada alternativa está íntegramente en el tramo indicado, es admisible y no cambia otros criterios. Sobre ideal, el umbral frente al MAG es 19 celdas, pero para mejorar también respecto a no instalar nada se requieren 22. Bajo ideal, 5 EUR/celda evita exigir 71 celdas como ocurriría con 1 EUR/celda; valores de 15 EUR/celda permitirían justificar un PIR con solo 5 celdas nuevas. No son resultados del solver. La utilidad MAG se redujo de 50 a 40 y la penalización adicional de 100% a 50% para moderar incentivos. Los pesos no eliminan toda posibilidad de preferencias indeseadas: la protección interior puede seguir compitiendo con cobertura.

Ejemplo económico estricto estudio_40, ideal 500 EUR y máximo 650 EUR (ilustrativos):

| PIR | Coste EUR | Exceso EUR | Penalización equivalente EUR |
|---:|---:|---:|---:|
| 0 | 460,80 | 0 | 460,80 |
| 1 | 531,70 | 31,70 | 547,55 |
| 2 | 602,60 | 102,60 | 653,90 |

Primer PIR requiere 18 celdas nuevas; segundo 22 respecto a configuración de uno. No se deduce cuál es óptima sin geometría y restricciones. Los presupuestos de ejemplo no sustituyen los de escenario ni fijan un ideal por defecto.

## 3. Consolidación (2.5.7 / D03.7)

Formulación secundaria general:

$$\max F=w_CC+w_PP_{int}-w_KK-w_EE,$$

con w_C,w_P,w_K enteros positivos, w_E entero no negativo. Valores MVP (1000,8000,2,1). Validar coeficientes y cotas de expresión compatibles con CP-SAT. Redundancia excluida. La protección exterior mantiene prioridad D02. No hay porcentaje de seguridad deducible de F ni comparabilidad directa entre escenarios distintos.

Métricas independientes: cobertura en celdas/m²/porcentaje; protección exterior e interior (protegidas/desprotegidas y porcentaje aplicable); coste, exceso y margen B_max-K; R,S,X; valor objetivo y contribuciones por término. No confundir utilidad con validación de seguridad física.

[D] D03.1–D03.6 aprobadas. Consolidación documental solicitada por el usuario, con apartado de mejoras reducido. D03 queda cerrada conceptualmente a efectos de continuidad (9/14 decisiones globales, 5/8 fases de modelización); no implica implementación ni validación.

## 4. Pruebas previstas y limitaciones

| Caso | Resultado esperado |
|---|---|
| Cobertura múltiple | n=0/1/2/3 implica c=0/1/1/1; R por celda=0/0/1/1; S=0/0/1/2; X=0/0/0/1. |
| PIR opcional sin nueva cobertura | Empeora F si coste positivo y resto constante. |
| Protección interior ausente | P_int=0, porcentaje no aplicable. |
| Exceso | Exacto bajo, en y sobre ideal, incluso w_E=0. |
| Pesos | Rechazar dominios inválidos y expresiones fuera de límites numéricos. |
| Prioridad exterior | Ninguna mejora secundaria sacrifica óptimo primario demostrado. |
| Objetivo | Evaluador independiente reproduce cada término y total entero. |

Pruebas no ejecutadas. No se garantiza cobertura máxima, factibilidad, rendimiento ni corrección computacional. D08/D11 (2.6) concretarán validación independiente y gestión de resolución; D12/D13 contrato y explicaciones; D14 evaluación experimental. Mantener pendientes de D02, incluida definición exacta de geometría, convenciones de montaje y presupuestos de referencia.

## 5. Principales ampliaciones para la entrega final

- **Calibración de pesos:** análisis reproducible de cobertura máxima y marginal, viviendas compartimentadas, sensibilidad y equilibrio MAG/PIR/coste.
- **Redundancia y solapamiento:** evaluar experimentalmente su posible incorporación a la función objetivo mediante recompensas o penalizaciones, considerando diversidad espacial y evitando concentración artificial. No se aprueba su inclusión por adelantado.
- **Ponderación según riesgo:** valorar prioridades diferenciadas de zonas y aberturas si existe justificación suficiente.

Son líneas de estudio, no compromisos de implementación. La evaluación básica y validación del MVP siguen siendo necesarias.

## 6. Fuentes y trazabilidad

Conversación de fase 2.5, plano estudio_40 aportado por el usuario, `informe_modelizacion_fase_2_4.md`, `informe_modelizacion_fases_2_1_a_2_3.md` y `continuidad_proyecto.md`. Las referencias técnicas de D02 se mantienen. No se realizó nueva inspección de repositorio ni consulta comercial.

**Nota editorial:** se interpreta la petición de realizar el informe como conformidad con la consolidación D03.7, no como aprobación de nuevas restricciones o mejoras. Se corrigen y recalculan umbrales económicos para los pesos revisados; se excluyen cifras geométricas no verificables. Los ejemplos de presupuesto son ilustrativos. No se ha modificado el repositorio.
