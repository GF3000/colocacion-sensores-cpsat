# Decisiones de modelización D01–D14

Estado: 6 de diciembre de 2026. Síntesis para memoria y defensa del MVP. La [especificación consolidada](especificacion_tecnica_consolidada.md) conserva el detalle normativo; las precisiones posteriores prevalecen sobre propuestas históricas.

## Registro de decisiones

| ID | Decisión | Justificación |
|---|---|---|
| D01 | Abertura física, no celda; MAG no sustituible por PIR. | Evita dependencia de discretización. |
| D02 | Restricciones duras; solo flexibilizar exteriores tras infactibilidad estricta. | Preserva infraestructura y seguridad modelada. |
| D03 | Prioridad lexicográfica exterior y suma ponderada secundaria. | Evita sacrificar exteriores por cobertura o coste. |
| D04 | Sector PIR 12 m, 88,5°, LOS simétrica conservadora. | Evita fugas por esquinas y redondeos. |
| D05 | Montaje mural PIR/SIR, PAN en centro libre, MAG fijo; ocho orientaciones PIR. | Evita poda arbitraria y unicidad por celda. |
| D06 | Sin segmentación de habitaciones. | Conectividad no equivale a semántica arquitectónica. |
| D07 | Clasificación interior/exterior explícita. | El borde no identifica necesariamente exteriores. |
| D08 | Evaluador independiente del solver y matrices. | Detecta inconsistencias sin confiar en el modelo construido. |
| D09 | RF estrella con distancia efectiva y tramos de muro. | No confunde propagación con LOS óptica. |
| D10 | Plano 0,5 m, montaje 0,25 m, orientación 45°. | Separa resoluciones y conserva escala física. |
| D11 | E1/E2/E3, incumbente validado y garantías diferenciadas. | UNKNOWN no demuestra infactibilidad. |
| D12 | Contrato JSON v2 estructural y semántico. | Evita resultados ambiguos y correcciones silenciosas. |
| D13 | Explicaciones deterministas vinculadas a evidencias. | No inventa causalidad ni necesidad individual. |
| D14 | EXP01 y EXP02 en MVP; comparación y sensibilidad aplazadas. | Alcance verificable y reproducible. |

## Modelo definitivo y supuestos

MVP: estudio_40, MAG/PIR/PAN/SIR, 16 × 10 celdas, 112 objetivos (28 m²), tres aberturas exteriores, ninguna interior. Inventario 4/2/1/1 respectivamente. Sea x_q binaria por candidato admisible. Exactamente un PAN, al menos una SIR y al menos un detector MAG o PIR. Inventario, capacidad PAN (100 provisional), presupuesto máximo y RF son restricciones duras. Se permite coexistencia de candidatos distintos, no duplicados idénticos.

Para cada objetivo t, n_t = suma de a_qt x_q (matriz de cobertura PIR); c_t binaria y c_t ≤ n_t ≤ M_t c_t, con M_t cota válida. C = suma de c_t; superficie 0,25 C m². No se exige cobertura mínima. P_int y P_ext cuentan aberturas físicas protegidas por MAG; U_ext = número de exteriores menos P_ext. En estricto U_ext = 0. Cada periférico cumple x_q ≤ suma de x_p de paneles compatibles. K = suma de costes seleccionados en céntimos; K ≤ B_max; 0 ≤ B_ideal ≤ B_max; E = max(0,K−B_ideal), exacto incluso con peso cero.

$$F=1000C+8000P_{int}-2K-E.$$

Pesos configurables: los tres primeros positivos, el de exceso no negativo. Preferencias provisionales equivalentes a 5 € por celda nueva, 40 € por interior, penalización de 1 por euro de coste y 0,5 adicional por euro de exceso. No son valoraciones reales de seguridad. Un PIR de 70,90 € necesita 15 celdas nuevas bajo ideal o 22 sobre ideal para mejorar estrictamente F, manteniendo el resto fijo y todo el coste en el tramo indicado. Redundancia R (celdas con ≥2 PIR), S (coberturas adicionales a la primera) y X=S−R son informativas: premiarlas puede concentrar sensores. No hay porcentaje aplicable cuando el denominador es cero.

Geometría: PIR horizontal, semiapertura 44,25°, alcance 12 m, límites inclusivos con tolerancia numérica 10⁻⁹ m/grados. Muros, puertas cerradas y ventanas bloquean LOS; esquinas y bordes intermedios también. Contacto puntual con soporte autorizado permitido si sale al espacio libre, conservando simetría. Montaje mural en extremos y puntos medios de lados libres adyacentes a muro; deduplicar coordenadas conservando soportes. Orientación compatible sin penetrar muro. PAN en centro libre ordinario, SIR mural sin orientación, MAG en centro de superficie interior de abertura. Radiador no admite montaje ni bloquea LOS. Se descarta PIR que vea radiador o ventana soleada dentro del sector; coincidencia también invalida. LOS térmica puede terminar en superficie interior de fuente opaca. No se adopta umbral térmico de 2 m por falta de calibración. Radiador sigue siendo objetivo: techo teórico 111/112, no necesariamente alcanzable.

RF: distancia euclídea + 3 m por tramo continuo de penetración positiva en unión de muros, máximo 15 m inclusivo; tangencias y bordes exteriores no penalizan, tampoco puertas, ventanas o radiador. PIR–PAN mínimo euclídeo 1 m. Parámetros provisionales. El manual Ajax motiva precauciones térmicas y de montaje, no certifica esta aproximación. Sin modelo acústico, altura, haces reales ni propagación electromagnética detallada.

## Protocolo y garantías

E1 maximiza F estricto; solo INFEASIBLE demostrado activa E2. E2 minimiza U_ext; FEASIBLE validado permite publicar sin garantía primaria; OPTIMAL validado habilita E3 fijando U_ext*. E3 maximiza F condicionado a ese óptimo. Conservar incumbente E2, usar pista y no devolver uno peor. Contradicción E1 infactible/E2 U_ext=0 bloquea publicación y garantías comprometidas. Fallo E3 aislado permite recuperar E2 fiable; fallo compartido o indeterminado bloquea publicación. UNKNOWN es inconcluyente, MODEL_INVALID error técnico. Entrada inválida no equivale a infactibilidad.

Evaluador reconstruye restricciones, métricas y objetivo sin OR-Tools ni matrices del generador; puede compartir primitivas geométricas. Contraste y contrato semántico bloquean inconsistencias. Explicaciones por dispositivo y globales vinculadas a IDs y métricas, sin atribuir causalidad no demostrada. Garantías limitadas al dominio discretizado.

30 s compartidos, incluyendo construcción y validaciones intermedias; preprocesamiento inicial y validación final medidos fuera. Semilla 42, un trabajador, límites de gap del solver cero. Gap absoluto |b−z| y relativo 100|b−z|/max(1,|z|), solo con cota fiable e incumbente validado; cota E3 condicionada a óptimo primario.

## Resultados EXP02

Ideal fijo 360 €, pesos predeterminados. Precios de referencia: MAG 35 €, PIR 70,90 €, PAN 289,90 €, SIR 65,90 €; no cotizaciones comerciales verificadas.

| Máximo | Resultado | Coste | Cobertura | Exteriores | F |
|---:|---|---:|---:|---:|---:|
| 360 € | E1/E2 INFEASIBLE | — | — | — | — |
| 450 € | E1 INFEASIBLE; E2/E3 OPTIMAL | 425,80 € | 0/112 | 2/3 | −91 740 |
| 600 € | E1 OPTIMAL | 531,70 € | 104/112 (92,86 %) | 3/3 | −19 510 |

360: PAN+SIR+detector más barato cuesta 390,80 €. 450: tres MAG con infraestructura cuestan 460,80 €; prioridad exterior impide sustituir uno de los dos MAG seleccionados por PIR para ganar cobertura. 600: tres MAG y un PIR factibles; dos PIR con tres MAG cuestan 602,60 €. Cobertura obtenida 26 m². Óptimos comunicados con gap cero. No comparar F aislado entre modalidades o diferentes U_ext. Una ejecución por configuración no permite conclusiones estadísticas ni superioridad frente a otros métodos.

## Evidencia y límites

Según informe de integración: 140 pruebas aprobadas en main (23,79 s), 118 casos EXP01 en validación previa, tres JSON EXP02 validados y huellas verificadas. Implementación c81626ff7c1cd436f1906c22ba6065efe5d92c0f; artefactos 29b30802ae18b5dff25a0e8a8551074619995b37; merge e3780143e662494410f07be1fc84367304dcf6cc. No se han repetido pruebas para redactar este documento.

El material de referencia menciona una captura de Streamlit Cloud: ideal 550 €, máximo 630 €, coste 531,70 €, cobertura 92,9 %, exteriores 3/3, F=−2340, óptimo estricto mostrado. La captura no se adjunta a esta publicación. La observación visual reportada se conserva como referencia aparte de EXP02. A09 parcialmente validado: descargas y escenarios completos en navegador pendientes. Capacidad PAN provisional, completitud limitada a planos ensayados, sin validación física. IS10, T27.12, voraz, piso_80, chalet_150 y EXP03–EXP08 aplazados; IS01–IS09 incluidos en alcance MVP.

## Alternativas y trazabilidad


> Extracto histórico de decisiones y alternativas; las cuestiones pendientes de esta fase se interpretan según las precisiones posteriores.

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



> Extracto histórico de decisiones y alternativas; las cuestiones pendientes de esta fase se interpretan según las precisiones posteriores.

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



Consultar el [índice](README.md) para los informes completos y criterios de aceptación.
