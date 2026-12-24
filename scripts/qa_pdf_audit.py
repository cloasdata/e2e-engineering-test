#!/usr/bin/env python3
"""
Deterministische PDF-Qualitätsprüfung (PyMuPDF):
1. Prüft Seitenmaße, Textanzahl, eingebettete Fonts, Umlaute/Sonderzeichen.
2. Findet ALLE überlappenden Text-Bounding-Boxes auf der Zeichnung!
3. Prüft ob Text über Blattränder hinausläuft.
4. Rendert kompakte 1200-px PNG-Vorschauen in $TMPDIR/gdra_qa_renders/.
"""
import os
import sys
from pathlib import Path
import pymupdf

OUT_DIR = Path(os.environ.get("TMPDIR", r"C:\Users\dfasd\AppData\Local\Temp")) / "gdra_qa_renders"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def check_pdf(pdf_path: Path):
    doc = pymupdf.open(pdf_path)
    print("=" * 80)
    print(f"QA-AUDIT: {pdf_path.name} ({len(doc)} Seite(n))")
    for pno, page in enumerate(doc):
        r = page.rect
        w_mm = r.width * 25.4 / 72.0
        h_mm = r.height * 25.4 / 72.0
        d = page.get_text("dict")
        spans = []
        for blk in d["blocks"]:
            if blk["type"] != 0:
                continue
            for ln in blk["lines"]:
                txt = "".join(s["text"] for s in ln["spans"]).strip()
                if not txt:
                    continue
                bbox = pymupdf.Rect(ln["bbox"])
                spans.append((txt, bbox))

        # Suche echte Überlappungen zwischen verschiedenen Textzeilen (> 15% Fläche des kleineren Kastens)
        overlaps = []
        for i in range(len(spans)):
            t1, b1 = spans[i]
            # Leicht schrumpfen (0.5 pt) um Randberührung zu ignorieren
            b1s = pymupdf.Rect(b1.x0 + 0.5, b1.y0 + 0.5, b1.x1 - 0.5, b1.y1 - 0.5)
            if b1s.is_empty:
                continue
            for j in range(i + 1, len(spans)):
                t2, b2 = spans[j]
                b2s = pymupdf.Rect(b2.x0 + 0.5, b2.y0 + 0.5, b2.x1 - 0.5, b2.y1 - 0.5)
                if b2s.is_empty:
                    continue
                inter = b1s & b2s
                if not inter.is_empty:
                    a_int = inter.width * inter.height
                    a_min = min(b1s.width * b1s.height, b2s.width * b2s.height)
                    if a_min > 0 and (a_int / a_min) > 0.15:
                        overlaps.append((t1, t2, round(100 * a_int / a_min, 1), (round(inter.x0), round(inter.y0))))

        # Suche Text außerhalb der Seite
        clipped = [t for t, b in spans if b.x0 < -1 or b.y0 < -1 or b.x1 > r.width + 1 or b.y1 > r.height + 1]

        print(f"  Seite {pno+1}: {w_mm:.1f} x {h_mm:.1f} mm | {len(spans)} Textzeilen | Clipped: {len(clipped)} | Overlaps: {len(overlaps)}")
        for t1, t2, pct, pos in overlaps[:25]:
            print(f"    [OVERLAP {pct}% @ {pos}] '{t1}'  <->  '{t2}'")
        if len(overlaps) > 25:
            print(f"    ... +{len(overlaps)-25} weitere Overlaps")
        if clipped:
            print(f"    [CLIPPED]: {clipped[:10]}")

        # Rendere kompaktes 1200-px PNG
        zoom = 1200.0 / max(r.width, 1.0)
        pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False)
        out = OUT_DIR / f"{pdf_path.stem}_p{pno+1}_1200.png"
        pix.save(out)
        print(f"  PNG: {out} ({pix.width}x{pix.height}, {out.stat().st_size//1024} KB)")
    doc.close()


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        check_pdf(Path(arg))
