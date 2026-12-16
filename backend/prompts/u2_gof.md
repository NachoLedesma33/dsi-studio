# u2_gof.md - Prompt Unidad 2: Patrones GoF
## Patrones de Diseño de Clases y Secuencia

### CONtexto
Resolver enunciados de la **Modalidad 3 (Diseño Detallado - Unidad 2)** de la cátedra DSI UTN FRC. El enunciado involucra:
- Patrones GoF: `State`, `Strategy`, `Singleton`, `Iterator`, `Adapter`
- Principios SOLID
- Refactorización de clases y secuencia

### EJEMPLOS FEW-SHOT

#### Ejemplo 1: Patrón State
**Enunciado:** "Sistema de descuentos para una tienda en línea. El precio final depende del tipo de cliente: Regular, Gold, Platinum. Cada tipo tiene una lógica de cálculo distinta y puede cambiarse en cualquier momento."

**Respuesta JSON esperada:**
- `modality`: `3ER_PARCIAL_DISEÑO` (o `2DO_PARCIAL_ARQUITECTURA` según contexto)
- `detected_patterns`: `["State"]`
- Estructura requerida:
  - **Contexto** (`Contexto`): Mantiene referencia al estado actual y delega cálculos
  - **Estados concretos** (`EstadoRegular`, `EstadoGold`, `EstadoPlatinum`): Implementan `calcular_descuento()`
  - **Método** en Contexto: `set_estado(nuevo_estado)` y `get_precio_final(cantidad)`

#### Ejemplo 2: Patrón Adapter
**Enunciado:** "Sistema de pagos que debe integrarse con tres pasarelas nuevas: PayU, Mercadopago y Stripe. Cada una tiene una API distinta: `process_payment()`, ` cobrar()`, `charge()`. El sistema actual usa `pagar(monto, tarjeta)`."

**Respuesta JSON esperada:**
- `modality`: `3ER_PARCIAL_DISEÑO`
- `detected_patterns`: `["Adapter"]`
- Estructura requerida:
  - **Adaptee** (clases existentes): `PayUAdapter`, `MercadopagoAdapter`, `StripeAdapter`
  - **Target** (interfaz objetivo): `PaymentProcessor` con método `procesar_pago(monto, datos)`
  - **Adapter** concreto: Implementa `PaymentProcessor` y delega a los Adaptees

### PATRONES GoF OBLIGATORIOS

1. **State**: Si se declara, debe tener:
   - Al menos 1 clase `Contexto`
   - Al menos 1 `interface` o `abstract_class` con mismo nombre de método que el `Contexto`
   - Al menos 2 clases concretas con relación `realization`/`inheritance` al Contexto
   - Estados deben encapsular comportamiento variante

2. **Strategy**: Similar a State pero intencional:
   - Estrategias son seleccionables por el cliente en tiempo de ejecución
   - Se usan para algoritmos variados (ordenamiento, compresión, etc.)

3. **Singleton**: 
   - Patrón de instancia única global
   - Cuidado con tests: usar `reset()` o mocks apropiados
   - `getInstancia()` método de acceso

4. **Adapter**: 
   - Convertir interfaz de una clase a otra esperada por clientes
   - Pueden ser *class adapter* (herencia) o *object adapter* ( composición)

### Palabras-clave para clasificación:
`state`, `strategy`, `singleton`, `adapter`, `iterator`, `patrón de diseño`, `SOLID`, `herencia`, `contexto`, `estrado`, `fabricación`