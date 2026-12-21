"""
Erzeugt eine normgerechte Rohrisometrie nach DIN EN ISO 6412-2
fuer den Prozessstrang Schiene A (Leitung NG-101A-DN200 / NG-201A-DN250)
vom Eingangssammler H-101 bis Ausgangssammler H-102 inkl. Entspannungs- und SBV-Abzweig,
Koordinaten, Hoehenkoten, Schweissnaht-/Flanschkennzeichnung und Stueckliste (MTO).
Blattformat: DIN A3 Quer (420 x 297 mm), Schriftfeld DIN EN ISO 7200.
Konvertierung nach .dwg, .pdf und .png erfolgt anschliessend ueber CADCraft (cadcraft-cli).
"""

import math
import os
import ezdxf
from ezdxf.enums import TextEntityAlignment

doc = ezdxf.new("R2010")
doc.units = ezdxf.units.MM
msp = doc.modelspace()

if "DASHED" not in doc.linetypes:
    doc.linetypes.add("DASHED", pattern=[4.0, 2.5, -1.5])

LAYERS = {
    "0_RAHMEN":     (7, 30, "Continuous"),
    "1_ROHR_HAUPT": (5, 50, "Continuous"),
    "2_ROHR_ABZW":  (3, 35, "Continuous"),
    "3_ARMATUREN":  (1, 30, "Continuous"),
    "4_FLANSCHE":   (7, 30, "Continuous"),
    "5_BEMASSUNG":  (7, 18, "Continuous"),
    "6_TEXT":       (7, 18, "Continuous"),
    "7_MTO":        (7, 20, "Continuous"),
    "8_REF":        (9, 15, "DASHED"),
}
for name, (c, lw, lt) in LAYERS.items():
    if name not in doc.layers:
        doc.layers.add(name, color=c, lineweight=lw, linetype=lt)

W, H = 420.0, 297.0
COS30 = math.cos(math.radians(30.0))
SIN30 = math.sin(math.radians(30.0))

# Isometrische Projektion:
# +X (Ost, Stroemungsrichtung) -> rechts-unten (-30 deg) oder rechts-oben (+30 deg)?
# Standard DIN EN ISO 6412-2: Nord = links-oben (+150 deg), Ost = rechts-oben (+30 deg), Z = senkrecht (+90 deg)
# Damit verlaeuft die Hauptleitung (+X = Ost) sauber von links-unten nach rechts-oben (+30 deg)!
ISO_OX, ISO_OY = 44.0, 62.0
ISO_SCALE = 0.022  # 8.800 mm X -> ~167 mm horizontal, sauberer Abstand zur MTO-Tabelle

def iso(x_mm, y_mm, z_mm):
    # Relativ zu Startpunkt (1650, 1850, 800)
    dx = (x_mm - 1650.0) * ISO_SCALE
    dy = (y_mm - 1850.0) * ISO_SCALE
    dz = (z_mm - 800.0) * ISO_SCALE * 1.45  # leichte vertikale Betonung fuer Lesbarkeit der Steigleitungen
    px = ISO_OX + dx * COS30 - dy * COS30
    py = ISO_OY + dx * SIN30 + dy * SIN30 + dz
    return (px, py)

def add_rect(x, y, w, h, layer):
    msp.add_lwpolyline([(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)], dxfattribs={"layer": layer})

def add_text(x, y, s, h=2.4, layer="6_TEXT", align=TextEntityAlignment.LEFT, rot=0.0):
    t = msp.add_text(s, dxfattribs={"layer": layer, "height": h, "rotation": rot})
    t.set_placement((x, y), align=align)
    return t

def add_iso_flange(x, y, z, r=3.2):
    """Flanschpaar senkrecht zur X-Rohrachse."""
    p = iso(x, y, z)
    # Normalenrichtung zur +30-deg-Achse ist 120 deg (-0.5, 0.866)
    nx, ny = -0.5 * r, 0.866 * r
    dx, dy = 0.866 * 0.8, 0.5 * 0.8
    msp.add_line((p[0] - dx - nx, p[1] - dy - ny), (p[0] - dx + nx, p[1] - dy + ny), dxfattribs={"layer": "4_FLANSCHE"})
    msp.add_line((p[0] + dx - nx, p[1] + dy - ny), (p[0] + dx + nx, p[1] + dy + ny), dxfattribs={"layer": "4_FLANSCHE"})

def add_weld_dot(x, y, z, label=None):
    p = iso(x, y, z)
    msp.add_circle(p, 0.9, dxfattribs={"layer": "4_FLANSCHE"})
    if label:
        add_text(p[0] + 1.2, p[1] - 3.2, label, h=1.8, layer="6_TEXT")

def add_iso_valve(x1, x2, y, z, tag, sub="", wheel=True):
    """Bowtie-Ventilsymbol entlang X-Achse zwischen x1 und x2."""
    p1 = iso(x1, y, z)
    p2 = iso(x2, y, z)
    pm = ((p1[0] + p2[0]) / 2.0, (p1[1] + p2[1]) / 2.0)
    # Quervektor
    nx, ny = -0.5 * 3.0, 0.866 * 3.0
    add_iso_flange(x1, y, z)
    add_iso_flange(x2, y, z)
    msp.add_lwpolyline([
        (p1[0] - nx, p1[1] - ny), (p1[0] + nx, p1[1] + ny),
        (p2[0] - nx, p2[1] - ny), (p2[0] + nx, p2[1] + ny),
        (p1[0] - nx, p1[1] - ny)
    ], dxfattribs={"layer": "3_ARMATUREN"})
    # Spindel & Handrad nach oben
    msp.add_line(pm, (pm[0], pm[1] + 6.5), dxfattribs={"layer": "3_ARMATUREN"})
    if wheel:
        msp.add_line((pm[0] - 3.0, pm[1] + 6.5), (pm[0] + 3.0, pm[1] + 6.5), dxfattribs={"layer": "3_ARMATUREN"})
    else:
        add_rect(pm[0] - 2.2, pm[1] + 6.5, 4.4, 3.5, "3_ARMATUREN")
    add_text(pm[0], pm[1] + 11.5, tag, h=2.4, layer="6_TEXT", align=TextEntityAlignment.BOTTOM_CENTER)
    if sub:
        add_text(pm[0], pm[1] + 8.6, sub, h=1.8, layer="6_TEXT", align=TextEntityAlignment.BOTTOM_CENTER)

def add_iso_dim(x1, x2, y, z, offset_z_mm, label):
    """Isometrische Masskette parallel zur X-Achse."""
    p1 = iso(x1, y, z)
    p2 = iso(x2, y, z)
    d1 = iso(x1, y, z + offset_z_mm)
    d2 = iso(x2, y, z + offset_z_mm)
    msp.add_line(p1, d1, dxfattribs={"layer": "5_BEMASSUNG"})
    msp.add_line(p2, d2, dxfattribs={"layer": "5_BEMASSUNG"})
    msp.add_line(d1, d2, dxfattribs={"layer": "5_BEMASSUNG"})
    for dp in (d1, d2):
        msp.add_line((dp[0] - 1.0, dp[1] - 1.0), (dp[0] + 1.0, dp[1] + 1.0), dxfattribs={"layer": "5_BEMASSUNG"})
    pm = ((d1[0] + d2[0]) / 2.0, (d1[1] + d2[1]) / 2.0)
    add_text(pm[0], pm[1] - 3.2, label, h=2.1, layer="5_BEMASSUNG", align=TextEntityAlignment.TOP_CENTER, rot=30.0)

# ===========================================================================
# 1. RAHMEN (DIN A3 QUER) & NORDPFEIL
# ===========================================================================
add_rect(0, 0, W, H, "0_RAHMEN")
add_rect(8, 8, W - 16, H - 16, "0_RAHMEN")

add_text(14, H - 16, "ROHRISOMETRIE (DIN EN ISO 6412-2) – STRANG SCHIENE A (NG-101A / NG-201A)", h=4.2, layer="6_TEXT")
add_text(14, H - 22, "GDRA Rinchnach 2 x 100 % | Von Eingangssammler H-101 bis Ausgangssammler H-102 | Centerline EL +800 mm OKF", h=2.3, layer="6_TEXT")

# Isometrischer Nordpfeil (oben links)
nx, ny = 34.0, 245.0
msp.add_line((nx, ny), (nx - 14 * COS30, ny + 14 * SIN30), dxfattribs={"layer": "0_RAHMEN"})
msp.add_lwpolyline([(nx - 14 * COS30, ny + 14 * SIN30), (nx - 10 * COS30 + 1.5, ny + 10 * SIN30 + 2.0), (nx - 10 * COS30 - 1.5, ny + 10 * SIN30 - 1.5), (nx - 14 * COS30, ny + 14 * SIN30)], dxfattribs={"layer": "0_RAHMEN"})
add_text(nx - 16 * COS30, ny + 16 * SIN30 + 2.0, "N", h=4.0, layer="0_RAHMEN", align=TextEntityAlignment.BOTTOM_CENTER)
# Achsenkreuz klein (O, Z)
msp.add_line((nx, ny), (nx + 10 * COS30, ny + 10 * SIN30), dxfattribs={"layer": "8_REF"})
add_text(nx + 11 * COS30, ny + 11 * SIN30, "O (+X)", h=2.0, layer="8_REF")
msp.add_line((nx, ny), (nx, ny + 10), dxfattribs={"layer": "8_REF"})
add_text(nx, ny + 11, "+Z", h=2.0, layer="8_REF", align=TextEntityAlignment.BOTTOM_CENTER)

# ===========================================================================
# 2. HAUPTSTRANG SCHIENE A (Y = 1850, Z = 800, X = 1650 .. 10450)
# ===========================================================================
Y = 1850.0
Z = 800.0

# Referenz: Eingangssammler H-101 (gestrichelt)
msp.add_line(iso(1650, Y - 500, Z), iso(1650, Y + 800, Z), dxfattribs={"layer": "8_REF"})
p_h1 = iso(1650, Y + 800, Z)
add_text(p_h1[0], p_h1[1] + 2, "Anschluss H-101 (DN 200)", h=2.2, layer="8_REF")
add_text(iso(1650, Y, Z)[0] - 2, iso(1650, Y, Z)[1] - 5, "E 1650 / N 1850 / EL +800", h=2.0, layer="6_TEXT", align=TextEntityAlignment.TOP_RIGHT)

# Referenz: Ausgangssammler H-102 (gestrichelt)
msp.add_line(iso(10450, Y - 500, Z), iso(10450, Y + 800, Z), dxfattribs={"layer": "8_REF"})
p_h2 = iso(10450, Y + 800, Z)
add_text(p_h2[0], p_h2[1] + 2, "Anschluss H-102 (DN 250)", h=2.2, layer="8_REF")
add_text(iso(10450, Y, Z)[0] + 2, iso(10450, Y, Z)[1] - 5, "E 10450 / N 1850", h=1.9, layer="6_TEXT", align=TextEntityAlignment.TOP_LEFT)
add_text(iso(10450, Y, Z)[0] + 2, iso(10450, Y, Z)[1] - 8.5, "EL +800 mm", h=1.9, layer="6_TEXT", align=TextEntityAlignment.TOP_LEFT)

# Rohrabschnitte HD (DN 200, X = 1650..8000)
for xa, xb in [(1650, 2000), (2660, 2900), (4000, 4400), (7000, 7400)]:
    msp.add_line(iso(xa, Y, Z), iso(xb, Y, Z), dxfattribs={"layer": "1_ROHR_HAUPT"})

# Schweissnaehte
for idx, xw in enumerate([1650, 1940, 2720, 2840, 4060, 4340, 7060, 7340, 8000, 8200, 8700, 9000, 9490, 10180, 10450], 1):
    add_weld_dot(xw, Y, Z, f"W{idx}" if idx in (1, 5, 9, 12, 15) else None)

# 1) Kugelhahn XV-102A (X=2000..2660)
add_iso_valve(2000, 2660, Y, Z, "XV-102A", "DN200 Cl.600", wheel=True)

# 2) Patronenfilter F-101A (X=2900..4000, gestrichelt als Apparat in Isometrie)
add_iso_flange(2900, Y, Z)
add_iso_flange(4000, Y, Z)
msp.add_line(iso(2900, Y, Z), iso(4000, Y, Z), dxfattribs={"layer": "8_REF"})
pf_bot = iso(3450, Y, 300)
pf_top = iso(3450, Y, 1850)
add_rect(pf_bot[0] - 5.5, pf_bot[1], 11.0, pf_top[1] - pf_bot[1], "8_REF")
add_text(pf_top[0] - 4, pf_top[1] + 2.5, "F-101A", h=2.4, layer="6_TEXT", align=TextEntityAlignment.BOTTOM_CENTER)
# Kondensatablass XV-105A nach unten
msp.add_line(iso(3450, Y, 300), iso(3450, Y, 50), dxfattribs={"layer": "2_ROHR_ABZW"})
add_text(iso(3450, Y, 50)[0] + 2, iso(3450, Y, 50)[1], "XV-105A (DN50 Ablass)", h=1.9, layer="6_TEXT")

# 3) HD-Entspannung XV-106A (X=4200, Steigleitung DN50 bis EL +3.200)
msp.add_line(iso(4200, Y, Z), iso(4200, Y, 2600), dxfattribs={"layer": "2_ROHR_ABZW"})
p_v1 = iso(4200, Y, 1300)
msp.add_lwpolyline([(p_v1[0]-2, p_v1[1]-3), (p_v1[0]+2, p_v1[1]-3), (p_v1[0]-2, p_v1[1]+3), (p_v1[0]+2, p_v1[1]+3), (p_v1[0]-2, p_v1[1]-3)], dxfattribs={"layer": "3_ARMATUREN"})
add_text(p_v1[0] - 3, p_v1[1], "XV-106A", h=2.1, layer="6_TEXT", align=TextEntityAlignment.MIDDLE_RIGHT)
add_text(iso(4200, Y, 2600)[0], iso(4200, Y, 2600)[1] + 2, "VENT HD DN50 (EL +3.200)", h=2.0, layer="2_ROHR_ABZW", align=TextEntityAlignment.BOTTOM_CENTER)

# 4) Indirekter Gasvorwaermer E-101A (X=4400..7000, Apparatesymbol)
add_iso_flange(4400, Y, Z)
add_iso_flange(7000, Y, Z)
msp.add_line(iso(4400, Y, Z), iso(7000, Y, Z), dxfattribs={"layer": "8_REF"})
pe1 = iso(4600, Y, Z)
pe2 = iso(6800, Y, Z)
nx, ny = -0.5 * 8.0, 0.866 * 8.0
msp.add_lwpolyline([
    (pe1[0] - nx, pe1[1] - ny), (pe2[0] - nx, pe2[1] - ny),
    (pe2[0] + nx, pe2[1] + ny), (pe1[0] + nx, pe1[1] + ny),
    (pe1[0] - nx, pe1[1] - ny)
], dxfattribs={"layer": "8_REF"})
pe_m = iso(5700, Y, Z)
add_text(pe_m[0] + 4, pe_m[1] + 12.0, "E-101A (1.000 kW)", h=2.4, layer="6_TEXT", align=TextEntityAlignment.BOTTOM_CENTER)

# 5) SAV SSV-101A (X=7400..8000)
add_iso_valve(7400, 8000, Y, Z, "SSV-101A", "HON 711", wheel=False)

# 6) Reduzierung DN200/150 (X=8000..8200)
pr1, pr2 = iso(8000, Y, Z), iso(8200, Y, Z)
msp.add_line(pr1, pr2, dxfattribs={"layer": "1_ROHR_HAUPT"})
msp.add_lwpolyline([
    (pr1[0] - 1.5, pr1[1] + 2.6), (pr1[0] + 1.5, pr1[1] - 2.6),
    (pr2[0] + 0.9, pr2[1] - 1.5), (pr2[0] - 0.9, pr2[1] + 1.5),
    (pr1[0] - 1.5, pr1[1] + 2.6)
], dxfattribs={"layer": "1_ROHR_HAUPT"})

# 7) Druckregler PCV-101A (X=8200..8700)
add_iso_valve(8200, 8700, Y, Z, "PCV-101A", "HON 512 DN150", wheel=False)

# 8) Diffusor DN150/250 (X=8700..9000)
pd1, pd2 = iso(8700, Y, Z), iso(9000, Y, Z)
msp.add_line(pd1, pd2, dxfattribs={"layer": "1_ROHR_HAUPT"})
msp.add_lwpolyline([
    (pd1[0] - 0.9, pd1[1] + 1.5), (pd1[0] + 0.9, pd1[1] - 1.5),
    (pd2[0] + 1.8, pd2[1] - 3.1), (pd2[0] - 1.8, pd2[1] + 3.1),
    (pd1[0] - 0.9, pd1[1] + 1.5)
], dxfattribs={"layer": "1_ROHR_HAUPT"})

# 9) MD-Rohr + SBV PSV-101A (X=9250) + XV-103A (X=9550..10118) + bis H-102
msp.add_line(iso(9000, Y, Z), iso(9550, Y, Z), dxfattribs={"layer": "1_ROHR_HAUPT"})
# SBV Abzweig nach oben + Ausblaseleitung DN 80 bis EL +3.200
msp.add_line(iso(9250, Y, Z), iso(9250, Y, 1300), dxfattribs={"layer": "2_ROHR_ABZW"})
msp.add_line(iso(9250, Y, 1300), iso(9470, Y, 1300), dxfattribs={"layer": "2_ROHR_ABZW"})
msp.add_line(iso(9470, Y, 1300), iso(9470, Y, 2600), dxfattribs={"layer": "2_ROHR_ABZW"})
p_psv = iso(9250, Y, 1300)
msp.add_circle(p_psv, 2.2, dxfattribs={"layer": "3_ARMATUREN"})
add_text(p_psv[0] - 3.5, p_psv[1] + 2.0, "PSV-101A (33 bar)", h=2.1, layer="6_TEXT", align=TextEntityAlignment.MIDDLE_RIGHT)
add_text(iso(9470, Y, 2600)[0], iso(9470, Y, 2600)[1] + 2.0, "SBV DN80 (EL +3.200)", h=2.0, layer="2_ROHR_ABZW", align=TextEntityAlignment.BOTTOM_CENTER)

add_iso_valve(9550, 10118, Y, Z, "XV-103A", "DN250 Cl.300", wheel=True)
msp.add_line(iso(10118, Y, Z), iso(10450, Y, Z), dxfattribs={"layer": "1_ROHR_HAUPT"})

# ===========================================================================
# 3. ISOMETRISCHE MASSKETTEN (UNTERHALB DER LEITUNG)
# ===========================================================================
add_iso_dim(1650, 2000, Y, Z, -420, "350")
add_iso_dim(2000, 2660, Y, Z, -420, "660")
add_iso_dim(2660, 2900, Y, Z, -420, "240")
add_iso_dim(2900, 4000, Y, Z, -420, "1100")
add_iso_dim(4000, 4400, Y, Z, -420, "400")
add_iso_dim(4400, 7000, Y, Z, -420, "2600")
add_iso_dim(7000, 7400, Y, Z, -420, "400")
add_iso_dim(7400, 8000, Y, Z, -420, "600")
add_iso_dim(8000, 8700, Y, Z, -420, "700")
add_iso_dim(8700, 9550, Y, Z, -420, "850")
add_iso_dim(9550, 10118, Y, Z, -420, "568")
add_iso_dim(10118, 10450, Y, Z, -420, "332")
add_iso_dim(1650, 10450, Y, Z, -860, "GESAMTLAENGE STRANG A = 8.800 mm")

# ===========================================================================
# 4. STUECKLISTE / MTO (RECHTE SEITE)
# ===========================================================================
MX, MY, MW, MH = 274.0, 96.0, 134.0, 189.0
add_rect(MX, MY, MW, MH, "7_MTO")
add_text(MX + 3, MY + MH - 5.5, "STUECKLISTE / MTO – STRANG SCHIENE A", h=3.0, layer="7_MTO")
msp.add_line((MX, MY + MH - 9), (MX + MW, MY + MH - 9), dxfattribs={"layer": "7_MTO"})

# Tabellenkopf
cols_x = [MX, MX + 10, MX + 68, MX + 86, MX + 114, MX + MW]
hdrs = ["Pos", "Bauteil / Beschreibung", "DN", "Werkst./PN", "Menge"]
for cx in cols_x[1:-1]:
    msp.add_line((cx, MY), (cx, MY + MH - 9), dxfattribs={"layer": "7_MTO"})
msp.add_line((MX, MY + MH - 16), (MX + MW, MY + MH - 16), dxfattribs={"layer": "7_MTO"})
for i, h_txt in enumerate(hdrs):
    add_text(cols_x[i] + 1.5, MY + MH - 13.5, h_txt, h=2.1, layer="7_MTO")

mto_items = [
    ("1", "Rohr nahtlos 219,1 x 8,0", "DN200", "P355NL1/PN100", "1,4 m"),
    ("2", "Rohr nahtlos 273,0 x 6,3", "DN250", "P355NL1/PN40", "0,9 m"),
    ("3", "Rohr nahtlos 60,3 x 3,6 (Vent)", "DN50", "P355NL1/PN100", "2,4 m"),
    ("4", "Rohr nahtlos 88,9 x 4,0 (SBV)", "DN80", "P355NL1/PN40", "2,2 m"),
    ("5", "Vorschweissflansch Cl.600 RF", "DN200", "A350 LF2", "8 St."),
    ("6", "Vorschweissflansch Cl.600 RF", "DN150", "A350 LF2", "2 St."),
    ("7", "Vorschweissflansch Cl.300 RF", "DN250", "A350 LF2", "2 St."),
    ("8", "Konz. Reduzierung 219,1/168,3", "200/150", "P355NL1", "1 St."),
    ("9", "Konz. Diffusor 168,3/273,0", "150/250", "P355NL1", "1 St."),
    ("10", "T-Stueck Abzweig DN200/50", "200/50", "P355NL1", "1 St."),
    ("11", "T-Stueck Abzweig DN250/50", "250/50", "P355NL1", "1 St."),
    ("12", "Bogen 90 deg R=1,5D DN80", "DN80", "P355NL1", "1 St."),
    ("13", "Kugelhahn XV-102A (Boehmer)", "DN200", "Cl.600 RF", "1 St."),
    ("14", "Patronenfilter F-101A (Fiorent.)", "DN200", "Cl.600 RF", "1 St."),
    ("15", "Gasvorwaermer E-101A (HEAT)", "DN200", "1.000 kW", "1 St."),
    ("16", "SAV SSV-101A (RMG HON 711)", "DN200", "Cl.600 RF", "1 St."),
    ("17", "Druckregler PCV-101A (HON 512)", "DN150", "Cl.600 RF", "1 St."),
    ("18", "SBV PSV-101A (LESER 441)", "50/80", "PN40/33 bar", "1 St."),
    ("19", "Kugelhahn XV-103A (Boehmer)", "DN250", "Cl.300 RF", "1 St."),
    ("20", "Vent-Kugelhahn XV-105A/106A", "DN50", "Cl.600 RF", "2 St."),
    ("21", "Spir.-Dichtungen + Stiftschr.", "Div.", "Graphit/A4", "1 Satz"),
]
y_row = MY + MH - 22.0
for item in mto_items:
    for i, val in enumerate(item):
        add_text(cols_x[i] + 1.5, y_row, val, h=1.9, layer="7_MTO")
    msp.add_line((MX, y_row - 2.0), (MX + MW, y_row - 2.0), dxfattribs={"layer": "8_REF"})
    y_row -= 7.8

# ===========================================================================
# 5. SCHRIFTFELD nach DIN EN ISO 7200 (unten rechts)
# ===========================================================================
TX, TY, TW, TH = 274.0, 12.0, 134.0, 78.0
add_rect(TX, TY, TW, TH, "0_RAHMEN")
msp.add_line((TX, TY + 20), (TX + TW, TY + 20), dxfattribs={"layer": "0_RAHMEN"})
msp.add_line((TX, TY + 40), (TX + TW, TY + 40), dxfattribs={"layer": "0_RAHMEN"})
msp.add_line((TX, TY + 62), (TX + TW, TY + 62), dxfattribs={"layer": "0_RAHMEN"})
msp.add_line((TX + 78, TY), (TX + 78, TY + TH), dxfattribs={"layer": "0_RAHMEN"})
msp.add_line((TX + 108, TY), (TX + 108, TY + 40), dxfattribs={"layer": "0_RAHMEN"})

add_text(TX + 3, TY + 73.5, "Planungsbuero (Beispiel):", 1.8, "6_TEXT")
add_text(TX + 3, TY + 66.0, "Bavaria Gas Engineering GmbH", 3.0, "6_TEXT")
add_text(TX + 80, TY + 73.5, "Dokumentart:", 1.8, "6_TEXT")
add_text(TX + 80, TY + 66.0, "Rohrisometrie", 2.9, "6_TEXT")

add_text(TX + 3, TY + 56.5, "Benennung:", 1.8, "6_TEXT")
add_text(TX + 3, TY + 49.5, "Schiene A (NG-101A/201A)", 2.5, "6_TEXT")
add_text(TX + 3, TY + 43.0, "GDRA Rinchnach | PS 70 / 40 bar", 2.2, "6_TEXT")
add_text(TX + 80, TY + 56.5, "Zeichnungsnummer:", 1.8, "6_TEXT")
add_text(TX + 80, TY + 49.0, "GDRA-ISO-101A", 3.2, "6_TEXT")
add_text(TX + 80, TY + 43.0, "Proj.: BGE-2026-GDRA-01", 2.0, "6_TEXT")

add_text(TX + 3, TY + 34.5, "Werkstoff / Pruefung:", 1.8, "6_TEXT")
add_text(TX + 3, TY + 25.5, "P355NL1 | EN 13480 | 100 % ZfP", 2.3, "6_TEXT")
add_text(TX + 80, TY + 34.5, "Massstab:", 1.8, "6_TEXT")
add_text(TX + 80, TY + 25.5, "o. M.", 2.8, "6_TEXT")
add_text(TX + 110, TY + 34.5, "Rev.:", 1.8, "6_TEXT")
add_text(TX + 110, TY + 25.5, "A", 2.8, "6_TEXT")

add_text(TX + 3, TY + 14.5, "Erstellt / Norm:", 1.8, "6_TEXT")
add_text(TX + 3, TY + 6.0, "AI-Eng 20.12.2026 | ISO 6412-2", 2.3, "6_TEXT")
add_text(TX + 80, TY + 14.5, "Format:", 1.8, "6_TEXT")
add_text(TX + 80, TY + 6.0, "DIN A3", 2.5, "6_TEXT")
add_text(TX + 110, TY + 14.5, "Blatt:", 1.8, "6_TEXT")
add_text(TX + 110, TY + 6.0, "1 / 1", 2.5, "6_TEXT")

os.makedirs("06_isometrie", exist_ok=True)
out_dxf = "06_isometrie/isometrie_strang_a.dxf"
doc.saveas(out_dxf)
print(f"Wrote {out_dxf}")
