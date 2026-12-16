# u3_arquitectura.md - Prompt Unidad 3: Arquitectura de Software
## Vistas Arquitectónicas y Despliegue de Microservicios

### CONtexto
Resolver enunciados de la **Modalidad 2 (Arquitectura - Unidad 3)** de la cátedra DSI UTN FRC. El enunciado involucra:
- Vista Arquitectónica de la Funcionalidad (RNF, justificación SPA)
- Vista de Diseño Detallada (Componentes/Paquetes, subdominios, puertos)
- Vista de Despliegue (nodos físicos/cloud, patrones de despliegue)

### EJEMPLOS FEW-SHOT

#### Ejemplo 1: Múltiple Service Per Host
**Enunciado:** "Sistema de procesamiento de video en tiempo real. Requisitos No Funcionales: RNF-01 (latencia < 100ms), RNF-02 (throughput > 1000 req/s), RNF-10 (alta disponibilidad). El enunciado especifica *Multiple Service Per Host*."

**Respuesta JSON esperada:**
- `modality`: `2DO_PARCIAL_ARQUITECTURA`
- `architecture_style`: `MICROSERVICAS`
- `detected_patterns`: `["Multiple Service Per Host"]`
- `spa_justification_table` con RNFs vinculadas a elementos de despliegue
- Vista de despliegue: Todos los `executionEnvironment` (microservicios) compartirán el mismo `parent_id` de tipo `device` (servidor/cloud)
- Nodos: `device` (servidor VPS), `executionEnvironment` (MS-Autenticacion, MS-Video, MS-Reportes)

#### Ejemplo 2: Vista de Componentes con RNF
**Enunciado:** "Sistema de e-commerce. Funcionales: carrito de compras, catálogo de productos, historial de pedidos. No Funcionales: SPA = Sí para todas las pantallas de catálogo, RNF-05 (escalabilidad horizontal)."

**Respuesta JSON esperada:**
- `modality`: `2DO_PARCIAL_ARQUITECTURA`
- `architecture_style`: `MONOLITO|MICROSERVICAS` (según decisión)
- `detected_patterns`: `["API Gateway", "Multiple Service Per Host"]`
- Tabla SPA: Todas las RNF con `SPA = Sí` deben aparecer en `traced_rnfs` de nodos/aristas
- Componentes: `Catálogo`, `Carrito`, `Historial` con `provided_interface` y `required_interface`

### VISADAS ARQUITECTÓNICAS OBLIGATORIAS

1. **Vista de Despliegue**:
   - Nodos `device` (servidores físicos/VPS)
   - Nodos `executionEnvironment` (microservicios, contenedores Docker)
   - Relaciones `communication_path` con protocolos `<<TCP/IP>>`, `<<HTTPS>>`
   - Si `Multiple Service Per Host`: todos los microservicios compartir `parent_id` de tipo `device`

2. **Vista de Componentes**:
   - Componentes con `stereotype: component`
   - `provided_interface` (servicios ofrecidos) y `required_interface` (servicios necesarios)
   - `port` elementos en los bordes de los componentes
   - Lollipop/socket connectors para interfaces

3. **Justificación SPA**:
   - Tabla `spa_justification_table` donde cada fila tiene:
     - `use_case`: caso de uso asociado
     - `is_spa`: boolean (Sí/No)
     - `linked_rnfs`: array de RNFs relacionadas
     - `architectural_impact`: justificación técnica

### Palabras-clave para clasificación:
`RNF`, `SPA`, `microservicios`, `despliegue`, `multiple service per host`, `componentes`, `paquetes`, `puertos`, `interfaces`, `vistas arquitectónicas`, `Arquitectura`