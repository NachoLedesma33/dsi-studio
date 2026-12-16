#!/usr/bin/env python3
"""
Script de ingeniería inversa para extraer activos visuales Sparx EA de PDFs.
Utiliza PyMuPDF (fitz) para extraer SVGs y configuración de estilo.
"""

import os
import json
import fitz  # PyMuPDF
from pathlib import Path

# Configuración de colores Sparx EA
SPARX_COLORS = {
    "background_fill": "#FFFFCC",
    "foreground_border": "#990033",
    "default_font": "Arial",
    "default_font_size": 9,
    "line_width": 1,
}

def extract_svg_from_drawings(drawings):
    """Extrae y limpia SVGs de las drawings de PyMuPDF."""
    svgs = []
    for drawing in drawings:
        # Cada drawing tiene: type, color, fill, width, etc.
        svg_data = {
            "type": drawing.get("type"),
            "color": drawing.get("color"),
            "fill": drawing.get("fill"),
            "width": drawing.get("width"),
        }
        svgs.append(svg_data)
    return svgs

def extract_ea_assets(pdf_dir: str, output_dir: str):
    """Extrae todos los activos EA de los PDFs en el directorio dado."""
    pdf_path = Path(pdf_dir)
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    theme_data = {
        "colors": SPARX_COLORS,
        "symbols": [],
    }
    
    # Procesar cada PDF en el directorio
    for pdf_file in sorted(pdf_path.glob("*.pdf")):
        print(f"Procesando: {pdf_file.name}")
        doc = fitz.open(pdf_file)
        
        for page_num in range(doc.page_count):
            page = doc[page_num]
            drawings = page.get_drawings()
            
            if drawings:
                extracted = extract_svg_from_drawings(drawings)
                theme_data["symbols"].extend(extracted)
    
    # Guardar tema generado
    theme_file = output_path / "ea-theme.json"
    with open(theme_file, "w", encoding="utf-8") as f:
        json.dump(theme_data, f, indent=2, ensure_ascii=False)
    
    print(f"Tema guardado en: {theme_file}")
    print(f"Símbolos extraídos: {len(theme_data['symbols'])}")
    
    doc.close()

if __name__ == "__main__":
    import sys
    
    pdf_dir = sys.argv[1] if len(sys.argv) > 1 else "./data/raw_pdfs"
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "./frontend/public/ea-assets"
    
    extract_ea_assets(pdf_dir, output_dir)