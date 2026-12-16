#!/usr/bin/env python3
"""
Script de ingesta RAG por colecciones para DSI Studio.
Indexa apuntes teóricos y enunciados en ChromaDB con 3 colecciones aisladas:
- u1_analisis: Unidad 1 (Análisis - Casos de uso, GRASP, Máquinas de Estados)
- u2_patrones_gof: Unidad 2 (Diseño Detallado - Patrones GoF)
- u3_arquitectura: Unidad 3 (Arquitectura - RNF, despliegue, microservicios)
"""

import os
import json
import hashlib
from pathlib import Path
import fitz  # PyMuPDF
import chromadb

# Configuración de colecciones RAG por unidad
RAG_COLLECTIONS = {
    "u1_analisis": {
        "name": "Unidad 1: Análisis",
        "description": "Apuntes y enunciados de análisis de sistemas: casos de uso, GRASP, máquinas de estados",
        "keywords": ["caso de uso", "GRASP", "máquina de estados", "boundary", "control", "entity", "secuencia"],
        "metadata_fields": ["unidad", "patron", "tipo_diagrama"]
    },
    "u2_patrones_gof": {
        "name": "Unidad 2: Patrones GoF",
        "description": "Patrones de diseño: State, Strategy, Singleton, Iterator, Adapter",
        "keywords": ["state", "strategy", "singleton", "iterator", "adapter", "patrón de diseño"],
        "metadata_fields": ["unidad", "patron", "tipo_diagrama"]
    },
    "u3_arquitectura": {
        "name": "Unidad 3: Arquitectura",
        "description": "Arquitectura de software: RNF, despliegue, microservicios, SPA",
        "keywords": ["RNF", "SPA", "microservicios", "despliegue", "multiple service per host", "arquitectura"],
        "metadata_fields": ["unidad", "patron", "tipo_diagrama"]
    }
}

class RGMIngestor:
    """Clase para ingesta de documentos en ChromaDB por colecciones."""
    
    def __init__(self, chroma_host="http://localhost:8001", chroma_port=8000):
        self.chroma_client = chromadb.HttpClient(host=chroma_host, port=chroma_port)
        self.collections = {}
        
    def _get_or_create_collection(self, collection_key):
        """Obtiene o crea una colección de ChromaDB."""
        if collection_key not in self.collections:
            config = RAG_COLLECTIONS[collection_key]
            self.collections[collection_key] = self.chroma_client.get_or_create_collection(
                name=config["name"],
                metadata={"description": config["description"], "unidad": collection_key}
            )
        return self.collections[collection_key]
    
    def _compute_hash(self, text: str) -> str:
        """Compute SHA-256 hash for caching."""
        return hashlib.sha256(text.encode('utf-8')).hexdigest()
    
    def ingest_pdf(self, pdf_path: str, collection_key: str):
        """Extrae texto de un PDF y lo indexa en la colección correspondiente."""
        if collection_key not in RAG_COLLECTIONS:
            print(f"❌ Colección desconocida: {collection_key}")
            return
        
        collection = self._get_or_create_collection(collection_key)
        config = RAG_COLLECTIONS[collection_key]
        
        doc = fitz.open(pdf_path)
        total_chunks = 0
        
        for page_num in range(doc.page_count):
            page = doc[page_num]
            text = page.get_text("text")
            
            if not text.strip():
                continue
            
            # Dividir en chunks semánticos (oraciones/párrafos)
            chunks = self._split_text(text)
            
            for chunk in chunks:
                # Determinar metadatos basándose en keywords
                metadata = self._derive_metadata(chunk.lower(), config["keywords"])
                
                # Calcular hash para caching
                query_hash = self._compute_hash(chunk)
                
                # Agregar a ChromaDB
                collection.add(
                    documents=[chunk],
                    ids=[query_hash],
                    metadatas=[{
                        "unidad": collection_key,
                        "source": os.path.basename(pdf_path),
                        **metadata
                    }]
                )
                total_chunks += 1
        
        doc.close()
        print(f"✅ {pdf_path}: {total_chunks} chunks indexados en {collection_key}")
        return total_chunks
    
    def _split_text(self, text: str, max_chars: int = 500) -> list:
        """Divide el texto en chunks semánticos."""
        # Dividir por oraciones y agrupar
        sentences = [s.strip() for s in text.replace("\n", " ").split(".") if s.strip()]
        chunks = []
        current_chunk = []
        current_length = 0
        
        for sentence in sentences:
            if current_length + len(sentence) > max_chars and current_chunk:
                chunks.append(". ".join(current_chunk) + ".")
                current_chunk = []
                current_length = 0
            current_chunk.append(sentence)
            current_length += len(sentence) + 1
        
        if current_chunk:
            chunks.append(". ".join(current_chunk) + ".")
        
        return chunks
    
    def _derive_metadata(self, text: str, keywords: list) -> dict:
        """Derive metadata from text content based on keywords."""
        metadata = {}
        
        # Detectar patrón/únidad basándose en keywords
        for keyword in keywords:
            if keyword in text:
                # Extraer valores basándose en patrones simples
                pass
        
        # Siempre incluir que es un chunk de texto
        metadata["texto_largo"] = len(text) > 200
        
        return metadata
    
    def ingest_directory(self, pdf_dir: str):
        """Ingesta todos los PDFs de un directorio."""
        pdf_path = Path(pdf_dir)
        
        if not pdf_path.exists():
            print(f"❌ Directorio no encontrado: {pdf_dir}")
            return
        
        total = 0
        for pdf_file in sorted(pdf_path.glob("*.pdf")):
            # Determinar qué colección basándose en keywords del nombre o contenido
            filename = pdf_file.name.lower()
            
            # Asignación simple basada en el nombre del archivo
            if any(kw in filename for kw in ["analisis", "u1", "caso", "grasp", "estados"]):
                collection_key = "u1_analisis"
            elif any(kw in filename for kw in ["patrones", "gof", "state", "strategy", "singleton"]):
                collection_key = "u2_patrones_gof"
            else:
                collection_key = "u3_arquitectura"
            
            count = self.ingest_pdf(str(pdf_file), collection_key)
            total += count
        
        print(f"\n📊 Total chunks indexados: {total}")
        return total

if __name__ == "__main__":
    import sys
    
    pdf_dir = sys.argv[1] if len(sys.argv) > 1 else "./data/raw_pdfs"
    
    print(f"🚀 Iniciando ingesta RAG desde: {pdf_dir}")
    print(f"📁 Colecciones objetivo: {list(RAG_COLLECTIONS.keys())}")
    print()
    
    ingestor = RGMIngestor()
    total = ingestor.ingest_directory(pdf_dir)
    
    print(f"\n✅ Ingesta completada: {total} chunks totales indexados")