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
