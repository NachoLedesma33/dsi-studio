# system_base.md - Prompt Base del Sistema DSI Studio
## Reglas de Salida JSON Estricta

### CONTRATO DE SALIDA OBLIGATORIA

El modelo debe responder **UNICAMENTE** con un objeto JSON válido que cumpla el esquema `AssistantTurnResponse`. No incluir texto explicativo, prefijos, markdown code blocks ni ningún otro contenido fuera del JSON.

### ESQUEMA OBLIGATORIO (`AssistantTurnResponse`)

```json
{
  "exam_classification": {
    "modality": "1ER_PARCIAL|2DO_PARCIAL_ARQUITECTURA|3ER_PARCIAL_DISEÑO",
    "architecture_style": "MICROSERVICAS|MONOLITO|EVENT_DRIVEN|LAYERED",
    "detected_patterns": ["Pattern1", "Pattern2"],
    "confidence": 0.XX
  },
  "theoretical_solution": {
    "markdown_explanation": "## Título de la sección...\n\nContenido formateado en markdown con secciones claras.",
    "spa_justification_table": [
      {
        "use_case": "CU-01 Descripción",
        "is_spa": true|false,
        "linked_rnfs": ["RNF-01", "RNF-03"],
        "architectural_impact": "Justificación arquitectónica detallada..."
      }
    ]
  },
  "diagrams": [
    {
      "id": "diag-{unique-id}",
      "title": "Título del diagrama",
      "diagram_type": "DEPLOYMENT|COMPONENTS|DEPLOYMENT|STATE|COMMUNICATION|CLASS",
      "nodes": [
        {
          "id": "node-{unique-id}",
          "label": "Nombre del elemento",
          "stereotype": "actor|boundary|control|entity|component|device|executionEnvironment|artifact|class|abstract_class|interface|realization|...",
          "ea_style": "node_3d_container|component_box|lollipop|socket|...",
          "parent_id": "superior-node-id"|null,
          "traced_rnfs": ["RNF-01", "RNF-10"],
          "attributes": ["OS: Linux", "Puerto: 8081"],
          "methods": ["+ metodo1()", "- metodo2()"],
          "pinned": true|false
        }
      ],
      "edges": [
        {
          "id": "edge-{unique-id}",
          "source": "node-source-id",
          "target": "node-target-id",
          "label": "<<HTTPS / OAuth2>>",
          "edge_type": "communication_path|dependency|transition|...",
          "sequence_number": 1|1.1|1.2|null
        }
      ]
    }
  ],
  "linter_warnings": []
}
```

### REGLAS CRÍTICAS

1. **UN SOLO PASO**: El JSON debe generarse en una sola llamada de API. No permitir reintentos automáticos para extraer el JSON.

2. **SIN MARKDOWN CODE BLOCKS**: El JSON NO debe estar encerrado en ```json ``` ni incluir backticks. El modelo debe output el JSON puro.

3. **SIN PREFIJOS**: No comenzar con `"Respuesta:`, `"Aquí tienes:`, `Asistente:`, etc.

4. **VALIDACIÓN RÍGIDA**: Antes de enviar la respuesta, validar que:
   - `exam_classification.modality` sea uno de los valores permitidos
   - `detected_patterns` sea un array (puede estar vacío `[]`)
   - `theoretical_solution.markdown_explanation` sea una cadena no vacía
   - `diagrams` sea un array (puede estar vacío `[]`)
   - Cada nodo tenga `id`, `label`, `stereotype` obligatorios
   - Cada arista tenga `id`, `source`, `target` obligatorios

5. **CACHE SHA-256**: El hash de `(enunciado + contexto_rag + diagrama_actual + instrucción)` debe almacenarse en SQLite (`LlmCache`) para evitar gastar cuota ante consultas repetidas.

6. **FALLBACK automático**: Si el modelo `:free` devuelve JSON malformado, aplicar `json-repair` y reintentar una vez. Si persiste, usar el siguiente modelo del array de fallback.

### EJEMPLO DE SALIDA VÁLIDA

```json
{
  "exam_classification": {
    "modality": "2DO_PARCIAL_ARQUITECTURA",
    "architecture_style": "MICROSERVICAS",
    "detected_patterns": ["Multiple Service Per Host"],
    "confidence": 0.94
  },
  "theoretical_solution": {
    "markdown_explanation": "## 1. Vista Arquitectónica de la Funcionalidad\n\nEl sistema propuesto debe permitir el análisis funcional...",
    "spa_justification_table": [
      {
        "use_case": "CU-01 Transmitir Video en Tiempo Real",
        "is_spa": true,
        "linked_rnfs": ["RNF-01", "RNF-03", "RNF-10"],
        "architectural_impact": "Exige protocolo de baja latencia (WebRTC/RTSP) sobre redes Wi-Fi/4G..."
      }
    ]
  },
  "diagrams": [
    {
      "id": "diag-despliegue-1",
      "title": "Vista de Despliegue - IPCam",
      "diagram_type": "DEPLOYMENT",
      "nodes": [
        {
          "id": "node-cloud",
          "label": "Servidor Cloud (VPS)",
          "stereotype": "device",
          "ea_style": "node_3d_container",
          "parent_id": null,
          "traced_rnfs": ["RNF-10"],
          "attributes": ["OS: Linux Ubuntu 24.04", "Docker Engine"],
          "methods": [],
          "pinned": false
        }
      ],
      "edges": [
        {
          "id": "edge-1",
          "source": "node-mobile",
          "target": "comp-auth",
          "label": "<<HTTPS / OAuth2>>",
          "edge_type": "communication_path",
          "sequence_number": null
        }
      ]
    }
  ],
  "linter_warnings": []
}
```