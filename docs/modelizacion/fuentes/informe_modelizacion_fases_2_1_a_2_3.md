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
