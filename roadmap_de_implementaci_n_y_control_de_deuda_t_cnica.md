# Roadmap de Implementación y Control de Calidad
## Proyecto: DSI Studio (UTN FRC)

Este plan divide el desarrollo en **6 fases incrementales**, diseñadas para que al finalizar cada fase exista un entregable funcional verificable en Docker y cero deuda técnica acumulada.

---

## Fase 1: Infraestructura Base, Docker y Extracción Visual EA
**Objetivo:** Levantar el entorno local contenedorizado y obtener los activos vectoriales y estilos reales de los PDFs de la cátedra.

* [ ] **1.1 Estructura del Monorepo y Docker:**
  * [ ] Crear estructura de carpetas (`backend/`, `frontend/`, `data/`).
  * [ ] Configurar `docker-compose.yml` con servicios `frontend`, `backend` y `chromadb`, con hot-reload en desarrollo y volúmenes persistentes.
  * [ ] Configurar `.env` con `OPENROUTER_API_KEY` y validación de variables al arranque en FastAPI (`pydantic-settings`).
* [ ] **1.2 Ingeniería Inversa de PDFs (`extract_ea_assets.py`):**
  * [ ] Implementar script con `PyMuPDF` (`fitz`) que analice los PDFs de referencia en `./data/raw_pdfs`.
  * [ ] Extraer y limpiar SVGs para los estereotipos base: `boundary`, `control`, `entity`, `actor`, `node_3d_container`, `component_box` e interfaces `lollipop`/`socket`.
  * [ ] Generar `ea-theme.json` con los colores exactos de Sparx EA (`#FFFFCC`, `#990033`, tipografías y grosores de trazo).
* [ ] **1.3 Persistencia Inicial:**
  * [ ] Configurar SQLite con SQLAlchemy/SQLModel para almacenar `Project`, `Message`, `DiagramSnapshot` y `LlmCache`.

**Criterio de Aceptación Fase 1 (Definition of Done):**
> `docker compose up` levanta los 3 contenedores sin errores; `/api/health` responde `200 OK` y la carpeta `frontend/public/ea-assets/` contiene los SVGs extraídos listos para usar.

**Control de Deuda Técnica Fase 1:**
* *Prohibido hardcodear colores o íconos en los componentes React:* todos deben leer de `ea-theme.json` y `ea-assets/` desde el día 1.

---

## Fase 2: Motor de Diagramación Interactivo (React Flow + ELKjs)
**Objetivo:** Construir el lienzo capaz de renderizar cualquiera de los 6 diagramas de DSI con estética clon de Sparx EA y edición manual fluida.

* [ ] **2.1 Custom Nodes con Estética Sparx EA:**
  * [ ] Implementar `RobustnessNode` (`actor`, `boundary`, `control`, `entity`) usando los SVGs extraídos.
  * [ ] Implementar `ClassGoFNode` (3 compartimentos: encabezado con estereotipo/cursiva, atributos con visibilidad `+/-/#`, métodos).
  * [ ] Implementar `ComponentNode` (ícono UML en esquina superior derecha, soporte de puertos e interfaces *provided/required*).
  * [ ] Implementar `DeploymentNode3D` (caja con bisel isométrico 3D y soporte de contenedores hijos anidados).
  * [ ] Implementar `StateNode` (`initial`, `state` con acciones internas, `final`).
* [ ] **2.2 Custom Edges y Layout Automático:**
  * [ ] Implementar aristas UML (`association`, `realization`, `dependency`, `transition`, `communication_path`) con etiquetas flotantes y numeración jerárquica (`1.1.2`).
  * [ ] Integrar `elkjs` (`lib/elkLayout.ts`) soportando nodos anidados y respetando coordenadas `(x, y)` de nodos marcados como `pinned: true`.
* [ ] **2.3 Barra de Herramientas del Canvas:**
  * [ ] Implementar selector de pestañas de diagramas (ej. cambiar entre *Vista de Componentes* y *Vista de Despliegue* en un mismo examen).
  * [ ] Implementar toggle **Modo Cátedra EA** vs. **Modo Estudio Dark**.
  * [ ] Permitir doble clic sobre cualquier nodo/arista para editar nombre, atributos, métodos o estereotipos en línea.

**Criterio de Aceptación Fase 2 (Definition of Done):**
> Cargando un JSON mock del examen de **IPCam** o **Bomberos**, el frontend renderiza los diagramas idénticos a los PDFs de la cátedra, permite arrastrar cajas sin romper conexiones y alternar entre Modo EA y Modo Dark.

**Control de Deuda Técnica Fase 2:**
* *Tipado estricto compartido:* los tipos TypeScript del grafo en el frontend deben reflejar 1 a 1 el esquema Pydantic del backend para evitar mapeos frágiles.

---

## Fase 3: RAG Metodológico por Unidad y Cliente OpenRouter (`:free`)
**Objetivo:** Conectar el cerebro agéntico usando exclusivamente los modelos gratuitos de OpenRouter y la base de conocimiento de UTN FRC.

* [ ] **3.1 Ingesta RAG por Colecciones (`ingest_rag.py`):**
  * [ ] Crear 3 colecciones aisladas en ChromaDB: `u1_analisis`, `u2_patrones_gof` y `u3_arquitectura`.
  * [ ] Indexar los apuntes teóricos y enunciados resueltos con metadatos de unidad, patrón y tipo de diagrama.
* [ ] **3.2 Cliente OpenRouter Resiliente (`openrouter_client.py`):**
  * [ ] Implementar llamada con array de fallback en servidor: `["nvidia/nemotron-3-ultra-550b-a55b:free", "particle-ai/particle-1:free", "google/gemma-4-31b-it:free", "openrouter/free"]`.
  * [ ] Implementar soporte multimodal con `nvidia/nemotron-3.5-super-vl:free` cuando el usuario adjunte un PDF con imágenes o tablas complejas.
  * [ ] Activar caché semántica en SQLite (`SHA-256`) para evitar gastar cuota diaria ante consultas repetidas.
* [ ] **3.3 Ingeniería de Prompts Especializados:**
  * [ ] Redactar `system_base.md` (reglas de salida JSON estricta `AssistantTurnResponse` en un solo paso).
  * [ ] Redactar prompts específicos por unidad (`u1_analisis.md`, `u2_gof.md`, `u3_arquitectura.md`) con ejemplos *few-shot* de tablas SPA, GRASP y GoF.

**Criterio de Aceptación Fase 3 (Definition of Done):**
> Al pegar el enunciado de **IPCam** o **Bomberos Voluntarios**, el backend clasifica correctamente el parcial, consulta la colección RAG correspondiente y devuelve en una sola llamada un JSON válido con la resolución teórica y los diagramas completos.

**Control de Deuda Técnica Fase 3:**
* *Validación y auto-reparación de JSON:* si un modelo `:free` devuelve JSON malformado, aplicar un reparador sintáctico (`json-repair`) antes de gastar un reintento de API.

---

## Fase 4: Linter Metodológico DSI y Edición Bidireccional
**Objetivo:** Asegurar rigor académico de UTN FRC y sincronizar el chat con las modificaciones manuales en el lienzo.

* [ ] **4.1 Motor de Reglas (`dsi_linter.py`):**
  * [ ] Implementar validaciones de Unidad 1 (prohibición de comunicación directa `boundary <-> entity`, validación de numeración en Comunicación).
  * [ ] Implementar validaciones de Unidad 2 (completitud estructural de patrones GoF: *State, Strategy, Singleton, Iterator, Adapter*).
  * [ ] Implementar validaciones de Unidad 3 (trazabilidad 100% entre RNF `SPA = Sí` y elementos de Componentes/Despliegue; validación de *Multiple Service Per Host*).
* [ ] **4.2 Feedback Visual en UI:**
  * [ ] Mostrar badges de advertencia/error sobre los nodos afectados en el canvas y un panel resumen con sugerencias de corrección rápida.
  * [ ] Implementar **Cross-Highlighting**: al pasar el cursor sobre una fila de la tabla SPA/RNF en el chat, resaltar en el diagrama los nodos y protocolos vinculados (`traced_rnfs`).
* [ ] **4.3 Sincronización Chat $\leftrightarrow$ Canvas:**
  * [ ] Al editar manualmente un nodo/arista en React Flow, persistir vía `PATCH` en SQLite, re-ejecutar el linter en el backend y enviar el estado actualizado del grafo como contexto en el siguiente mensaje al asistente.

**Criterio de Aceptación Fase 4 (Definition of Done):**
> Si el usuario conecta manualmente un `<<boundary>>` directo con una `<<entity>>`, el linter marca el error en tiempo real; si le pide al chat *"corregí los errores marcados por el linter"*, el asistente intercala el `<<control>>` faltante sin desarmar el resto del diagrama.

**Control de Deuda Técnica Fase 4:**
* *Desacoplamiento del Linter:* las reglas deben estar definidas como funciones puras independientes del LLM para poder testearlas con `pytest` en milisegundos.

---

## Fase 5: Exportación Profesional e Historial de Versiones
**Objetivo:** Permitir llevar el trabajo fuera de la aplicación en formatos estándar de diagramación y entrega de examen.

* [ ] **5.1 Exportador a `.drawio` (`mxGraph` XML):**
  * [ ] Mapear cada nodo, contenedor anidado, estereotipo y arista ortogonal al esquema XML nativo de Draw.io para poder abrirlo y editarlo en diagrams.net.
* [ ] **5.2 Exportador a PDF de Examen:**
  * [ ] Generar plantilla HTML/CSS con `WeasyPrint` que incluya: encabezado estilo examen UTN FRC, justificación teórica formateada, tablas de análisis SPA/GRASP/GoF y los diagramas renderizados en SVG vectorial nítido.
* [ ] **5.3 Sistema de Snapshots (Historial):**
  * [ ] Guardar automáticamente un snapshot en SQLite tras cada respuesta del asistente, permitiendo previsualizar y restaurar versiones anteriores del diagrama con un clic.

**Criterio de Aceptación Fase 5 (Definition of Done):**
> El archivo `.drawio` exportado abre sin errores en Draw.io conservando jerarquías y etiquetas, y el PDF generado reproduce la calidad editorial de los documentos oficiales de la cátedra.

---

## Fase 6: Batería de Pruebas End-to-End con Casos Reales y Hardening
**Objetivo:** Validar el sistema completo frente a exámenes reales de la cátedra y dejar la documentación operativa lista.

* [ ] **6.1 Suite de Tests Automatizados:**
  * [ ] Tests unitarios con `pytest` para `dsi_linter.py`, `exporters.py` y `extract_ea_assets.py`.
  * [ ] Tests de integración validando los 3 escenarios reales:
    1. *Caso 1er Parcial:* Análisis + Comunicación + Máquina de Estados.
    2. *Caso 2do Parcial:* Final **IPCam (21/04/2026)** (Microservicios + *Multiple Service Per Host*).
    3. *Caso 3er Parcial:* Final **Cuartel de Bomberos Voluntarios (15/12/2026)** con patrón **State**.
* [ ] **6.2 Pulido de UX y Documentación:**
  * [ ] Agregar pantallas de carga con progreso por etapa (*"Analizando enunciado..." $\rightarrow$ "Consultando apuntes U3..." $\rightarrow$ "Validando reglas DSI..."*).
  * [ ] Redactar `README.md` con guía de inicio rápido en 3 pasos (`cp .env.example .env`, cargar PDFs en `data/raw_pdfs`, `docker compose up -d`).

**Criterio de Aceptación Final:**
> Cualquier enunciado nuevo de DSI (1er, 2do o 3er parcial) se resuelve de punta a punta en local, pasa las validaciones del linter sin errores y se exporta limpio en menos de 30 segundos.