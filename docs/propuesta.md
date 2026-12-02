# Propuesta inicial (copia del 1-dic-2026)

Origen: documento "Propuestas" del grupo. Las fórmulas en línea no se ven en la vista de texto: los huecos marcados con […] eran símbolos.

## Propuesta seleccionada: configuración y colocación óptima de sensores en planos (CSP)

La propuesta lleva al proyecto el problema de un instalador de seguridad: repartir un número limitado de dispositivos en un espacio arquitectónico finito de forma que todos los puntos vulnerables queden protegidos, sin saltarse las restricciones de presupuesto ni las físicas.

### Fundamento teórico y modelo de razonamiento
- **Paradigma:** problema de satisfacción de restricciones y de optimización combinatoria (CSP / COP).
- **Mecanismo de inferencia:** búsqueda en el espacio de estados apoyada en consistencia local (de arcos y propagación de límites) y en generación perezosa de cláusulas (Lazy Clause Generation / CDCL).
- **Herramienta:** CP-SAT de Google OR-Tools (Python).
- **Representación del conocimiento:**
  - Variables de decisión: x[i,j,k] ∈ {0,1}, que vale 1 si en la celda (i,j) se instala un dispositivo de tipo k: MAG (magnético o de impacto), PIR (volumétrico), PAN (panel central), CAM (cámara) o SIR (sirena). Además, una variable booleana por celda que indica si está bajo cobertura efectiva.
  - Restricciones:
    - **Cobertura perimetral estricta:** toda celda de acceso exterior (puerta o ventana) lleva un sensor de apertura o queda en el campo visual directo de un PIR.
    - **Línea de visión:** cada PIR tiene un alcance radial […] y una apertura […], y su campo de visión no atraviesa muros.
    - **Conectividad RF:** la distancia (euclídea o Manhattan) de cualquier sensor al panel central no supera […].
    - **Incompatibilidad física:** un PIR no puede apuntar a fuentes de perturbación (ventanas con sol directo o radiadores).
- **Función objetivo:** maximizar la superficie cubierta y la redundancia en los accesos críticos, penalizando el coste total del kit y el solapamiento innecesario entre sensores.

### Viabilidad y experimentación
- **Datos sintéticos:** matrices 2D (hasta […] celdas) que representan planos simplificados de un estudio diáfano (40 m²), un piso estándar con pasillo y tabiques (90 m²) y un chalet de dos plantas o con zona exterior (200 m²).
- **Métricas:** tiempo de resolución (wall-clock) y ramas exploradas, frente al tamaño del grid y la densidad de obstáculos. Compromiso entre coste y porcentaje de superficie protegida (frontera de Pareto).
