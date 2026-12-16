"""Servicio de caché semántico determinístico con SQLite para DSI Studio.

Proporciona caché SHA-256 para evitar gastar cuota diaria de API ante
consultas repetidas idénticas (mismo enunciado + mismo contexto RGM + 
mismo diagrama actual + misma instrucción).
"""

import sqlite3
import hashlib
import json
from typing import Optional, Any, Dict, List
from datetime import datetime
import os


class LlmCacheService:
    """Servicio de caché LLM con hash SHA-256 determinístico."""

    def __init__(self, db_path: str = "./data/sqlite/app.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self) -> None:
        """Inicializa la tabla de caché si no existe."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS LlmCache (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                query_hash TEXT NOT NULL UNIQUE,
                response_json TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                access_count INTEGER DEFAULT 1,
                last_accessed DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
        conn.close()

    def _compute_hash(self, *args: Any) -> str:
        """Compute SHA-256 hash from combination of arguments."""
        # Normalizar todos los argumentos a string y concatenar
        combined = "|".join(str(arg) for arg in args)
        return hashlib.sha256(combined.encode('utf-8')).hexdigest()

    def get_cached_response(self, query_hash: str) -> Optional[Dict]:
        """Retrieve a cached response if it exists."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT response_json, access_count, last_accessed FROM LlmCache WHERE query_hash = ?",
            (query_hash,)
        )
        row = cursor.fetchone()
        conn.close()

        if row:
            response_json = json.loads(row[0])
            # Incrementar contador de acceso
            self._increment_access(query_hash)
            return response_json
        return None

    def _increment_access(self, query_hash: str) -> None:
        """Incrementar el contador de accesos a un caché."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE LlmCache 
            SET access_count = access_count + 1, last_accessed = CURRENT_TIMESTAMP
            WHERE query_hash = ?
        """, (query_hash,))
        conn.commit()
        conn.close()

    def store_response(self, query_hash: str, response: Any) -> None:
        """Almacenar una respuesta en el caché."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        # Serializar respuesta a JSON
        response_json = json.dumps(response, ensure_ascii=False, default=str)
        
        # Verificar si ya existe (por si se llama dos veces)
        existing = self.get_cached_response(query_hash)
        if existing:
            # Actualizar en lugar de insertar
            cursor.execute("""
                UPDATE LlmCache 
                SET response_json = ?, access_count = access_count + 1, last_accessed = CURRENT_TIMESTAMP
                WHERE query_hash = ?
            """, (response_json, query_hash))
        else:
            cursor.execute("""
                INSERT INTO LlmCache (query_hash, response_json) 
                VALUES (?, ?)
            """, (query_hash, response_json))
        
        conn.commit()
        conn.close()

    def exists(self, query_hash: str) -> bool:
        """Verificar si un hash ya está en caché."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT 1 FROM LlmCache WHERE query_hash = ? LIMIT 1",
            (query_hash,)
        )
        result = cursor.fetchone()
        conn.close()
        return result is not None


# Instancia global
cache_service: Optional[LlmCacheService] = None


def get_cache_service(db_path: str = "./data/sqlite/app.db") -> LlmCacheService:
    """Obtiene o crea el servicio de caché global."""
    global cache_service
    if cache_service is None:
        cache_service = LlmCacheService(db_path)
    return cache_service