from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .app.services.openrouter_client import get_openrouter_client
from .app.services.rag_service import rag_service
from .app.services.dsi_linter import dsi_linter

app = FastAPI(
    title="DSI Studio API",
    description="Asistente virtual y diagramador arquitectónico para exámenes UTN FRC",
    version="1.0.0"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Eventos de inicio
@app.on_event("startup")
async def startup():
    """Inicializar servicios al arrancar."""
    print("🚀 DSI Studio iniciando...")
    # Aquí se inicializarían ChromaDB connections, etc.
    print("✅ Servicios listos")

# Endpoints principales

@app.post("/api/projects")
async def create_project(name: str, description: Optional[str] = None):
    """Crear un nuevo proyecto/examen."""
    print(f"Creando proyecto: {name}")
    return {"id": 1, "name": name, "description": description}

@app.post("/api/projects/{id}/chat")
async def project_chat(id: int, message: str):
    """Procesar mensaje en un proyecto."""
    print(f"Mensaje en proyecto {id}: {message[:50]}...")
    # Lógica: RAG + Linter + OpenRouter
    return {
        "exam_classification": {
            "modality": "1ER_PARCIAL",
            "architecture_style": "",
            "detected_patterns": [],
            "confidence": 0.9
        },
        "theoretical_solution": {
            "markdown_explanation": "# Análisis en curso",
            "spa_justification_table": []
        },
        "diagrams": [],
        "linter_warnings": []
    }

@app.get("/api/projects/{id}/export/drawio")
async def export_drawio(id: int):
    """Exportar diagrama a .drawio."""
    return {"xml": "<mxfile></mxfile>"}

@app.get("/api/projects/{id}/export/pdf")
async def export_pdf(id: int):
    """Exportar PDF de examen."""
    return {"pdf": "generating..."}

# Linter endpoint
@app.post("/api/projects/{id}/diagrams/{diag_id}")
async def sync_diagram(id: int, diag_id: str, diagram_data: dict):
    """Sincronizar edición de diagrama y ejecutar linter."""
    warnings = dsi_linter.validate(diagram_data)
    return {"warnings": warnings, "diagram": diagram_data}

print("✅ API endpoints registrados")