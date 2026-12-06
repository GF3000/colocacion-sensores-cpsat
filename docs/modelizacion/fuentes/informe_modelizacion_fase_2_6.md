# Informe de decisiones de modelización — fase 2.6

**Proyecto:** Colocación de sensores mediante CP-SAT · Modelos de Razonamiento, Máster en IA, UPM  
**Fecha:** 6 de diciembre de 2026 · **Estado:** 56 acuerdos aprobados; fase 2.6 cerrada conceptualmente y consolidación ratificada. Implementación y pruebas pendientes.

## 1. Alcance y fuentes

Complementa los informes de las fases 2.1–2.3, 2.4 (D02) y 2.5 (D03). Consolida D08 (evaluador independiente) y D11 (gestión de resolución). [D] acuerdo aprobado; [H] evidencia documental; [I] inferencia; [R] recomendación; [P] pendiente. No se ha inspeccionado nuevamente el repositorio ni ejecutado el solver o las pruebas. Las cifras de ejemplo no son resultados experimentales.

## 2. Registro de acuerdos D08

### 2.6.1 — Arquitectura e independencia

- [D] D08.1.a: arquitectura híbrida; evita tanto confiar en matrices como duplicar toda la geometría.
- [D] D08.1.b: evaluador sin dependencia de OR-Tools ni del método de resolución.
- [D] D08.1.c: compartir primitivas geométricas (distancia, ángulo, LOS, penetración RF), con pruebas unitarias.
- [D] D08.1.d: reconstruir montaje, relaciones, restricciones, métricas y objetivo desde instancia e instalación, sin confiar en matrices ni variables auxiliares.
- [D] D08.1.e: evaluador común para CP-SAT, voraz e instalaciones manuales.
- [D] D08.1.f: distinguir validez semántica, optimalidad, completitud de candidatos y validez física.

La independencia es respecto a la formulación y resultados precalculados, no respecto a todos los algoritmos geométricos. Un defecto compartido puede afectar a ambos componentes. En estudio_40, dos PIR y 112 objetivos implican como máximo 224 parejas PIR–objetivo por instalación, no una medición de rendimiento.

### 2.6.2 — Entradas y conocimiento

- [D] D08.2.a: esquemas JSON y comprobaciones semánticas programáticas.
- [D] D08.2.b: distinguir entrada inválida de instancia válida infactible; no rechazar por insuficiencia de recursos o ausencia de candidatos.
- [D] D08.2.c: plano rectangular, tipos y coordenadas válidos, aberturas físicas con identificadores únicos, clasificación explícita, pertenencia coherente y geometría recta y contigua para MVP.
- [D] D08.2.d: validar catálogo por tipo e inventario; conservar catálogo completo, rechazar habilitación de tipos no implementados.
- [D] D08.2.e: céntimos exactos (Decimal), valores finitos, pesos enteros, control de desbordamiento de expresiones y dominios CP-SAT.
- [D] D08.2.f: actualizar conocimiento DOM/REL/RES/FLEX/OBJ, sin motor genérico; R1–R8 como trazabilidad histórica.
- [D] D08.2.g: distinguir errores, advertencias y diagnósticos de factibilidad; acumular errores independientes.
- [D] D08.2.h: no corregir ni sustituir silenciosamente entradas inválidas; normalización exacta permitida.
- [D] D08.2.i: registrar condiciones necesarias de factibilidad sin sustituir el protocolo CP-SAT en MVP.

Escala 0,5 m/celda, montaje mural 0,25 m, ocho orientaciones PIR; objetivos derivados del plano, radiador incluido. No exigir habitaciones ni cobertura mínima. Inventarios enteros no negativos; 0 <= B_ideal <= B_max. Costes positivos con precisión de céntimos. Alcances positivos, apertura en (0,360], penalización RF no negativa; parámetros físicos provisionales no equivalen a certificación. Pesos w_C,w_P,w_K positivos enteros y w_E no negativo entero. La cota factible |F| <= w_C|T| + w_P|A_int| + w_K B_max + w_E(B_max-B_ideal) no sustituye la comprobación de dominios declarados y expresiones del modelo. Validar entradas antes de preprocesar; validar modelo construido antes de resolver.

### 2.6.3 — Evaluación semántica

- [D] D08.3.a: evaluar por dependencias, acumular infracciones independientes y omitir comprobaciones sin prerrequisitos.
- [D] D08.3.b: reconstruir DOM01–04 (montaje, unicidad, orientación, térmica).
- [D] D08.3.c: reconstruir REL01–06 y métricas derivadas.
- [D] D08.3.d: comprobar RES01–07, FLEX01 y U_ext fijado en E3.
- [D] D08.3.e: objetivo entero exacto, contribuciones y métricas informativas.
- [D] D08.3.f: contrastar métricas individuales y objetivo; bloquear publicación de resultados inconsistentes.
- [D] D08.3.g: abertura sin MAG admisible tiene protección cero.
- [D] D08.3.h: PAN en centro de celda libre ordinaria; coordenadas canónicas en unidades de 0,25 m.
- [D] D08.3.i: orientación compatible con algún soporte válido sin penetración inicial en muro; lado de montaje explícito en aberturas interiores ambiguas. MAG en centro geométrico de superficie de montaje.
- [D] D08.3.j: separar validez semántica, consistencia con solver y error interno.

| ID | Comprobación |
|---|---|
| DOM01 | MAG por abertura; PIR/SIR mural; PAN centro libre ordinario. |
| DOM02 | Identidad semántica, sin duplicados; coexistencia D02 permitida. |
| DOM03 | Ocho orientaciones, soporte válido y dirección admisible. |
| DOM04 | Fuente térmica coincidente o visible en sector invalida PIR completo. |
| REL01 | Sector PIR 12 m, 88,5°, LOS conservadora; tolerancias D02. |
| REL02 | n_t número de PIR que cubren t; c_t=1[n_t>=1]; C=sum c_t. |
| REL03 | b_a=1 si MAG admisible protege abertura; P_ext/P_int por categoría; U_ext=|A_ext|-P_ext. |
| REL04 | d_eff=d+3N_m, máximo 15 m; mínimo euclídeo PIR–PAN 1 m. |
| REL05 | K suma de precios de catálogo en céntimos. |
| REL06 | E=max(0,K-B_ideal). |
| RES01–03 | Exactamente un PAN, al menos una SIR, al menos un MAG o PIR. |
| RES04–07 | RF de todos los periféricos, presupuesto máximo, inventario, capacidad PAN. |
| FLEX01 | U_ext=0 en estricto; flexible permite desprotección; E3 fija U_ext*. |
| OBJ01–05 | F=w_C C+w_P P_int-w_K K-w_E E; redundancia neutral. |

Pesos MVP (1000,8000,2,1). R=sum 1[n_t>=2], S=sum(n_t-c_t), X=S-R. Superficie 0,25C; porcentajes no aplicables con denominador vacío; margen B_max-K. Comparar valores enteros por celda, abertura y agregado cuando estén disponibles; reconstruir objetivo entero de variables, no confiar exclusivamente en ObjectiveValue() flotante. Diferencias exclusivamente visuales de redondeo no invalidan. F negativo no implica invalidez. El evaluador no demuestra óptimo ni completitud.

### 2.6.7 — Errores y pruebas D08

- [D] D08.4.a: identificadores estables; distinguir errores técnicos, semánticos e infactibilidad.
- [D] D08.4.b: pytest, reglas normativas y casos límite.
- [D] D08.4.c: intersección geométrica directa LOS; penetraciones de longitud positiva en interior de unión de muros para RF.
- [D] D08.4.d: tolerancias RF 1e-9 m; magnitudes enteras exactas. Cobertura conserva 1e-9 m y grados.
- [D] D08.4.e: pruebas negativas e inconsistencias deliberadas.
- [D] D08.4.f: enumeración exhaustiva pequeña (inicialmente hasta 12 candidatos) y prueba separada de completitud.

LOS bloquea contactos intermedios con bordes/esquinas; excepción de soporte puntual autorizado si sale a espacio libre, simétrica al invertir segmento. LOS térmica permite terminar en superficie de fuente según D02; radiador no bloquea. RF no penaliza tangencias exteriores; fronteras internas de unión no son espacio libre. Preferir aritmética exacta para topología discretizada. Comparaciones RF inclusivas con tolerancia: d_eff <= R_RF+eps y d_PIR,PAN >= 1-eps.

## 3. Registro de acuerdos D11

### 2.6.4 — Estados y garantías

- [D] D11.1.a: conservar estado original por ejecución.
- [D] D11.1.b: separar estado, modalidad, validez, consistencia y garantía de optimalidad.
- [D] D11.1.c: distinguir garantías primaria, secundaria y lexicográfica.
- [D] D11.1.d: absolute_gap_limit=relative_gap_limit=0.
- [D] D11.1.e: publicar OPTIMAL/FEASIBLE solo tras validación y contraste satisfactorios.
- [D] D11.1.f: UNKNOWN, MODEL_INVALID y fallos de validación no prueban infactibilidad.

OPTIMAL refiere al modelo construido y criterio exacto configurado; FEASIBLE no demuestra optimalidad; INFEASIBLE prueba ausencia de solución en ese modelo; UNKNOWN inconcluyente; MODEL_INVALID error técnico. E1 óptimo implica óptimo estricto; E2 óptimo implica máxima protección exterior; E3 óptimo implica óptimo lexicográfico. E3 FEASIBLE conserva garantía primaria si respeta U_ext*. No atribuir garantía física.

### 2.6.5 — Protocolo e incumbentes

- [D] D11.2.a: E1 maximiza F estricto; solo INFEASIBLE activa E2 minimizando U_ext; solo OPTIMAL validado de E2 activa E3 maximizando F con U_ext fijado.
- [D] D11.2.b: conservar externamente incumbente validado de E2 antes de E3.
- [D] D11.2.c: selección lexicográfica; nunca devolver peor incumbente validado.
- [D] D11.2.d: recuperar E2 ante fallo de E3, informar incidencia.
- [D] D11.2.e: detectar contradicción E3 INFEASIBLE u OPTIMAL con F inferior a E2.
- [D] D11.2.f: trasladar incumbente mediante AddHint(), sin garantía de rendimiento.
- [D] D11.2.g: trazabilidad de estados, objetivos y garantías por etapa.

| Resultado | Actuación |
|---|---|
| E1 OPTIMAL/FEASIBLE válido | Devolver estricto. |
| E1 INFEASIBLE | E2 si hay tiempo. |
| E1 UNKNOWN/MODEL_INVALID/fallo validación | Finalizar sin flexibilizar. |
| E2 FEASIBLE válido, U_ext>0 | Devolver sin garantía primaria. |
| E2 OPTIMAL válido, U_ext>0 | Guardar; E3 si hay tiempo. |
| E2 FEASIBLE/OPTIMAL con U_ext=0 tras E1 INFEASIBLE | Contradicción; bloquear resultado y no iniciar E3 (D11.5.a). |
| E2 INFEASIBLE | Sin instalación; ambos modelos infactibles. |
| E2 UNKNOWN/error | Sin solución nueva; no afirmar infactibilidad global. |
| E3 OPTIMAL válido con F>=F_E2 | Devolver E3, garantía completa. |
| E3 FEASIBLE válido con F>F_E2 | Devolver E3, garantía primaria. |
| E3 FEASIBLE válido con F<=F_E2 | Conservar E2. |
| E3 UNKNOWN/error/contradicción | Conservar E2 si sigue siendo fiable, informar incidencia; no afirmar óptimo secundario. |

### 2.6.6 — Tiempo, cotas y gap

- [D] D11.3.a: límite global compartido sin reparto anticipado.
- [D] D11.3.b: 30 s configurables y provisionales.
- [D] D11.3.c: reloj monotónico; distinguir tiempo solver por etapa, resolución (construcción y validaciones intermedias) y total. Preprocesamiento inicial y validación final medidos fuera del límite; no interrumpir validación necesaria.
- [D] D11.3.d: registrar cotas por etapa y sentido, BestObjectiveBound(), solo fiables.
- [D] D11.3.e: gap absoluto |b-z| y relativo 100|b-z|/max(1,|z|), no aplicable sin incumbente validado o cota fiable; no criterio de parada.
- [D] D11.3.f: semilla 42, un trabajador, registrar configuración efectiva; no garantiza repetibilidad con tiempo real.
- [D] D11.3.g: no iniciar etapa sin tiempo restante; conservar incumbente validado.

Maximización: z<=óptimo<=b; minimización: b<=óptimo<=z. E2 gap absoluto en aberturas. E3 cota condicionada al óptimo primario. No mezclar cotas de objetivos diferentes. El límite global no es garantía estricta de latencia total.

### 2.6.7 — Pruebas D11

- [D] D11.4.a: mocks de estados y ejecuciones reales para comprobar protocolo.
- [D] D11.4.b: pruebas extremo a extremo estudio_40; toda instalación publicada validada; no exigir optimalidad en todos los escenarios reales en 30 s.

## 4. Plan mínimo de pruebas (no ejecutado)

| Área | Casos mínimos |
|---|---|
| Entradas | Plano irregular, clasificación ausente, inventario negativo/fraccionario, ideal>máximo, precios no exactos, parámetros no finitos, desbordamiento. Inventario cero válido. |
| Montaje | PAN centro libre, SIR mural sin orientación, MAG único por abertura, soportes múltiples, duplicado idéntico prohibido, coexistencia permitida. |
| LOS/sector | Bordes y esquinas bloquean, excepción soporte, simetría, 12 m y 44,25° incluidos, cruce 0/360, vidrio opaco. |
| Térmica | Fuente visible, coincidente, fuera de sector u ocluida; ventana fuente no se oculta por sí misma. |
| RF | Muros contiguos un tramo, tangencia cero, frontera interna, 15 m incluido, 0,99 m PIR incompatible y 1 m compatible si máximo satisfecho. |
| REL/OBJ | n=0/1/2/3, c, R/S/X, abertura multicelda una vez, PIR no sustituye MAG, exceso exacto incluso peso cero, objetivo negativo válido. |
| RES/FLEX | Ausencia/duplicación PAN, ausencia SIR/detector, desconexión, exceso un céntimo/unidad, capacidad, exterior desprotegida estricta vs flexible. |
| Contraste | Métricas incorrectas, objetivo incorrecto, errores compensados en total, excepción evaluador. |
| Protocolo | Todas las ramas E1/E2/E3, tiempo agotado, recuperación E2, contradicciones, no flexibilizar por error. |
| Enumeración | Hasta 12 candidatos (4096 combinaciones); comparar factibilidad y óptimos, no identidad de selección; conjunto esperado de candidatos independiente. |
| Extremo a extremo | estudio_40 con máximos 360, 450 y 600 EUR. |

[H] Costes heredados: PAN+SIR=355,80 EUR; con MAG=390,80 EUR; con tres MAG exteriores=460,80 EUR. 360 implica infactibilidad económica de ambos modelos; 450 del estricto, flexible por determinar; 600 no demuestra factibilidad estricta. 112 objetivos, techo condicionado 111/112 bajo térmica. No fijar cobertura esperada sin ejecución. Capacidad PAN 100 mencionada anteriormente pendiente de verificación documental del modelo concreto.

## 5. Revisión de coherencia y precisiones de cierre aprobadas

[I] D08/D11 mantienen D02/D03: única flexibilización exterior, objetivo secundario intacto, redundancia informativa, validación independiente y prioridad lexicográfica. Se concretan centro PAN, lado de montaje, soportes y tolerancias RF; no se modifican escala ni inventarios.

[D] Tres precisiones de cierre aprobadas expresamente:

1. **D11.5.a:** E2 con U_ext=0 tras E1 INFEASIBLE contradice la equivalencia de los modelos salvo FLEX01. Detectarlo, bloquear resultado contradictorio y revisar formulación; no iniciar E3. E2 FEASIBLE no implica necesariamente protección parcial en abstracto, pero cero sería inconsistente en este protocolo.
2. **D11.5.b:** Si un error de E3 compromete datos, primitivas o formulación compartidos, no presentar E2 automáticamente como fiable ni conservar una garantía primaria sin fundamento. Recuperar solo cuando la incidencia está aislada o se ha confirmado la fiabilidad anterior.
3. **D11.5.c:** BestObjectiveBound() es flotante: no usar valor redondeado ni gap visual cero como prueba exacta; comprobar sentido, finitud y precisión, omitir gap si no es fiable. Mantener objetivo entero exacto y distinguir garantía del estado de las métricas informativas.

[P] Contrato concreto, códigos y campos JSON, representación de errores, etapas no ejecutadas y explicaciones en D12/D13. Detalles de implementación de intersecciones y pruebas de completitud aún no verificados. No se certifica seguridad física ni se garantiza completitud por el mero uso de CP-SAT.

## 6. MVP y mejoras finales

MVP: validación estructural/semántica, primitivas compartidas probadas, evaluador independiente, protocolo y recuperación, límite global y trazabilidad, pruebas unitarias/negativas/integración/exhaustivas y estudio_40. Priorizar corrección antes de optimizar rendimiento.

Entrega final: pruebas generativas/diferenciales, geometría alternativa de referencia, versionado de esquemas, diagnóstico mediante assumptions, terminación analítica anticipada, calibración de tiempos/pesos, paralelismo, tiempo determinista, impacto de hints, callbacks y escalabilidad. Comparación sistemática CP-SAT/voraz en D14.

## 7. Continuidad

56 subdecisiones aprobadas (6+9+10+6+7+7+8+3). La subfase 2.6.8 queda ratificada expresamente; D08 y D11 cerradas conceptualmente: 11/14 decisiones globales y 6/8 fases de modelización. Restan D12/D13 (2.7 contrato y explicaciones) y D14 (2.8 experimentación). Revisar HEAD y cambios del compañero antes de implementar. Este informe no acredita cambios de código ni resultados de pruebas.

Fuentes: informes de fases 2.1–2.3, 2.4 y 2.5, continuidad_proyecto.md y acuerdos explícitos de la conversación de fase 2.6.
