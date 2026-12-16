from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import datetime

# Modelos base para la persistencia de la Fase 1

class Project(SQLModel, table=True):
    """Proyecto/examen asociado a una sesión."""
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    description: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relaciones
    messages: List["Message"] = Relationship(back_pop="project")
    diagrams: List["DiagramSnapshot"] = Relationship(back_pop="project")


class Message(SQLModel, table=True):
    """Mensaje/chat asociado a un proyecto."""
    id: Optional[int] = Field(default=None, primary_key=True)
    content: str
    role: str = Field(default="user")  # user o assistant
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    project_id: Optional[int] = Field(default=None, foreign_key="project.id")


class DiagramSnapshot(SQLModel, table=True):
    """Snapshot del diagrama en un punto en tiempo dado."""
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    diagram_json: str  # JSON con el estado del diagrama
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    project_id: Optional[int] = Field(default=None, foreign_key="project.id")


class LlmCache(SQLModel, table=True):
    """Cache semántico para respuestas LLM (hash SHA-256)."""
    id: Optional[int] = Field(default=None, primary_key=True)
    query_hash: str = Field(index=True, unique=True)
    response_json: str
    created_at: datetime = Field(default_factory=datetime.utcnow)