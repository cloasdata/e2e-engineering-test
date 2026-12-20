"""
Erzeugt die bemasste 2D-Draufsicht (Aufstellungsplan / General Arrangement)
abgeleitet aus den 3D-Konstruktionskoordinaten (04_cad_3d/gdra_anlage.sc).
Blattformat: DIN A2 Quer (594 x 420 mm), Massstab 1:35 (exakte Modellgeometrie in mm im Papierkoordinatensystem),
Normrahmen DIN EN ISO 5457, Schriftfeld DIN EN ISO 7200 (Bavaria Gas Engineering GmbH).
Konvertierung nach .dwg, .pdf und .png erfolgt anschliessend ueber CADCraft (cadcraft-cli).
"""

import os
import ezdxf
from ezdxf.enums import TextEntityAlignment

doc = ezdxf.new("R2010")
doc.units = ezdxf.units.MM
msp = doc.modelspace()

# Linetypes
if "DASHED" not in doc.linetypes:
    doc.linetypes.add("DASHED", pattern=[6.0, 4.0, -2.0])
if "CENTER" not in doc.linetypes:
    doc.linetypes.add("CENTER", pattern=[12.0, 8.0, -1.5, 1.0, -1.5])

# CAD Layers (ACI Farben: 7=schwarz/weiss, 8=grau, 5=blau, 1=rot, 3=gruen, 30=orange, 4=cyan)
LAYERS = {
    "0_RAHMEN":       (7, 35, "Continuous"),
    "1_FUNDAMENT":    (9, 30, "Continuous"),
    "2_ROHRE_HD":     (5, 35, "Continuous"),
    "3_ROHRE_MD":     (4, 35, "Continuous"),
    "4_APPARATE":     (7, 30, "Continuous"),
    "5_ARMATUREN":    (1, 30, "Continuous"),
    "6_UNTERIRDISCH": (30, 25, "DASHED"),
    "7_ACHSEN":       (8, 13, "CENTER"),
    "8_BEMASSUNG":    (7, 18, "Continuous"),
    "9_TEXT_TAGS":    (7, 18, "Continuous"),
    "10_SCHRIFTFELD": (7, 25, "Continuous"),
}
for name, (color, lw, lt) in LAYERS.items():
    if name not in doc.layers:
        doc.layers.add(name, color=color, lineweight=lw, linetype=lt)

# Blatt DIN A2 Querformat: 594 x 420 mm
W, H = 594.0, 420.0
SCALE = 1.0 / 35.0  # 1:35 -> 12.000 mm = 342,86 mm; 6.500 mm = 185,71 mm (passt ideal auf A2!)
# Ursprung Fundament (0,0) im Blatt:
OX, OY = 105.0, 145.0  # X: 105..447.9 mm, Y: 145..330.7 mm

def pt(x_mm, y_mm):
    return (OX + x_mm * SCALE, OY + y_mm * SCALE)

def sc(d_mm):
    return d_mm * SCALE

def add_rect(x, y, w, h, layer):
    msp.add_lwpolyline([(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)], dxfattribs={"layer": layer})

def add_text(x, y, s, h=3.0, layer="9_TEXT_TAGS", align=TextEntityAlignment.LEFT, rot=0.0):
    t = msp.add_text(s, dxfattribs={"layer": layer, "height": h, "rotation": rot})
    t.set_placement((x, y), align=align)
    return t

def add_dim_h(x1_mm, x2_mm, y_ref_mm, offset_paper_mm, label=None):
    """Horizontale Masslinie mit Masshilfslinien und Schraegstrichen (DIN 406)."""
    p1 = pt(x1_mm, y_ref_mm)
    p2 = pt(x2_mm, y_ref_mm)
    yd = p1[1] + offset_paper_mm
    # Masshilfslinien
    sgn = 1.0 if offset_paper_mm >= 0 else -1.0
    msp.add_line((p1[0], p1[1] + sgn * 1.5), (p1[0], yd + sgn * 2.0), dxfattribs={"layer": "8_BEMASSUNG"})
    msp.add_line((p2[0], p2[1] + sgn * 1.5), (p2[0], yd + sgn * 2.0), dxfattribs={"layer": "8_BEMASSUNG"})
    # Masslinie
    msp.add_line((p1[0], yd), (p2[0], yd), dxfattribs={"layer": "8_BEMASSUNG"})
    # Architektur-/DIN-Ticks
    for xp in (p1[0], p2[0]):
        msp.add_line((xp - 1.2, yd - 1.2), (xp + 1.2, yd + 1.2), dxfattribs={"layer": "8_BEMASSUNG"})
    val = label if label is not None else f"{int(round(abs(x2_mm - x1_mm)))}"
    add_text((p1[0] + p2[0]) / 2.0, yd + 1.4, val, h=2.5, layer="8_BEMASSUNG", align=TextEntityAlignment.BOTTOM_CENTER)

def add_dim_v(y1_mm, y2_mm, x_ref_mm, offset_paper_mm, label=None):
    """Vertikale Masslinie mit Masshilfslinien und Schraegstrichen."""
    p1 = pt(x_ref_mm, y1_mm)
    p2 = pt(x_ref_mm, y2_mm)
    xd = p1[0] + offset_paper_mm
    sgn = 1.0 if offset_paper_mm >= 0 else -1.0
    msp.add_line((p1[0] + sgn * 1.5, p1[1]), (xd + sgn * 2.0, p1[1]), dxfattribs={"layer": "8_BEMASSUNG"})
    msp.add_line((p2[0] + sgn * 1.5, p2[1]), (xd + sgn * 2.0, p2[1]), dxfattribs={"layer": "8_BEMASSUNG"})
    msp.add_line((xd, p1[1]), (xd, p2[1]), dxfattribs={"layer": "8_BEMASSUNG"})
    for yp in (p1[1], p2[1]):
        msp.add_line((xd - 1.2, yp - 1.2), (xd + 1.2, yp + 1.2), dxfattribs={"layer": "8_BEMASSUNG"})
    val = label if label is not None else f"{int(round(abs(y2_mm - y1_mm)))}"
    add_text(xd - 1.4, (p1[1] + p2[1]) / 2.0, val, h=2.5, layer="8_BEMASSUNG", align=TextEntityAlignment.BOTTOM_CENTER, rot=90.0)

def add_pipe_rect(x1_mm, x2_mm, y_mm, d_mm, layer):
    p = pt(x1_mm, y_mm - d_mm / 2.0)
    add_rect(p[0], p[1], sc(x2_mm - x1_mm), sc(d_mm), layer)

def add_pipe_v_rect(x_mm, y1_mm, y2_mm, d_mm, layer):
    p = pt(x_mm - d_mm / 2.0, y1_mm)
    add_rect(p[0], p[1], sc(d_mm), sc(y2_mm - y1_mm), layer)

def add_valve_top(x_start, length, y_mm, fl_d, fl_t, body_d, tag, wheel_dir=-1, tag_dy=10.5):
    # Flansche + Koerper
    add_pipe_rect(x_start, x_start + fl_t, y_mm, fl_d, "5_ARMATUREN")
    add_pipe_rect(x_start + length - fl_t, x_start + length, y_mm, fl_d, "5_ARMATUREN")
    add_pipe_rect(x_start + fl_t, x_start + length - fl_t, y_mm, body_d, "5_ARMATUREN")
    # Handrad seitlich
    xm = x_start + length / 2.0
    wy = y_mm + wheel_dir * 230
    msp.add_line(pt(xm, y_mm), pt(xm, wy), dxfattribs={"layer": "5_ARMATUREN"})
    msp.add_line(pt(xm - 190, wy), pt(xm + 190, wy), dxfattribs={"layer": "5_ARMATUREN"})
    # Tag
    pm = pt(xm, y_mm)
    add_text(pm[0], pm[1] + tag_dy, tag, h=2.6, layer="9_TEXT_TAGS", align=TextEntityAlignment.MIDDLE_CENTER)

# ===========================================================================
# 1. NORMRAHMEN (DIN EN ISO 5457)
# ===========================================================================
add_rect(0, 0, W, H, "0_RAHMEN")
add_rect(10, 10, W - 20, H - 20, "0_RAHMEN")
add_rect(18, 18, W - 36, H - 36, "0_RAHMEN")

# Raster 8 x 6
for i in range(8):
    xm = 18 + (i + 0.5) * (W - 36) / 8.0
    add_text(xm, 14.0, str(i + 1), 2.8, "0_RAHMEN", TextEntityAlignment.MIDDLE_CENTER)
    add_text(xm, H - 14.0, str(i + 1), 2.8, "0_RAHMEN", TextEntityAlignment.MIDDLE_CENTER)
    if i > 0:
        xt = 18 + i * (W - 36) / 8.0
        msp.add_line((xt, 10), (xt, 18), dxfattribs={"layer": "0_RAHMEN"})
        msp.add_line((xt, H - 18), (xt, H - 10), dxfattribs={"layer": "0_RAHMEN"})
for j in range(6):
    ym = H - 18 - (j + 0.5) * (H - 36) / 6.0
    lbl = chr(ord("A") + j)
    add_text(14.0, ym, lbl, 2.8, "0_RAHMEN", TextEntityAlignment.MIDDLE_CENTER)
    add_text(W - 14.0, ym, lbl, 2.8, "0_RAHMEN", TextEntityAlignment.MIDDLE_CENTER)
    if j > 0:
        yt = H - 18 - j * (H - 36) / 6.0
        msp.add_line((10, yt), (18, yt), dxfattribs={"layer": "0_RAHMEN"})
        msp.add_line((W - 18, yt), (W - 10, yt), dxfattribs={"layer": "0_RAHMEN"})

# Titel oben links
add_text(26, H - 30, "AUFSTELLUNGSPLAN (2D-DRAUFSICHT) – GDRA RINCHNACH (2 x 100 %)", h=5.5, layer="9_TEXT_TAGS")
add_text(26, H - 37, "Abgeleitet aus 3D-CAD (SolidCraft: gdra_anlage.sc) | Rohrmittenhoehe Centerline Z = +800 mm OKF | Alle Masse in mm", h=2.8, layer="9_TEXT_TAGS")

# Nordpfeil oben rechts
nx, ny = 545.0, 365.0
msp.add_circle((nx, ny), 10.0, dxfattribs={"layer": "0_RAHMEN"})
msp.add_lwpolyline([(nx, ny + 9.0), (nx - 4.0, ny - 6.0), (nx, ny - 2.5), (nx + 4.0, ny - 6.0), (nx, ny + 9.0)], dxfattribs={"layer": "0_RAHMEN"})
add_text(nx, ny + 12.5, "N", h=4.5, layer="0_RAHMEN", align=TextEntityAlignment.BOTTOM_CENTER)

# ===========================================================================
# 2. FUNDAMENT & ACHSEN
# ===========================================================================
p_f0 = pt(0, 0)
add_rect(p_f0[0], p_f0[1], sc(12000), sc(6500), "1_FUNDAMENT")
add_text(p_f0[0] + 4, p_f0[1] + 4, "FLACHES BETONFUNDAMENT 12.000 x 6.500 x 400 mm (OKF = ±0,000 m)", h=2.6, layer="1_FUNDAMENT")

# Mittelachsen (Schiene A, Mitte, Schiene B)
Y_A, Y_MID, Y_B = 1850.0, 3250.0, 4650.0
for y_ax, lbl in [(Y_A, "Achse Schiene A (Betrieb)"), (Y_MID, ""), (Y_B, "Achse Schiene B (Reserve)")]:
    msp.add_line(pt(-1000, y_ax), pt(13000, y_ax), dxfattribs={"layer": "7_ACHSEN"})
    if lbl:
        p_lbl = pt(12150, y_ax)
        add_text(p_lbl[0] + 18, p_lbl[1] + 1.5, lbl, h=2.4, layer="9_TEXT_TAGS")

# ATEX Feld-Schaltschrank (Nordrand Fundament)
p_sc = pt(5400, 5700)
add_rect(p_sc[0], p_sc[1], sc(1200), sc(480), "4_APPARATE")
add_text(p_sc[0] + sc(600), p_sc[1] + sc(240), "SCH-101 (ATEX)", h=2.4, layer="9_TEXT_TAGS", align=TextEntityAlignment.MIDDLE_CENTER)

# ===========================================================================
# 3. EINGANG (UNTERIRDISCH -> OBERIRDISCH) & SAMMLER H-101
# ===========================================================================
# Unterirdische Eingangspipeline (gestrichelt)
add_pipe_rect(-800, 600, Y_MID, 219.1, "6_UNTERIRDISCH")
add_text(26.0, pt(0, Y_MID)[1] + 12, "EINGANG (unterird., Z=-1.200)", h=2.4, layer="6_UNTERIRDISCH")
add_text(26.0, pt(0, Y_MID)[1] - 13, "DN 200 PN 100 | 40-60 bar(ue)", h=2.2, layer="6_UNTERIRDISCH")

# Erdübergang & KKS IJ-101 (Draufsicht: Kreise bei X=600)
msp.add_circle(pt(600, Y_MID), sc(310 / 2.0), dxfattribs={"layer": "4_APPARATE"})
msp.add_circle(pt(600, Y_MID), sc(219.1 / 2.0), dxfattribs={"layer": "2_ROHRE_HD"})
add_text(pt(600, Y_MID)[0], pt(600, Y_MID)[1] + 11.5, "IJ-101", h=2.6, layer="9_TEXT_TAGS", align=TextEntityAlignment.MIDDLE_CENTER)

# Rohr bis XV-101 + XV-101 + H-101
add_pipe_rect(600, 800, Y_MID, 219.1, "2_ROHRE_HD")
add_valve_top(800, 660, Y_MID, 420, 56, 360, "XV-101", wheel_dir=-1, tag_dy=-13.5)
add_pipe_rect(1460, 1650, Y_MID, 219.1, "2_ROHRE_HD")

# Eingangssammler H-101
add_pipe_v_rect(1650, Y_A - 110, Y_B + 110, 219.1, "2_ROHRE_HD")
add_text(pt(1650, Y_MID)[0] - 6.0, pt(1650, Y_MID)[1] + 18, "H-101", h=2.8, layer="9_TEXT_TAGS", align=TextEntityAlignment.MIDDLE_RIGHT)

# ===========================================================================
# 4. ZWEI PARALLELE 100 %-SCHIENEN (A & B)
# ===========================================================================
for suf, y, wdir, tdy in [("A", Y_A, -1, -12.0), ("B", Y_B, 1, 12.0)]:
    # H-101 -> XV-102 -> F-101
    add_pipe_rect(1650, 2000, y, 219.1, "2_ROHRE_HD")
    add_valve_top(2000, 660, y, 420, 56, 360, f"XV-102{suf}", wheel_dir=wdir, tag_dy=tdy)
    add_pipe_rect(2660, 2900, y, 219.1, "2_ROHRE_HD")

    # Patronenfilter F-101 (X=2900..4000, Mitte 3450, Ø508 / Deckel Ø580)
    add_pipe_rect(2900, 2956, y, 420, "4_APPARATE")
    add_pipe_rect(2956, 3944, y, 219.1, "2_ROHRE_HD")
    add_pipe_rect(3944, 4000, y, 420, "4_APPARATE")
    msp.add_circle(pt(3450, y), sc(580 / 2.0), dxfattribs={"layer": "4_APPARATE"})
    msp.add_circle(pt(3450, y), sc(508 / 2.0), dxfattribs={"layer": "4_APPARATE"})
    add_text(pt(3450, y)[0], pt(3450, y)[1] + tdy, f"F-101{suf}", h=2.8, layer="9_TEXT_TAGS", align=TextEntityAlignment.MIDDLE_CENTER)

    # F-101 -> E-101 + HD-Vent XV-106 bei X=4200
    add_pipe_rect(4000, 4400, y, 219.1, "2_ROHRE_HD")
    msp.add_circle(pt(4200, y), sc(70), dxfattribs={"layer": "5_ARMATUREN"})

    # Indirekter Gasvorwaermer E-101 (X=4400..7000, Mantel Ø780 x 2200, Brennerbox seitlich)
    add_pipe_rect(4400, 4456, y, 420, "4_APPARATE")
    add_pipe_rect(4456, 4600, y, 219.1, "2_ROHRE_HD")
    add_pipe_rect(4600, 6800, y, 780, "4_APPARATE")
    # Ausdehnungsdom (gestrichelt / obenliegend)
    add_pipe_rect(5050, 6350, y, 420, "4_APPARATE")
    # Brennerbox aussen
    by = (y - 390 - 480) if suf == "A" else (y + 390)
    pb = pt(5100, by)
    add_rect(pb[0], pb[1], sc(1100), sc(480), "4_APPARATE")
    # Kamin
    cy = (y - 630) if suf == "A" else (y + 630)
    msp.add_circle(pt(5650, cy), sc(100), dxfattribs={"layer": "4_APPARATE"})
    add_pipe_rect(6800, 6944, y, 219.1, "2_ROHRE_HD")
    add_pipe_rect(6944, 7000, y, 420, "4_APPARATE")
    add_text(pt(5700, y)[0], pt(5700, y)[1], f"E-101{suf} (1.000 kW)", h=2.8, layer="9_TEXT_TAGS", align=TextEntityAlignment.MIDDLE_CENTER)

    # E-101 -> SSV-101
    add_pipe_rect(7000, 7400, y, 219.1, "2_ROHRE_HD")
    # SAV SSV-101 (X=7400..8000)
    add_pipe_rect(7400, 7456, y, 420, "5_ARMATUREN")
    add_pipe_rect(7456, 7944, y, 390, "5_ARMATUREN")
    add_pipe_rect(7944, 8000, y, 420, "5_ARMATUREN")
    add_text(pt(7700, y)[0], pt(7700, y)[1] + tdy, f"SSV-101{suf}", h=2.6, layer="9_TEXT_TAGS", align=TextEntityAlignment.MIDDLE_CENTER)

    # Reduzierung DN200/150 (X=8000..8200)
    msp.add_lwpolyline([pt(8000, y - 109.5), pt(8200, y - 84.1), pt(8200, y + 84.1), pt(8000, y + 109.5), pt(8000, y - 109.5)], dxfattribs={"layer": "2_ROHRE_HD"})

    # Druckregler PCV-101 (X=8200..8700)
    add_pipe_rect(8200, 8248, y, 355, "5_ARMATUREN")
    add_pipe_rect(8248, 8652, y, 320, "5_ARMATUREN")
    add_pipe_rect(8652, 8700, y, 355, "5_ARMATUREN")
    msp.add_circle(pt(8450, y), sc(170), dxfattribs={"layer": "5_ARMATUREN"})
    add_text(pt(8450, y)[0], pt(8450, y)[1] + (-tdy * 0.95), f"PCV-101{suf}", h=2.6, layer="9_TEXT_TAGS", align=TextEntityAlignment.MIDDLE_CENTER)

    # Diffusor DN150/250 (X=8700..9000)
    msp.add_lwpolyline([pt(8700, y - 84.1), pt(9000, y - 136.5), pt(9000, y + 136.5), pt(8700, y + 84.1), pt(8700, y - 84.1)], dxfattribs={"layer": "3_ROHRE_MD"})

    # MD-Rohr + PSV-101 (X=9250) + XV-103 (X=9550..10118)
    add_pipe_rect(9000, 9550, y, 273.0, "3_ROHRE_MD")
    msp.add_circle(pt(9250, y), sc(90), dxfattribs={"layer": "5_ARMATUREN"})
    msp.add_circle(pt(9470, y), sc(90), dxfattribs={"layer": "5_ARMATUREN"})
    add_text(pt(9280, y)[0], pt(9280, y)[1] + tdy, f"PSV-101{suf}", h=2.5, layer="9_TEXT_TAGS", align=TextEntityAlignment.MIDDLE_CENTER)

    add_valve_top(9550, 568, y, 445, 48, 390, f"XV-103{suf}", wheel_dir=wdir, tag_dy=(-tdy * 0.95))
    add_pipe_rect(10118, 10450, y, 273.0, "3_ROHRE_MD")

# ===========================================================================
# 5. AUSGANGSSAMMLER H-102 + XV-104 + KKS IJ-102 + UNTERIRDISCHER AUSGANG
# ===========================================================================
add_pipe_v_rect(10450, Y_A - 136.5, Y_B + 136.5, 273.0, "3_ROHRE_MD")
add_text(pt(10450, Y_MID)[0] + 6.0, pt(10450, Y_MID)[1] + 18, "H-102", h=2.8, layer="9_TEXT_TAGS", align=TextEntityAlignment.MIDDLE_LEFT)

add_pipe_rect(10450, 10650, Y_MID, 273.0, "3_ROHRE_MD")
add_valve_top(10650, 568, Y_MID, 445, 48, 390, "XV-104", wheel_dir=-1, tag_dy=10.5)
add_pipe_rect(11218, 11500, Y_MID, 273.0, "3_ROHRE_MD")

# Erdübergang & KKS IJ-102
msp.add_circle(pt(11500, Y_MID), sc(365 / 2.0), dxfattribs={"layer": "4_APPARATE"})
msp.add_circle(pt(11500, Y_MID), sc(273.0 / 2.0), dxfattribs={"layer": "3_ROHRE_MD"})
add_text(pt(11500, Y_MID)[0], pt(11500, Y_MID)[1] + 10.5, "IJ-102", h=2.6, layer="9_TEXT_TAGS", align=TextEntityAlignment.MIDDLE_CENTER)

# Unterirdische Ausgangspipeline (gestrichelt)
add_pipe_rect(11500, 12800, Y_MID, 273.0, "6_UNTERIRDISCH")
add_text(pt(12900, Y_MID)[0], pt(12900, Y_MID)[1] + 7, "AUSGANG (unterird., Z=-1.200)", h=2.4, layer="6_UNTERIRDISCH")
add_text(pt(12900, Y_MID)[0], pt(12900, Y_MID)[1] - 7, "DN 250 PN 40 | 30 bar(ue), >=5 C", h=2.2, layer="6_UNTERIRDISCH")

# ===========================================================================
# 6. HAUPTBEMASSUNG (DIN 406)
# ===========================================================================
# Gesamtlänge & Teilmaße Fundament (unten)
add_dim_h(0, 12000, 0, -26.0, "12.000 (Fundamentlaenge)")
add_dim_h(0, 600, 0, -14.0)
add_dim_h(600, 1650, 0, -14.0)
add_dim_h(1650, 3450, 0, -14.0)
add_dim_h(3450, 5700, 0, -14.0)
add_dim_h(5700, 7700, 0, -14.0)
add_dim_h(7700, 8450, 0, -14.0)
add_dim_h(8450, 10450, 0, -14.0)
add_dim_h(10450, 11500, 0, -14.0)
add_dim_h(11500, 12000, 0, -14.0)

# Breite & Schienenabstaende (links)
add_dim_v(0, 6500, 0, -28.0, "6.500")
add_dim_v(0, Y_A, 0, -15.0)
add_dim_v(Y_A, Y_B, 0, -15.0, "2.800")
add_dim_v(Y_B, 6500, 0, -15.0)

# ===========================================================================
# 7. LEGENDE & HINWEISE (unten links)
# ===========================================================================
add_rect(26, 26, 260, 76, "10_SCHRIFTFELD")
add_text(30, 95, "AUFSTELLUNGS- & AUSFUEHRUNGSHINWEISE", h=3.2, layer="10_SCHRIFTFELD")
msp.add_line((26, 91), (286, 91), dxfattribs={"layer": "10_SCHRIFTFELD"})
ga_notes = [
    "1. Fundament: Flaches Stahlbetonfundament 12.000 x 6.500 x 400 mm, OKF = ±0,000 m.",
    "2. Rohrmittenhoehe (Centerline) aller oberirdischen Hauptleitungen: Z = +800 mm OKF.",
    "3. Unterirdische Pipeline-Anbindung (West/Ost) auf Z = -1.200 mm mit KKS-Isolierstuecken.",
    "4. Redundanz 2 x 100 %: Schiene A (Y = 1.850) Betrieb, Schiene B (Y = 4.650) Reserve.",
    "5. Schienenabstand 2.800 mm ermoeglicht freien Bedien- und Wartungszugang (Filter/Brenner).",
    "6. Ausblaseleitungen (XV-106A/B DN 50, PSV-101A/B DN 80) muenden auf Z = +3.200 mm.",
    "7. Standort: Rinchnach (Bay. Wald), Aussenaufstellung, Werkstoff P355NL1 (-40 degC).",
]
for idx, ln in enumerate(ga_notes):
    add_text(30, 84 - idx * 8.2, ln, h=2.4, layer="10_SCHRIFTFELD")

# ===========================================================================
# 8. SCHRIFTFELD nach DIN EN ISO 7200 (unten rechts)
# ===========================================================================
TX, TY, TW, TH = 386.0, 26.0, 182.0, 68.0
add_rect(TX, TY, TW, TH, "10_SCHRIFTFELD")
msp.add_line((TX, TY + 16), (TX + TW, TY + 16), dxfattribs={"layer": "10_SCHRIFTFELD"})
msp.add_line((TX, TY + 32), (TX + TW, TY + 32), dxfattribs={"layer": "10_SCHRIFTFELD"})
msp.add_line((TX, TY + 52), (TX + TW, TY + 52), dxfattribs={"layer": "10_SCHRIFTFELD"})
msp.add_line((TX + 115, TY), (TX + 115, TY + TH), dxfattribs={"layer": "10_SCHRIFTFELD"})
msp.add_line((TX + 55, TY), (TX + 55, TY + 32), dxfattribs={"layer": "10_SCHRIFTFELD"})
msp.add_line((TX + 150, TY), (TX + 150, TY + 32), dxfattribs={"layer": "10_SCHRIFTFELD"})

add_text(TX + 3, TY + 63, "Planungsbuero / Firma (Beispiel):", 2.0, "10_SCHRIFTFELD")
add_text(TX + 3, TY + 55.5, "Bavaria Gas Engineering GmbH", 3.6, "10_SCHRIFTFELD")
add_text(TX + 118, TY + 63, "Dokumentart:", 2.0, "10_SCHRIFTFELD")
add_text(TX + 118, TY + 55.5, "2D-Aufstellungsplan", 3.2, "10_SCHRIFTFELD")

add_text(TX + 3, TY + 47, "Benennung:", 2.0, "10_SCHRIFTFELD")
add_text(TX + 3, TY + 40.5, "GDRA Rinchnach (2 x 100 %)", 3.8, "10_SCHRIFTFELD")
add_text(TX + 3, TY + 34.5, "Draufsicht / General Arrangement", 2.6, "10_SCHRIFTFELD")
add_text(TX + 118, TY + 47, "Zeichnungsnummer:", 2.0, "10_SCHRIFTFELD")
add_text(TX + 118, TY + 39.5, "GDRA-GA-001", 4.0, "10_SCHRIFTFELD")
add_text(TX + 118, TY + 34.0, "Proj.: BGE-2026-GDRA-01", 2.2, "10_SCHRIFTFELD")

add_text(TX + 3, TY + 27.5, "Erstellt / Datum:", 1.9, "10_SCHRIFTFELD")
add_text(TX + 3, TY + 20.5, "AI-Eng / 20.12.2026", 2.5, "10_SCHRIFTFELD")
add_text(TX + 58, TY + 27.5, "Regelwerk:", 1.9, "10_SCHRIFTFELD")
add_text(TX + 58, TY + 20.5, "DVGW G 491 / EN 13480", 2.4, "10_SCHRIFTFELD")
add_text(TX + 118, TY + 27.5, "Massstab:", 1.9, "10_SCHRIFTFELD")
add_text(TX + 118, TY + 20.5, "1 : 35", 3.2, "10_SCHRIFTFELD")
add_text(TX + 153, TY + 27.5, "Rev.:", 1.9, "10_SCHRIFTFELD")
add_text(TX + 153, TY + 20.5, "A", 3.2, "10_SCHRIFTFELD")

add_text(TX + 3, TY + 11.5, "Format:", 1.9, "10_SCHRIFTFELD")
add_text(TX + 3, TY + 4.5, "DIN A2 Quer", 2.6, "10_SCHRIFTFELD")
add_text(TX + 58, TY + 11.5, "Einheit / Norm:", 1.9, "10_SCHRIFTFELD")
add_text(TX + 58, TY + 4.5, "mm / DIN EN ISO 7200", 2.5, "10_SCHRIFTFELD")
add_text(TX + 118, TY + 11.5, "Status:", 1.9, "10_SCHRIFTFELD")
add_text(TX + 118, TY + 4.5, "Basic Eng.", 2.5, "10_SCHRIFTFELD")
add_text(TX + 153, TY + 11.5, "Blatt:", 1.9, "10_SCHRIFTFELD")
add_text(TX + 153, TY + 4.5, "1 / 1", 2.8, "10_SCHRIFTFELD")

os.makedirs("05_zeichnungen_2d", exist_ok=True)
out_dxf = "05_zeichnungen_2d/draufsicht.dxf"
doc.saveas(out_dxf)
print(f"Wrote {out_dxf}")
