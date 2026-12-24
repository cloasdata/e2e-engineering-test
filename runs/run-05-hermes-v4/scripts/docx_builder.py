#!/usr/bin/env python3
"""
Publikationsreife Word (.docx) Engine (auszuführen mit Hermes documents Python / python-docx).
Liest eine strukturierte JSON-Spezifikation eines Engineering-Berichts ein und erzeugt
ein sauber gestaltetes deutsches Word-Dokument (.docx) mit Deckblatt, laufender Kopf-/Fußzeile,
formatierten Tabellen (wiederholte Kopfzeilen, Zebra-Shading), Callout-Boxen & eingebetteten Bildern.
"""

import json
import sys
from pathlib import Path
import docx
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

NAVY_HEX = "1B365D"
SLATE_HEX = "334E68"
BLUE_HEX = "0369A1"
SUBHDR_HEX = "D9E2EC"
ZEBRA_HEX = "F8FAFC"
TOTAL_HEX = "E2E8F0"
CALLOUT_HEX = "F1F5F9"
NAVY_RGB = RGBColor(0x1B, 0x36, 0x5D)
BLUE_RGB = RGBColor(0x03, 0x69, 0xA1)
DARK_RGB = RGBColor(0x1E, 0x29, 0x3B)
MUTED_RGB = RGBColor(0x47, 0x55, 0x69)


def set_cell_shading(cell, fill_hex: str):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=60, bottom=60, left=90, right=90):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color="CBD5E1"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="{NAVY_HEX}"/>'
        f'<w:bottom w:val="single" w:sz="8" w:space="0" w:color="{NAVY_HEX}"/>'
        f'<w:left w:val="none"/>'
        f'<w:right w:val="none"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def add_page_number_field(run):
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls("w"))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def build_docx(spec_path: Path, out_docx: Path):
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    doc = docx.Document()

    # Seitenränder A4 (2,0 cm links/rechts, 2,2 cm oben/unten)
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.left_margin = Cm(2.0)
    sec.right_margin = Cm(1.8)
    sec.top_margin = Cm(2.2)
    sec.bottom_margin = Cm(2.0)
    sec.different_first_page_header_footer = True

    # Standardschrift Arial 9.5 pt
    normal = doc.styles["Normal"]
    normal.font.name = "Arial"
    normal.font.size = Pt(9.5)
    normal.font.color.rgb = DARK_RGB
    normal.paragraph_format.space_after = Pt(4)
    normal.paragraph_format.line_spacing = 1.15

    # Laufende Kopf- & Fußzeile (ab Seite 2)
    hdr = sec.header.paragraphs[0]
    hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r_h = hdr.add_run(f"GDRA Rinchnach — {spec['doc_type']}  |  {spec['doc_no']}  |  {spec.get('rev', 'Rev. 0')}")
    r_h.font.name = "Arial"
    r_h.font.size = Pt(8)
    r_h.font.color.rgb = MUTED_RGB

    ftr = sec.footer.paragraphs[0]
    ftr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r_f1 = ftr.add_run(f"Basic Engineering Angebotsgrundlage  |  Stand: {spec.get('date', '2026-12-24')}  |  Seite ")
    r_f1.font.name = "Arial"
    r_f1.font.size = Pt(8)
    r_f1.font.color.rgb = MUTED_RGB
    r_pg = ftr.add_run()
    r_pg.font.name = "Arial"
    r_pg.font.size = Pt(8)
    r_pg.font.bold = True
    r_pg.font.color.rgb = NAVY_RGB
    add_page_number_field(r_pg)

    # --- Deckblatt ---
    p_top = doc.add_paragraph()
    p_top.paragraph_format.space_before = Pt(18)
    r_k = p_top.add_run("BASIC ENGINEERING — ANGEBOTSGRUNDLAGE\nGASDRUCKREGELANLAGE (GDRA) RINCHNACH IN SKIDBAUWEISE")
    r_k.font.size = Pt(11)
    r_k.font.bold = True
    r_k.font.color.rgb = BLUE_RGB

    p_t = doc.add_paragraph()
    p_t.paragraph_format.space_before = Pt(10)
    r_t = p_t.add_run(spec["title"])
    r_t.font.size = Pt(22)
    r_t.font.bold = True
    r_t.font.color.rgb = NAVY_RGB

    p_s = doc.add_paragraph()
    p_s.paragraph_format.space_after = Pt(12)
    r_s = p_s.add_run(spec["subtitle"])
    r_s.font.size = Pt(11)
    r_s.font.italic = True
    r_s.font.color.rgb = MUTED_RGB

    if spec.get("cover_image") and Path(spec["cover_image"]).exists():
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.add_run().add_picture(spec["cover_image"], width=Cm(16.2))

    # Kurzfassung auf Deckblatt
    p_sum = doc.add_paragraph()
    p_sum.paragraph_format.space_before = Pt(8)
    p_sum.paragraph_format.space_after = Pt(12)
    r_sum = p_sum.add_run(spec["cover_summary"])
    r_sum.font.size = Pt(9.5)

    # Metadaten-Tabelle
    mt = doc.add_table(rows=len(spec["cover_meta"]), cols=2)
    mt.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(mt)
    for idx, (k, v) in enumerate(spec["cover_meta"]):
        c0, c1 = mt.rows[idx].cells
        c0.width = Cm(5.5)
        c1.width = Cm(11.7)
        set_cell_shading(c0, SUBHDR_HEX)
        if idx % 2 == 1:
            set_cell_shading(c1, ZEBRA_HEX)
        set_cell_margins(c0, 50, 50, 80, 80)
        set_cell_margins(c1, 50, 50, 80, 80)
        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_after = Pt(0)
        r0 = p0.add_run(k)
        r0.bold = True
        r0.font.size = Pt(9)
        r0.font.color.rgb = NAVY_RGB
        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_after = Pt(0)
        r1 = p1.add_run(v)
        r1.font.size = Pt(9)

    doc.add_page_break()

    # --- Inhaltselemente ---
    for item in spec["blocks"]:
        kind = item["type"]
        if kind == "h1":
            p = doc.add_heading(item["text"], level=1)
            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(5)
            for run in p.runs:
                run.font.name = "Arial"
                run.font.size = Pt(14)
                run.font.color.rgb = NAVY_RGB
        elif kind == "h2":
            p = doc.add_heading(item["text"], level=2)
            p.paragraph_format.space_before = Pt(9)
            p.paragraph_format.space_after = Pt(3)
            for run in p.runs:
                run.font.name = "Arial"
                run.font.size = Pt(11.5)
                run.font.color.rgb = BLUE_RGB
        elif kind == "p":
            p = doc.add_paragraph(item["text"])
            p.paragraph_format.space_after = Pt(4.5)
        elif kind == "callout":
            t = doc.add_table(rows=1, cols=1)
            t.alignment = WD_TABLE_ALIGNMENT.CENTER
            cell = t.rows[0].cells[0]
            cell.width = Cm(17.2)
            set_cell_shading(cell, CALLOUT_HEX)
            set_cell_margins(cell, 80, 80, 120, 100)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(item["text"])
            r.font.size = Pt(9)
            r.font.color.rgb = NAVY_RGB
            doc.add_paragraph().paragraph_format.space_after = Pt(2)
        elif kind == "bullets":
            for b in item["items"]:
                p = doc.add_paragraph(style="List Bullet")
                p.paragraph_format.space_after = Pt(2)
                if isinstance(b, list) and len(b) == 2:
                    r1 = p.add_run(b[0] + " ")
                    r1.bold = True
                    r2 = p.add_run(b[1])
                else:
                    p.add_run(str(b))
        elif kind == "table":
            headers = item["headers"]
            rows = item["rows"]
            tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
            tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
            set_table_borders(tbl)
            # Repeat header row across pages
            trPr = tbl.rows[0]._tr.get_or_add_trPr()
            trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
            for j, h in enumerate(headers):
                c = tbl.rows[0].cells[j]
                set_cell_shading(c, NAVY_HEX)
                set_cell_margins(c, 55, 55, 70, 70)
                c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                p = c.paragraphs[0]
                p.paragraph_format.space_after = Pt(0)
                r = p.add_run(str(h))
                r.bold = True
                r.font.size = Pt(8.5)
                r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            for i, rdata in enumerate(rows):
                is_tot = (i == len(rows) - 1 and item.get("total_last", False))
                bg = TOTAL_HEX if is_tot else (ZEBRA_HEX if i % 2 == 1 else None)
                for j, val in enumerate(rdata):
                    c = tbl.rows[i + 1].cells[j]
                    if bg:
                        set_cell_shading(c, bg)
                    set_cell_margins(c, 45, 45, 70, 70)
                    p = c.paragraphs[0]
                    p.paragraph_format.space_after = Pt(0)
                    r = p.add_run(str(val))
                    r.font.size = Pt(8.3)
                    if is_tot or j == 0:
                        r.bold = is_tot
            doc.add_paragraph().paragraph_format.space_after = Pt(3)
        elif kind == "image":
            img_p = Path(item["path"])
            if img_p.exists():
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_before = Pt(5)
                p.paragraph_format.space_after = Pt(2)
                p.add_run().add_picture(str(img_p), width=Cm(item.get("width_cm", 16.5)))
                if item.get("caption"):
                    pc = doc.add_paragraph()
                    pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    pc.paragraph_format.space_after = Pt(6)
                    rc = pc.add_run(item["caption"])
                    rc.italic = True
                    rc.font.size = Pt(8.2)
                    rc.font.color.rgb = MUTED_RGB
        elif kind == "pagebreak":
            doc.add_page_break()

    out_docx.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_docx))
    print(f"DOCX erstellt: {out_docx} ({out_docx.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    build_docx(Path(sys.argv[1]), Path(sys.argv[2]))
