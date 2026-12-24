#!/usr/bin/env python3
"""Rendert Projekt-PDFs als PNG-Vorschauen in $TMPDIR für visuelle Qualitätsprüfung."""
import os
import sys
from pathlib import Path
import fitz  # PyMuPDF

OUT_DIR = Path(os.environ.get("TMPDIR", r"C:\Users\dfasd\AppData\Local\Temp")) / "gdra_qa_renders"
OUT_DIR.mkdir(parents=True, exist_ok=True)

for arg in sys.argv[1:]:
    p = Path(arg)
    doc = fitz.open(p)
    for i, page in enumerate(doc):
        # Zielbreite ~1800 px -> optimale Balance aus Schärfe und Vision-Geschwindigkeit
        zoom = 1800.0 / max(page.rect.width, 1.0)
        mat = fitz.Matrix(zoom, zoom)
        pix = page.get_pixmap(matrix=mat, alpha=False)
        out = OUT_DIR / f"{p.stem}_p{i+1}.png"
        pix.save(out)
        print(f"Rendered: {out} ({pix.width}x{pix.height}, {out.stat().st_size//1024} KB)")
    doc.close()
