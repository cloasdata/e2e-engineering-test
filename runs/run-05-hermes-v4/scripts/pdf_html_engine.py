#!/usr/bin/env python3
"""
Publikationsreife A4-PDF-Engine auf Basis von PyMuPDF Story (HTML5 + CSS3 -> Vektor-PDF).
Erzeugt automatisch:
  - Gestyltes Deckblatt (Seite 1 ohne Kopf-/Fußzeile)
  - Laufende Kopfzeile & Fußzeile ab Seite 2 (Dokumentnummer, Titel, Rev., Seite X von Y)
  - PDF-Metadaten (Title, Author, Subject, Creator)
  - Automatische PDF-Lesezeichen (Outline / TOC) für h1/h2
"""

from pathlib import Path
import pymupdf

COMMON_CSS = """
@page { size: A4; margin: 0; }
body {
    font-family: Arial, Helvetica, sans-serif;
    font-size: 9.4pt;
    line-height: 1.42;
    color: #1e293b;
}
h1 {
    font-size: 14.5pt;
    color: #1b365d;
    border-bottom: 1.8pt solid #1b365d;
    padding-bottom: 3pt;
    margin-top: 14pt;
    margin-bottom: 7pt;
    page-break-after: avoid;
}
h2 {
    font-size: 11.2pt;
    color: #0369a1;
    margin-top: 11pt;
    margin-bottom: 5pt;
    page-break-after: avoid;
}
h3 {
    font-size: 9.8pt;
    color: #334155;
    margin-top: 8pt;
    margin-bottom: 3pt;
    page-break-after: avoid;
}
p {
    margin-top: 0;
    margin-bottom: 6pt;
    text-align: left;
}
ul, ol {
    margin-top: 2pt;
    margin-bottom: 6pt;
    padding-left: 16pt;
}
li {
    margin-bottom: 2.5pt;
}
table {
    width: 100%;
    border-collapse: collapse;
    margin-top: 5pt;
    margin-bottom: 9pt;
    font-size: 8.3pt;
    line-height: 1.3;
}
th {
    background-color: #1b365d;
    color: #ffffff;
    font-weight: bold;
    text-align: left;
    padding: 4.5pt 5pt;
    border: 0.6pt solid #1b365d;
}
td {
    padding: 3.8pt 5pt;
    border: 0.5pt solid #cbd5e1;
    vertical-align: top;
}
tr:nth-child(even) td {
    background-color: #f8fafc;
}
tr.total-row td {
    background-color: #e2e8f0;
    font-weight: bold;
    border-top: 1.2pt solid #1b365d;
    border-bottom: 1.4pt solid #1b365d;
}
tr.warn-row td {
    background-color: #fef2f2;
}
tr.ok-row td {
    background-color: #f0fdf4;
}
.num {
    text-align: right;
    white-space: nowrap;
}
th.num {
    white-space: normal;
}
.ctr {
    text-align: center;
}
.callout {
    background-color: #f1f5f9;
    border-left: 3.5pt solid #1b365d;
    padding: 7pt 9pt;
    margin: 7pt 0 9pt 0;
    font-size: 8.8pt;
}
.callout-warn {
    background-color: #fef2f2;
    border-left: 3.5pt solid #dc2626;
    padding: 7pt 9pt;
    margin: 7pt 0 9pt 0;
    font-size: 8.8pt;
}
.callout-ok {
    background-color: #f0fdf4;
    border-left: 3.5pt solid #15803d;
    padding: 7pt 9pt;
    margin: 7pt 0 9pt 0;
    font-size: 8.8pt;
}
.formula {
    background-color: #f8fafc;
    border: 0.6pt solid #cbd5e1;
    padding: 5pt 8pt;
    margin: 5pt 0 7pt 0;
    font-family: "Courier New", Courier, monospace;
    font-size: 8.4pt;
    color: #0f172a;
}
.fig-box {
    text-align: center;
    margin: 8pt 0 10pt 0;
    page-break-inside: avoid;
}
.fig-box img {
    max-width: 100%;
    height: auto;
    border: 0.5pt solid #cbd5e1;
}
.fig-cap {
    font-size: 8.0pt;
    color: #475569;
    font-style: italic;
    margin-top: 3pt;
}
.kpi-table td {
    background-color: #f8fafc !important;
    border: 0.8pt solid #cbd5e1;
    padding: 6pt 7pt;
    text-align: center;
}
.kpi-val {
    font-size: 12.5pt;
    font-weight: bold;
    color: #1b365d;
}
.kpi-lbl {
    font-size: 7.5pt;
    color: #475569;
}
.badge-ok {
    color: #15803d;
    font-weight: bold;
}
.badge-warn {
    color: #dc2626;
    font-weight: bold;
}
"""


def build_pdf_from_html(
    out_pdf: Path,
    doc_no: str,
    title: str,
    subtitle: str,
    doc_type: str,
    cover_meta: list[tuple[str, str]],
    cover_summary: str,
    body_html: str,
    archive_dir: Path,
    cover_image: Path | None = None,
    rev: str = "Rev. 0",
    date_str: str = "2026-12-24",
):
    """Baut ein komplettes A4-Vektor-PDF mit professionellem Deckblatt & laufender Kopf-/Fußzeile."""
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    mediabox = pymupdf.paper_rect("a4")  # 595 x 842 pt

    # 1. Body-Seiten mit PyMuPDF Story fließen lassen
    # Ränder: links 48 pt (~17 mm), rechts 45 pt (~16 mm), oben 62 pt (Kopfzeile), unten 54 pt (Fußzeile)
    content_rect = pymupdf.Rect(48, 62, mediabox.width - 45, mediabox.height - 54)
    full_html = f"<html><head><meta charset='utf-8'></head><body>{body_html}</body></html>"

    # Story-Archiv für lokale Bilder (Projektwurzel + Unterordner)
    arch = pymupdf.Archive(str(archive_dir))
    story = pymupdf.Story(html=full_html, user_css=COMMON_CSS, archive=arch)

    body_buf = pymupdf.Document()
    writer_path = out_pdf.with_suffix(".tmp_body.pdf")
    writer = pymupdf.DocumentWriter(str(writer_path))

    toc_entries = []
    page_num = 1  # Seite 1 = Deckblatt, Body startet auf Seite 2!
    more = True
    while more:
        page_num += 1
        dev = writer.begin_page(mediabox)
        more, _ = story.place(content_rect)
        story.draw(dev)
        writer.end_page()
    writer.close()

    # 2. Finales PDF zusammensetzen: Deckblatt (Seite 1) + Body-Seiten (ab Seite 2)
    final_doc = pymupdf.open()

    # --- Deckblatt (Seite 1) direkt vektorbasiert zeichnen ---
    cover = final_doc.new_page(width=mediabox.width, height=mediabox.height)
    # Dunkelblauer Kopfbalken oben
    cover.draw_rect(pymupdf.Rect(0, 0, mediabox.width, 165), color=None, fill=(0.106, 0.212, 0.365))
    # Akzentstreifen Bernstein/Gold (DIN Gas-Farbe)
    cover.draw_rect(pymupdf.Rect(0, 165, mediabox.width, 173), color=None, fill=(0.851, 0.467, 0.024))
    # Linker schmaler Akzentstreifen
    cover.draw_rect(pymupdf.Rect(0, 173, 14, mediabox.height), color=None, fill=(0.106, 0.212, 0.365))

    cover.insert_text((48, 46), "BASIC ENGINEERING — ANGEBOTSGRUNDLAGE",
                      fontsize=10, fontname="hebo", color=(0.85, 0.90, 0.96))
    cover.insert_text((48, 66), "GASDRUCKREGELANLAGE (GDRA) RINCHNACH IN SKIDBAUWEISE",
                      fontsize=12.5, fontname="hebo", color=(1, 1, 1))
    cover.insert_textbox(pymupdf.Rect(48, 82, mediabox.width - 45, 138), title,
                         fontsize=20, fontname="hebo", color=(1, 1, 1))
    cover.insert_textbox(pymupdf.Rect(48, 132, mediabox.width - 45, 160), subtitle,
                         fontsize=10.5, fontname="helv", color=(0.88, 0.92, 0.98))

    # Optionales 3D-Deckbild (z. B. isometrische CAD-Ansicht!)
    y_cursor = 195
    if cover_image and cover_image.exists():
        img_rect = pymupdf.Rect(48, y_cursor, mediabox.width - 45, y_cursor + 250)
        cover.draw_rect(img_rect, color=(0.8, 0.84, 0.88), width=0.8)
        cover.insert_image(img_rect, filename=str(cover_image), keep_proportion=True)
        y_cursor += 264

    # Kurzbeschreibung / Executive Box auf Deckblatt
    sum_rect = pymupdf.Rect(48, y_cursor, mediabox.width - 45, y_cursor + 92)
    cover.draw_rect(sum_rect, color=(0.8, 0.84, 0.88), fill=(0.965, 0.975, 0.988), width=0.6)
    cover.draw_rect(pymupdf.Rect(48, y_cursor, 52, y_cursor + 92), color=None, fill=(0.106, 0.212, 0.365))
    cover.insert_textbox(pymupdf.Rect(60, y_cursor + 8, mediabox.width - 55, y_cursor + 88),
                         cover_summary, fontsize=9.2, fontname="helv", color=(0.12, 0.16, 0.23))
    y_cursor += 108

    # Dokument-Metadaten-Tabelle unten auf Deckblatt
    row_h = 22
    tbl_top = max(y_cursor, mediabox.height - 46 - len(cover_meta) * row_h)
    for idx, (k, v) in enumerate(cover_meta):
        ry0 = tbl_top + idx * row_h
        ry1 = ry0 + row_h
        bg = (0.95, 0.965, 0.98) if idx % 2 == 0 else (1, 1, 1)
        cover.draw_rect(pymupdf.Rect(48, ry0, 210, ry1), color=(0.8, 0.84, 0.88), fill=(0.90, 0.93, 0.96), width=0.5)
        cover.draw_rect(pymupdf.Rect(210, ry0, mediabox.width - 45, ry1), color=(0.8, 0.84, 0.88), fill=bg, width=0.5)
        cover.insert_text((55, ry0 + 14.5), k, fontsize=8.8, fontname="hebo", color=(0.106, 0.212, 0.365))
        cover.insert_text((218, ry0 + 14.5), v, fontsize=8.8, fontname="helv", color=(0.12, 0.16, 0.23))

    # --- Body-Seiten anfügen & Kopf-/Fußzeilen aufstempeln ---
    del writer
    body_doc = pymupdf.open(str(writer_path))
    final_doc.insert_pdf(body_doc)
    body_doc.close()
    del body_doc
    try:
        writer_path.unlink(missing_ok=True)
    except PermissionError:
        pass

    total_pages = len(final_doc)
    for p_idx in range(1, total_pages):
        pg = final_doc[p_idx]
        # Kopfzeile
        pg.draw_line((48, 44), (mediabox.width - 45, 44), color=(0.106, 0.212, 0.365), width=0.8)
        pg.insert_text((48, 37), f"GDRA Rinchnach — {doc_type}", fontsize=8.0, fontname="hebo", color=(0.106, 0.212, 0.365))
        pg.insert_text((mediabox.width - 175, 37), f"{doc_no}  |  {rev}", fontsize=8.0, fontname="helv", color=(0.35, 0.42, 0.50))
        # Fußzeile
        y_ft = mediabox.height - 34
        pg.draw_line((48, y_ft - 9), (mediabox.width - 45, y_ft - 9), color=(0.75, 0.80, 0.85), width=0.6)
        pg.insert_text((48, y_ft), f"Basic Engineering Angebotsgrundlage | Stand: {date_str}", fontsize=7.6, fontname="helv", color=(0.40, 0.46, 0.54))
        pg.insert_text((mediabox.width - 110, y_ft), f"Seite {p_idx + 1} von {total_pages}", fontsize=7.8, fontname="hebo", color=(0.106, 0.212, 0.365))

        # Automatische Lesezeichen aus h1-Überschriften (Fontgröße >= 13.5 pt)
        d = pg.get_text("dict")
        for b in d["blocks"]:
            if b["type"] != 0:
                continue
            for ln in b["lines"]:
                txt = "".join(s["text"] for s in ln["spans"]).strip()
                max_sz = max((s["size"] for s in ln["spans"]), default=0)
                if max_sz >= 13.5 and len(txt) > 3:
                    toc_entries.append([1, txt, p_idx + 1])

    if toc_entries:
        final_doc.set_toc(toc_entries)

    final_doc.set_metadata({
        "title": f"GDRA Rinchnach - {title}",
        "author": "Basic Engineering Team / Prozess- & Anlagenplanung",
        "subject": subtitle,
        "creator": "GDRA Rinchnach Basic Engineering Pipeline (PyMuPDF)",
    })
    final_doc.save(str(out_pdf), garbage=4, deflate=True)
    final_doc.close()
    print(f"PDF erstellt: {out_pdf} ({total_pages} Seiten, {out_pdf.stat().st_size // 1024} KB)")
