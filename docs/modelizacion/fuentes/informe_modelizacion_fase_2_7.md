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
