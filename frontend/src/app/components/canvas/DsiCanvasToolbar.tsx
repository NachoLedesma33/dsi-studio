/* DsiCanvasToolbar.tsx - Barra de herramientas del canvas
   Permite cambiar entre modos y tipos de diagrama
*/

import React from "react";
import { Button } from "@/components/ui/button";
import { Toggle } from "@/components/ui/toggle";

export const DsiCanvasToolbar = ({
  mode,
  onModeChange,
  diagramType,
  onDiagramChange,
}) => {
  return (
    <div style={{ padding: "1rem 1.5rem", background: "#F0F0F0", borderBottom: "1px solid #ddd" }}>
      <Button variant="outline" onClick={() => onDiagramChange("analysis")}>
        Análisis (U1)
      </Button>
      <Button variant="outline" onClick={() => onDiagramChange("componentes")}>
        Componentes (U3)
      </Button>
      <Button variant="outline" onClick={() => onDiagramChange("despliegue")}>
        Despliegue (U3)
      </Button>

      <br />

      <span style={{ marginRight: "1rem", fontWeight: "500" }}>
        Modo: {/* Mode label */}
      </span>

      <Toggle
        label="Modo EA"
        checked={mode === "ea"}
        onChange={(checked) => onModeChange(checked ? "ea" : "dark")}
      />

      <Toggle
        label="Modo Dark"
        checked={mode === "dark"}
        onChange={(checked) => onModeChange(checked ? "dark" : "ea")}
      />
    </div>
  );
};