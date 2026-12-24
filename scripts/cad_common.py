#!/usr/bin/env python3
"""
Gemeinsame CAD-Hilfsfunktionen für DIN EN ISO 5457 Zeichnungsrahmen,
DIN EN ISO 7200 Schriftfeld, Layer-Standards und saubere Vektor-Symbole (ezdxf).
Alle Farben sind für hochkontrastigen Weißpapier-PDF-Plot optimiert (kein blasses Gelb!).
"""

import ezdxf
from ezdxf.enums import TextEntityAlignment

# Standard-Blattgrößen [mm] (Querformat)
SHEETS = {
    "A1": (841.0, 594.0),
    "A2": (594.0, 420.0),
    "A3": (420.0, 297.0),
}


def setup_doc(sheet: str = "A1"):
    """Erstellt ein metrisches R2018-DXF-Dokument mit standardisierten Layern und Linientypen."""
    doc = ezdxf.new("R2018", setup=True)
    doc.units = ezdxf.units.MM
    # Linientyp-Skalierung für saubere Darstellung in mm-Blattkoordinaten
    doc.header["$LTSCALE"] = 1.0
    doc.header["$INSUNITS"] = 4  # Millimeter
    doc.header["$MEASUREMENT"] = 1  # Metrisch

    # Zusätzliche Linientypen sicherstellen
    for lt_name, desc, pat in [
        ("ISO_DASH", "Strichlinie __ __", [8.0, 5.0, -3.0]),
        ("ISO_DASHDOT", "Strichpunkt ___ . ___", [14.0, 8.0, -2.5, 1.0, -2.5]),
        ("ISO_DOT", "Punktlinie . . .", [3.0, 0.5, -2.5]),
        ("ISO_CENTER", "Mittellinie ____ _ ____", [20.0, 12.0, -2.5, 3.0, -2.5]),
    ]:
        if lt_name not in doc.linetypes:
            doc.linetypes.add(lt_name, pattern=pat, description=desc)

    # Textstile (saubere skalierbare Schriftart)
    if "ISO_TEXT" not in doc.styles:
        doc.styles.add("ISO_TEXT", font="Arial.ttf")
    if "ISO_BOLD" not in doc.styles:
        doc.styles.add("ISO_BOLD", font="Arialbd.ttf")

    # Layer-Definitionen: (Name, true_color_rgb, aci_fallback, lineweight_100mm, linetype)
    layers = [
        ("FRAME",        (20, 20, 20),    7, 50, "CONTINUOUS"),
        ("FRAME_THIN",   (60, 60, 60),    8, 20, "CONTINUOUS"),
        ("TITLEBLOCK",   (15, 15, 15),    7, 35, "CONTINUOUS"),
        ("TEXT_MAIN",    (15, 15, 15),    7, 25, "CONTINUOUS"),
        ("TEXT_SUB",     (55, 55, 55),    8, 18, "CONTINUOUS"),
        ("GAS_HD",       (180, 83, 9),   30, 60, "CONTINUOUS"),   # Dunkelorange-Braun (60 bar Gas)
        ("GAS_MD",       (146, 64, 14),  32, 55, "CONTINUOUS"),   # Warmes Ocker/Braun (30 bar Gas)
        ("GAS_VENT",     (71, 85, 105),   9, 30, "ISO_DASH"),     # Schiefergrau gestrichelt (Entspannung/SBV)
        ("WW_VL",        (200, 25, 25),   1, 45, "CONTINUOUS"),   # Kräftiges Rot (WW Vorlauf 90 °C)
        ("WW_RL",        (20, 95, 195),   5, 45, "CONTINUOUS"),   # Kräftiges Blau (WW Rücklauf 70 °C)
        ("WW_VENT",      (120, 50, 140),  6, 25, "ISO_DASH"),     # Violett gestrichelt (W-SAV Entgasung)
        ("EQUIP",        (12, 74, 110),   4, 40, "CONTINUOUS"),   # Dunkelpetrol (Apparate)
        ("VALVES",       (20, 35, 95),    5, 35, "CONTINUOUS"),   # Marineblau (Armaturen)
        ("SAFETY",       (185, 28, 28),   1, 40, "CONTINUOUS"),   # Sicherheitsrot (SAV, SBV, W-SAV)
        ("INSTR",        (15, 118, 110),  3, 22, "CONTINUOUS"),   # Dunkeltürkis (EMSR)
        ("SIGNAL",       (15, 118, 110),  3, 18, "ISO_DASH"),     # EMSR Wirklinie gestrichelt
        ("IMPULSE",      (90, 90, 90),    8, 18, "ISO_DOT"),      # Impulsleitung gepunktet
        ("SKID_STEEL",   (70, 80, 95),    8, 35, "CONTINUOUS"),   # Stahlbau Skid
        ("SKID_BORDER",  (30, 64, 175),   5, 30, "ISO_DASHDOT"),  # Skid-Grenze / Liefergrenze
        ("CIVIL",        (110, 105, 95),  9, 25, "CONTINUOUS"),   # Fundament
        ("DIM",          (25, 25, 25),    7, 18, "CONTINUOUS"),   # Bemaßung
        ("ATEX_Z1",      (190, 18, 60),   1, 30, "ISO_DASHDOT"),  # ATEX Zone 1
        ("ATEX_Z2",      (180, 83, 9),   30, 25, "ISO_DASH"),     # ATEX Zone 2
        ("MAINT_ZONE",   (22, 130, 60),   3, 20, "ISO_DASH"),     # Wartungs- & Ziehbereiche
        ("WELD",         (180, 20, 20),   1, 25, "CONTINUOUS"),   # Schweißnahtmarker Iso
        ("CENTERLINE",   (100, 100, 100), 8, 15, "ISO_CENTER"),   # Mittellinien
    ]
    for name, rgb, aci, lw, lt in layers:
        if name in doc.layers:
            lyr = doc.layers.get(name)
        else:
            lyr = doc.layers.add(name)
        lyr.color = aci
        lyr.rgb = rgb
        lyr.dxf.lineweight = lw
        lyr.dxf.linetype = lt

    return doc


def add_text(msp, text: str, x: float, y: float, height: float = 3.0, layer: str = "TEXT_MAIN",
             align: TextEntityAlignment = TextEntityAlignment.LEFT, bold: bool = False, rotation: float = 0.0):
    style = "ISO_BOLD" if bold else "ISO_TEXT"
    t = msp.add_text(text, dxfattribs={"height": height, "layer": layer, "style": style, "rotation": rotation})
    t.set_placement((x, y), align=align)
    return t


def add_rect(msp, x0: float, y0: float, x1: float, y1: float, layer: str = "FRAME"):
    return msp.add_lwpolyline([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], dxfattribs={"layer": layer})


def draw_iso5457_frame_and_titleblock(
    msp,
    sheet: str,
    doc_no: str,
    title_de: str,
    subtitle_de: str,
    doc_type: str,
    scale_str: str,
    sheet_str: str = "1 / 1",
    norm_ref: str = "DIN EN ISO 5457 / 7200",
    rev: str = "Rev. 0",
    date_str: str = "2026-12-24",
):
    """
    Zeichnet normgerechten Zeichnungsrahmen nach DIN EN ISO 5457:2017-10
    (20 mm Heftrand links, 10 mm übrige Ränder, Suchfeld-Koordinaten, Zentriermarken)
    sowie vollständiges Schriftfeld nach DIN EN ISO 7200:2004-05 (180 x 54 mm unten rechts).
    """
    W, H = SHEETS[sheet]
    # Äußere Blattkante (dünn)
    add_rect(msp, 0, 0, W, H, "FRAME_THIN")

    # Innerer Zeichenfeldrahmen (20 mm links, 10 mm rechts/oben/unten)
    ix0, iy0, ix1, iy1 = 20.0, 10.0, W - 10.0, H - 10.0
    # Koordinaten-Randstreifen (5 mm außerhalb des Zeichenfeldes -> 15..20 links, W-10..W-5 rechts etc.)
    add_rect(msp, ix0 - 5.0, iy0 - 5.0, ix1 + 5.0, iy1 + 5.0, "FRAME_THIN")
    add_rect(msp, ix0, iy0, ix1, iy1, "FRAME")

    # Suchfeld-Unterteilung (Zonen: Spalten 1..N horizontal, Zeilen A..M vertikal)
    n_cols = 12 if sheet == "A1" else 8
    n_rows = 8 if sheet == "A1" else 6
    col_w = (ix1 - ix0) / n_cols
    row_h = (iy1 - iy0) / n_rows

    for i in range(n_cols):
        cx = ix0 + i * col_w
        if i > 0:
            msp.add_line((cx, iy0 - 5.0), (cx, iy0), dxfattribs={"layer": "FRAME_THIN"})
            msp.add_line((cx, iy1), (cx, iy1 + 5.0), dxfattribs={"layer": "FRAME_THIN"})
        add_text(msp, str(i + 1), cx + col_w / 2.0, iy0 - 2.5, 2.4, "TEXT_SUB", TextEntityAlignment.MIDDLE_CENTER)
        add_text(msp, str(i + 1), cx + col_w / 2.0, iy1 + 2.5, 2.4, "TEXT_SUB", TextEntityAlignment.MIDDLE_CENTER)

    row_labels = "ABCDEFGHJKLM"
    for j in range(n_rows):
        ry = iy1 - j * row_h
        if j > 0:
            msp.add_line((ix0 - 5.0, ry), (ix0, ry), dxfattribs={"layer": "FRAME_THIN"})
            msp.add_line((ix1, ry), (ix1 + 5.0, ry), dxfattribs={"layer": "FRAME_THIN"})
        lbl = row_labels[j]
        add_text(msp, lbl, ix0 - 2.5, ry - row_h / 2.0, 2.4, "TEXT_SUB", TextEntityAlignment.MIDDLE_CENTER)
        add_text(msp, lbl, ix1 + 2.5, ry - row_h / 2.0, 2.4, "TEXT_SUB", TextEntityAlignment.MIDDLE_CENTER)

    # Zentriermarken (DIN EN ISO 5457)
    mx, my = W / 2.0, H / 2.0
    msp.add_line((mx, 0), (mx, iy0 + 5.0), dxfattribs={"layer": "FRAME"})
    msp.add_line((mx, H), (mx, iy1 - 5.0), dxfattribs={"layer": "FRAME"})
    msp.add_line((0, my), (ix0 + 5.0, my), dxfattribs={"layer": "FRAME"})
    msp.add_line((W, my), (ix1 - 5.0, my), dxfattribs={"layer": "FRAME"})

    # -----------------------------------------------------------------------
    # Schriftfeld nach DIN EN ISO 7200:2004-05 (180 mm breit x 54 mm hoch, unten rechts)
    # -----------------------------------------------------------------------
    tb_w, tb_h = 180.0, 54.0
    tx0, ty0 = ix1 - tb_w, iy0
    tx1, ty1 = ix1, iy0 + tb_h

    add_rect(msp, tx0, ty0, tx1, ty1, "TITLEBLOCK")

    # Horizontale Unterteilungen im Schriftfeld (von unten: 0, 12, 24, 38, 54)
    for dy in [12.0, 24.0, 38.0]:
        msp.add_line((tx0, ty0 + dy), (tx1, ty0 + dy), dxfattribs={"layer": "TITLEBLOCK"})

    # Vertikale Unterteilungen
    # Reihe 4 (oben, y=38..54): Projekt (0..120) | Dokumentstatus / Phase (120..180)
    msp.add_line((tx0 + 120.0, ty0 + 38.0), (tx0 + 120.0, ty1), dxfattribs={"layer": "TITLEBLOCK"})
    # Reihe 3 (y=24..38): Titel & Untertitel (0..120) | Maßstab (120..150) | Blatt (150..180)
    msp.add_line((tx0 + 120.0, ty0 + 24.0), (tx0 + 120.0, ty0 + 38.0), dxfattribs={"layer": "TITLEBLOCK"})
    msp.add_line((tx0 + 150.0, ty0 + 24.0), (tx0 + 150.0, ty0 + 38.0), dxfattribs={"layer": "TITLEBLOCK"})
    # Reihe 2 (y=12..24): Dokumentnummer (0..75) | Dokumentart (75..135) | Revision (135..157) | Datum (157..180)
    msp.add_line((tx0 + 75.0, ty0 + 12.0), (tx0 + 75.0, ty0 + 24.0), dxfattribs={"layer": "TITLEBLOCK"})
    msp.add_line((tx0 + 135.0, ty0 + 12.0), (tx0 + 135.0, ty0 + 24.0), dxfattribs={"layer": "TITLEBLOCK"})
    msp.add_line((tx0 + 157.0, ty0 + 12.0), (tx0 + 157.0, ty0 + 24.0), dxfattribs={"layer": "TITLEBLOCK"})
    # Reihe 1 (unten, y=0..12): Erstellt (0..45) | Geprüft (45..90) | Freigegeben (90..130) | Normbezug (130..180)
    msp.add_line((tx0 + 45.0, ty0), (tx0 + 45.0, ty0 + 12.0), dxfattribs={"layer": "TITLEBLOCK"})
    msp.add_line((tx0 + 90.0, ty0), (tx0 + 90.0, ty0 + 12.0), dxfattribs={"layer": "TITLEBLOCK"})
    msp.add_line((tx0 + 130.0, ty0), (tx0 + 130.0, ty0 + 12.0), dxfattribs={"layer": "TITLEBLOCK"})

    # Feldbezeichner (klein, oben links je Feld) & Feldwerte (ISO 7200)
    def tb_field(x, y, w, h, lbl, val, val_size=3.0, bold=False, sub_val=None):
        add_text(msp, lbl, x + 1.5, y + h - 2.3, 1.6, "TEXT_SUB")
        if sub_val:
            add_text(msp, val, x + 2.0, y + h - 6.8, val_size, "TEXT_MAIN", bold=bold)
            add_text(msp, sub_val, x + 2.0, y + 2.0, 2.1, "TEXT_SUB")
        else:
            add_text(msp, val, x + 2.0, y + 2.8, val_size, "TEXT_MAIN", bold=bold)

    tb_field(tx0, ty0 + 38.0, 120.0, 16.0, "PROJEKT / STANDORT (ISO 7200)",
             "GDRA Rinchnach (Skidbauweise)", 3.4, True,
             "94269 Rinchnach (Bayerischer Wald) | Erdgas H, 40-60 -> 30 bar(ü), 2x100%")
    tb_field(tx0 + 120.0, ty0 + 38.0, 60.0, 16.0, "PLANUNGSPHASE / STATUS",
             "Basic Engineering", 2.8, True, "Angebotsgrundlage")

    tb_field(tx0, ty0 + 24.0, 120.0, 14.0, "BENENNUNG / TITEL",
             title_de, 3.2, True, subtitle_de)
    tb_field(tx0 + 120.0, ty0 + 24.0, 30.0, 14.0, "MASSSTAB", scale_str, 2.8, True)
    tb_field(tx0 + 150.0, ty0 + 24.0, 30.0, 14.0, "BLATT", sheet_str, 2.8, True)

    tb_field(tx0, ty0 + 12.0, 75.0, 12.0, "DOKUMENTNUMMER", doc_no, 2.8, True)
    tb_field(tx0 + 75.0, ty0 + 12.0, 60.0, 12.0, "DOKUMENTART", doc_type, 2.5, False)
    tb_field(tx0 + 135.0, ty0 + 12.0, 22.0, 12.0, "INDEX", rev, 2.6, True)
    tb_field(tx0 + 157.0, ty0 + 12.0, 23.0, 12.0, "DATUM", date_str, 2.2, False)

    tb_field(tx0, ty0, 45.0, 12.0, "ERSTELLT", "Basic Eng. Team", 2.2)
    tb_field(tx0 + 45.0, ty0, 45.0, 12.0, "GEPRÜFT", "Projektingenieur", 2.2)
    tb_field(tx0 + 90.0, ty0, 40.0, 12.0, "FREIGEGEBEN", "Zur Anfrage", 2.2)
    tb_field(tx0 + 130.0, ty0, 50.0, 12.0, "NORMBEZUG / FORMAT", f"{norm_ref} ({sheet})", 2.0)

    return (ix0, iy0, ix1, iy1, tx0, ty1)
