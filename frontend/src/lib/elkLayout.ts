/* elkLayout.ts - Cálculo de layout híbrido con ELKjs
   Preserva nodos pinned y acomoda solo los nuevos
   Integración con React Flow para DSI Studio
*/

import { getElkLayout } from "elk-client";

// Tipos para el layout
export interface ElkNode {
  id: string;
  label: string;
  width: number;
  height: number;
  x: number;
  y: number;
  pinned: boolean;
  style?: {
    backgroundColor?: string;
    borderColor?: string;
  };
}

export interface ElkEdge {
  id: string;
  source: string;
  target: string;
  label?: string;
  type?: string;
}

/**
 * Ejecuta el layout ELKjs sobre el contenedor dado
 * - Nodos con pinned: true mantienen sus coordenadas
 * - Solo los nodos nuevos son posicionados por ELK
 */
export const useElkLayout = (container: HTMLElement) => {
  // Collect all flow elements from React Flow
  const elements = container.querySelectorAll("[data-element-id]");

  const elkNodes: ElkNode[] = [];
  const elkEdges: ElkEdge[] = [];

  // Parsear nodos
  elements.forEach((el) => {
    const id = el.getAttribute("data-element-id");
    if (!id) return;

    const style = el.getAttribute("data-style") || "";
    elkNodes.push({
      id,
      label: el.getAttribute("data-label") || "Node",
      width: parseInt(el.getAttribute("data-width") || "120", 10),
      height: parseInt(el.getAttribute("data-height") || "60", 10),
      pinned: el.getAttribute("data-pinned") === "true",
      style: {
        backgroundColor: el.getAttribute("data-bg") || "#FFFFCC",
        borderColor: el.getAttribute("data-border") || "#990033",
      },
    });
  });

  // Parsear aristas
  const edgeElements = container.querySelectorAll("[data-edge-id]");
  edgeElements.forEach((el) => {
    const id = el.getAttribute("data-edge-id");
    if (!id) return;
    elkEdges.push({
      id,
      source: el.getAttribute("data-source") || "",
      target: el.getAttribute("data-target") || "",
      label: el.getAttribute("data-label"),
      type: el.getAttribute("data-edge-type"),
    });
  });

  if (elkNodes.length === 0) return;

  // Configurar ELKjs
  const elkConfig = {
    nodes: elkNodes,
    edges: elkEdges,
    // Preservar coordenadas de nodos pinned
    preserveViewport: true,
    // Layout layered (recomendado para diagramas jerárquicos)
    hierarchical: {
      direction: "DOWN",
      nodeSpacing: 40,
      edgeRouting: "ORTHOGONAL",
    },
  };

  // Ejecutar layout
  getElkLayout(elkConfig).then((layout) => {
    const content = container.querySelector(".react-flow__viewport");
    if (!content) return;

    // Aplicar nuevas coordenadas solo a nodos no pinned
    layout.nodes.forEach((node) => {
      const element = document.getElementById(node.id);
      if (element && !element.getAttribute("data-pinned") === "true") {
        element.style.transform = `translate(${node.x}px, ${node.y}px)`;
        // Actualizar dimensiones si cambiaron
        element.setAttribute("data-width", `${node.width}`);
        element.setAttribute("data-height", `${node.height}`);
      }
    });

    // Actualizar posiciones de aristas
    layout.edges.forEach((edge) => {
      const edgeEl = document.getElementById(edge.id);
      if (edgeEl) {
        const pathString = `M ${edge.sourceX} ${edge.sourceY} L ${edge.targetX} ${edge.targetY}`;
        edgeEl.setAttribute("d", pathString);
      }
    });
  }).catch((err) => {
    console.error("Error en ELK layout:", err);
  });
};