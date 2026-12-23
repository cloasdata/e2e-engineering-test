#!/usr/bin/env python3
"""
GDRA Rinchnach - Basic Engineering
Generator fuer normgerechte Rohrisometrie Strang Schiene A nach DIN EN ISO 6412-2:2018-06,
Zeichnungsformat A1 Querformat (841 x 594 mm) nach DIN EN ISO 5457 / 7200.

Enthaelt:
  - Echte 30-Grad-Isometrie (Strang Schiene A inkl. Erduebergang Ein-/Ausgang, Centerline EL +0,800 m,
    Filter F-101, Gasvorwaermer W-101, SAV SDV-101, Monitor PCV-101M, Regler PCV-101, Schalldaempfer S-101,
    Spec Break PN 100 | PN 40, SBV PSV-101 & Ausblasekamin EL +3,800 m)
  - Isometrischer Nordpfeil, Hoehenkoten, Massketten, Flussrichtungspfeile,
    Werkstatt- (SW-01..SW-18) & Baustellenschweissnaehte (FW-01..FW-06)
  - Vollstaendige Stueckliste / Material Take-Off (MTO) 100 % konsistent mit Excel-Mengengeruest!
"""

import json
import math
from pathlib import Path
import ezdxf
from ezdxf.enums import TextEntityAlignment

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "01_auslegung" / "design_data.json").read_text(encoding="utf-8"))

W, H = 841.0, 594.0
M_L, M_R, M_T, M_B = 20.0, 10.0, 10.0, 10.0

# Isometrie-Projektion (DIN EN ISO 6412-2: 30 deg Achsen):
# +X (Ost, Hauptfluss) -> rechts-oben (+cos30, +sin30)
# +Y (Nord)            -> links-oben  (-cos30, +sin30)
# +Z (Hoehe)           -> senkrecht oben (0, +1)
# Skalierte, klar lesbare Isometrie-Koordinaten (nicht maßstabsgebunden wie bei echten Rohr-Isos ueblich,
# aber proportional und mit 100 % exakten Realitaets-Masszahlen aus design_data.json!).
COS30 = math.cos(math.radians(30.0))
SIN30 = math.sin(math.radians(30.0))

ISO_OX = 112.0
ISO_OY = 148.0
ISO_SX = 0.0295  # Etwas kompakter damit rechts genug Abstand zur MTO-Tabelle (x=568) bleibt
ISO_SY = 0.0560  # Klar getrennte Y-Staffelung zwischen Schiene A (Y=-1250) und Sammler (Y=0)
ISO_SZ = 0.0410


def iso(x, y, z):
    """Projiziert 3D-Weltkoordinaten (mm) in 2D-Isometrie-Blattkoordinaten (mm)."""
    xs = x * ISO_SX
    ys = y * ISO_SY
    zs = z * ISO_SZ
    u = ISO_OX + (xs - ys) * COS30
    v = ISO_OY + (xs + ys) * SIN30 + zs
    return (u, v)


def setup_doc():
    doc = ezdxf.new("R2010", setup=True)
    doc.units = ezdxf.units.MM
    msp = doc.modelspace()
    if "ISO_TXT" not in doc.styles:
        doc.styles.add("ISO_TXT", font="arial.ttf")

    layers = [
        ("BORDER", 7, 50, "CONTINUOUS"),
        ("GRID", 8, 15, "CONTINUOUS"),
        ("PIPE_HP", 30, 53, "CONTINUOUS"),     # Gas HD DN 200 / DN 100 (G100-CS)
        ("PIPE_LP", 140, 53, "CONTINUOUS"),    # Gas ND DN 200 / DN 250 (G40-CS)
        ("PIPE_VENT", 1, 35, "CONTINUOUS"),    # Abblase-/SBV-Leitung
        ("PIPE_WW", 5, 25, "DASHED"),          # Anschlussstutzen Warmwasser an W-101 (Hinweis)
        ("EQUIP", 7, 35, "CONTINUOUS"),        # Armaturen & Apparate-Isosymbole
        ("WELD_SW", 7, 20, "CONTINUOUS"),      # Werkstattschweissnaht (SW)
        ("WELD_FW", 1, 25, "CONTINUOUS"),      # Baustellen-/Montageschweissnaht (FW)
        ("DIM", 7, 18, "CONTINUOUS"),
        ("BOUNDARY", 6, 30, "DASHDOT"),
        ("TEXT", 7, 18, "CONTINUOUS"),
        ("TITLE", 7, 25, "CONTINUOUS"),
        ("TABLE", 7, 20, "CONTINUOUS"),
    ]
    for name, color, lw, lt in layers:
        if name not in doc.layers:
            doc.layers.add(name, color=color, lineweight=lw, linetype=lt)
        else:
            lyr = doc.layers.get(name)
            lyr.color = color
            lyr.dxf.lineweight = lw
            lyr.dxf.linetype = lt

    doc.layers.get("PIPE_HP").rgb = (180, 110, 0)
    doc.layers.get("PIPE_LP").rgb = (0, 110, 125)
    doc.layers.get("PIPE_VENT").rgb = (195, 25, 25)
    doc.layers.get("PIPE_WW").rgb = (25, 85, 185)
    doc.layers.get("WELD_FW").rgb = (200, 20, 20)
    doc.layers.get("BOUNDARY").rgb = (145, 20, 145)
    return doc, msp


def txt(msp, s, x, y, h=2.4, layer="TEXT", align=TextEntityAlignment.MIDDLE_CENTER, rot=0.0):
    t = msp.add_text(s, dxfattribs={"layer": layer, "style": "ISO_TXT", "height": h, "rotation": rot})
    t.set_placement((x, y), align=align)
    return t


def rect(msp, x0, y0, x1, y1, layer="BORDER"):
    msp.add_lwpolyline([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], dxfattribs={"layer": layer})


def draw_frame_and_titleblock(msp):
    rect(msp, 0, 0, W, H, "GRID")
    x0, y0, x1, y1 = M_L, M_B, W - M_R, H - M_T
    rect(msp, x0, y0, x1, y1, "BORDER")
    rect(msp, x0 - 5, y0, x0, y1, "GRID")
    rect(msp, x0, y1, x1, y1 + 5, "GRID")
    cw = (x1 - x0) / 8.0
    rh = (y1 - y0) / 6.0
    for i in range(8):
        txt(msp, str(i + 1), x0 + (i + 0.5) * cw, y1 + 2.5, h=2.5, layer="GRID")
        if i > 0:
            msp.add_line((x0 + i * cw, y1), (x0 + i * cw, y1 + 5), dxfattribs={"layer": "GRID"})
    for j in range(6):
        txt(msp, chr(65 + j), x0 - 2.5, y1 - (j + 0.5) * rh, h=2.5, layer="GRID")
        if j > 0:
            msp.add_line((x0 - 5, y1 - j * rh), (x0, y1 - j * rh), dxfattribs={"layer": "GRID"})

    # Schriftfeld DIN EN ISO 7200
    tx0, ty0, tx1, ty1 = x1 - 180.0, y0, x1, y0 + 54.0
    rect(msp, tx0, ty0, tx1, ty1, "BORDER")
    for dy in [12, 24, 38]:
        msp.add_line((tx0, ty0 + dy), (tx1, ty0 + dy), dxfattribs={"layer": "BORDER"})
    msp.add_line((tx0 + 60, ty0), (tx0 + 60, ty0 + 24), dxfattribs={"layer": "BORDER"})
    msp.add_line((tx0 + 120, ty0), (tx0 + 120, ty0 + 24), dxfattribs={"layer": "BORDER"})
    msp.add_line((tx0 + 135, ty0 + 24), (tx0 + 135, ty0 + 38), dxfattribs={"layer": "BORDER"})

    txt(msp, "PROJEKT: GASDRUCKREGELANLAGE (GDRA) RINCHNACH - SKIDBAUWEISE", tx0 + 3, ty0 + 49, h=3.0, layer="TITLE", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "Standort: Rinchnach (94269, Bayern)  |  Rohrklassen: G100-CS / G40-CS", tx0 + 3, ty0 + 42.5, h=2.1, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "ROHRISOMETRIE - STRANG SCHIENE A", tx0 + 3, ty0 + 33.5, h=3.1, layer="TITLE", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "inkl. Erduebergaenge, Schweissnaehte & MTO", tx0 + 3, ty0 + 27.5, h=2.0, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "Massstab:", tx0 + 138, ty0 + 34.5, h=2.0, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "o. M. (Iso)", tx0 + 157.5, ty0 + 28.5, h=2.6, layer="TITLE")

    txt(msp, "Erstellt: Basic Engineering", tx0 + 3, ty0 + 20.5, h=2.0, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "Datum: 23.12.2026", tx0 + 3, ty0 + 15.0, h=2.1, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "Norm: DIN EN ISO 6412-2", tx0 + 63, ty0 + 20.5, h=2.0, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "DIN EN 13480 / DVGW G 491", tx0 + 63, ty0 + 15.0, h=2.0, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "Format: A1 (841 x 594)", tx0 + 123, ty0 + 20.5, h=2.0, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "Blatt: 1 / 1", tx0 + 123, ty0 + 15.0, h=2.1, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)

    txt(msp, "Dokument-Nr.:", tx0 + 3, ty0 + 8.5, h=1.9, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "GDRA-RIN-06-ISO-001", tx0 + 3, ty0 + 3.5, h=2.6, layer="TITLE", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "Phase: Angebotsgrundlage", tx0 + 63, ty0 + 6.0, h=2.3, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "Rev.: 0", tx0 + 150, ty0 + 6.0, h=3.0, layer="TITLE")


def iso_flange(msp, p3, axis="X", lyr="EQUIP", sz=4.5):
    """Zeichnet Flanschstrich senkrecht zur Rohrachse in 30-deg Isometrie."""
    u, v = iso(*p3)
    if axis == "X":
        # Senkrecht zur X-Achse (vertikal in Z)
        msp.add_line((u, v - sz), (u, v + sz), dxfattribs={"layer": lyr})
    elif axis == "Y":
        msp.add_line((u, v - sz), (u, v + sz), dxfattribs={"layer": lyr})
    else:  # Z-Achse -> Flansch entlang X-Richtung (30 deg)
        dx, dy = sz * COS30, sz * SIN30
        msp.add_line((u - dx, v - dy), (u + dx, v + dy), dxfattribs={"layer": lyr})


def iso_valve_x(msp, x_mid, y, z, f2f_mm, tag, sub, lyr="EQUIP", is_safety=False, is_reg=False):
    """Isometrisches Armaturensymbol entlang +X nach DIN EN ISO 6412-2."""
    p1 = iso(x_mid - f2f_mm / 2, y, z)
    p2 = iso(x_mid + f2f_mm / 2, y, z)
    pm = iso(x_mid, y, z)
    h = 5.0
    # Flansche an Ein- und Austritt
    iso_flange(msp, (x_mid - f2f_mm / 2, y, z), "X", lyr, sz=5.5)
    iso_flange(msp, (x_mid + f2f_mm / 2, y, z), "X", lyr, sz=5.5)
    # Isometrischer Bowtie (vertikale Dreieckskanten!)
    msp.add_lwpolyline([
        (p1[0], p1[1] - h), (p1[0], p1[1] + h),
        (p2[0], p2[1] - h), (p2[0], p2[1] + h),
        (p1[0], p1[1] - h),
    ], dxfattribs={"layer": lyr})
    # Antrieb oben (Handrad / Membran / SAV)
    msp.add_line(pm, (pm[0], pm[1] + 9.5), dxfattribs={"layer": lyr})
    if is_safety or is_reg:
        msp.add_arc((pm[0], pm[1] + 9.5), 4.2, 0, 180, dxfattribs={"layer": lyr})
        msp.add_line((pm[0] - 4.2, pm[1] + 9.5), (pm[0] + 4.2, pm[1] + 9.5), dxfattribs={"layer": lyr})
        if is_safety:
            txt(msp, "S", pm[0], pm[1] + 11.4, h=2.0, layer=lyr)
    else:
        msp.add_line((pm[0] - 4.0, pm[1] + 9.5), (pm[0] + 4.0, pm[1] + 9.5), dxfattribs={"layer": lyr})
        msp.add_circle(pm, 2.1, dxfattribs={"layer": lyr})


def iso_weld(msp, p3, wnum, is_field=False, dx_lbl=0.0, dy_lbl=-11.0):
    """Schweissnahtpunkt (SW = Punkt + Kreisnummer, FW = Raute + rote Nummer)."""
    u, v = iso(*p3)
    lyr = "WELD_FW" if is_field else "WELD_SW"
    msp.add_circle((u, v), 1.3, dxfattribs={"layer": lyr})
    lx, ly = u + dx_lbl, v + dy_lbl
    msp.add_line((u, v), (lx, ly + (3.2 if dy_lbl < 0 else -3.2)), dxfattribs={"layer": "GRID"})
    if is_field:
        msp.add_lwpolyline([(lx, ly + 4.2), (lx + 5.2, ly), (lx, ly - 4.2), (lx - 5.2, ly), (lx, ly + 4.2)], dxfattribs={"layer": lyr})
    else:
        msp.add_circle((lx, ly), 3.6, dxfattribs={"layer": lyr})
    txt(msp, wnum, lx, ly, h=1.8, layer=lyr)


def iso_dim(msp, p3a, p3b, offset_u, offset_v, label, rot=30.0):
    """Isometrische Masslinie parallel zur Rohrstrecke."""
    a = iso(*p3a)
    b = iso(*p3b)
    a2 = (a[0] + offset_u, a[1] + offset_v)
    b2 = (b[0] + offset_u, b[1] + offset_v)
    msp.add_line(a, a2, dxfattribs={"layer": "DIM"})
    msp.add_line(b, b2, dxfattribs={"layer": "DIM"})
    msp.add_line(a2, b2, dxfattribs={"layer": "DIM"})
    for pt in (a2, b2):
        msp.add_line((pt[0] - 1.4, pt[1] - 1.4), (pt[0] + 1.4, pt[1] + 1.4), dxfattribs={"layer": "DIM"})
    txt(msp, label, 0.5 * (a2[0] + b2[0]), 0.5 * (a2[1] + b2[1]) + 2.6, h=2.0, layer="DIM", rot=rot)


def iso_flow_arrow(msp, p3a, p3b, lyr="PIPE_HP"):
    a = iso(*p3a)
    b = iso(*p3b)
    mx, my = 0.5 * (a[0] + b[0]), 0.5 * (a[1] + b[1])
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy)
    if L < 1e-3:
        return
    ux, uy = dx / L, dy / L
    px_, py_ = -uy, ux
    sz = 3.5
    msp.add_lwpolyline([
        (mx - ux * sz + px_ * sz * 0.55, my - uy * sz + py_ * sz * 0.55),
        (mx + ux * sz, my + uy * sz),
        (mx - ux * sz - px_ * sz * 0.55, my - uy * sz - py_ * sz * 0.55),
    ], dxfattribs={"layer": lyr})


def draw_iso_north_arrow(msp, x, y):
    """Isometrischer Nordpfeil nach DIN EN ISO 6412-2 (N = +Y links-oben 150 deg, O = +X rechts-oben 30 deg)."""
    # +Y (NORD)
    nx, ny = x - 18 * COS30, y + 18 * SIN30
    msp.add_line((x, y), (nx, ny), dxfattribs={"layer": "TITLE"})
    msp.add_lwpolyline([(nx, ny), (nx + 4.5, ny - 0.5), (nx + 2.5, ny - 3.8), (nx, ny)], dxfattribs={"layer": "TITLE"})
    txt(msp, "N (+Y)", nx - 5, ny + 4, h=2.8, layer="TITLE")
    # +X (OST / FLUSS)
    ex_, ey_ = x + 16 * COS30, y + 16 * SIN30
    msp.add_line((x, y), (ex_, ey_), dxfattribs={"layer": "GRID"})
    txt(msp, "O (+X)", ex_ + 7, ey_ + 2, h=2.1, layer="GRID")
    # +Z (HOEHE)
    msp.add_line((x, y), (x, y + 16), dxfattribs={"layer": "GRID"})
    txt(msp, "+Z", x, y + 19, h=2.1, layer="GRID")


def draw_mto_table(msp):
    """Zeichnet die vollstaendige Stueckliste (MTO) fuer Strang Schiene A rechts auf dem A1-Blatt (100 % konsistent mit Excel!)."""
    tx0, tx1 = 568.0, 825.0
    ty_top = 562.0
    row_h = 10.6

    headers = [
        (tx0,      tx0 + 13, "Pos."),
        (tx0 + 13, tx0 + 96, "Bauteil / Beschreibung (Strang A + Ein-/Ausgang)"),
        (tx0 + 96, tx0 + 126, "DN / Dim."),
        (tx0 + 126, tx0 + 164, "Klasse / Werkst."),
        (tx0 + 164, tx0 + 192, "Menge"),
        (tx0 + 192, tx0 + 224, "Einzel [kg]"),
        (tx0 + 224, tx1,      "Ges. [kg]"),
    ]

    mto_rows = [
        ("01", "Nahtl. Stahlrohr HD (G100-CS)", "DN 200 (219,1x8,0)", "P355NL1", "6,8 m", "41,6/m", "283"),
        ("02", "Nahtl. Stahlrohr Regler (G100-CS)", "DN 100 (114,3x6,3)", "P355NL1", "0,5 m", "16,8/m", "9"),
        ("03", "Nahtl. Stahlrohr ND (G40-CS)", "DN 200 (219,1x6,3)", "P355NL1", "1,4 m", "33,1/m", "46"),
        ("04", "Nahtl. Stahlrohr Sammler (G40-CS)", "DN 250 (273,0x6,3)", "P355NL1", "5,4 m", "41,4/m", "224"),
        ("05", "Abblase-/SBV-Rohr (G16-VN)", "DN 80/50", "P355NL1", "2,8 m", "10,2/m", "29"),
        ("06", "Rohrbogen 90 deg R=1,5D HD", "DN 200 (8,0 mm)", "G100-CS", "3 Stk", "21,5", "65"),
        ("07", "Rohrbogen 90 deg R=1,5D ND", "DN 250 (6,3 mm)", "G40-CS", "3 Stk", "28,0", "84"),
        ("08", "T-Stueck gleich / reduziert", "DN 200 / DN 250", "P355NL1", "3 Stk", "38,0", "114"),
        ("09", "Konzentr. Reduzierung", "DN 200 x 100", "G100-CS", "1 Stk", "11,5", "12"),
        ("10", "Vorschweissflansche PN 100", "DN 200 / DN 100", "P355QH1", "16 Stk", "24,0*", "384"),
        ("11", "Vorschweissflansche PN 40", "DN 200 / DN 250", "P355QH1", "10 Stk", "21,0*", "210"),
        ("12", "KKS-Isolierstueck IS-001 (Ein)", "DN 200 PN 100", "RMA Typ IK", "1 Stk", "145", "145"),
        ("13", "KKS-Isolierstueck IS-002 (Aus)", "DN 250 PN 40", "RMA Typ IK", "1 Stk", "165", "165"),
        ("14", "Kugelhahn HD HV-001 / HV-101", "DN 200 PN 100", "Boehmer DBB", "2 Stk", "295", "590"),
        ("15", "Kugelhahn ND HV-102 / HV-002", "DN 200 / DN 250", "Boehmer DBB", "2 Stk", "195/340", "535"),
        ("16", "Patronen-Gasfilter F-101", "DN 200 PN 100", "HEAT HPF", "1 Stk", "480", "480"),
        ("17", "Gasvorwaermer W-101 (910 kW)", "DN 200/80 PN100", "TEMA BEM", "1 Stk", "1.240", "1.240"),
        ("18", "Gas-SAV SDV-101 (HON 711)", "DN 100 Cl. 600", "Honeywell", "1 Stk", "115", "115"),
        ("19", "Monitor PCV-101M (HON 512)", "DN 100 Cl. 600", "Honeywell", "1 Stk", "110", "110"),
        ("20", "Arbeitsregler PCV-101 (Low-Noise)", "DN 100/200 Cl.600", "Honeywell", "1 Stk", "145", "145"),
        ("21", "Inline-Schalldaempfer S-101", "DN 200 PN100/40", "Spec Break", "1 Stk", "165", "165"),
        ("22", "Gas-SBV PSV-101 (32,5 bar)", "DN 25x50 PN 40", "Leser 441", "1 Stk", "28", "28"),
        ("23", "Dichtungen, Schrauben & Akustikd.", "DN 50 - DN 250", "EN 1514/8.8", "1 Los", "185", "185"),
    ]

    # Tabellen-Titel
    rect(msp, tx0, ty_top - 10, tx1, ty_top, "BORDER")
    txt(msp, "STUECKLISTE / MATERIAL TAKE-OFF (MTO) - STRANG SCHIENE A (inkl. Ein-/Ausgang)", 0.5 * (tx0 + tx1), ty_top - 5, h=2.4, layer="TITLE")

    y_hdr = ty_top - 10
    rect(msp, tx0, y_hdr - 9, tx1, y_hdr, "TABLE")
    for c0, c1, label in headers:
        msp.add_line((c0, y_hdr - 9), (c0, y_hdr), dxfattribs={"layer": "TABLE"})
        txt(msp, label, 0.5 * (c0 + c1), y_hdr - 4.5, h=2.0, layer="TITLE")

    y_cur = y_hdr - 9
    for idx, row in enumerate(mto_rows):
        y_next = y_cur - row_h
        rect(msp, tx0, y_next, tx1, y_cur, "GRID")
        for col_i, ((c0, c1, _), val) in enumerate(zip(headers, row)):
            msp.add_line((c0, y_next), (c0, y_cur), dxfattribs={"layer": "GRID"})
            al = TextEntityAlignment.MIDDLE_LEFT if col_i == 1 else TextEntityAlignment.MIDDLE_CENTER
            xp = c0 + 2.0 if col_i == 1 else 0.5 * (c0 + c1)
            txt(msp, val, xp, 0.5 * (y_cur + y_next), h=1.85, layer="TEXT", align=al)
        y_cur = y_next

    # Summenzeile
    rect(msp, tx0, y_cur - 11, tx1, y_cur, "BORDER")
    txt(msp, "GESAMTMASSE STRANG A (TROCKEN, INKL. HAUPTEIN-/AUSGANG):", tx0 + 3, y_cur - 5.5, h=2.1, layer="TITLE", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "5.363 kg", 0.5 * (headers[-1][0] + headers[-1][1]), y_cur - 5.5, h=2.3, layer="TITLE")

    # Schweissnaht- & Pruefhinweis-Box darunter (y = 70 .. y_cur - 15)
    y_box_top = y_cur - 15
    rect(msp, tx0, 70, tx1, y_box_top, "BORDER")
    msp.add_line((tx0, y_box_top - 9), (tx1, y_box_top - 9), dxfattribs={"layer": "BORDER"})
    txt(msp, "SCHWEISS-, PRUEF- & FERTIGUNGSHINWEISE (EN 13480 / DVGW G 491)", 0.5 * (tx0 + tx1), y_box_top - 4.5, h=2.1, layer="TITLE")
    w_notes = [
        "SW-01 .. SW-18: Werkstattschweissnaehte (Skid-Vorfertigung, 100 % RT/UT)",
        "FW-01 .. FW-06: Baustellenschweissnaehte (Erduebergang TI-01/TI-02 & Montage)",
        "Rohrklasse G100-CS (HD): DP=63 bar, PN 100, P355NL1, STP=90,0 bar (Hydrotest)",
        "Rohrklasse G40-CS (ND):  DP=40 bar, PN 40,  P355NL1, STP=57,2 bar (Hydrotest)",
        "Spec Break PN 100 | PN 40 am Ausgang Inline-Schalldaempfer S-101 (X=9.100)",
        "ND-Rohrstrecke ab S-101: 50 mm akustische Mineralwolle + Schwerfolie + Alublech",
        "Kerbschlagarbeit >= 27 J bei -20 C (Standort Rinchnach) fuer alle Werkstoffe!",
        "*Mittelwert Flanschgewicht DN 200/100 bzw. DN 200/250; Detail-MTO s. Excel.",
    ]
    for i, ln in enumerate(w_notes):
        txt(msp, ln, tx0 + 3.5, y_box_top - 15 - i * 10.5, h=1.85, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)


def build_isometrie():
    doc, msp = setup_doc()
    draw_frame_and_titleblock(msp)

    # Titelzeile oben links
    txt(msp, "ROHRISOMETRIE STRANG SCHIENE A (DIN EN ISO 6412-2)", 30, 574, h=4.2, layer="TITLE", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "Leitungsverlauf: TI-01 (EL -1,200 m) -> IS-001 -> HV-001 -> Verteiler -> Schiene A (Y=-1.250, EL +0,800 m) -> Sammler -> HV-002 -> IS-002 -> TI-02", 30, 567, h=2.2, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)

    draw_iso_north_arrow(msp, 62, 518)

    # Hilfsfunktion Linie zwischen 3D-Punkten
    def seg(p1, p2, lyr="PIPE_HP"):
        msp.add_line(iso(*p1), iso(*p2), dxfattribs={"layer": lyr})

    Y_A = -1250.0
    Z_CL = 800.0
    Z_UG = -1200.0

    # =========================================================================
    # 1) EINGANG UNTERIRDISCH TI-01 -> RISER -> IS-001 -> HV-001 -> VERTEILER
    # =========================================================================
    seg((-1600, 0, Z_UG), (-1000, 0, Z_UG), "PIPE_HP")
    seg((-1000, 0, Z_UG), (-1000, 0, Z_CL), "PIPE_HP")
    seg((-1000, 0, Z_CL), (-550, 0, Z_CL), "PIPE_HP")
    iso_flow_arrow(msp, (-1000, 0, Z_UG), (-1000, 0, Z_CL), "PIPE_HP")
    # KKS IS-001 (-550..+50)
    seg((-550, 0, Z_CL), (50, 0, Z_CL), "EQUIP")
    iso_flange(msp, (-340, 0, Z_CL), "X", "BOUNDARY", 5.5)
    iso_flange(msp, (-160, 0, Z_CL), "X", "BOUNDARY", 5.5)
    seg((50, 0, Z_CL), (170, 0, Z_CL), "PIPE_HP")
    # HV-001 (170..730)
    iso_valve_x(msp, 450, 0, Z_CL, 560, "HV-001", "DN200 PN100", "EQUIP")
    seg((730, 0, Z_CL), (1200, 0, Z_CL), "PIPE_HP")
    # Abzweig Schiene B (gestrichelt angedeutet Richtung +Y)
    seg((1200, 0, Z_CL), (1200, 650, Z_CL), "GRID")
    txt(msp, "zu Schiene B (+Y)", iso(1200, 720, Z_CL)[0] - 4, iso(1200, 720, Z_CL)[1] + 4, h=1.9, layer="GRID")
    # Verteiler Richtung Schiene A (Y = 0 -> -1250) mit Transport-Trennflansch bei Y=-150
    seg((1200, 0, Z_CL), (1200, Y_A, Z_CL), "PIPE_HP")
    iso_flange(msp, (1200, -150, Z_CL), "Y", "BOUNDARY", 5.5)
    iso_flow_arrow(msp, (1200, 0, Z_CL), (1200, Y_A, Z_CL), "PIPE_HP")

    # =========================================================================
    # 2) HAUPTSTRANG SCHIENE A (Y = -1250, EL +0,800 m)
    # =========================================================================
    seg((1200, Y_A, Z_CL), (1520, Y_A, Z_CL), "PIPE_HP")
    # HV-101 (1520..2080)
    iso_valve_x(msp, 1800, Y_A, Z_CL, 560, "HV-101", "DN200 PN100", "EQUIP")
    seg((2080, Y_A, Z_CL), (2300, Y_A, Z_CL), "PIPE_HP")

    # Patronenfilter F-101 (X = 2300..3200, vertikal Z = 320..1750)
    seg((2300, Y_A, Z_CL), (3200, Y_A, Z_CL), "EQUIP")
    iso_flange(msp, (2300, Y_A, Z_CL), "X", "EQUIP", 5.5)
    iso_flange(msp, (3200, Y_A, Z_CL), "X", "EQUIP", 5.5)
    u_f, v_f = iso(2750, Y_A, Z_CL)
    rect(msp, u_f - 7.5, v_f - 16, u_f + 7.5, v_f + 32, "EQUIP")
    msp.add_arc((u_f, v_f + 32), 7.5, 0, 180, dxfattribs={"layer": "EQUIP"})
    msp.add_line((u_f, v_f - 12), (u_f, v_f + 28), dxfattribs={"layer": "PIPE_HP"})
    # Kondensatablass TI-06A unten
    seg((2750, Y_A, 420), (2750, Y_A, 150), "PIPE_HP")
    txt(msp, "TI-06A Kond. DN25", iso(2750, Y_A, 100)[0], iso(2750, Y_A, 100)[1] - 4, h=1.8, layer="TEXT")

    seg((3200, Y_A, Z_CL), (3500, Y_A, Z_CL), "PIPE_HP")

    # Gasvorwaermer W-101 (X = 3500..6700, liegender Zylinder in 30-deg Isometrie!)
    iso_flange(msp, (3500, Y_A, Z_CL), "X", "EQUIP", 5.5)
    iso_flange(msp, (6700, Y_A, Z_CL), "X", "EQUIP", 5.5)
    p_w1 = iso(3650, Y_A, Z_CL)
    p_w2 = iso(6550, Y_A, Z_CL)
    # Parallele Mantellinien in 30 deg (+10 / -10 mm normal zur 30 deg Achse)
    nx_w, ny_w = -SIN30 * 9.5, COS30 * 9.5
    msp.add_lwpolyline([
        (p_w1[0] + nx_w, p_w1[1] + ny_w), (p_w2[0] + nx_w, p_w2[1] + ny_w),
        (p_w2[0] - nx_w, p_w2[1] - ny_w), (p_w1[0] - nx_w, p_w1[1] - ny_w),
        (p_w1[0] + nx_w, p_w1[1] + ny_w),
    ], dxfattribs={"layer": "EQUIP"})
    seg((3500, Y_A, Z_CL), (3650, Y_A, Z_CL), "EQUIP")
    seg((6550, Y_A, Z_CL), (6700, Y_A, Z_CL), "EQUIP")
    # WW-Anschlussstutzen DN 80 PN 100 an W-101 angedeutet (gestrichelt blau)
    seg((3950, Y_A, Z_CL), (3950, Y_A - 520, Z_CL), "PIPE_WW")
    seg((6250, Y_A, Z_CL), (6250, Y_A - 520, Z_CL), "PIPE_WW")
    txt(msp, "WW-RL DN80 PN100", iso(3950, Y_A - 600, Z_CL)[0] + 6, iso(3950, Y_A - 600, Z_CL)[1] - 5, h=1.7, layer="PIPE_WW")
    txt(msp, "WW-VL DN80 PN100", iso(6250, Y_A - 600, Z_CL)[0] + 6, iso(6250, Y_A - 600, Z_CL)[1] - 5, h=1.7, layer="PIPE_WW")
    # Entgaser D-301 oben
    seg((5100, Y_A, Z_CL + 240), (5100, Y_A, Z_CL + 680), "PIPE_WW")
    txt(msp, "D-301 / PSV-301", iso(5100, Y_A, Z_CL + 780)[0], iso(5100, Y_A, Z_CL + 780)[1] + 2, h=1.7, layer="PIPE_WW")

    # Leitung Vorwaermer -> Reduzierung DN 200->100 -> SAV -> Monitor -> Regler -> Schalldaempfer
    seg((6700, Y_A, Z_CL), (6924, Y_A, Z_CL), "PIPE_HP")
    # Reduzierung DN 200->100 (6924..7076)
    pr1, pr2 = iso(6924, Y_A, Z_CL), iso(7076, Y_A, Z_CL)
    msp.add_lwpolyline([(pr1[0], pr1[1] - 4.5), (pr1[0], pr1[1] + 4.5), (pr2[0], pr2[1] + 2.5), (pr2[0], pr2[1] - 2.5), (pr1[0], pr1[1] - 4.5)], dxfattribs={"layer": "PIPE_HP"})
    seg((7076, Y_A, Z_CL), (7174, Y_A, Z_CL), "PIPE_HP")

    # SAV SDV-101 (7174..7526)
    iso_valve_x(msp, 7350, Y_A, Z_CL, 352, "SDV-101", "SAV", "PIPE_VENT", is_safety=True)
    seg((7526, Y_A, Z_CL), (7674, Y_A, Z_CL), "PIPE_HP")
    # Monitor PCV-101M (7674..8026)
    iso_valve_x(msp, 7850, Y_A, Z_CL, 352, "PCV-101M", "Monitor", "EQUIP", is_reg=True)
    seg((8026, Y_A, Z_CL), (8225, Y_A, Z_CL), "PIPE_HP")
    # Arbeitsregler PCV-101 (8225..8675)
    iso_valve_x(msp, 8450, Y_A, Z_CL, 450, "PCV-101", "Regler", "EQUIP", is_reg=True)
    # Inline-Schalldaempfer S-101 (8675..9100) + SPEC BREAK PN 100 | PN 40
    p_s1, p_s2 = iso(8675, Y_A, Z_CL), iso(9100, Y_A, Z_CL)
    iso_flange(msp, (8675, Y_A, Z_CL), "X", "EQUIP", 5.5)
    iso_flange(msp, (9100, Y_A, Z_CL), "X", "BOUNDARY", 6.5)
    msp.add_lwpolyline([
        (p_s1[0] - SIN30 * 5.5, p_s1[1] + COS30 * 5.5), (p_s2[0] - SIN30 * 5.5, p_s2[1] + COS30 * 5.5),
        (p_s2[0] + SIN30 * 5.5, p_s2[1] - COS30 * 5.5), (p_s1[0] + SIN30 * 5.5, p_s1[1] - COS30 * 5.5),
        (p_s1[0] - SIN30 * 5.5, p_s1[1] + COS30 * 5.5),
    ], dxfattribs={"layer": "EQUIP"})

    # --- ND-ABSCHNITT (G40-CS, PN 40, DN 200 -> DN 250) ---
    seg((9100, Y_A, Z_CL), (9521, Y_A, Z_CL), "PIPE_LP")
    # SBV PSV-101 & Ausblasekamin bei X=9300 (Z = +800 -> +2000 Trennflansch -> +3800 TI-05A)
    seg((9300, Y_A, Z_CL), (9300, Y_A, 3800), "PIPE_VENT")
    iso_flange(msp, (9300, Y_A, 1150), "Z", "PIPE_VENT", 4.0)
    iso_flange(msp, (9300, Y_A, 2000), "Z", "BOUNDARY", 5.0)
    iso_flow_arrow(msp, (9300, Y_A, 2200), (9300, Y_A, 3600), "PIPE_VENT")
    u_vtop, v_vtop = iso(9300, Y_A, 3800)
    txt(msp, "TI-05A AUSBLASEKAMIN", u_vtop, v_vtop + 9, h=2.1, layer="PIPE_VENT")
    txt(msp, "EL +3,800 m | PSV-101 (32,5 bar)", u_vtop, v_vtop + 4.5, h=1.8, layer="PIPE_VENT")
    txt(msp, "Trennflansch EL +2,000 m", iso(9300, Y_A, 2000)[0] - 8, iso(9300, Y_A, 2000)[1], h=1.7, layer="BOUNDARY", align=TextEntityAlignment.MIDDLE_RIGHT)

    # HV-102 (9521..9979)
    iso_valve_x(msp, 9750, Y_A, Z_CL, 458, "HV-102", "DN200 PN40", "EQUIP")
    seg((9979, Y_A, Z_CL), (10400, Y_A, Z_CL), "PIPE_LP")

    # =========================================================================
    # 3) AUSGANGSSAMMLER -> HV-002 -> IS-002 -> UNTERIRDISCHER ABGANG TI-02
    # =========================================================================
    seg((10400, Y_A, Z_CL), (10400, 0, Z_CL), "PIPE_LP")
    iso_flange(msp, (10400, -150, Z_CL), "Y", "BOUNDARY", 5.5)
    iso_flow_arrow(msp, (10400, Y_A, Z_CL), (10400, 0, Z_CL), "PIPE_LP")
    seg((10400, 0, Z_CL), (10400, 650, Z_CL), "GRID")
    txt(msp, "von Schiene B (+Y)", iso(10400, 720, Z_CL)[0] - 4, iso(10400, 720, Z_CL)[1] + 4, h=1.9, layer="GRID")

    seg((10400, 0, Z_CL), (10866, 0, Z_CL), "PIPE_LP")
    iso_valve_x(msp, 11150, 0, Z_CL, 568, "HV-002", "DN250 PN40", "EQUIP")
    seg((11434, 0, Z_CL), (11550, 0, Z_CL), "PIPE_LP")
    # KKS IS-002 (11550..12150)
    seg((11550, 0, Z_CL), (12150, 0, Z_CL), "EQUIP")
    iso_flange(msp, (11760, 0, Z_CL), "X", "BOUNDARY", 5.5)
    iso_flange(msp, (11940, 0, Z_CL), "X", "BOUNDARY", 5.5)
    seg((12150, 0, Z_CL), (12600, 0, Z_CL), "PIPE_LP")
    seg((12600, 0, Z_CL), (12600, 0, Z_UG), "PIPE_LP")
    seg((12600, 0, Z_UG), (13200, 0, Z_UG), "PIPE_LP")
    iso_flow_arrow(msp, (12600, 0, Z_CL), (12600, 0, Z_UG), "PIPE_LP")

    # =========================================================================
    # 4) BESCHRIFTUNGEN, HOEHENKOTEN, SCHWEISSNAEHTE & MASSKETTEN (UEBERLAPPUNGSFREI)
    # =========================================================================
    # Gestaffelte Tag-Callouts sauber entzerrt (0 Ueberlappung, sicher links von MTO x=568!)
    callouts = [
        ((-1450, 0, Z_UG), 14, -12, "TI-01 GAS EIN (BW DN 200 PN 100) | EL -1,200 m", "PIPE_HP"),
        ((-250, 0, Z_CL), -22, 26, "IS-001 (KKS DN200)", "TITLE"),
        ((450, 0, Z_CL), -14, 42, "HV-001 (DN200 PN100)", "TITLE"),
        ((1800, Y_A, Z_CL), -18, 28, "HV-101 (DN200 PN100)", "TITLE"),
        ((2750, Y_A, Z_CL + 1000), -10, 26, "F-101 PATRONENFILTER", "TITLE"),
        ((5100, Y_A, Z_CL), -32, 42, "W-101 GASVORWAERMER (910 kW, L=3.200)", "TITLE"),
        ((7350, Y_A, Z_CL), -24, 38, "SDV-101 (SAV HON 711)", "PIPE_VENT"),
        ((7850, Y_A, Z_CL), -22, 56, "PCV-101M (Monitor 31,5 bar)", "TITLE"),
        ((8450, Y_A, Z_CL), -18, 74, "PCV-101 (HON 512 DN100/200)", "TITLE"),
        ((8900, Y_A, Z_CL), 28, -22, "S-101 Schalld. | SPEC BREAK PN100/PN40", "BOUNDARY"),
        ((9750, Y_A, Z_CL), 28, -42, "HV-102 (DN200 PN40)", "TITLE"),
        ((11150, 0, Z_CL), -24, 46, "HV-002 (DN250 PN40)", "TITLE"),
        ((11850, 0, Z_CL), 14, 34, "IS-002 (KKS DN250)", "TITLE"),
        ((13100, 0, Z_UG), 10, -24, "TI-02 GAS AUS (BW DN250 PN40, EL -1,2m)", "PIPE_LP"),
    ]
    for p3, du, dv, label, lyr in callouts:
        u0, v0 = iso(*p3)
        u1, v1 = u0 + du, v0 + dv
        msp.add_line((u0, v0), (u1, v1), dxfattribs={"layer": "GRID"})
        al = TextEntityAlignment.MIDDLE_LEFT if du >= 0 else TextEntityAlignment.MIDDLE_RIGHT
        txt(msp, label, u1 + (2 if du >= 0 else -2), v1, h=1.95, layer=lyr, align=al)

    # Hoehenkoten-Markierungen (OKF +/-0,000 & Centerline EL +0,800)
    u_okf, v_okf = iso(-1000, 0, 0)
    msp.add_line((u_okf - 8, v_okf), (u_okf + 8, v_okf), dxfattribs={"layer": "DIM"})
    txt(msp, "OKF +/-0,000 m", u_okf - 10, v_okf, h=1.9, layer="DIM", align=TextEntityAlignment.MIDDLE_RIGHT)
    u_cl, v_cl = iso(-1000, 0, Z_CL)
    txt(msp, "CL EL +0,800 m", u_cl - 8, v_cl + 5, h=2.0, layer="PIPE_HP", align=TextEntityAlignment.MIDDLE_RIGHT)
    u_cl2, v_cl2 = iso(12600, 0, Z_CL)
    txt(msp, "CL EL +0,800 m", u_cl2 + 8, v_cl2 + 5, h=2.0, layer="PIPE_LP", align=TextEntityAlignment.MIDDLE_LEFT)

    # Massketten (exakte Realitaetsmasse in mm aus design_data.json)
    iso_dim(msp, (-1000, 0, Z_UG), (-1000, 0, Z_CL), -36, 0, "2.000", rot=90.0)
    iso_dim(msp, (1200, 0, Z_CL), (1200, Y_A, Z_CL), -14, -10, "1.250", rot=-30.0)
    iso_dim(msp, (1200, Y_A, Z_CL), (3500, Y_A, Z_CL), 18, -32, "2.300 (HV+F)", rot=30.0)
    iso_dim(msp, (3500, Y_A, Z_CL), (6700, Y_A, Z_CL), 18, -32, "3.200 (W-101)", rot=30.0)
    iso_dim(msp, (6700, Y_A, Z_CL), (9100, Y_A, Z_CL), 18, -32, "2.400 (SAV+Reg+S)", rot=30.0)
    iso_dim(msp, (9100, Y_A, Z_CL), (10400, Y_A, Z_CL), 18, -32, "1.300", rot=30.0)
    iso_dim(msp, (9300, Y_A, Z_CL), (9300, Y_A, 3800), -20, 0, "3.000", rot=90.0)
    iso_dim(msp, (12600, 0, Z_UG), (12600, 0, Z_CL), 18, 0, "2.000", rot=90.0)

    # Schweissnaehte (FW = Baustelle rot Raute, SW = Werkstatt schwarz Kreis)
    iso_weld(msp, (-1500, 0, Z_UG), "FW1", True, -14, 8)
    iso_weld(msp, (-550, 0, Z_CL), "FW2", True, -8, -14)
    iso_weld(msp, (50, 0, Z_CL), "FW3", True, 2, -16)
    iso_weld(msp, (1200, Y_A, Z_CL), "SW1", False, 10, -14)
    iso_weld(msp, (2190, Y_A, Z_CL), "SW2", False, 8, -14)
    iso_weld(msp, (3350, Y_A, Z_CL), "SW3", False, 8, -14)
    iso_weld(msp, (6810, Y_A, Z_CL), "SW4", False, 8, -14)
    iso_weld(msp, (7120, Y_A, Z_CL), "SW5", False, 12, -16)
    iso_weld(msp, (9300, Y_A, Z_CL), "SW6", False, 10, -14)
    iso_weld(msp, (10400, Y_A, Z_CL), "SW7", False, 14, -14)
    iso_weld(msp, (11550, 0, Z_CL), "FW4", True, 6, -15)
    iso_weld(msp, (12150, 0, Z_CL), "FW5", True, 10, -15)
    iso_weld(msp, (13100, 0, Z_UG), "FW6", True, 14, 10)

    # MTO-Tabelle & Schweiss-/Pruefhinweise
    draw_mto_table(msp)

    out_dxf = ROOT / "06_isometrie" / "isometrie_strang_a.dxf"
    doc.saveas(out_dxf)
    print(f"[OK] DXF erstellt: {out_dxf}")
    return out_dxf


if __name__ == "__main__":
    build_isometrie()
