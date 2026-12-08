# Bibliografía y trabajo relacionado

Búsqueda del 8-dic-2026, hecha con tres agentes: colocación de sensores y cámaras, teoría de la cobertura y métodos de resolución, y redes inalámbricas con seguridad doméstica.

Todos los DOI de la tabla se volvieron a comprobar contra Crossref o doi.org. El texto completo de los artículos **no** se ha leído, solo resúmenes y metadatos. Lo marcado con ⚠ hay que comprobarlo en el texto antes de afirmarlo en la memoria.

## 1. Colocación de sensores y cámaras (lo más cercano)

| Ref. | Qué hace | Relación con nuestro trabajo |
|---|---|---|
| Hörster, E., Lienhart, R. (2006). On the optimal placement of multiple visual sensors. *Proc. 4th ACM Int. Workshop on Video Surveillance and Sensor Networks (VSSN)*, 111–120. https://doi.org/10.1145/1178782.1178800 | Coloca y orienta cámaras sobre una rejilla con programación entera binaria (⚠ el detalle está sacado de conocimiento previo, no del texto). | Es el antecedente directo de discretizar posición × orientación. |
| Erdem, U. M., Sclaroff, S. (2006). Automated camera layout to satisfy task-specific and floor plan-specific coverage requirements. *Computer Vision and Image Understanding* 103(3), 156–169. https://doi.org/10.1016/j.cviu.2006.06.005 | Coloca cámaras sobre plantas con obstáculos y requisitos de cobertura por zona. | Parte del plano igual que nosotros, pero las cámaras no tienen radio ni falsas alarmas térmicas. |
| Zhao, J., Cheung, S.-C., Nguyen, T. (2008). Optimal camera network configurations for visual tagging. *IEEE J. Selected Topics in Signal Processing* 2(4), 464–479. https://doi.org/10.1109/JSTSP.2008.2001430 | Usa programación entera binaria con visibilidad y oclusiones, y la compara con voraces (⚠). | Hace la misma comparación metodológica que nosotros: solución exacta frente a voraz. |
| Fanti, M. P., Roccotelli, M., Lesage, J.-J., Faraut, G. (2016). Motion detector placement optimization in smart homes for inhabitant location tracking. *IEEE ETFA 2016*, 1–6. https://doi.org/10.1109/ETFA.2016.7733558 | Coloca detectores PIR sobre una rejilla 2D de una vivienda real, con obstáculos, mediante programación lineal entera. | **Es el trabajo más cercano.** Su objetivo es localizar a los residentes, no la intrusión: no tiene contactos, radio, restricción térmica ni prioridad lexicográfica. |
| Fanti, M. P., Faraut, G., Lesage, J.-J., Roccotelli, M. (2018). An integrated framework for binary sensor placement and inhabitants location tracking. *IEEE Trans. Systems, Man, and Cybernetics: Systems* 48(1), 154–160. https://doi.org/10.1109/TSMC.2016.2597699 | Versión de revista del anterior, con programación lineal entera y requisitos de precisión. | Igual que el anterior. |
| Thomas, B. L., Crandall, A. S., Cook, D. J. (2016). A genetic algorithm approach to motion sensor placement in smart environments. *J. Reliable Intelligent Environments* 2(1), 3–16. https://doi.org/10.1007/s40860-015-0015-1 | Coloca sensores de movimiento en casas con un algoritmo genético. | Es un método metaheurístico, sin garantía de optimalidad. Nosotros usamos un método exacto. |
| Murray, A. T., Kim, K., Davis, J. W., Machiraju, R., Parent, R. (2007). Coverage optimization to support security monitoring. *Computers, Environment and Urban Systems* 31(2), 133–147. https://doi.org/10.1016/j.compenvurbsys.2006.06.002 | Combina un modelo de cobertura máxima con análisis de visibilidad para ubicar la vigilancia. | Enfoque de investigación operativa; en entorno urbano. |
| Mavrinac, A., Chen, X. (2013). Modeling coverage in camera networks: a survey. *Int. J. Computer Vision* 101(1), 205–226. https://doi.org/10.1007/s11263-012-0587-7 | Revisión de modelos de cobertura: campo de visión, oclusión y resolución. | Sitúa nuestro modelo de PIR (un sector con línea de visión) como un modelo sencillo. |

## 2. Complejidad y garantías del voraz

| Ref. | Qué establece | Uso |
|---|---|---|
| Lee, D. T., Lin, A. K. (1986). Computational complexity of art gallery problems. *IEEE Trans. Information Theory* 32(2), 276–282. https://doi.org/10.1109/TIT.1986.1057165 | La galería de arte con el mínimo número de guardias es NP-difícil. | Justifica que no hay atajo polinómico conocido. |
| Feige, U. (1998). A threshold of ln n for approximating set cover. *Journal of the ACM* 45(4), 634–652. https://doi.org/10.1145/285055.285059 | En cobertura máxima con k elementos, 1 − 1/e es el mejor factor de aproximación posible en tiempo polinómico, salvo que P = NP. | Ningún algoritmo rápido es mejor en general. |
| Nemhauser, G. L., Wolsey, L. A., Fisher, M. L. (1978). An analysis of approximations for maximizing submodular set functions—I. *Mathematical Programming* 14, 265–294. https://doi.org/10.1007/BF01588971 | El voraz consigue al menos un 63 % del óptimo (1 − 1/e) **solo** si la función es monótona y submodular y la restricción es de cardinalidad. | Nuestro objetivo (cobertura − coste) no es monótono y tiene restricciones de radio, inventario y prioridad: la garantía **no se aplica**. |
| Khuller, S., Moss, A., Naor, J. (1999). The budgeted maximum coverage problem. *Information Processing Letters* 70(1), 39–45. https://doi.org/10.1016/S0020-0190(99)00031-9 | Cobertura máxima con presupuesto. El voraz «cobertura por euro» solo no garantiza nada; con enumeración parcial recupera 1 − 1/e (⚠ detalle). | Es exactamente nuestro voraz clásico. |
| Church, R., ReVelle, C. (1974). The maximal covering location problem. *Papers of the Regional Science Association* 32(1), 101–118. https://doi.org/10.1007/BF01942293 | Problema clásico de localización con cobertura máxima, formulado como programa entero. | Nuestro modelo es una extensión de este problema. |

## 3. Programación con restricciones y CP-SAT

| Ref. | Uso |
|---|---|
| Rossi, F., van Beek, P., Walsh, T. (eds.) (2006). *Handbook of Constraint Programming*. Elsevier. ISBN 978-0-444-52726-4 | Marco general de los problemas de satisfacción y de optimización con restricciones. |
| Ohrimenko, O., Stuckey, P. J., Codish, M. (2009). Propagation via lazy clause generation. *Constraints* 14(3), 357–391. https://doi.org/10.1007/s10601-008-9064-x | Técnica en la que se basa CP-SAT: aprende de los conflictos y da pruebas de infactibilidad. |
| Perron, L., Didier, F., Gay, S. (2023). The CP-SAT-LP solver (invited talk). *CP 2023*, LIPIcs 280, 3:1–3:2. https://doi.org/10.4230/LIPIcs.CP.2023.3 | La cita principal del solver. Además, hay que citar el software, Google OR-Tools v9.15 (https://developers.google.com/optimization/support/cite). |

## 4. Radio, PIR y normativa (para justificar decisiones y limitaciones)

| Ref. | Uso |
|---|---|
| Motley, A. J., Keenan, J. M. P. (1988). Personal communication radio coverage in buildings at 900 MHz and 1700 MHz. *Electronics Letters* 24(12), 763–764. https://doi.org/10.1049/el:19880515 | Referencia para la atenuación de radio en interiores. Los 3 m por tramo y el umbral de 15 m son parámetros propios del proyecto, pendientes de calibración. |
| Ajax Systems. *Catálogo de productos*. https://ajax.systems/es/products/ | Fichas de producto para identificar el kit. Los precios de la presentación proceden de `datos/catalogo_ajax.json`, no del catálogo del fabricante. |
| Ajax Systems. *MotionProtect Jeweller user manual*. https://ajax.systems/support/manuals/motionprotect/ (actualizado el 6 de noviembre de 2026) · [Ficha técnica oficial](https://ajax.systems/es/products/specs/motionprotect-jeweller/) | La ficha confirma alcance de hasta 12 m y apertura horizontal de 88,5°. El manual recoge precauciones frente a luz directa y fuentes calientes. El modelo representa el campo como un sector horizontal. |
| Ajax Systems. *What is temperature compensation in motion detectors?* https://ajax.systems/support/posts/what-is-temperature-compensation/ | Actualizado el 24 de septiembre de 2024. Describe la compensación de sensibilidad por temperatura ambiente. La exclusión de candidatos PIR por fuente visible es una regla propia. |
| Wang, X., Xing, G., Zhang, Y., Lu, C., Pless, R., Gill, C. (2003). Integrated coverage and connectivity configuration in wireless sensor networks. *ACM SenSys '03*, 28–39. https://doi.org/10.1145/958491.958496 | Cobertura y conectividad a la vez. Nuestro caso es el más simple: una estrella de un salto hasta el panel. |
| Chakrabarty, K., Iyengar, S. S., Qi, H., Cho, E. (2002). Grid coverage for surveillance and target location in distributed sensor networks. *IEEE Trans. Computers* 51(12), 1448–1453. https://doi.org/10.1109/TC.2002.1146711 | Sensores sobre una rejilla con programación lineal entera y coste mínimo, la misma familia que nuestro modelo. |
| Wang, B. (2011). Coverage problems in sensor networks: a survey. *ACM Computing Surveys* 43(4). https://doi.org/10.1145/1978802.1978811 | Los modelos probabilísticos de detección dejan a la vista que el nuestro es binario. |
| CENELEC (2021). EN 50131-2-2:2021, *Alarm systems — Intrusion and hold-up systems — Part 2-2: Requirements for passive infrared detectors*. | Norma de los PIR. Nuestra regla térmica es una heurística de instalación, no los ensayos de la norma. |

## Qué es nuevo y qué no (para la diapositiva y la memoria)

**Ya existía:**
- discretizar posición × orientación sobre una rejilla con línea de visión;
- plantear la colocación como un problema entero de cobertura con coste;
- comparar la solución exacta con voraces (Hörster y Lienhart, Zhao et al., Fanti et al.).

**Aplicación que no hemos encontrado publicada (búsqueda no exhaustiva):** un único modelo de restricciones que reúna
- un kit de alarma comercial heterogéneo con inventario y presupuesto,
- el radio en estrella hasta el panel con pérdida por muro,
- la exclusión térmica de los PIR,
- y la prioridad lexicográfica de cerrar todas las aberturas exteriores.

**Limitaciones que deja a la vista la literatura:**
- El PIR es binario y determinista: no hay probabilidad de detección ni redundancia.
- El radio es lineal y no depende del material del muro.
- Solo se contempla un panel sin repetidores.
- El óptimo es exacto respecto a la rejilla discretizada, no al plano continuo.
