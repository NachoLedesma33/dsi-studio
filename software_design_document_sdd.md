# Software Design Document (SDD)
## Proyecto: DSI Studio — Asistente Virtual y Diagramador Arquitectónico (UTN FRC)

**Versión:** 1.0  
**Fecha:** Diciembre 2026  
**Entorno Objetivo:** 100% Local mediante Docker Compose + OpenRouter API (`:free` tier)

---

## 1. Visión General y Objetivos del Sistema

### 1.1 Propósito
**DSI Studio** es una aplicación web local con arquitectura dividida (chat agéntico a la izquierda, lienzo UML interactivo a la derecha) diseñada para resolver exámenes prácticos y trabajos de la cátedra **Diseño de Sistemas de Información (UTN FRC)**. El sistema clasifica automáticamente el enunciado según las modalidades de evaluación de la cátedra (1er, 2do o 3er Parcial), redacta la fundamentación teórica exigida y genera diagramas UML vectoriales **visualmente idénticos** a los producidos en Sparx Enterprise Architect (EA) utilizados en los apuntes y exámenes oficiales.

### 1.2 Alcance Funcional
* **Clasificación y Resolución Integral:** Detección automática del tipo de examen:
  * *Modalidad 1 (Análisis - Unidad 1):* Realización de Casos de Uso (`<<boundary>>`, `<<control>>`, `<<entity>>`), Diagramas de Comunicación/Secuencia con patrones GRASP y Máquinas de Estados.
  * *Modalidad 2 (Arquitectura - Unidad 3):* Vista Arquitectónica de la Funcionalidad (análisis de RNF y justificación SPA), Vista de Diseño Detallada (Componentes/Paquetes, subdominios y puertos) y Vista de Despliegue (nodos físicos/cloud, patrones como *Multiple Service Per Host*, protocolos).
  * *Modalidad 3 (Diseño Detallado - Unidad 2):* Refinamiento de clases y secuencia aplicando patrones GoF (*State, Strategy, Singleton, Iterator, Adapter*) y principios SOLID/GRASP.
* **Motor de Diagramación Clon de Sparx EA:** Renderizado interactivo con íconos estereotipados extraídos por ingeniería inversa de los PDFs de la cátedra, paleta clásica EA (`#FFFFCC` / `#990033`) y layout automático con preservación de nodos fijados manualmente (`pinned`).
* **Linter Metodológico DSI:** Validación determinística en backend que detecta errores conceptuales de la cátedra antes y después de renderizar.
* **Exportación Multi-formato:** Exportación a `.drawio` (XML compatible con diagrams.net), PDF con formato de examen completo (teoría + tablas + diagramas SVG) y snapshots JSON.

---

## 2. Arquitectura del Sistema (Docker Compose Local)

Todo el ecosistema se levanta con un único comando (`docker compose up -d`), sin requerir GPU local gracias al enrutamiento hacia los modelos gratuitos de OpenRouter.

```text
+-------------------------------------------------------------------+
|                        HOST LOCAL (Docker)                        |
|                                                                   |
|  +-----------------------------+   +---------------------------+  |
|  |   frontend (Next.js 15)     |   |   backend (FastAPI)       |  |
|  | - Chat Panel (SSE Stream)   |<->| - Orquestador OpenRouter  |  |
|  | - React Flow + ELKjs Canvas |   | - Linter Metodológico DSI |  |
|  | - Custom SVG Nodes (EA)     |   | - Exportador .drawio/PDF  |  |
|  +-----------------------------+   +-------------+-------------+  |
|                                                  |                |
|                       +--------------------------+-----------+    |
|                       |                          |           |    |
|                       v                          v           v    |
|             +-------------------+      +--------------+  +------+ |
|             | ChromaDB (Vector) |      | SQLite + WAL |  | Assets| |
|             | - Colección U1    |      | - Proyectos  |  | SVGs | |
|             | - Colección U2    |      | - Caché LLM  |  | EA   | |
|             | - Colección U3    |      | - Snapshots  |  | PDFs | |
|             +-------------------+      +--------------+  +------+ |
+----------------------------------------------------------+--------+
                                                           | HTTPS
                                                           v
                                             +-----------------------+
                                             |   OpenRouter API      |
                                             | (Modelos :free array) |
                                             +-----------------------+
```

### 2.1 Servicios en `docker-compose.yml`
1. **`frontend` (Puerto `3000`):** Next.js (App Router) + TypeScript + Tailwind CSS + shadcn/ui + `@xyflow/react` + `elkjs`.
2. **`backend` (Puerto `8000`):** Python 3.12 + FastAPI + Pydantic v2 + `PyMuPDF` (`fitz`) + `WeasyPrint` (exportación PDF).
3. **`chromadb` (Puerto `8001`):** Base de datos vectorial persistente con 3 colecciones aisladas por unidad académica (`u1_analisis`, `u2_patrones_gof`, `u3_arquitectura`).
4. **Volúmenes Persistentes:**
   * `./data/sqlite`: Base relacional con proyectos, historial de chat, versiones de diagramas y caché semántica de respuestas.
   * `./data/chroma`: Embeddings locales (`all-MiniLM-L6-v2` corriendo en CPU dentro del contenedor).
   * `./data/raw_pdfs`: Carpeta de entrada con los PDFs de la cátedra para ingesta RAG y extracción de vectores SVG.
   * `./frontend/public/ea-assets`: SVGs y tokens de estilo extraídos automáticamente.

---

## 3. Estrategia de IA y Optimización para OpenRouter (`:free`)

Para maximizar la calidad y evitar límites de cuota (20 RPM / 50–1000 RPD) de las variantes `:free` en OpenRouter:

### 3.1 Enrutamiento y Cadena de Fallback Nativa
El backend utiliza la propiedad `"models"` (array de fallback en servidor de OpenRouter) en una única llamada **Single-Pass Structured Output** por turno:

* **Pipeline de Razonamiento y Generación Estructurada:**
  1. `nvidia/nemotron-3-ultra-550b-a55b:free` (1M contexto — razonamiento arquitectónico profundo y análisis de RNF/GRASP/GoF).
  2. `particle-ai/particle-1:free` (1M contexto — alta velocidad y precisión en generación de JSON estricto).
  3. `google/gemma-4-31b-it:free` (262K contexto — respaldo general).
  4. `openrouter/free` (router automático ante errores `429` o saturación).
* **Pipeline Multimodal (Lectura de PDFs con imágenes/diagramas):**
  1. `nvidia/nemotron-3.5-super-vl:free`
  2. `google/gemma-4-31b-it:free`

### 3.2 Caché Semántica y RAG Selectivo
* **RAG por Unidad:** Primero un clasificador ligero basado en reglas/keywords (o el propio prompt) determina si el enunciado corresponde a Unidad 1, 2 o 3, inyectando **únicamente** los fragmentos de esa colección de ChromaDB para reducir tokens de entrada y evitar contaminación conceptual.
* **Caché Determinística (SQLite):** Hash `SHA-256` del `(enunciado + contexto_rag + diagrama_actual + instrucción)` para evitar consumir peticiones gratuitas si el usuario reintenta o recarga la sesión.

---

## 4. Ingeniería Inversa de Estética Sparx EA y Motor de Renderizado

### 4.1 Pipeline de Extracción (`scripts/extract_ea_assets.py`)
Al iniciar el entorno por primera vez, un script en Python procesa los PDFs de referencia en `./data/raw_pdfs`:
1. Utiliza `PyMuPDF` (`page.get_drawings()`) para detectar primitivas vectoriales recurrentes (círculos con barra lateral izquierda para *Boundary*, círculos con flecha superior para *Control*, círculos con base horizontal para *Entity*, polígonos hexagonales/cubos 3D para *Nodes*, semicírculos y círculos para interfaces *Provided/Required*).
2. Extrae los colores de relleno (`fill`), trazo (`color`), grosor de línea (`width`) y familias tipográficas (`Arial` / `Segoe UI` 9pt–10pt).
3. Serializa cada símbolo como un componente SVG limpio en `./frontend/public/ea-assets/` y genera un archivo `ea-theme.json` con los tokens visuales exactos.

### 4.2 Motor de Layout Híbrido (ELKjs + Coordenadas Fijadas)
* Se utiliza **ELKjs (`elk.layered` y `elk.box`)** porque soporta **nodos contenedores anidados** (indispensable para representar microservicios dentro de un nodo *Cloud Server* en Despliegue o clases dentro de *Paquetes* en Arquitectura) y enrutamiento ortogonal de aristas.
* **Preservación de Ediciones Manuales:** Cada nodo tiene un flag `pinned: boolean`. Cuando el usuario arrastra un nodo en el canvas, `pinned` pasa a `true`. Si luego el asistente agrega nodos nuevos por chat, ELKjs fija las coordenadas de los nodos `pinned` (`org.eclipse.elk.position`) y acomoda únicamente los elementos nuevos.
* **Modos Visuales:** Switch instantáneo en la barra superior entre **Modo Cátedra EA** (fondo blanco, cajas crema `#FFFFCC`, bordes bordó `#990033`, tipografía clásica) y **Modo Estudio Dark** (superficies slate oscuro con acentos de alto contraste).

---

## 5. Modelo de Datos y Esquema Unificado de Respuesta

### 5.1 Esquema Pydantic / JSON del Asistente (`AssistantTurnResponse`)
En cada interacción, el LLM responde ajustándose a este contrato JSON estricto:

```json
{
  "exam_classification": {
    "modality": "2DO_PARCIAL_ARQUITECTURA",
    "architecture_style": "MICROSERVICES",
    "detected_patterns": ["Multiple Service Per Host", "API Gateway"],
    "confidence": 0.96
  },
  "theoretical_solution": {
    "markdown_explanation": "## 1. Vista Arquitectónica de la Funcionalidad...",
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
        },
        {
          "id": "comp-auth",
          "label": "MS-Autenticacion",
          "stereotype": "executionEnvironment",
          "ea_style": "component_box",
          "parent_id": "node-cloud",
          "traced_rnfs": ["RNF-04", "RNF-10"],
          "attributes": ["Puerto: 8081"],
          "methods": ["+ validarTokenGoogle()"],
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

### 5.2 Catálogo de Estereotipos Soportados (`stereotype`)
| Diagrama DSI | Valores de `stereotype` / `edge_type` | Representación Visual EA |
| :--- | :--- | :--- |
| **Análisis / Robustez (U1)** | `actor`, `boundary`, `control`, `entity` | Stickman y círculos estereotipados de Jacobson con nombre subrayado/centrado. |
| **Comunicación (U1)** | `object_boundary`, `object_control`, `object_entity`, `link` | Cajas/íconos de instancia (`:NombreClase`) con flechas dirigidas y `sequence_number` (`1`, `1.1`, `1.2`). |
| **Máquina de Estados (U1)** | `initial_state`, `state`, `final_state`, `transition` | Círculo negro, rectángulo redondeado con compartimentos (`entry`/`do`/`exit`), ojo de buey y etiquetas `evento [guarda] / acción`. |
| **Diseño Detallado / GoF (U2)** | `class`, `abstract_class`, `interface`, `realization`, `aggregation`, `composition`, `dependency` | Rectángulos de 3 compartimentos (`Nombre`, `Atributos`, `Métodos`), encabezados en cursiva para abstractas y flechas UML 2.5. |
| **Componentes (U3)** | `component`, `provided_interface`, `required_interface`, `port`, `package` | Caja con ícono de componente en esquina superior derecha, puertos cuadrados en borde y conectores *lollipop* / *socket*. |
| **Despliegue (U3)** | `device`, `executionEnvironment`, `artifact`, `communication_path` | Cubos 3D con perspectiva isométrica superior/derecha, contenedores anidados y líneas de protocolo `<<TCP/IP>>`, `<<HTTPS>>`. |

---

## 6. Motor de Validación Metodológica (Linter DSI)

El módulo `backend/app/services/dsi_linter.py` ejecuta reglas determinísticas sobre el grafo JSON antes de enviarlo al frontend (y cada vez que el usuario edita manualmente un nodo):

1. **Reglas de Unidad 1 (Análisis):**
   * `U1-ERR-01`: Un nodo `boundary` no puede tener una arista directa hacia o desde un nodo `entity` (debe mediar un `control`).
   * `U1-ERR-02`: Un `actor` solo puede conectarse a nodos `boundary`.
   * `U1-WARN-01`: En diagramas de Comunicación, todo mensaje debe poseer numeración jerárquica válida (`^\d+(\.\d+)*$`).
2. **Reglas de Unidad 2 (Patrones GoF):**
   * `U2-ERR-01`: Si se declara el patrón **State** o **Strategy**, debe existir al menos 1 clase `Contexto`, 1 `interface` o `abstract_class` con el mismo nombre de método que el `Contexto`, y $\ge 2$ clases concretas con relación `realization`/`inheritance`.
   * `U2-WARN-01`: Verificar presencia de métodos de fabricación pura o acceso (`getInstancia()` en Singleton).
3. **Reglas de Unidad 3 (Arquitectura):**
   * `U3-ERR-01`: Todo RNF marcado como `SPA = Sí` en la tabla teórica debe aparecer en el array `traced_rnfs` de al menos un nodo o arista del diagrama de Componentes o Despliegue.
   * `U3-ERR-02`: Si el enunciado especifica *Multiple Service Per Host*, todos los microservicios (`executionEnvironment`) deben compartir el mismo `parent_id` de tipo `device`.

---

## 7. API Endpoints Principales (FastAPI)

* `POST /api/projects` — Crea una nueva sesión de examen/proyecto a partir de texto o subida de PDF.
* `POST /api/projects/{id}/chat` — Envía mensaje/consigna al asistente; ejecuta RAG + OpenRouter `:free` + Linter DSI y devuelve el `AssistantTurnResponse` actualizado.
* `PATCH /api/projects/{id}/diagrams/{diag_id}` — Sincroniza ediciones manuales realizadas en el canvas React Flow (posiciones `pinned`, nuevos métodos, cambio de estereotipos) y re-ejecuta el linter en tiempo real.
* `GET /api/projects/{id}/export/drawio` — Compila el JSON del diagrama activo a XML nativo de `mxGraph` (`.drawio`).
* `GET /api/projects/{id}/export/pdf` — Genera el documento PDF con formato de entrega de examen (carátula, tablas SPA/GRASP/GoF y diagramas vectoriales).
* `POST /api/admin/ingest-pdfs` — Re-indexa apuntes en ChromaDB y actualiza los SVGs extraídos de `./data/raw_pdfs`.

---

## 8. Estructura de Directorios del Repositorio

```text
dsi-studio/
├── docker-compose.yml
├── .env.example                  # OPENROUTER_API_KEY, preferencias de modelos
├── data/
│   ├── raw_pdfs/                 # PDFs de la cátedra (IPCam, Bomberos, Apuntes U1-U3)
│   ├── sqlite/                   # Base de datos relacional y caché
│   └── chroma/                   # Índices vectoriales
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── scripts/
│   │   ├── extract_ea_assets.py  # Ingeniería inversa de SVGs y paleta EA desde PDFs
│   │   └── ingest_rag.py         # Indexación por unidad en ChromaDB
│   └── app/
│       ├── main.py
│       ├── schemas/
│       │   └── dsi_models.py     # Contratos Pydantic (Nodos, Aristas, Respuesta LLM)
│       ├── services/
│       │   ├── openrouter_client.py # Cliente con array fallback :free y caché SHA-256
│       │   ├── rag_service.py       # Recuperación selectiva por unidad
│       │   ├── dsi_linter.py        # Reglas metodológicas UTN FRC
│       │   └── exporters.py         # Generadores .drawio XML y PDF
│       └── prompts/
│           ├── system_base.md
│           ├── u1_analisis.md
│           ├── u2_gof.md
│           └── u3_arquitectura.md
└── frontend/
    ├── Dockerfile
    ├── package.json
    ├── public/
    │   └── ea-assets/            # SVGs extraídos + ea-theme.json
    └── src/
        ├── app/
        │   └── page.tsx          # Split view (Chat + Canvas)
        ├── components/
        │   ├── chat/             # Panel de conversación, tabla SPA y badges del Linter
        │   └── canvas/
        │       ├── DsiCanvas.tsx # Wrapper React Flow + ELKjs
        │       ├── nodes/        # Custom Nodes (Boundary, Control, Entity, Node3D, Component, Class)
        │       └── edges/        # Aristas ortogonales, lollipops y numeración Comunicación
        └── lib/
            └── elkLayout.ts      # Cálculo de layout respetando nodos pinned
```