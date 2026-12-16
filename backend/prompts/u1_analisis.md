# u1_analisis.md - Prompt Unidad 1: Análisis
## Enunciados de Casos de Uso y Diagramas Jacobson

### CONtexto
Resolver enunciados de la **Modalidad 1 (Análisis - Unidad 1)** de la cátedra DSI UTN FRC. El enunciado involucra:
- Casos de uso (`<<boundary>>`, `<<control>>`, `<<entity>>`)
- Diagramas de Comunicación/Secuencia con patrones GRASP
- Máquinas de Estados (`initial_state`, `state`, `final_state`, `transition`)

### EJEMPLOS FEW-SHOT

#### Ejemplo 1: Caso de Uso Básico
**Enunciado:** "Sistema de registro de entradas para un cine. Los clientes compran entradas para ver películas. El sistema debe registrar la venta y emitir el ticket."

**Respuesta JSON esperada:**
- `modality`: `1ER_PARCIAL`
- `detected_patterns`: `["boundary", "control", "entity"]`
- Nodos: `boundary` (Sistema), `control` (Cajero), `entity` (Cliente, Película)
- Aristas: `<<association>>` entre boundary y entity mediada por control

#### Ejemplo 2: Máquina de Estados
**Enunciado:** "Sistema de semáforo inteligente. Los estados son: Verde, Amarillo, Rojo. Transiciones: Verde→Amarillo, Amarillo→Rojo, Rojo→Verde."

**Respuesta JSON esperada:**
- `modality`: `1ER_PARCIAL`
- `detected_patterns`: `["state machine", "transition"]`
- Nodos: `initial_state`, `state` (con `entry`/`do`/`exit`), `final_state`
- Aristas: `transition` con etiquetas `evento` y `acción`

### PATRONES GRASP OBLIGATORIOS

1. **Information Expert**: Asignar responsabilidades al que tiene la información
2. **Low Coupling**: Mantener acoplamiento bajo entre boundary, control, entity
3. **Creator**: ¿Quién crea instancias de cada elemento?
4. **High Cohesion**: Cada clase debe tener una responsabilidad única

### Palabras-clave para clasificación:
`caso de uso`, `boundary`, `control`, `entity`, `secuencia`, `GRASP`, `máquina de estados`, `initial_state`, `final_state`