# Especificación D01–D14 — 6 diciembre 2026
Los informes íntegros siguientes constituyen el registro detallado. Las precisiones de cierre 2.7 y 2.8 están ratificadas. Decisiones aprobadas posteriores prevalecen sobre anteriores; no convertir propuestas históricas en requisitos. D14 prevalece en alcance: solo CP-SAT MVP; voraz, T27.12, enumeración exhaustiva IS10 y experimentos avanzados aplazados. Mantener pruebas esenciales. SIR mural (2.4), PAN centro libre (2.6), cuadrícula 0,5/0,25 m y ocho orientaciones normativas. F=1000C+8000P_int−2K−E en céntimos; solo protección exterior flexibilizable. E1/E2/E3 según D11, 30 s globales. Evaluador independiente obligatorio. Contrato v2 sin compatibilidad v1 obligatoria. Codex puede reestructurar ampliamente. Presupuesto ideal experimental 360 EUR no es defecto de aplicación. Capacidad PAN 100 provisional. No certificar seguridad física. Ante ambigüedad semántica consultar.

## Fuente: informe_modelizacion_fase_2_4.md

# Informe de decisiones de modelización — fase 2.4

**Proyecto:** Colocación de sensores mediante CP-SAT · Modelos de Razonamiento, Máster en IA, UPM  
**Fecha:** 6 de diciembre de 2026 · **Estado:** D02 cerrada a nivel conceptual; implementación y validación pendientes.

## 1. Propósito, alcance y fuentes

Complementa `informe_modelizacion_fases_2_1_a_2_3.md` y `continuidad_proyecto.md`. Prevalece sobre ellos en las revisiones expresamente identificadas. `analisis_inicial.md` es antecedente histórico. Etiquetas: [D] acuerdo aprobado; [H] evidencia; [I] inferencia; [R] recomendación; [P] pendiente. Los acuerdos son especificación de diseño, no evidencia de funcionamiento.

[D] MVP: estudio_40, MAG, PIR, PAN y SIR, CP-SAT real, geometría, validación y conexión básica al frontend. Presentación 9 de diciembre; resultados preliminares admisibles. Comparaciones sistemáticas y ampliaciones para entrega final. No se modificó el repositorio en esta fase.

[H] Informe de Codex (`Texto pegado(5).txt`): main limpio, HEAD local/remoto `ee8e07d630565ee4aaf63c0a1b0b92192646a08b`, coincidente con auditoría anterior en el momento de la consulta. No se ejecutaron pruebas nuevas. Revisar HEAD antes de implementar. Fuentes: `datos/restricciones.json`, su esquema, catálogo y esquema, plano, documentación y generador ilustrativo. El backend auditado no es el solver definitivo.

### Diagnóstico de reglas originales

| Regla | Problema o cambio necesario |
|---|---|
| R1 | Montaje por celda insuficiente; catálogo SIR mural frente a D05 anterior. |
| R2 | Unicidad por celda incompatible con coexistencia aprobada. |
| R3 | Separar cobertura volumétrica de protección directa. |
| R4 | Protección por celda y equivalencia MAG/PIR incorrectas para la nueva semántica. |
| R5 | LOS conservadora y simétrica; no reutilizar Bresenham sin revisión. |
| R6 | Penalización por muros originalmente desactivada; mock no verifica conectividad general. |
| R7 | Incompatibilidad térmica necesita interpretación documentada. |
| R8 | Mock puede exceder presupuesto/inventario; no constituye solución válida. |

La configuración original declara reglas duras, pero la documentación contempla flexibilizar R4 y el mock usa RELAJADO y penalización de accesos. El esquema permite parámetros poco tipados. No conservar estas contradicciones. El objetivo histórico 10C+20D-K-2S-500U no está aprobado; D03 lo sustituirá.

## 2. Registro de acuerdos D02 (42 decisiones)

### 2.4.1 — R1/R2: montaje e infraestructura

- [D] D02.1: SIR en puntos murales sin orientación (REV08). Alternativas descartadas: centro libre cualquiera o centro libre adyacente al muro; se reutiliza geometría mural y se respeta catálogo.
- [D] D02.2: montaje duro por generación de candidatos admisibles; no mediante penalización.
- [D] D02.3: unicidad de candidato, no de celda. Permitir coexistencia de tipos y PIR de distinta orientación incluso en mismo punto. No duplicar candidato idéntico ni MAG de una misma abertura. Abstracción de alturas, no garantía de montaje físico simultáneo.
- [D] D02.4: exactamente un PAN.
- [D] D02.5: al menos una SIR. Infraestructura completa aunque no aporte cobertura; no hacerla opcional para abaratar resultados.

Sea Q_k el conjunto de candidatos del tipo k, Q su unión disjunta, x_q binaria. Cada candidato identifica tipo, posición física, orientación si procede, soportes y abertura si procede. MAG fijo por abertura; PAN en celda libre ordinaria (centro recomendado, aún pendiente de ratificación explícita); PIR/SIR en puntos murales. Generar extremos y punto medio de cada lado libre adyacente ortogonalmente a muro, deduplicar coordenadas conservando soportes. Ocho orientaciones PIR de 45°; eje hacia interior o paralelo a soporte válido, nunca penetrando muro. SIR sin modelo acústico. Cuadrícula fija 0,5 m, montaje 0,25 m, sin remuestreo. Pendiente criterio exacto en esquinas múltiples y coordenadas internas.

$$\sum_{q\in Q_{PAN}}x_q=1,\qquad\sum_{q\in Q_{SIR}}x_q\ge1.$$

### 2.4.2 — R3/R5: cobertura y visibilidad

- [D] D02.6: matriz binaria de cobertura geométrica precalculada.
- [D] D02.7: límites de distancia y ángulo inclusivos; LOS conservadora. Tolerancias iniciales propuestas y aceptadas: 10^-9 m y 10^-9 grados, numéricas, no márgenes físicos.
- [D] D02.8: cobertura volumétrica exclusiva del PIR; MAG protege aberturas, PAN/SIR no cubren.
- [D] D02.9: conteo y reificación exactos, no relajables.
- [D] D02.10: métricas en celdas, m² y porcentaje; sin mínimo obligatorio de cobertura.

T: centros de celdas objetivo (111 libres ordinarias y un radiador en estudio). a_qt=1 si q es PIR y distancia euclídea <=12 m, diferencia angular circular mínima <=44,25° y LOS válida; cero en otro caso. Ángulo 0° este, 90° norte, filas desde arriba. No redondear apertura a 90° ni truncar alcance. La LOS bloquea muros, puertas cerradas y ventanas; radiador no bloquea. Contacto intermedio con esquina o recorrido por borde bloquea incluso sin penetración. Contacto puntual con soporte autorizado en extremo de montaje permitido si sale al espacio libre; al invertir segmento se conserva la excepción en ese mismo extremo. No extenderla a otros extremos. Coincidencia PIR-centro objetivo imposible con candidatos murales del MVP. Algoritmo exacto pendiente.

$$n_t=\sum_q a_{qt}x_q,\quad c_t\in\{0,1\},\quad c_t\le n_t\le M_t c_t.$$

M_t es cota superior válida, por ejemplo inventario PIR (2 en estudio); puede ajustarse por número de candidatos. Así c_t equivale exactamente a n_t>=1, incluso si objetivo no premia cobertura. C=sum c_t; superficie=0,25C m²; porcentaje=100C/|T|. Estudio: 112 objetivos, 28 m². No excluir radiador ni exigir cubrirlo individualmente. Accesos fuera de T. R5 es definición geométrica, no interruptor del solver. Redundancia/solapamiento quedan para D03.

### 2.4.3 — R4: protección de aberturas

- [D] D02.11: protección directa solo MAG; no introducir protección indirecta PIR en MVP (requeriría trayectorias y zonas de tránsito).
- [D] D02.12: exteriores obligatorias en modelo estricto; interiores opcionales. Clasificación explícita, no inferida por borde. Todas las aberturas del estudio son exteriores.
- [D] D02.13: indicador por abertura física y métricas separadas.
- [D] D02.14: dos modelos, flexibilizar únicamente ante infactibilidad estricta demostrada; prioridad de protección exterior.
- [D] D02.15: al menos un detector MAG o PIR, incluso en modelo flexibilizado. PAN+SIR solos no constituyen sistema funcional según el modelo.

A=A_ext unión disjunta A_int. b_a=x_MAG(a) para candidato único de abertura (si no existe candidato admisible, indicador cero; esta convención de caso límite se propone para implementación, no fue ratificada expresamente). P_ext=sum b_a sobre exteriores, P_int análogo; U_ext=|A_ext|-P_ext. En estricto b_a=1 para toda exterior. En flexibilizado se minimiza U_ext prioritariamente. No equiparar PIR con MAG. No exigir MAG interiores por defecto ni decidir aún su recompensa.

$$\sum_{q\in Q_{MAG}\cup Q_{PIR}}x_q\ge1.$$

Alternativas descartadas: obligación permanente sin salida parcial, protección como simple término ponderado, obligatoriedad de todas las interiores. Motivo: conservar prioridad exterior y ofrecer solución parcial controlada cuando sea imposible cumplirla.

### 2.4.4 — R6: conectividad RF

- [D] D02.16: estrella, único PAN, sin repetidores; coordenadas físicas, orientación irrelevante para RF.
- [D] D02.17: contar tramos continuos de penetración de longitud positiva en interior de unión de muros, no celdas. Tangencia puntual, borde exterior y contacto puntual de soporte no penalizan; frontera interna de celdas contiguas no es espacio libre. Puertas, ventanas y radiador no penalizan.
- [D] D02.18: R_RF=15 m y lambda=3 m/tramo, provisionales, configurables, límite inclusivo; lambda=0 desactiva pérdida, no conectividad.
- [D] D02.19: vinculación con paneles compatibles, alternativa B; menos restricciones no garantiza mejor rendimiento.
- [D] D02.20: conectividad dura, no relajable.

$$d_{eff}(p,q)=\|p-q\|_2+\lambda N_m(p,q).$$

h_pq=1 si d_eff<=R_RF y, para PIR, distancia euclídea >=1 m (REV09 posterior); cero si no. No extender mínimo a otros tipos sin evidencia. Para cada periférico:

$$x_q\le\sum_{p\in Q_{PAN}}h_{pq}x_p.$$

Equivalente con un único PAN a x_p+x_q<=1 para cada pareja incompatible. No eliminar candidato por incompatibilidad con un solo panel. Diagonales brutas 9,43/14,15/22,36 m en estudio/piso/chalet: sin muros, 15 m no limita los dos primeros. Modelo simplificado, no propagación electromagnética; igual penalización para muro grueso y fino. No reducir alcance para forzar efecto experimental.

### 2.4.5 — R7: interferencia térmica

- [D] D02.21: modelo conservador de orientación y visibilidad (alternativa A revisada tras consultar manual).
- [D] D02.22: radiador y ventana soleada como fuentes potenciales; radiador en centro de celda, ventana como abertura física con punto representativo sobre superficie interior. Ventana ordinaria sin regla térmica específica.
- [D] D02.23: filtrar candidatos PIR incompatibles antes de CP-SAT.
- [D] D02.24: sin umbral térmico independiente de 2 m; usar alcance PIR como límite geométrico. Alternativa C con umbral configurable queda como posible sensibilidad, no modelo base.
- [D] D02.25: admisibilidad térmica dura, no flexibilizable automáticamente.

H: fuentes potenciales. I_qh=1 si distancia <= alcance PIR, diferencia angular <= semiapertura y visibilidad térmica válida. Coincidencia exacta con fuente implica incompatibilidad sin calcular ángulo. Visibilidad térmica permite terminar en superficie interior de fuente opaca, sin atravesar otros obstáculos; conserva excepción de soporte. Q_PIR válido contiene solo candidatos con I_qh=0 para toda fuente. No modificar T al filtrar.

[H] Manual Ajax MotionProtect Jeweller, actualizado 06/11/2026, pp. 19–20: evitar luz solar directa en lente, orientación hacia objetos de temperatura rápidamente variable (calefactores), objetos calientes en movimiento (cortinas sobre radiador), corrientes rápidas de aire, obstáculos y vidrio. No especifica distancia térmica mínima. Artículo de compensación (24/09/2024), pp. 1–2: ajuste interno de sensibilidad según temperatura ambiente, no inmunidad a interferencias. No modelar algoritmo interno sin datos.

[I] La regla adoptada aproxima conservadoramente estos riesgos; radiador estático no es necesariamente incompatible físicamente, ventana visible no implica sol directo y el alcance de detección no es alcance térmico certificado. No hay datos de horarios, temperatura, sol, corrientes o tasa de falsas alarmas. No atribuir la fórmula a Ajax. Alternativas B (distancia independiente de orientación), C (umbral de 2 m inicialmente propuesto) y D (dos umbrales) descartadas como base por falta de calibración. [I] Bajo esta regla, el centro del radiador no puede cubrirse por PIR admisible: techo 111/112=99,107...%, no garantía de alcanzar ese valor. REV03 queda resuelta bajo la política actual.

[H] Manual p.20 indica evitar PIR a menos de 1 m del hub/repetidor; REV09 añade mínimo euclídeo PIR–PAN. Manual pp.17,21 respalda montaje mural/esquina y altura 2,4 m; altura como condición física asumida recomendada, no dimensión optimizada. P.19 muestra geometría de detección, p.22 alcance 12 m. Pp.18,21–22 recomiendan pruebas de señal y detección reales; el solver no las sustituye.

### 2.4.6 — R8: recursos

- [D] D02.26: presupuesto máximo duro; importes enteros en céntimos, conversión decimal exacta.
- [D] D02.27: coste de equipamiento únicamente; no mano de obra, accesorios extra, mantenimiento, suscripciones ni energía.
- [D] D02.28: inventario máximo por tipo; conservar valores iniciales.
- [D] D02.29: capacidad PAN como restricción general; omisión solo si redundancia demostrada. Capacidad 100 según catálogo, pendiente verificar modelo concreto.
- [D] D02.30: conservar presupuestos originales; 600 EUR referencia de demostración del estudio.
- [D] D02.31: recursos duros, no flexibilizar automáticamente.
- [D] D02.32: presupuesto ideal flexible y máximo duro, penalización lineal del exceso; REV10. Pesos conjuntamente con D03, calibración posterior.

Usar K_cost para coste total (evita confundir K conjunto de tipos con K coste en discusión anterior).

$$K_{cost}=\sum_q k_q x_q\le B_{max},\qquad \sum_{q\in Q_k}x_q\le L_k.$$
$$\sum_{q\notin Q_{PAN}}x_q\le\sum_{p\in Q_{PAN}}H_p x_p.$$
$$0\le B_{ideal}\le B_{max},\qquad E=\max(0,K_{cost}-B_{ideal}).$$

E debe ser exacto (p. ej. AddMaxEquality en CP-SAT); no condición de factibilidad adicional. Penalización -w_E E; [R] combinar con -w_K K_cost para incentivar ahorro también bajo ideal, pendiente formalización D03. Pesos coherentes con céntimos, no confundir penalización por euro con por céntimo. [R] Compatibilidad con datos antiguos: único presupuesto interpretado como máximo e ideal igual al máximo; revisar contrato D12. No se han fijado ideales de referencia ni pesos. Usuario prefiere evaluarlos conjuntamente y variar experimentalmente, especialmente para entrega final.

| Tipo | EUR | Céntimos | Estudio | Piso | Chalet |
|---|---:|---:|---:|---:|---:|
| MAG |35,00|3500|4|8|14|
| PIR |70,90|7090|2|4|8|
| PAN |289,90|28990|1|1|1|
| SIR |65,90|6590|1|2|3|

Presupuestos originales 450/800/1400 EUR. Inventario periférico máximo 7/14/25, inferior a capacidad catalogada 100. Precios no totalmente verificados; MAG estimado. Inventario no obliga a consumir unidades ni equivale a candidatos.

| Configuración estudio | Coste EUR |
|---|---:|
| PAN+SIR |355,80|
| +1 MAG |390,80|
| +2 MAG |425,80|
| +1 PIR (sin MAG) |426,70|
| +3 MAG |460,80|
| +3 MAG+1 PIR |531,70|
| +3 MAG+2 PIR |602,60|

Son cotas económicas, no soluciones verificadas. A 450 no cabe protección completa; con prioridad exterior, si dos MAG son factibles, no cabe PIR adicional. A 500 caben tres MAG pero no PIR adicional; a 600 cabe uno, no dos. [R] Ensayar máximos 300,360,400,450,500,550,600,650 EUR; D14 cierra diseño. A 300 infraestructura imposible; a 360 no cabe detector. Ideal inferior a coste estricto no autoriza flexibilizar si máximo permite solución.

### 2.4.7 — Política de flexibilización e infactibilidad

- [D] D02.33: protección exterior única condición flexibilizable automáticamente; dominios, definiciones y demás restricciones permanecen.
- [D] D02.34: F0 conjunto que cumple todas condiciones no flexibilizables; F_E={x en F0: U_ext=0}; F_F=F0. F_E subconjunto F_F.
- [D] D02.35: validar entrada, generar candidatos/relaciones, resolver estricto; solo INFEASIBLE demostrado autoriza flexibilizar. OPTIMAL/FEASIBLE devuelven instalación estricta validada; UNKNOWN/MODEL_INVALID no autorizan flexibilización.
- [D] D02.36: prioridad lexicográfica en flexibilizado: minimizar U_ext, si óptimo demostrado fijar U_ext=U_ext* y optimizar criterios secundarios D03. Hasta tres ejecuciones incluyendo estricta. Si primera etapa flexible solo FEASIBLE, solución parcial válida tras evaluación, sin afirmar máxima protección. Gestión de tiempos y conservación de incumbentes pendiente D11.
- [D] D02.37: separar estado solver (OPTIMAL, FEASIBLE, INFEASIBLE, UNKNOWN, MODEL_INVALID), modelo (ESTRICTO/FLEXIBILIZADO), validación (VÁLIDA/INVÁLIDA/NO APLICABLE). Conservar estados de etapas; optimalidad local no equivale a global. RELAJADO no es estado CP-SAT.
- [D] D02.38: diagnósticos verificables mediante condiciones necesarias y resultados de resolución; no inventar causas. Núcleos de infactibilidad mediante assumptions como posible ampliación.

Si ambos modelos son INFEASIBLE, no hay instalación admisible. Si flexible UNKNOWN, no concluir infactibilidad global. Una entrada inválida no es una instancia infactible. Evaluador independiente obligatorio según D08 pendiente; nunca devolver como válida una instalación que incumpla restricciones duras. El contrato de errores y resultados se concreta en D11/D12. Una solución parcial no equivale a una instalación con protección exterior completa.

### 2.4.8 — Consolidación

- [D] D02.39: reorganizar en DOM, REL, RES, FLEX, OBJ.
- [D] D02.40: conservar R1–R8 como trazabilidad histórica, no estructura normativa ni interruptores indiscriminados.
- [D] D02.41: separación conceptual de responsabilidades backend.
- [D] D02.42: consolidar 42 decisiones y revisiones en este informe.

## 3. Catálogo normativo consolidado

| ID | Semántica | Origen |
|---|---|---|
| DOM01 | Montaje admisible por tipo | R1 |
| DOM02 | Unicidad de candidato y coexistencia | R2 |
| DOM03 | Orientaciones PIR admisibles | D05 |
| DOM04 | Admisibilidad térmica | R7 |
| REL01 | Cobertura geométrica y LOS | R5 |
| REL02 | Conteo y reificación | R3 |
| REL03 | Protección directa por abertura | R4 |
| REL04 | Compatibilidad RF | R6, REV09 |
| REL05 | Coste de equipamiento | R8 |
| REL06 | Exceso sobre ideal | D02.32 |
| RES01 | Exactamente un PAN | R2 |
| RES02 | Al menos una SIR | R2 |
| RES03 | Al menos un detector | Nueva |
| RES04 | Conectividad RF | R6 |
| RES05 | Presupuesto máximo | R8 |
| RES06 | Inventario máximo | R8 |
| RES07 | Capacidad PAN | Nueva |
| FLEX01 | Protección exterior completa | R4 |
| OBJ01 | Cobertura volumétrica | Provisional D03 |
| OBJ02 | Protección directa | Provisional D03 |
| OBJ03 | Coste | Provisional D03 |
| OBJ04 | Exceso ideal | Provisional D03 |
| OBJ05 | Redundancia/solapamiento | Provisional D03 |

DOM y REL no son preferencias conmutables. RES nunca se flexibilizan automáticamente. FLEX01 obligatorio en estricto. OBJ son identificadores provisionales, no una función objetivo aprobada; evitar premiar dos veces magnitudes sin justificación. Protección exterior es constante en estricto y tras fijar óptimo primario flexible. D03 debe decidir utilidad de interiores, redundancia, coste y exceso, unidades y prioridades. No introducir cobertura mínima sin revisión explícita.

Arquitectura: datos → validación de entradas → generación de candidatos DOM → precálculo geométrico/térmico/RF → construcción CP-SAT (REL algebraicas, RES, FLEX, OBJ) → protocolo de resolución → evaluador independiente → resultado y explicación. La admisibilidad térmica requiere geometría durante generación; las etapas pueden compartir primitivas geométricas sin dependencia circular. No se aprueban aún nombres de módulos, clases o interfaces.

## 4. Revisiones de informes anteriores

| Revisión | Cambio y efecto |
|---|---|
| REV08 | D05.a: SIR deja de ubicarse en centro libre; puntos murales sin orientación. Reutilizar soportes, coordenadas RF y visor. PAN permanece libre ordinario. |
| REV09 | D09: añadir mínimo euclídeo PIR–PAN de 1 m documentado. Matriz h cambia, formulación B no. Otros tipos pendientes de evidencia. |
| REV10 | Datos de escenario: dos presupuestos, máximo duro e ideal flexible; exceso exacto y futura penalización. Adaptar configuración, contrato y pruebas. |

REV01–REV07 siguen vigentes con precisiones: REV01 MAG fijo, ambigüedad de aberturas interiores pendiente; REV02 LOS y excepción de soporte precisadas, fuente opaca con excepción térmica separada; REV03 techo condicionado ahora aplicable bajo R7 aprobada; REV04 coexistencia intacta; REV05 orientación y esquinas aún pendientes de detalle; REV06 coordenadas RF y penetración precisadas; REV07 discretizaciones intactas. D01 y D07 concretadas por R4; D04 límites y métricas cerrados; D09 formulación B sustituye A como elección inicial. D06 sin habitaciones y D10 escala fija no cambian. D02 pasa a cerrada: 8 de 14 decisiones globales aprobadas, cuatro de ocho fases del bloque 2 cerradas. No confundir 42 subdecisiones con 42 decisiones globales.

## 5. Plan de pruebas y revisión de coherencia

Pruebas previstas, no ejecutadas:

| Área | Caso y resultado esperado |
|---|---|
| Montaje | SIR mural sin orientación; MAG único por abertura; PIR/SIR no en radiador; deduplicar puntos conservando soportes. |
| Coexistencia | PIR mismo punto distinta orientación permitido; duplicado idéntico prohibido; múltiples tipos por celda permitidos. |
| LOS | Esquina intermedia y borde bloquean; soporte puntual autorizado permite salida; invertir segmento conserva resultado. |
| Sector | 12 m y 44,25° incluidos; fuera de límites excluido; cruce 0/360 correcto; vidrio opaco. |
| Cobertura | n=0/1/2 implica c=0/1/1; 112 objetivos constantes; radiador no bloquea. |
| Aberturas | Dos celdas de una abertura cuentan una vez; PIR no sustituye MAG; interior opcional. |
| RF | 8 m+0=8 válido; 8+6=14 válido; 9+6=15 válido; 10+6=16 inválido; 16 sin muro inválido; grosor continuo cuenta una vez; tangencia cero. |
| RF mínimo | PIR a 0,99 m incompatible; a 1 m admisible si cumple máximo; no eliminar por un panel incompatible si otro compatible. |
| Térmica | Fuente visible dentro de sector incompatible; fuera de sector/alcance u ocluida admisible según R7; ventana fuente no se oculta por su propia superficie; radiador no cubrible bajo regla base. |
| Recursos | Igualdad de presupuesto/inventario permitida; un céntimo o unidad extra prohibidos; PAN inventario cero infactible; PIR inventario cero permitido si demás condiciones. |
| Entrada | Presupuesto negativo, ideal mayor que máximo, inventario negativo/no entero: inválidos. |
| Exceso | Coste menor/igual ideal E=0; mayor E=diferencia exacta; superar máximo prohibido. |
| Protocolo | Estricto UNKNOWN no flexibiliza; INFEASIBLE sí; flexible FEASIBLE sin óptimo primario no prueba máxima protección; 360 EUR infactible incluso flexible. |

No se detectó contradicción conceptual que impida cierre, pero no se ha demostrado factibilidad de configuraciones ni corrección computacional. Casos sintéticos con muros y fuentes necesarios aunque estudio sea diáfano. No eliminar candidatos por baja cobertura sin prueba de dominancia; tampoco confundir reducción de restricciones con rendimiento garantizado.

## 6. Pendientes y continuidad

- D03 / 2.5: formulación completa, objetivos y prioridades, pesos y unidades, ideales de referencia, penalización coste/exceso, redundancia, protección interior. Coeficientes iniciales razonados para presentación, sensibilidad sistemática para entrega final. No adoptar objetivo histórico automáticamente.
- D08/D11 / 2.6: evaluador independiente, estados por etapa, tiempos, incumbentes, cotas/gap, errores, pruebas. Algoritmos LOS y conteo RF robustos, tolerancias RF, casos de esquinas, candidatos sin cobertura y fuentes coincidentes.
- D12/D13 / 2.7: contrato y esquemas, coordenadas, aberturas interiores ambiguas, centro PAN, múltiples dispositivos, dos presupuestos, estados y explicaciones verificables; adaptar frontend sin confundir mock y solver.
- D14 / 2.8: diseño experimental, CP-SAT vs voraz con mismas entradas y semántica, sensibilidad de presupuesto/pesos/RF/térmica y 8 vs 16 orientaciones; registrar candidatos, variables, restricciones, métricas, coste, objetivo, tiempo, estados, cotas, versiones, semilla, workers y límites. No variar resolución del plano sin revisar D10. No presentar CSV ilustrativo como resultados.
- Documentación: verificar precios, modelo y capacidad PAN, manuales MAG/SIR (incluidas posibles distancias RF mínimas), viabilidad de orientaciones y montaje real. Conservar manuales aportados. Validación física fuera de garantías del prototipo.
- Coordinación: revisar cambios del compañero y HEAD actual antes de implementar; reparto detallado pendiente. No modificar repo hasta especificación suficiente y aprobación.

## 7. Referencias y trazabilidad documental

- Ajax Systems (2026), *MotionProtect Jeweller user manual*, actualizado 6 noviembre 2026. https://ajax.systems/support/manuals/motionprotect/ — PDF aportado, pp. 3–5 (principio/compensación), 17–22 (ubicación, señal, geometría, restricciones y pruebas).
- Ajax Systems (2024), *What is temperature compensation in motion detectors*, actualizado 24 septiembre 2024. https://ajax.systems/support/posts/what-is-temperature-compensation/ — PDF aportado, pp. 1–2.
- Informe Codex `Texto pegado(5).txt`, inspección estática del HEAD indicado; reglas, catálogo, esquema, documentación y mock. No equivale a verificación actual del repo.
- `informe_modelizacion_fases_2_1_a_2_3.md`, `continuidad_proyecto.md`, `analisis_inicial.md`, `Guidelines for Student Projects.pdf`, `Suggested Topics for Student Projects.pdf`.

**Nota editorial:** se distingue K_cost de K tipos para evitar colisión de notación; se explicita como propuesta el caso de abertura sin candidato y la implementación exacta de E. Se corrige el recuento de avance global (8/14) y se conservan como pendientes las convenciones no ratificadas. Ninguna de estas precisiones constituye una nueva aprobación del usuario. El informe no sustituye las fuentes originales ni certifica una instalación real.


---

## Fuente: informe_modelizacion_fase_2_5.md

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


---

## Fuente: informe_modelizacion_fase_2_6.md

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


---

## Fuente: informe_modelizacion_fase_2_7.md

# Informe de decisiones de modelización — fase 2.7

**Proyecto:** Colocación de sensores mediante CP-SAT · Modelos de Razonamiento, Máster en IA, UPM  
**Fecha:** 6 de diciembre de 2026 · **Estado:** 69 acuerdos aprobados; consolidación 2.7.9 pendiente de ratificación. Implementación y pruebas pendientes.

## 1. Alcance y fuentes

Consolida D12 (contratos e integración) y D13 (explicabilidad). Complementa los informes de las fases 2.1–2.6; no sustituye sus restricciones, objetivo ni protocolo. [D] acuerdo aprobado; [H] evidencia; [I] inferencia; [R] recomendación; [P] pendiente.

[H] Auditoría estática aportada por Codex (`Texto pegado(7).txt`): HEAD main `ee8e07d630565ee4aaf63c0a1b0b92192646a08b`, limpio y sincronizado en el momento de la auditoría. Backend simulado, motores reales pendientes; contrato v1 basado en filas/columnas, referencias por índices y estado agregado. El simulador selecciona ejemplos por presupuesto nominal, incluso el menor si ninguno cabe; no representa resolución real. El agrupamiento ortogonal de símbolos no garantiza identidad física de aberturas. Solo estudio_40 dispone de plano según la auditoría. No se ha comprobado nuevamente HEAD ni ejecutado pruebas.

## 2. Registro normativo D12

### 2.7.1 — Auditoría y adaptación (9 acuerdos)

- [D] D12.1.a: adaptación selectiva de la arquitectura existente.
- [D] D12.1.b: sustituir el contrato de solución por v2.
- [D] D12.1.c: sin compatibilidad retrospectiva obligatoria; actualizar consumidores.
- [D] D12.1.d: interfaz Python directa, sin servicio HTTP obligatorio.
- [D] D12.1.e: conservar simulador como ilustrativo, sin garantías computacionales.
- [D] D12.1.f: modelo aprobado como fuente de verdad.
- [D] D12.1.g: adaptar pruebas existentes y sustituir las obsoletas.
- [D] D12.1.h: Codex puede crear, modificar, reorganizar o eliminar archivos cuando esté justificado.
- [D] D12.1.i: elaborar especificación consolidada y plan incremental para Codex al terminar la modelización, separando MVP y mejoras.

Las decisiones de fases 2.1–2.8 prevalecen sobre el código existente. Reutilización preferible, no obligatoria; preservar trabajo útil del compañero cuando sea compatible. Codex implementa, prueba y propone estructura; ChatGPT especifica y revisa; usuario aprueba. No trasladar conversaciones sin depurar como requisitos normativos.

### 2.7.2 — Entrada y configuración efectiva (8 acuerdos)

- [D] D12.2.a: representación común de instancia para CP-SAT, voraz y evaluador.
- [D] D12.2.b: separar escenario, catálogo, recursos, parámetros del modelo y resolución.
- [D] D12.2.c: presupuesto ideal y máximo explícitos; migrar presupuesto antiguo a ambos inicialmente, modificables.
- [D] D12.2.d: céntimos enteros, metros, grados, inventarios y pesos enteros.
- [D] D12.2.e: configuración centralizada, sin duplicación de defaults ni modificación de restricciones normativas.
- [D] D12.2.f: validación estructural y semántica previa a candidatos según D08.
- [D] D12.2.g: registrar configuración efectiva completa y referencias a datos utilizados.
- [D] D12.2.h: distribución física y estructuras Python delegadas a Codex.

Entrada conceptual: escenario (ID, plano, aberturas), catálogo, recursos (ideal, máximo, inventario), configuración (tipos habilitados, geometría, RF), optimización (pesos), resolución (método, tiempo, semilla, trabajadores). Valores MVP: escala 0,5 m, montaje 0,25 m, ocho orientaciones PIR, alcance PIR 12 m y apertura 88,5°, RF 15 m, penalización 3 m/muro, mínimo PIR–PAN 1 m, pesos (1000,8000,2,1), 30 s, semilla 42, un trabajador. Migrar ideal=max desactiva inicialmente el exceso; no es una preferencia económica universal. Validar dominios, precisión y desbordamiento según D08.

### 2.7.3 — Representación espacial (8 acuerdos)

- [D] D12.3.a: posiciones canónicas enteras (u,v) en unidades de 0,25 m.
- [D] D12.3.b: origen superior izquierdo, u derecha, v abajo; 0° este, 90° norte.
- [D] D12.3.c: coordenadas métricas derivadas, sin fuentes duplicadas.
- [D] D12.3.d: IDs explícitos únicos en su ámbito, independientes del orden.
- [D] D12.3.e: deduplicar candidatos por tipo, posición, orientación y abertura cuando proceda; conservar soportes asociados.
- [D] D12.3.f: abertura con ID, tipo, celdas, clasificación y superficie de montaje, lado explícito si ambiguo.
- [D] D12.3.g: coexistencia según D02; separación visual sin alterar posición.
- [D] D12.3.h: estructuras y algoritmos concretos delegados a Codex.

Centro de celda (r,c), índices desde cero: (u,v)=(2c+1,2r+1); x=0,25u, y=0,25v. Para ángulo θ, dirección en ejes del plano (cos θ,-sin θ). Identidad de tipo por catálogo, abertura por ID de escenario, dispositivo por ID de instalación, soporte por referencia geométrica. No inferir identidad física únicamente por conectividad de símbolos.

### 2.7.4 — Salida y métricas (9 acuerdos)

- [D] D12.4.a: contrato común independiente del método.
- [D] D12.4.b: instalación explícita conforme a D12.3.
- [D] D12.4.c: publicar métricas y relaciones reconstruidas por evaluador tras comprobaciones.
- [D] D12.4.d: cobertura por celda y PIR, protección por abertura, enlaces RF individuales.
- [D] D12.4.e: todas las métricas D02/D03/D08, incluida redundancia informativa.
- [D] D12.4.f: objetivo entero exacto, pesos y contribuciones; U_ext separado como criterio primario flexible.
- [D] D12.4.g: instalación y evaluación null cuando no haya solución publicable; no inventar ceros.
- [D] D12.4.h: null para magnitudes no aplicables; distinguir cero real de ausencia.
- [D] D12.4.i: registrar etapas, sin historial completo obligatorio de incumbentes.

Bloques conceptuales: identificación (version "2", escenario, método, procedencia), configuración efectiva, resolución, instalación, evaluación, validación, explicación. Dispositivos: ID, tipo, posición; orientación PIR; abertura MAG; soportes MAG/PIR/SIR; campos no aplicables sin valores ficticios. Evaluación: matriz n_t, celdas por PIR, MAG por abertura, enlaces periférico–PAN con distancia euclídea, tramos de muro, distancia efectiva y compatibilidad; inventario utilizado/disponible, capacidad PAN; coste, exceso y margen; cobertura, superficie y porcentaje; protección interior/exterior separadas; redundancia y objetivo.

C=sum c_t; superficie=0,25C; porcentaje=100C/|T| si denominador positivo. R=sum 1[n_t>=2], S=sum(n_t-c_t), X=S-R. P_ext/P_int cuentan aberturas físicas protegidas por MAG; U_ext=|A_ext|-P_ext. K en céntimos; E=max(0,K-B_ideal); margen=B_max-K. F=w_C C+w_P P_int-w_K K-w_E E. Pesos por defecto (1000,8000,2,1). F no es porcentaje de seguridad. Radiador permanece en denominador. No añadir cobertura mínima ni premiar redundancia.

### 2.7.5 — Estados, garantías y errores (9 acuerdos)

- [D] D12.5.a: separar estado original, modalidad, validación, consistencia y resultado global.
- [D] D12.5.b: garantías explícitas conforme a D11.
- [D] D12.5.c: trazabilidad E1/E2/E3, incluso no ejecutadas y motivo.
- [D] D12.5.d: etapa de procedencia del incumbente publicado.
- [D] D12.5.e: cotas, gaps y tiempos D11; null si no fiables/aplicables.
- [D] D12.5.f: incidencias con códigos estables, categorías, mensajes y evidencias.
- [D] D12.5.g: recuperación transparente sin invalidar incumbente todavía fiable.
- [D] D12.5.h: procedencia computacional/ilustrativa obligatoria; ejemplos sin garantías reales.
- [D] D12.5.i: no atribuir estados o garantías CP-SAT al voraz.

Dimensiones conceptuales: estado bruto OPTIMAL/FEASIBLE/INFEASIBLE/UNKNOWN/MODEL_INVALID; modalidad estricta/flexible/no aplicable; validez válida/inválida/no aplicable; consistencia consistente/inconsistente/no aplicable; resultado global instalación disponible/infactibilidad demostrada/inconcluyente/entrada inválida/error interno. No confundir error técnico con infactibilidad. Registrar por etapa ejecución, criterio y sentido, valor, cota, gaps, tiempo, validación, consistencia, incidencias y aceptación/descarte.

| Etapa y resultado | Tratamiento y garantía |
|---|---|
| E1 OPTIMAL válido | Óptimo estricto |
| E1 FEASIBLE válido | Factibilidad estricta |
| E1 INFEASIBLE | Activar E2 si queda tiempo |
| E1 UNKNOWN/error | No flexibilizar |
| E2 FEASIBLE válido, U_ext>0 | Factibilidad flexible, sin óptimo primario |
| E2 OPTIMAL válido, U_ext>0 | Máxima protección exterior; E3 si queda tiempo |
| E2 U_ext=0 tras E1 INFEASIBLE | Contradicción, bloquear, no E3 |
| E2 INFEASIBLE | Ambos modelos infactibles |
| E2 UNKNOWN/error | Sin prueba de infactibilidad global |
| E3 OPTIMAL válido, F>=F_E2 | Óptimo lexicográfico |
| E3 FEASIBLE válido, F>F_E2 | Publicar E3, garantía primaria |
| E3 FEASIBLE válido, F<=F_E2 | Conservar E2 |
| E3 error/UNKNOWN/contradicción | Recuperar E2 solo si sigue siendo fiable |

D11 prevalece: única relajación exterior; E3 fija U_ext óptimo. Tiempo global monotónico compartido; preprocesamiento inicial y validación final fuera del límite, construcción y validaciones intermedias dentro. Cotas fiables por criterio y sentido; gap absoluto |b-z|, relativo 100|b-z|/max(1,|z|); no mezclar criterios ni inferir optimalidad de redondeos. Garantías asociadas al incumbente publicado. Defecto compartido puede invalidar recuperación.

### 2.7.8 — Integración D12.6 (7 acuerdos)

- [D] D12.6.a: arquitectura modular lógica sin árbol físico impuesto.
- [D] D12.6.b: esquemas formales entrada/salida v2 y validación semántica.
- [D] D12.6.c: adaptar o sustituir componentes incompatibles.
- [D] D12.6.d: frontend configura y presenta, sin duplicar modelo.
- [D] D12.6.e: pruebas unitarias, semánticas, contrato e integración automatizadas.
- [D] D12.6.f: evaluador y métricas comunes para CP-SAT y voraz.
- [D] D12.6.g: migrar escenarios, ejemplos, esquemas, consumidores y documentación.

Arquitectura lógica: Streamlit ↔ contratos v2 ↔ orquestador (validación/configuración/protocolo) → generación de candidatos y relaciones → CP-SAT o voraz → evaluación independiente → explicabilidad y resultado. Evaluador reconstruye desde instancia e instalación, sin matrices precalculadas ni OR-Tools; puede compartir primitivas geométricas probadas. El orquestador invoca evaluación intermedia según D11, no solo al final. JSON Schema valida estructura; validación semántica verifica dominios y relaciones; evaluador comprueba instalación y contraste. Frontend adapta presupuestos, visor, indicadores, estados, explicaciones, comparación, simulador y exportación.

## 3. Registro normativo D13

### 2.7.6 — Instalaciones válidas (8 acuerdos)

- [D] D13.1.a: explicaciones deterministas mediante reglas y plantillas, sin LLM.
- [D] D13.1.b: función, contribución, coste y relaciones de cada dispositivo.
- [D] D13.1.c: cobertura individual, exclusiva y compartida por PIR, sin modificar objetivo.
- [D] D13.1.d: explicación global de cobertura, protección, economía, RF, restricciones y garantías.
- [D] D13.1.e: evidencias vinculadas a IDs, restricciones y métricas verificadas.
- [D] D13.1.f: no atribuir motivos de selección no demostrados; contribución no implica necesidad.
- [D] D13.1.g: backend genera evidencias y explicaciones; frontend presenta.
- [D] D13.1.h: sin resoluciones adicionales obligatorias en MVP.

MAG: abertura, categoría, coste, RF. PIR: posición, orientación, cobertura, coste, RF. PAN: central, periféricos y capacidad. SIR: señalización, coste y RF. Para conjunto T_i cubierto por PIR i, individual=|T_i|, exclusiva=|{t en T_i:n_t=1}|, compartida=|{t en T_i:n_t>=2}|. Exclusiva equivale a pérdida de cobertura al retirar i con resto fijo, no prueba validez de retirada ni necesidad individual. Ejemplo: dos PIR con 50 y 45 celdas, 20 compartidas, exclusivas 30 y 25, unión 75. No afirmar que una ubicación es la mejor individualmente por ser parte de un óptimo global.

### 2.7.7 — Infactibilidad, flexibilización e incertidumbre (8 acuerdos)

- [D] D13.2.a: adaptar explicación a resultado global, modalidad y garantías.
- [D] D13.2.b: identificar flexibilización, aberturas desprotegidas y restantes restricciones cumplidas.
- [D] D13.2.c: diagnósticos verificables económicos, inventario y candidatos.
- [D] D13.2.d: distinguir causas suficientes, factores limitantes y causas no determinadas.
- [D] D13.2.e: no atribuir desprotección o falta de cobertura a causa específica sin evidencia.
- [D] D13.2.f: incertidumbre explícita, distinguir factibilidad, infactibilidad y optimalidad.
- [D] D13.2.g: explicar errores, interrupciones y recuperación D11.
- [D] D13.2.h: no exigir diagnóstico exhaustivo ni nuevas resoluciones en MVP.

Diagnósticos: cota inferior de coste superior a máximo, inventario menor que mínimo obligatorio, ausencia de candidatos PAN/SIR, abertura sin MAG admisible (impide estricto si exterior; no necesariamente flexible), descartes térmicos PIR (factor limitante salvo prueba suficiente). La ausencia de candidatos solo prueba imposibilidad en el dominio modelado y con generación completa. Los diagnósticos no sustituyen protocolo D11. En flexible informar prueba de infactibilidad estricta, única relajación, aberturas afectadas y garantías primaria/secundaria. Si E1 INFEASIBLE y E2 UNKNOWN, informar prueba estricta y resultado flexible inconcluyente. UNKNOWN no equivale a INFEASIBLE.

[H] Corrección del ejemplo de conversación: PAN 289,90 EUR y SIR 65,90 EUR (no 199,90 y 155,90). Con MAG 35 EUR, mínimo económico 390,80 EUR; déficit 30,80 EUR para máximo 360. Con tres MAG exteriores, mínimo estricto 460,80 EUR. Máximo 450 implica infactibilidad estricta; flexible por determinar. Máximo 600 no demuestra factibilidad. Son cotas analíticas con catálogo de referencia, no ejecuciones. Estudio_40: 112 objetivos, tres exteriores, cero interiores; techo condicionado 111/112, no demostrado alcanzable.

### 2.7.8 — Integración D13.3 (3 acuerdos)

- [D] D13.3.a: presentar evidencias y explicaciones estructuradas del backend.
- [D] D13.3.b: diferenciar ilustraciones, garantías, diagnósticos e incertidumbre.
- [D] D13.3.c: probar coherencia de explicaciones con evidencias y ausencia de afirmaciones injustificadas.

## 4. Pruebas de contrato e integración (pendientes)

| ID | Caso | Resultado esperado |
|---|---|---|
| T27.01 | Entrada estructural inválida | Rechazo explícito |
| T27.02 | Entrada semántica inválida | Rechazo previo a resolución |
| T27.03 | Estricto válido | Publicación y garantías correctas |
| T27.04 | Flexible válido | Aberturas desprotegidas identificadas |
| T27.05 | Infactibilidad demostrada | Sin instalación ni métricas ficticias |
| T27.06 | Inconcluyente | Sin afirmar infactibilidad no demostrada |
| T27.07 | Métricas inconsistentes | Bloqueo del incumbente afectado |
| T27.08 | Recuperación E2 fiable | Garantía primaria conservada |
| T27.09 | Dispositivos superpuestos | Posiciones reales intactas |
| T27.10 | Reordenar dispositivos | Relaciones preservadas por IDs |
| T27.11 | Ilustración | Advertencia y sin garantías reales |
| T27.12 | Comparar métodos | Métricas homogéneas verificadas |
| T27.13 | Magnitud no aplicable | null |
| T27.14 | Backend–frontend | Consumo correcto v2 |

Complementar pruebas D08/D11; verificar plantillas para todos los estados, contribuciones PIR y diagnósticos positivos/negativos. No exigir óptimo en escenarios reales con tiempo limitado. No se han ejecutado estas pruebas.

## 5. Revisión de coherencia y precisiones propuestas para ratificación

[I] D12/D13 no cambian función objetivo, restricciones, geometría ni protocolo D11. Las métricas explicativas son derivadas. El contrato v2 básico pasa a MVP por D12.6.b, aunque la evolución avanzada de versiones queda para después.

[R] Precisiones de cierre (no son acuerdos adicionales hasta ratificación):

1. La infactibilidad estricta y flexible se registra por separado: una prueba estricta no demuestra infactibilidad global. Los diagnósticos no activan por sí solos la flexibilización en el MVP. El voraz no certifica infactibilidad por no hallar solución.
2. Los ejemplos ilustrativos deben ser identificados por su propia procedencia, no solo por el backend activo. No presentar una instalación manual como validada sin evaluación real; una evaluación manual válida no otorga optimalidad.
3. La configuración efectiva debe permitir identificar inequívocamente los datos utilizados; si referencias mutables no bastan, conservar instantánea o identificador de contenido. Los errores de entrada pueden impedir construir configuración efectiva completa; el contrato debe admitir esa rama sin inventar datos.
4. La cuadrícula 0,5/0,25 y las ocho orientaciones son convenciones normativas MVP, no controles arbitrarios de usuario. Los parámetros configurables respetan D08. La consistencia con variables de solver es no aplicable cuando no existen; no equivale a validación semántica omitida.

[P] Nombres exactos de campos, enumeraciones, códigos, esquemas JSON y firmas Python no fijados; deben concretarse en especificación de implementación y revisarse. No hay bloqueador conceptual identificado, pero no se ha verificado el código ni la completitud de candidatos. Capacidad PAN 100 pendiente de comprobación documental. No se certifica seguridad física.

## 6. MVP, mejoras y transferencia a Codex

MVP: contratos v2, configuración centralizada, representación exacta, IDs, evaluación independiente, estados y garantías, explicaciones deterministas, diagnósticos básicos, migración integral y pruebas esenciales. Sin HTTP obligatorio, LLM explicativo, historial de incumbentes ni reoptimización explicativa.

Mejoras finales: perfiles y reproducción avanzada, visualización de superposición, geometrías complejas, historial/animación, exportación avanzada, estadísticas, contrafactuales, núcleos de infactibilidad mediante supuestos, pruebas generativas y regresión visual. No confundir mejoras con requisitos aprobados del MVP.

Tras fase 2.8 preparar: informes de trazabilidad, especificación normativa consolidada, plan incremental, criterios de aceptación y prompt maestro para Codex. Revisar HEAD y cambios del compañero antes de implementar. Codex puede reestructurar ampliamente, pero no alterar semántica aprobada sin consulta. Recomendación: implementar por dependencias, probar cada bloque y revisar diferencias antes de integrar.

## 7. Continuidad

69 acuerdos aprobados: D12 50 (9+8+8+9+9+7), D13 19 (8+8+3). Ocho de nueve subfases aprobadas; 2.7.9 pendiente de ratificación. Tras ratificación: D12/D13 cerradas conceptualmente, 13/14 decisiones globales y 7/8 fases de modelización. Resta D14, fase 2.8, experimentación y comparación de métodos. Este informe no acredita implementación ni ejecución de pruebas.

Fuentes: conversaciones y aprobaciones de fase 2.7, auditoría de Codex aportada por el usuario, informes de fases 2.1–2.6 y continuidad_proyecto.md.


---

## Fuente: informe_modelizacion_fase_2_8.md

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


---

## Fuente: informe_modelizacion_fases_2_1_a_2_3.md

# Informe de decisiones de modelización — fases 2.1–2.3

**Proyecto:** Colocación de sensores mediante CP-SAT · Modelos de Razonamiento, Máster en IA, UPM  
**Fecha:** 5 de diciembre de 2026 · **Estado:** diseño conceptual consolidado, sin implementación ni validación experimental.

## 1. Propósito y fuentes

Registro permanente para especificación, implementación, presentación y memoria académica. Complementa `continuidad_proyecto.md` (auditoría del bloque 1), no lo reemplaza. `analisis_inicial.md` es antecedente histórico, no especificación vigente. Los documentos académicos `Guidelines for Student Projects.pdf` y `Suggested Topics for Student Projects.pdf` establecen el marco del trabajo; consultar originales para citas académicas. Este informe recoge acuerdos de la conversación de diseño, no una nueva inspección del código. Etiquetas: [D] decisión aprobada; [H] hecho verificado con evidencia; [I] inferencia; [R] recomendación; [P] pendiente. Los datos del repositorio citados aquí proceden del informe de auditoría, no de una verificación independiente actual.

## 2. Alcance y arquitectura (fase 2.1)

[D] Prototipo de razonamiento automatizado para seleccionar dispositivos, posiciones y orientaciones en un plano residencial 2D, sujeto a restricciones y optimización. No es un sistema certificado de diseño de alarmas ni una simulación física completa. Priorizar un núcleo real, verificable y limitado frente a una demo extensa simulada.

[D] MVP para presentación del 9 de diciembre: escenario `estudio_40`, tipos MAG, PIR, PAN y SIR; conservar catálogo completo, habilitar subconjunto. CP-SAT real, geometría, restricciones coherentes, estados correctos, pruebas pequeñas y conexión básica al frontend. Voraz si hay tiempo; comparación sistemática y ampliación a otros escenarios y dispositivos para entrega final (aproximadamente un mes después, fecha exacta pendiente). No prometer resultados aún inexistentes. Alternativas descartadas para el hito: implementar los ocho tipos o formalizarlos todos antes del MVP, por coste y riesgo de retraso.

Arquitectura conceptual: conocimiento declarativo (plano, catálogo, inventario, presupuesto, reglas) → generación de candidatos y relaciones geométricas/RF → modelo CP-SAT → evaluación semántica independiente → resultado y visualización. Separar hechos de dominio, abstracciones, restricciones y objetivo. Usuario responsable principalmente del backend CP-SAT; compañero del resto. [R] Repartir pruebas, escenarios, integración y materiales con el compañero; reparto detallado y permisos pendientes de confirmar. Trabajar en Windows/VS Code/Codex, WSL disponible. Codex inspecciona el repo; ChatGPT formaliza y prepara consultas dirigidas.

## 3. Registro de decisiones aprobadas (7 de 14)

### D01 — Unidad de protección de aberturas (fase 2.2)

- [D] D01.a: una abertura física operable es la unidad de protección, no cada celda. Un MAG representa un contacto por abertura, con independencia de su discretización. Una abertura con varias hojas operables podría requerir más contactos en realidad; no se modela automáticamente.
- [D] D01.b: distinguir protección directa por contacto MAG y cobertura volumétrica por PIR. Un PIR no sustituye automáticamente a un MAG. La protección indirecta por zonas de acceso podría ampliarse en el futuro. D02 decidirá qué protección es obligatoria; D03 sus métricas y pesos.
- [D] REV01: MAG en punto representativo fijo, centro de la abertura sobre su lado interior, para RF y visor. No optimizar su ubicación dentro de la abertura. [P] Definir lado interior y punto representativo para aberturas interiores con dos lados, formas no rectas y geometrías ambiguas; no inventar una convención sin acuerdo.
- Alternativa anterior: protección por celda o equivalencia indiscriminada MAG/PIR. Descartada por confundir fenómenos y depender de discretización. El generador ilustrativo no constituye referencia normativa.
- Consecuencia: R4, contrato y métricas deben trabajar con identificadores de abertura. Si se exigiesen tres MAG y PAN+SIR, coste mínimo 460,80 EUR; con un PIR, 531,70 EUR. A 450 EUR no cabe esa configuración. Esto no justifica alterar la semántica para obtener factibilidad.

### D06 — Habitaciones (fase 2.2)

[D] Sin segmentación explícita de habitaciones en MVP; estudio se considera un espacio abierto. No inferir habitaciones mediante conectividad de celdas, que no equivale a semántica arquitectónica. [P] Posible representación explícita en escenarios posteriores, especialmente para GLASS y reglas dependientes de habitación. No está aprobada su implementación final.

### D07 — Accesos interiores/exteriores (fase 2.2)

[D] Representar explícitamente la clasificación interior/exterior desde el MVP, aunque estudio solo tenga aberturas exteriores. No inferirla exclusivamente por posición en borde: patios y otras geometrías pueden invalidar esa inferencia. [P] Adaptar datos y contrato, definir formato y efecto de cada clase en R4. La auditoría indica que el formato actual no distingue estas clases.

### D10 — Discretización (fase 2.3)

[D] Cuadrícula fija de 0,5 m para los tres escenarios, tanto MVP como alcance final previsto. Centralizar escala; no introducir selector de resolución ni remuestreo. Distancias en metros, sin truncar radios a número entero de celdas. Cobertura expresable en celdas, m² y porcentaje. Cambiar escala sin remuestrear cambia dimensiones físicas; remuestrear introduce problemas de geometría y comparabilidad. La sensibilidad a resolución queda fuera del alcance acordado, como posible trabajo futuro.

[D] REV07: distinguir tres discretizaciones: plano/cobertura 0,5 m; montaje mural 0,25 m entre puntos consecutivos de un tramo recto; orientación 45° inicialmente. No confundir densidad de candidatos con resolución del plano. D01 sigue justificada por unidad física de protección, incluso con resolución fija.

### D04 — Geometría y cobertura (fase 2.3)

- [D] PIR como sector circular horizontal 2D, alcance 12 m y apertura 88,5° según catálogo auditado; sin modelar altura, patrón real de haces ni apertura vertical. Evaluar centro de celda objetivo, distancia métrica y ángulo respecto al eje. Convención auditada: fila/columna desde arriba izquierda, 0° este y 90° norte. [P] Fijar formalmente inclusión de bordes y tolerancias numéricas.
- [D] LOS simétrica y conservadora: muros, puertas cerradas y ventanas opacas; contacto con esquina intermedia bloquea. Radiador no bloquea. No reutilizar Bresenham auditado sin corregir asimetrías y fugas por esquinas.
- [D] REV02: permitir contacto puntual inicial con muro de soporte, sin penetración ni recorrido sobre obstáculos. Para preservar simetría, la excepción corresponde al extremo de montaje autorizado al invertir el segmento, no a cualquier contacto arbitrario. La discusión anterior mencionó ambos extremos; esta precisión evita extender la excepción a obstáculos no autorizados. [P] Formalizar y probar el caso de fuentes térmicas en superficies opacas por separado.
- [D] Radiador: objetivo de cobertura, no posición de instalación, no obstáculo óptico, sí fuente térmica. Estudio: 111 celdas libres ordinarias + 1 radiador = 112 objetivos (28 m²). Incluir en denominador no significa exigir cobertura individual. Accesos se evalúan separadamente. No eliminar objetivos difíciles para mejorar métricas.
- [D] D04.e revisada: la celda asociada al montaje puede cubrirse si satisface geometría ordinaria; no excluirla automáticamente. [P] Convención para puntos coincidentes si llegaran a existir.
- [D] REV03: resolver tratamiento térmico en D02. Si se prohibiese toda fuente térmica visible dentro del sector, la celda del radiador podría quedar necesariamente sin cobertura (en MVP solo PIR aporta cobertura volumétrica; bajo ese supuesto, techo 111/112 = 99,11 %). No es un límite del modelo aprobado: depende de R7 aún abierta.

### D05 — Posiciones, orientaciones y candidatos (fase 2.3)

- [D] D05.a: MAG por abertura; PIR mural junto a muro; PAN y SIR en celdas libres ordinarias. SIR no tiene modelo acústico en MVP. [R] Usar centros de celdas para PAN/SIR; confirmar al formalizar. No montar sobre radiador, muro o acceso salvo MAG en su abertura.
- [D] D05.e: por cada lateral de celda libre adyacente ortogonalmente a muro, generar extremos y punto medio. Deduplicar por coordenadas físicas y conservar soportes asociados. Una pared recta de n laterales tiene 2n+1 puntos únicos. Permite esquinas y puntos intermedios sin refinar plano. [P] Definir representación exacta de coordenadas (recomendación: enteros en unidades de 0,25 m para montaje), soportes en esquinas y casos de límites.
- [D] D05.b: ocho orientaciones 0°,45°,…,315° como base. Dieciséis (paso 22,5°) solo si la mejora representacional y coste computacional lo justifican experimentalmente. Mantener apertura 88,5° sin redondear a 90°. Los ejes a 45° pueden excluir direcciones separadas 45° porque semia­pertura es 44,25°; los nuevos puntos de montaje pueden mitigar, no garantizan resolver, la discretización angular. Comparar ambos conjuntos en D14.
- [D] D05.c: filtrar solo candidatos demostrablemente inadmisibles o duplicados equivalentes. No eliminar por baja cobertura, coste o aparente redundancia sin prueba de preservación del problema. No confundir duplicado de representación con dos dispositivos distintos que aporten redundancia.
- [D] REV05: eje del PIR hacia interior o paralelo a un soporte válido; no hacia el muro. No imponer ±45° arbitrario. El sector puede quedar parcialmente ocluido por muros. [P] Precisar normal interior y criterio en esquinas con múltiples soportes; una orientación paralela a un soporte no debe aceptarse automáticamente si apunta al interior de otro muro. Verificar recomendaciones reales de montaje.
- [D] D05.d / REV04: permitir distintos dispositivos por celda, distintos PIR en una celda e incluso varios PIR en el mismo punto con orientaciones diferentes. Excluir duplicados idénticos (tipo, punto, orientación); interpretar coexistencia como abstracción de montaje a diferentes alturas. No imponer máximo un PIR por punto. Con una variable por candidato no aumenta el número de variables respecto a prohibir coexistencia, pero amplía espacio factible; rendimiento no medido. Inventario y presupuesto limitan cantidad.
- Consecuencias: R1 y R2 deben cambiar; la celda deja de ser identificador físico suficiente. Contrato/visor deben representar coordenadas y múltiples dispositivos. Evaluador debe validar soportes, duplicados, orientaciones y montaje.

### D09 — Radiofrecuencia (fase 2.3)

- [D] D09.a: estrella, todos los dispositivos seleccionados se comunican directamente con único PAN; sin repetidores.
- [D] D09.b–c: distancia efectiva d_eff(p,s)=distancia euclídea(p,s)+lambda*N_m(p,s). N_m cuenta tramos continuos de material de muro atravesados, no celdas individuales. Contactos puntuales sin penetración no penalizan. Puertas, ventanas y radiador no penalizan en esta aproximación. No confundir LOS óptica con RF. [P] Precisar tangencias, segmentos sobre límites y uniones de muros.
- [D] D09.d: admisible si d_eff <= R_RF; valores iniciales provisionales R_RF=15 m, lambda=3 m por tramo, configurables (lambda=0 permite desactivar). Activar inicialmente penalización, revisar con evidencia. No son valores físicamente validados ni mediciones de propagación. La auditoría señalaba penalización desactivada en configuración original. No ajustar solo para forzar factibilidad.
- [D] REV06: utilizar coordenadas físicas reales del modelo, no centros asociados. Orientación PIR no afecta a RF en esta abstracción.
- [D] D09.e: precalcular compatibilidad de cada posición de panel con cada dispositivo. Para pareja incompatible, x_p+x_s<=1. No eliminar sensor por incompatibilidad con un único panel. Con exactamente un PAN, todos los seleccionados quedan conectados. Puede estudiarse formulación equivalente x_s<=suma de x_p compatibles para reducir restricciones, sin cambiar semántica (no aprobada como implementación definitiva).
- [I] Diagonales brutas: estudio 9,43 m, piso 14,15 m, chalet 22,36 m; con 15 m sin penalización, distancia sola no limita los dos primeros. Validar proporción de parejas compatibles, posiciones de panel, efecto en factibilidad, sensibilidad y casos sintéticos con muros. No inventar resultados.

## 4. R7: cuestión abierta prioritaria

La última discusión distinguió proximidad física de fuente térmica y presencia dentro del sector. Un PIR responde a cambios de radiación infrarroja, no simplemente a calor estático. No hay evidencia específica del fabricante verificada en esta fase que justifique prohibir cualquier radiador visible a cualquier distancia.

Alternativas para D02: A) prohibir toda fuente visible en sector (conservadora); B) distancia mínima de montaje independiente de orientación; C) prohibir fuente visible en sector dentro de umbral térmico; D) combinar B y C si hay justificación. [R] Estudiar C o combinación, no aprobada todavía. No fijar umbral arbitrario como hecho físico. Consultar documentación oficial del modelo Ajax concreto, diferenciando radiadores y ventanas soleadas, exposición directa, corrientes y recomendaciones de instalación. Si no hay distancia cuantificada, declarar parámetro experimental o elegir simplificación explícita. La opacidad de una ventana no debe ocultar automáticamente su condición de fuente térmica: evaluar superficie/posición térmica con semántica específica. D04 y D05 se mantienen.

## 5. Revisión de coherencia completada

| Revisión | Resultado |
|---|---|
| REV01 | MAG representativo fijo; detalles geométricos pendientes |
| REV02 | Excepción de contacto en soporte y cobertura ordinaria de celda asociada |
| REV03 | Radiador objetivo, no obligación individual; R7 abierta |
| REV04 | Coexistencia incluso mismo punto con distinta orientación; sin duplicados idénticos |
| REV05 | Orientaciones hacia interior o paralelas a soporte; esquinas pendientes de formalizar |
| REV06 | RF por coordenadas físicas; penetración distinta de contacto óptico |
| REV07 | Separar discretización espacial, montaje y angular |

D06 y D07 no requieren reapertura. Las revisiones fueron aceptadas en conversación, con aclaraciones del usuario sobre radiador y coexistencia. Las precisiones de implementación marcadas [P]/[R] no constituyen nuevos acuerdos.

## 6. Fase 2.4: dependencias y trabajo pendiente

D02 — formalizar R1–R8, separar restricciones duras, relaxables y definiciones derivadas. Revisar texto exacto de `datos/restricciones.json` y esquema antes de decidir. La auditoría describe las ocho reglas como duras, pero el mock usa RELAJADO y penalización por accesos sin protección; no adoptar esa contradicción. Propuesta de orden: R1 montaje y R2 ocupación/infraestructura; R3 cobertura y R5 LOS; R4 protección física; R6 RF; R7 térmica; R8 presupuesto/inventario; política de inviabilidad/relajación. Acordar cada regla y sus consecuencias antes de pasar a D03.

| Regla auditada | Impacto del nuevo diseño |
|---|---|
| R1 montaje | Candidatos por punto y soporte, MAG por abertura |
| R2 ocupación e infraestructura | Sustituir unicidad por celda; discutir exactamente un PAN y al menos una SIR como obligaciones |
| R3 cobertura | Conteos/reificación exactos sobre 112 objetivos del estudio; no confundir con obligación de cubrir todo |
| R4 accesos | Aberturas físicas, clases interior/exterior, protección directa vs volumétrica |
| R5 visibilidad | LOS conservadora con excepción de soporte |
| R6 RF | Estrella, compatibilidad métrica y penalización configurable |
| R7 térmica | Decisión abierta descrita arriba |
| R8 recursos | Presupuesto e inventario; recomendación mantenerlos estrictos, ratificar en D02 |

D03 (fase 2.5): función objetivo, unidades enteras CP-SAT (céntimos), prioridades y pesos, cobertura, protección, redundancia y solapamiento. Objetivo histórico 10C+20D-K-2S-500U no aprobado; revisar doble conteo y coherencia con R4.

D08 y D11 (fase 2.6): evaluador independiente, pruebas de semántica, estados OPTIMAL/FEASIBLE/INFEASIBLE/UNKNOWN/MODEL_INVALID, incumbente y cota, errores y significado de relajación. No declarar óptimo sin prueba ni confundir UNKNOWN con INFEASIBLE.

D12 y D13 (fase 2.7): contrato de datos y resultado, coordenadas físicas, clases de aberturas, coexistencia, ausencia de solución, procedencia real/ilustrativa, explicaciones verificables sin causalidad inventada.

D14 (fase 2.8): comparación CP-SAT/voraz con misma semántica, entradas y recursos; sensibilidad presupuesto/RF/térmica si procede; 8 vs 16 orientaciones con mismos puntos, apertura y objetivo. Registrar candidatos, variables, restricciones, cobertura, protección, coste, objetivo, tiempo, estado, cota/gap, revisión, versiones, semilla, workers y límites. No fijar aún umbral de mejora angular; acordarlo antes de interpretar resultados para evitar sesgo retrospectivo. No presentar CSV manual como Pareto real.

## 7. Implementación y validación futuras

Orden orientativo, no autorización de cambios: adaptar representación de datos y candidatos → geometría y RF → restricciones y objetivo → resolver y evaluador independiente → pruebas → integración/visor → experimentos. Casos mínimos: abertura de varias celdas; esquinas y puntos duplicados; LOS simétrica, contacto inicial y esquina intermedia; límites de distancia/ángulo; radiador; múltiples PIR mismo punto; RF con tramos de muro, tangencia y panel alternativo; presupuesto inferior a infraestructura; inventario; estados sin solución. Validar con configuraciones pequeñas de resultado conocido.

Estado auditado: main HEAD `ee8e07d630565ee4aaf63c0a1b0b92192646a08b`; repo https://github.com/GF3000/colocacion-sensores-cpsat ; app https://colocacion-sensores.streamlit.app/. Verificar revisión actual y cambios del compañero. Backend simulado, núcleo real pendiente según auditoría. Los 22 tests aprobados son antecedente previo, no prueba de este diseño. No se modificó repo ni se ejecutó solver en estas fases.

## 8. Utilidad académica y límites

Para presentación/memoria: explicar evolución de celda a abertura física, separación de discretizaciones, candidatos murales, distinción protección/cobertura, LOS y RF, y compromisos entre fidelidad y complejidad. Presentar resultados parciales como tales. Diferenciar catálogo auditado de especificaciones comerciales verificadas. No atribuir mejoras cuantitativas a decisiones todavía no ensayadas. La presentación es el 9 de diciembre; priorizar resultados reales pequeños y reproducibles. Consultar guidelines originales para requisitos exactos.

Este documento no es todavía una especificación matemática completa. No se han verificado recomendaciones Ajax, texto exacto actual de R1–R8, rendimiento, ni compatibilidad del contrato con el nuevo diseño. Los pendientes explícitos deben resolverse o registrarse como simplificaciones antes de implementar. La fase 2.4 comienza en otra conversación por decisión del usuario.
