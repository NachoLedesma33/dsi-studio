/* DsiCanvas.tsx - Canvas interactivo con React Flow + ELKjs
   Fase 2: Motor de Diagramación Interactivo
   Features:
   - Custom nodes con estética Sparx EA
   - Layout automático con ELKjs
   - Modo Cátedra EA vs Modo Dark
   - Toolbar de selección de diagramas
*/

import React, { useState, useRef, useEffect } from "react";
import { ReactFlowNode, ReactFlowEdge, addEdge, onConnect } from "@xyflow/react";
import { useElkLayout } from "./elkLayout";
import { DsiCanvasToolbar } from "../toolbar";
import { useCanvasStore } from "@/lib/canvasStore";

// Nodos customizados con estética Sparx EA
const BoundaryNode = ({ data }) => (
  <div
    style={{
      width: "120px",
      height: "60px",
      backgroundColor: "#FFFFCC",
      border: "2px solid #990033",
      color: "#000",
      fontFamily: "Arial, sans-serif",
      fontSize: "9pt",
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      position: "relative",
      userSelect: "none",
    }}
  >
    <span style={{ textDecoration: "underline" }}>{data.label}</span>
  </div>
);

const ControlNode = ({ data }) => (
  <div
    style={{
      width: "120px",
      height: "60px",
      backgroundColor: "#FFFFCC",
      border: "2px solid #990033",
      color: "#000",
      fontFamily: "Arial, sans-serif",
      fontSize: "9pt",
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      position: "relative",
      userSelect: "none",
    }}
  >
    <span>▼</span>{data.label}
  </div>
);

const EntityNode = ({ data }) => (
  <div
    style={{
      width: "120px",
      height: "60px",
      backgroundColor: "#FFFFCC",
      border: "2px solid #990033",
      color: "#000",
      fontFamily: "Arial, sans-serif",
      fontSize: "9pt",
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      position: "relative",
      userSelect: "none",
    }}
  >
    <span>◼</span>{data.label}
  </div>
);

const ComponentNode = ({ data }) => (
  <div
    style={{
      width: "140px",
      height: "60px",
      backgroundColor: "#FFFFCC",
      border: "2px solid #990033",
      color: "#000",
      fontFamily: "Arial, sans-serif",
      fontSize: "9pt",
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      position: "relative",
      userSelect: "none",
      borderRadius: "4px",
    }}
  >
    <span style={{ position: "absolute", top: "2", right: "2", background: "#990033", color: "#fff", width: "12", height: "12", fontSize: "6", borderRadius: "50%" }}>📦</span>{data.label}
  </div>
);

const Node3DContainer = ({ data }) => (
  <div
    style={{
      width: "130px",
      height: "70px",
      background: "linear-gradient(135deg, #FFFFCC 0%, #FFE8B0 100%)",
      border: "2px solid #990033",
      color: "#000",
      fontFamily: "Arial, sans-serif",
      fontSize: "9pt",
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      position: "relative",
      userSelect: "none",
      boxShadow: "2px 2px 0 #990033",
    }}
  >
    <span>{data.label}</span>
  </div>
);

// El componente principal del canvas
export const DsiCanvas = () => {
  const [elements, setElements] = useState<ReactFlowNode[] | ReactFlowEdge[]>([]);
  const [selectedMode, setSelectedMode] = useState<"ea" | "dark">("ea");
  const [diagramType, setDiagramType] = useState<string>("analysis");

  // Toolbar actions
  const handleChangeMode = (mode: "ea" | "dark") => {
    setSelectedMode(mode);
  };

  const handleDiagramChange = (type: string) => {
    setDiagramType(type);
    // Load mock data based on type
    loadMockDiagram(type);
  };

  // Layout con ELKjs cuando hay cambios
  useEffect(() => {
    const layoutRef = useRef<HTMLElement>(document.getElementById("flow-root"));
    if (layoutRef.current) {
      useElkLayout(layoutRef.current);
    }
  }, [elements]);

  return (
    <div style={{ height: "100%", width: "100%" }}>
      {/* Toolbar */}
      <DsiCanvasToolbar 
        mode={selectedMode} 
        onModeChange={handleChangeMode} 
        diagramType={diagramType} 
        onDiagramChange={handleDiagramChange} 
      />
      
      {/* Canvas React Flow */}
      <div style={{ height: "calc(100vh - 160px)", width: "100%" }}>
        <ReactFlow
          ref={useRef<any>(null)}
          elements={elements}
          onElementsChange={setElements}
          onConnect={onConnect}
          pan={{ x: 0, y: 0 }}
          zoom={1}
          defaultMesh={({ x1, y1, x2, y2 }) => [
            { x: x1, y: y1 },
            { x: x2, y: y2 },
          ]}
          grid={[{ x: 20, y: 20 }]}
          style={{ height: "100%", width: "100%" }}
        >
          {/* Nodos según el tipo de diagrama */}
          {diagramType === "analysis" && elements.filter((el) => el.type === "node").map((node) => {
            const type = node.data?.stereotype;
            switch (type) {
              case "boundary":
                return <BoundaryNode key={node.id} data={node.data} />;
              case "control":
                return <ControlNode key={node.id} data={node.data} />;
              case "entity":
                return <EntityNode key={node.id} data={node.data} />;
              default:
                return <BoundaryNode key={node.id} data={node.data} />;
            }
          })}

          {diagramType === "deployment" && elements.filter((el) => el.type === "node").map((node) => {
            const type = node.data?.stereotype;
            if (type === "device") {
              return <Node3DContainer key={node.id} data={node.data} />;
            }
            if (type === "component_box") {
              return <ComponentNode key={node.id} data={node.data} />;
            }
            return <BoundaryNode key={node.id} data={node.data} />;
          })}

          {/* Aristas */}
          {elements.filter((el) => el.type === "edge").map((edge) => (
            <ReactFlowEdge key={edge.id} ...edge />
          ))}
        </ReactFlow>
      </div>
    </div>
  );
};