"""Motor de validación metodológica DSI (Linter DSI).

Módulo de reglas determinísticas en backend que detecta errores conceptuales
de la cátedra UTN FRC antes y después de renderizar. Las reglas están definidas
como funciones puras independientes del LLM para poder testearlas con pytest en milisegundos.

Soporte de tres unidades:
- Unidad 1 (Análisis): validación de comunicación boundary↔entity, numeración en comunicación
- Unidad 2 (GoF): validación de patrones State/Strategy, verificación Singleton
- Unidad 3 (Arquitectura): validación de RNF/SPA trazabilidad, Multiple Service Per Host
"""

from typing import List, Dict, Any, Optional
from .openrouter_client import get_openrouter_client
from .cache_service import get_cache_service


# ============================================================
# REGLAS DE UNIDAD 1: ANÁLISIS
# ============================================================

def validate_u1_boundary_entity_isolation(nodes: List[Dict], edges: List[Dict]) -> List[Dict]:
    """
    Validación U1-ERR-01: Un nodo `boundary` no puede tener una arista directa hacia 
    o desde un nodo `entity` (debe mediar un `control`).
    
    Returns list of warnings/errors in format: [{"type": "err|warn", "message": "..."}]
    """
    warnings = []
    
    boundary_nodes = {n["id"] for n in nodes if n.get("stereotype") == "boundary"}
    entity_nodes = {n["id"] for n in nodes if n.get("stereotype") == "entity"}
    control_nodes = {n["id"] for n in nodes if n.get("stereotype") == "control"}
    
    # Construir mapa de conexiones directas
    direct_edges = []
    for edge in edges:
        if edge.get("source") in boundary_nodes and edge.get("target") in entity_nodes:
            direct_edges.append(("boundary", "entity"))
        if edge.get("source") in entity_nodes and edge.get("target") in boundary_nodes:
            direct_edges.append(("entity", "boundary"))
    
    if direct_edges:
        warnings.append({
            "type": "U1-ERR-01",
            "message": "Un nodo `boundary` no puede tener arista directa hacia `entity`. Debe mediar un nodo `control`."
        })
    
    # Validación U1-ERR-02: Un `actor` solo puede conectarse a nodos `boundary`
    actor_nodes = {n["id"] for n in nodes if n.get("stereotype") == "actor"}
    actor_edges = []
    for edge in edges:
        if edge.get("source") in actor_nodes or edge.get("target") in actor_nodes:
            actor_edges.append(edge)
    
    for edge in actor_edges:
        source_is_actor = edge.get("source") in actor_nodes
        target_is_actor = edge.get("target") in actor_nodes
        
        # Si el actor es source, target debe ser boundary
        if source_is_actor and edge.get("target") not in boundary_nodes:
            warnings.append({
                "type": "U1-ERR-02",
                "message": "Un nodo `actor` solo puede conectarse a nodos `boundary`."
            })
        # Si el actor es target, source debe ser boundary
        elif target_is_actor and edge.get("source") not in boundary_nodes:
            warnings.append({
                "type": "U1-ERR-02",
                "message": "Un nodo `actor` solo puede conectarse a nodos `boundary`."
            })
    
    return warnings


def validate_u1_communication_numeration(edges: List[Dict]) -> List[Dict]:
    """
    Validación U1-WARN-01: En diagramas de Comunicación, todo mensaje debe poseer 
    numeración jerárquica válida (`^\\d+(\\.\\d+)*$`).
    
    Returns list of warnings/errors.
    """
    warnings = []
    import re
    
    for edge in edges:
        label = edge.get("label", "")
        # Verificar si la etiqueta tiene numeración jerárquica
        if "<<>>" not in label and re.match(r'^\d+(\.\d+)*$', label):
            # Asumimos que es un mensaje de comunicación y validar numeración
            if not re.match(r'^\d+(\.\d+)*$', label):
                warnings.append({
                    "type": "U1-WARN-01",
                    "message": f"Mensaje en arista '{label}' debe tener numeración jerárquica válida (ej: 1, 1.1, 1.2)."
                })
    
    return warnings


# ============================================================
# REGLAS DE UNIDAD 2: PATRONES GoF
# ============================================================

def validate_u2_state_pattern(nodes: List[Dict], edges: List[Dict]) -> List[Dict]:
    """
    Validación U2-ERR-01: Si se declara el patrón State o Strategy, debe existir:
    - Al menos 1 clase `Contexto`
    - Al menos 1 `interface` o `abstract_class` con mismo nombre de método que el Contexto
    - Al menos 2 clases concretas con relación `realization`/`inheritance` al Contexto
    
    Returns list of warnings/errors.
    """
    warnings = []
    
    # Buscar nodos con stereotype state, strategy o context
    context_nodes = [n for n in nodes if n.get("stereotype") in ("contexto", "Context")]
    concrete_nodes = [n for n in nodes if n.get("stereotype") in ("clase", "Clase", "concrete")]
    interface_abstract_nodes = [n for n in nodes if n.get("stereotype") in ("interface", "abstract_class", "Interface", "Abstract")]
    
    # Contar clases con realization/inheritance
    realization_links = 0
    for edge in edges:
        edge_type = edge.get("edge_type", "")
        if edge_type in ("realization", "inheritance"):
            realization_links += 1
    
    # Validación: Si hay nodos de estado/strategy, deben cumplirse condiciones
    state_nodes = [n for n in nodes if n.get("stereotype") in ("state", "State", "initial_state", "final_state")]
    
    if state_nodes:
        if len(context_nodes) < 1:
            warnings.append({
                "type": "U2-ERR-01",
                "message": "Si se declara el patrón State, debe existir al menos 1 clase `Contexto`."
            })
        
        if len(interface_abstract_nodes) < 1:
            warnings.append({
                "type": "U2-ERR-01",
                "message": "Si se declara el patrón State, debe existir al menos 1 `interface` o `abstract_class` con mismo nombre de método que el `Contexto`."
            })
        
        if realization_links < 2:
            warnings.append({
                "type": "U2-ERR-01",
                "message": "Si se declara el patrón State, debe haber >= 2 clases concretas con relación `realization`/`inheritance` al Contexto."
            })
    
    return warnings


def validate_u2_singleton_access(nodes: List[Dict]) -> List[Dict]:
    """
    Validación U2-WARN-01: Verificar presencia de métodos de fabricación pura o acceso (`getInstancia()` en Singleton).
    
    Returns list of warnings.
    """
    warnings = []
    
    singleton_nodes = [n for n in nodes if n.get("stereotype") == "singleton"]
    
    for node in singleton_nodes:
        methods = node.get("methods", [])
        has_get_instancia = any("getInstancia()" in m or "+ getInstancia()" in m for m in methods)
        
        if not has_get_instancia:
            warnings.append({
                "type": "U2-WARN-01",
                "message": f"Clase `Singleton` '{node.get('label')}' debería tener método `getInstancia()` de acceso clásico."
            })
    
    return warnings


# ============================================================
# REGLAS DE UNIDAD 3: ARQUITECTURA
# ============================================================

def validate_u3_rnf_spa_trazabilidad(nodes: List[Dict], edges: List[Dict], 
                                     rnfs_marked_as_spa: List[str]) -> List[Dict]:
    """
    Validación U3-ERR-01: Todo RNF marcado como `SPA = Sí` en la tabla teórica 
    debe aparecer en el array `traced_rnfs` de al menos un nodo o arista del diagrama.
    
    Returns list of warnings/errors.
    """
    warnings = []
    
    # Collect all traced_rnfs from nodes and edges
    all_traced_rnfs = []
    for node in nodes:
        traced = node.get("traced_rnfs", [])
        all_traced_rnfs.extend(traced)
    
    for edge in edges:
        traced = edge.get("traced_rnfs", [])
        all_traced_rnfs.extend(traced)
    
    # Validar que cada RNF marcada como SPA aparezca en el diagrama
    for rnf in rnfs_marked_as_spa:
        if rnf not in all_traced_rnfs:
            warnings.append({
                "type": "U3-ERR-01",
                "message": f"RNF '{rnf}' marcada como SPA=Sí no aparece en el array `traced_rnfs` de ningún nodo o arista del diagrama."
            })
    
    return warnings


def validate_u3_multiple_service_per_host(nodes: List[Dict]) -> List[Dict]:
    """
    Validación U3-ERR-02: Si el enunciado especifica *Multiple Service Per Host*, 
    todos los microservicios (`executionEnvironment`) deben compartir el mismo `parent_id` 
    de tipo `device`.
    
    Returns list of warnings/errors.
    """
    warnings = []
    
    env_nodes = [n for n in nodes if n.get("stereotype") == "executionEnvironment"]
    
    if len(env_nodes) < 2:
        # No hay suficientes microservicios para validar
        return warnings
    
    # Obtener parent_id de cada microservicio
    parent_ids = set()
    for node in env_nodes:
        parent_id = node.get("parent_id")
        if parent_id:
            parent_ids.add(parent_id)
    
    # Verificar que todos compartan el mismo parent_id
    if len(parent_ids) > 1:
        warnings.append({
            "type": "U3-ERR-02",
            "message": "Si el enunciado especifica *Multiple Service Per Host*, todos los microservicios (`executionEnvironment`) deben compartir el mismo `parent_id` de tipo `device`."
        })
    
    return warnings


# ============================================================
# VALIDADOR PRINCIPAL
# ============================================================

def validate_project_diagram(nodes: List[Dict], edges: List[Dict], 
                            rnfs_spa: List[str] = None,
                            unit: str = "1") -> List[Dict]:
    """
    Validador principal que ejecuta las reglas correspondientes a la unidad especificada.
    
    Args:
        nodes: Lista de nodos del diagrama JSON
        edges: Lista de aristas del diagrama JSON
        rnfs_spa: Lista de RNFs marcadas como SPA=Sí (solo para Unidad 3)
        unit: Número de unidad (1, 2 o 3) para aplicar las reglas correspondientes
    
    Returns:
        Lista de warnings/errors detectados
    """
    warnings = []
    
    if unit == "1":
        # Reglas de Unidad 1
        warnings.extend(validate_u1_boundary_entity_isolation(nodes, edges))
        warnings.extend(validate_u1_communication_numeration(edges))
    
    elif unit == "2":
        # Reglas de Unidad 2
        warnings.extend(validate_u2_state_pattern(nodes, edges))
        warnings.extend(validate_u2_singleton_access(nodes))
    
    elif unit == "3":
        # Reglas de Unidad 3
        if rnfs_spa:
            warnings.extend(validate_u3_rnf_spa_trazabilidad(nodes, edges, rnfs_spa))
        warnings.extend(validate_u3_multiple_service_per_host(nodes))
    
    return warnings