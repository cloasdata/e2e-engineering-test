"""
Erzeugt eine bemaßte 2D-Draufsicht (Aufstellungsplan / General Arrangement) aus 01_auslegung/master_data.json
im Format ISO A2 quer (594 x 420 mm), Maßstab 1:25, mit Zeichnungsrahmen (DIN EN ISO 5457)
und Schriftfeld (DIN EN ISO 7200).
Ausgabe: 05_zeichnungen_2d/draufsicht.dxf (wird anschließend in CADCraft als .dwg und .pdf gespeichert & geprüft).
"""

import json
import math
from pathlib import Path
import ezdxf
from ezdxf.enums import TextEntityAlignment

ROOT = Path(__file__).resolve().parent.parent
M = json.loads((ROOT / "01_auslegung" / "master_data.json").read_text(encoding="utf-8"))

doc = ezdxf.new("R2018", setup=True)
msp = doc.modelspace()

# Sheet ISO A2 landscape: 594 x 420 mm
SW, SH = 594.0, 420.0
SCALE = 1.0 / 25.0  # 1:25 -> 1000 mm real = 40 mm on sheet
# Map plant origin (X=0, Y=0) onto paper so X=-1400..10200 fits cleanly in x=45..520, Y=-2900..2500 in y=145..365
OX = 102.0
OY = 252.0

def px(x_mm: float) -> float:
    return OX + x_mm * SCALE

def py(y_mm: float) -> float:
    return OY + y_mm * SCALE

def pt(x_mm: float, y_mm: float):
    return (px(x_mm), py(y_mm))

# Layers (AutoCAD ACI colors)
LAYERS = {
    "BORDER":      (7, "CONTINUOUS", 50),
    "TITLEBLOCK":  (7, "CONTINUOUS", 25),
    "FOUNDATION":  (8, "CONTINUOUS", 30),
    "SKID_STEEL":  (252, "CONTINUOUS", 35),
    "SKID_SPLIT":  (5, "DASHED", 25),
    "GAS_HD":      (5, "CONTINUOUS", 40),
    "GAS_MD":      (4, "CONTINUOUS", 40),
    "HOTWATER_VL": (1, "CONTINUOUS", 35),
    "HOTWATER_RL": (6, "CONTINUOUS", 35),
    "VENT":        (30, "DASHED", 25),
    "BATTERY_LIM": (1, "DASHDOT", 40),
    "ATEX_ZONE":   (40, "DASHED", 20),
    "MAINTENANCE": (3, "DASHED", 18),
    "DIMS":        (7, "CONTINUOUS", 18),
    "TAGS":        (7, "CONTINUOUS", 20),
}
for name, (col, lt, lw) in LAYERS.items():
    if name not in doc.layers:
        doc.layers.add(name, color=col, linetype=lt, lineweight=lw)

def draw_rect(x1, y1, x2, y2, layer, closed=True):
    msp.add_lwpolyline([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], close=closed, dxfattribs={"layer": layer})

def draw_text(x, y, s, h=2.5, layer="TAGS", align=TextEntityAlignment.MIDDLE_CENTER, rot=0.0):
    t = msp.add_text(s, dxfattribs={"height": h, "layer": layer, "rotation": rot})
    t.set_placement((x, y), align=align)

def draw_dim_h(x1, x2, y_line, y_ref1, y_ref2, label, layer="DIMS"):
    # Extension lines
    msp.add_line((x1, y_ref1), (x1, y_line + (2 if y_line > y_ref1 else -2)), dxfattribs={"layer": layer})
    msp.add_line((x2, y_ref2), (x2, y_line + (2 if y_line > y_ref2 else -2)), dxfattribs={"layer": layer})
    # Main dimension line
    msp.add_line((x1, y_line), (x2, y_line), dxfattribs={"layer": layer})
    # Ticks / arrowheads
    for x, sgn in [(x1, 1), (x2, -1)]:
        msp.add_lwpolyline([(x + sgn * 2.5, y_line + 0.9), (x, y_line), (x + sgn * 2.5, y_line - 0.9)], dxfattribs={"layer": layer})
    draw_text((x1 + x2) / 2, y_line + 2.2, label, 2.5, layer)

def draw_dim_v(y1, y2, x_line, x_ref1, x_ref2, label, layer="DIMS"):
    msp.add_line((x_ref1, y1), (x_line + (2 if x_line > x_ref1 else -2), y1), dxfattribs={"layer": layer})
    msp.add_line((x_ref2, y2), (x_line + (2 if x_line > x_ref2 else -2), y2), dxfattribs={"layer": layer})
    msp.add_line((x_line, y1), (x_line, y2), dxfattribs={"layer": layer})
    for y, sgn in [(y1, 1), (y2, -1)]:
        msp.add_lwpolyline([(x_line - 0.9, y + sgn * 2.5), (x_line, y), (x_line + 0.9, y + sgn * 2.5)], dxfattribs={"layer": layer})
    draw_text(x_line - 2.6, (y1 + y2) / 2, label, 2.5, layer, rot=90.0)

# ==============================================================================
# 1. DIN EN ISO 5457 DRAWING FRAME (A2: 594 x 420 mm)
# ==============================================================================
draw_rect(0, 0, SW, SH, "BORDER")
draw_rect(10, 10, SW - 10, SH - 10, "BORDER")
draw_text(SW / 2, SH - 16.5, "AUFSTELLUNGSPLAN (2D-DRAUFSICHT) – GASDRUCKREGELANLAGE (GDRA) 2 × 100 % IN SKIDBAUWEISE – RINCHNACH", 4.0, "TITLEBLOCK")
draw_text(SW / 2, SH - 22.0, "Maßstab 1:25 | Maße in mm | Rohrmittenhöhe CL = 800 mm über OK Fundament (OKF ±0,000) | 2 × LKW-transportfähige Skid-Module (≤ 2,55 m StVZO)", 2.5, "TITLEBLOCK")

# ==============================================================================
# 2. FOUNDATION (FUND-01: -500..9300 x -2900..2500) & MAINTENANCE PERIMETER
# ==============================================================================
draw_rect(px(-500), py(-2900), px(9300), py(2500), "FOUNDATION")
# Maintenance walkway envelope (+600 mm outside foundation)
draw_rect(px(-1100), py(-3500), px(9900), py(3100), "MAINTENANCE")
draw_text(px(4400), py(2900), "WARTUNGS- & FLUCHTWEG (min. 1000 mm umlaufend, hindernisfrei)", 2.3, "MAINTENANCE")

# Filter & HX tube-bundle maintenance zone callout (West/East of E-101)
draw_text(px(2100), py(2220), "Filter-Ausbauzone nach oben (TRC)", 2.0, "MAINTENANCE")

# ==============================================================================
# 3. SKID MODULES SKID-01A & SKID-01B (Y=-2400..0 & Y=0..+2000, X=0..8800)
# ==============================================================================
draw_rect(px(0), py(-2400), px(8800), py(-10), "SKID_STEEL")
draw_rect(px(0), py(10), px(8800), py(2000), "SKID_STEEL")
# Skid split centerline Y=0
msp.add_line(pt(-300, 0), pt(9100, 0), dxfattribs={"layer": "SKID_SPLIT"})
draw_text(px(1450), py(-2260), "SKID-01A (8800 x 2400 mm, 6,12 t)", 2.3, "SKID_STEEL")
draw_text(px(1450), py(1840), "SKID-01B (8800 x 2000 mm, 5,38 t)", 2.3, "SKID_STEEL")
draw_text(px(5500), py(85), "MODUL-TRENNLINIE Y = 0 (StVZO <= 2550 mm)", 2.0, "SKID_SPLIT")

# 8x Lifting lugs (circles + cross)
for skid in M["geometry"]["skids"]:
    for lx, ly in skid["lifting_lugs_xy"]:
        msp.add_circle(pt(lx, ly), 2.2, dxfattribs={"layer": "SKID_STEEL"})
        msp.add_line((px(lx) - 2.2, py(ly)), (px(lx) + 2.2, py(ly)), dxfattribs={"layer": "SKID_STEEL"})

# ==============================================================================
# 4. GAS PIPING & EQUIPMENT (EXACT COORDINATES FROM master_data.json)
# ==============================================================================
def draw_pipe_rect(x1, y1, x2, y2, od_mm, layer):
    r = (od_mm / 2.0) * SCALE
    if abs(y2 - y1) < 1e-3:
        draw_rect(px(min(x1, x2)), py(y1) - r, px(max(x1, x2)), py(y1) + r, layer)
        msp.add_line(pt(x1, y1), pt(x2, y1), dxfattribs={"layer": layer, "linetype": "DASHDOT"})
    else:
        draw_rect(px(x1) - r, py(min(y1, y2)), px(x1) + r, py(max(y1, y2)), layer)
        msp.add_line(pt(x1, y1), pt(x1, y2), dxfattribs={"layer": layer, "linetype": "DASHDOT"})

def draw_valve_top(cx, cy, length_mm, od_mm, tag, layer, orient="x", tag_dy=10.5):
    hl = (length_mm / 2.0) * SCALE
    hr = (od_mm / 2.0) * SCALE
    if orient == "x":
        draw_rect(px(cx) - hl, py(cy) - hr, px(cx) + hl, py(cy) + hr, layer)
        # Flanges
        msp.add_line((px(cx) - hl, py(cy) - hr * 1.45), (px(cx) - hl, py(cy) + hr * 1.45), dxfattribs={"layer": layer})
        msp.add_line((px(cx) + hl, py(cy) - hr * 1.45), (px(cx) + hl, py(cy) + hr * 1.45), dxfattribs={"layer": layer})
        # Handwheel circle
        msp.add_circle(pt(cx, cy), hr * 0.85, dxfattribs={"layer": layer})
        draw_text(px(cx), py(cy) + tag_dy, tag, 2.2, "TAGS")
    else:
        draw_rect(px(cx) - hr, py(cy) - hl, px(cx) + hr, py(cy) + hl, layer)
        msp.add_line((px(cx) - hr * 1.45, py(cy) - hl), (px(cx) + hr * 1.45, py(cy) - hl), dxfattribs={"layer": layer})
        msp.add_line((px(cx) - hr * 1.45, py(cy) + hl), (px(cx) + hr * 1.45, py(cy) + hl), dxfattribs={"layer": layer})
        draw_text(px(cx) + tag_dy, py(cy), tag, 2.1, "TAGS", align=TextEntityAlignment.MIDDLE_LEFT if tag_dy > 0 else TextEntityAlignment.MIDDLE_RIGHT)

# Inlet main run (-950..850, Y=0) & riser circle
draw_pipe_rect(-1250, 0, 850, 0, 219.1, "GAS_HD")
msp.add_circle(pt(-950, 0), 219.1 / 2 * SCALE, dxfattribs={"layer": "GAS_HD"})
draw_text(px(-950), py(420), "BL-GAS-IN (u.G. -1200)", 2.1, "BATTERY_LIM")
draw_valve_top(-400, 0, 700, 280, "IJ-101 (KKS)", "GAS_HD", "x", -11.5)
draw_valve_top(275, 0, 450, 310, "XV-101", "GAS_HD", "x", 11.5)

# Inlet header (X=850, Y=-800..+800)
draw_pipe_rect(850, -800, 850, 800, 219.1, "GAS_HD")

# Outlet header (X=7900, Y=-800..+800) & main outlet run (7900..9750, Y=0)
draw_pipe_rect(7900, -800, 7900, 800, 219.1, "GAS_MD")
draw_pipe_rect(7900, 0, 10050, 0, 219.1, "GAS_MD")
msp.add_circle(pt(9750, 0), 219.1 / 2 * SCALE, dxfattribs={"layer": "GAS_MD"})
draw_text(px(9750), py(420), "BL-GAS-OUT (u.G. -1200)", 2.1, "BATTERY_LIM")
draw_valve_top(8375, 0, 450, 295, "XV-104", "GAS_MD", "x", 11.5)
draw_valve_top(9100, 0, 700, 275, "IJ-102 (KKS)", "GAS_MD", "x", -11.5)

# Train A (Y=-800) & Train B (Y=+800)
for tr, yt, sgn in [("A", -800, -1), ("B", 800, 1)]:
    # HD pipe & MD pipe
    draw_pipe_rect(850, yt, 4750, yt, 219.1, "GAS_HD")
    draw_pipe_rect(4750, yt, 6300, yt, 114.3, "GAS_HD")
    draw_pipe_rect(6300, yt, 7900, yt, 219.1, "GAS_MD")

    # XV-102A/B
    draw_valve_top(1275, yt, 450, 310, f"XV-102{tr}", "GAS_HD", "x", sgn * 11.5)
    # F-101A/B Filter (circle OD 470 top lid)
    msp.add_circle(pt(2100, yt), 235 * SCALE, dxfattribs={"layer": "GAS_HD"})
    msp.add_circle(pt(2100, yt), 203 * SCALE, dxfattribs={"layer": "GAS_HD"})
    draw_text(px(2100), py(yt) + sgn * 13.5, f"F-101{tr} (Filter)", 2.3, "TAGS")
    # E-101A/B Preheater (2000 x 508)
    draw_rect(px(2750), py(yt - 254), px(4750), py(yt + 254), "GAS_HD")
    draw_text(px(3750), py(yt) + sgn * 14.0, f"E-101{tr} (950 kW, 30 m2)", 2.3, "TAGS")
    # SSV-101A/B, PCV-102A/B, PCV-101A/B
    draw_valve_top(5125, yt, 350, 190, f"SSV-101{tr}", "GAS_HD", "x", sgn * 10.5)
    draw_valve_top(5525, yt, 350, 210, f"PCV-102{tr}", "GAS_HD", "x", -sgn * 10.5)
    draw_valve_top(6025, yt, 550, 260, f"PCV-101{tr}", "GAS_HD", "x", sgn * 12.0)
    # PSV-101A/B
    msp.add_circle(pt(6650, yt), 70 * SCALE, dxfattribs={"layer": "VENT"})
    draw_text(px(6650), py(yt) + sgn * 11.0, f"PSV-101{tr}", 2.0, "VENT")
    # XV-103A/B
    draw_valve_top(7275, yt, 450, 295, f"XV-103{tr}", "GAS_MD", "x", sgn * 11.5)

# Vent stack collector (X=6650, Y=-800..+800) & ATEX Zone 1/2 circles (DVGW G 442)
msp.add_line(pt(6650, -800), pt(6650, 800), dxfattribs={"layer": "VENT"})
msp.add_circle(pt(6650, 0), 80 * SCALE, dxfattribs={"layer": "VENT"})
# ATEX Zone 1 (r=1500 mm around vent stack at Z=3800, projected) & Zone 2 (r=3000 mm dashed)
msp.add_circle(pt(6650, 0), 1500 * SCALE, dxfattribs={"layer": "ATEX_ZONE"})
draw_text(px(6650), py(-250), "Ausblasekamin Z=+3800", 2.0, "VENT")
draw_text(px(6650), py(1550), "ATEX Zone 1 (r=1,5m) / Zone 2 (r=3,0m)", 2.0, "ATEX_ZONE")

# ==============================================================================
# 5. HOT-WATER PIPING (VL 90°C X=3350, RL 70°C X=4050) + W-SAV + BATTERY LIMIT
# ==============================================================================
draw_pipe_rect(3350, -2450, 3350, 800, 114.3, "HOTWATER_VL")
draw_pipe_rect(4050, -2450, 4050, 800, 114.3, "HOTWATER_RL")

# Battery Limit Line along South Edge of SKID-01A (Y=-2400)
msp.add_line(pt(2600, -2400), pt(4800, -2400), dxfattribs={"layer": "BATTERY_LIM"})
draw_text(px(3700), py(-2650), "LIEFERGRENZE WARMWASSER: GEGENFLANSCH NACH W-SAV (DN 100 PN 16)", 2.3, "BATTERY_LIM")
draw_text(px(3020), py(-2500), "BL-WW-VL (90 °C)", 2.0, "HOTWATER_VL", align=TextEntityAlignment.MIDDLE_RIGHT)
draw_text(px(4380), py(-2500), "BL-WW-RL (70 °C)", 2.0, "HOTWATER_RL", align=TextEntityAlignment.MIDDLE_LEFT)

# W-SAVs SSV-201 & SSV-202 + XV-201/202 + TCV-201A/B + XV-203A/B
draw_valve_top(3350, -2240, 160, 215, "SSV-201 (W-SAV VL)", "BATTERY_LIM", "y", -7.5)
draw_valve_top(4050, -2240, 160, 215, "SSV-202 (W-SAV RL)", "BATTERY_LIM", "y", 7.5)
draw_valve_top(3350, -1920, 240, 185, "XV-201", "HOTWATER_VL", "y", -7.5)
draw_valve_top(4050, -1920, 240, 185, "XV-202", "HOTWATER_RL", "y", 7.5)
draw_valve_top(3350, -1320, 280, 195, "TCV-201A", "HOTWATER_VL", "y", -7.5)
draw_valve_top(3350, 280,   280, 195, "TCV-201B", "HOTWATER_VL", "y", -7.5)
draw_valve_top(4050, -1320, 240, 185, "XV-203A", "HOTWATER_RL", "y", 7.5)
draw_valve_top(4050, 280,   240, 185, "XV-203B", "HOTWATER_RL", "y", 7.5)

# ATEX Field Cabinet JB-01 (X=6900..7700, Y=-2250..-1850)
draw_rect(px(6900), py(-2250), px(7700), py(-1850), "SKID_STEEL")
draw_text(px(7300), py(-2050), "JB-01 (ATEX)", 2.1, "TAGS")

# ==============================================================================
# 6. DIMENSIONS (EXACT mm FROM master_data.json)
# ==============================================================================
# Top horizontal dimension chains
draw_dim_h(px(-500), px(9300), py(3250), py(2500), py(2500), "9800 (Fundament FUND-01)")
draw_dim_h(px(0),    px(8800), py(2960), py(2000), py(2000), "8800 (Skid-Länge SKID-01A/B)")
# Bottom horizontal station dimensions
draw_dim_h(px(0),    px(850),  py(-3250), py(-2400), py(-2400), "850")
draw_dim_h(px(850),  px(2100), py(-3250), py(-2400), py(-2400), "1250")
draw_dim_h(px(2100), px(3750), py(-3250), py(-2400), py(-2400), "1650")
draw_dim_h(px(3750), px(6025), py(-3250), py(-2400), py(-2400), "2275")
draw_dim_h(px(6025), px(7900), py(-3250), py(-2400), py(-2400), "1875")
draw_dim_h(px(7900), px(8800), py(-3250), py(-2400), py(-2400), "900")

# Left vertical dimension chains
draw_dim_v(py(-2900), py(2500), px(-1650), px(-500), px(-500), "5400 (Fundament)")
draw_dim_v(py(-2400), py(0),    px(-1300), px(0),    px(0),    "2400 (SKID-01A)")
draw_dim_v(py(0),     py(2000), px(-1300), px(0),    px(0),    "2000 (SKID-01B)")
# Right vertical train spacing
draw_dim_v(py(-800),  py(800),  px(10350), px(7900), px(7900), "1600 (Schienenabstand)")

# North Arrow (top-left inside sheet)
nx, ny = 34.0, 365.0
msp.add_circle((nx, ny), 9.0, dxfattribs={"layer": "BORDER"})
msp.add_lwpolyline([(nx, ny + 8.5), (nx - 3.5, ny - 5.0), (nx, ny - 2.0), (nx + 3.5, ny - 5.0), (nx, ny + 8.5)], dxfattribs={"layer": "BORDER"})
draw_text(nx, ny + 12.5, "N", 4.5, "BORDER")

# ==============================================================================
# 7. TECHNICAL NOTES BOX (BOTTOM-LEFT) & DIN EN ISO 7200 TITLE BLOCK (BOTTOM-RIGHT)
# ==============================================================================
draw_rect(14, 14, 385, 108, "TITLEBLOCK")
draw_text(20, 102, "TECHNISCHE HINWEISE, TRANSPORT- & ATEX-KONZEPT (STANDORT RINCHNACH)", 2.8, "TITLEBLOCK", TextEntityAlignment.MIDDLE_LEFT)
msp.add_line((14, 97), (385, 97), dxfattribs={"layer": "TITLEBLOCK"})
notes = [
    "1. AUFSTELLUNG & FUNDAMENT: Flaches Stahlbetonfundament FUND-01 (9800 x 5400 x 300 mm, C30/37), OKF = ±0,000 m. Bodenpressung 12,1 kN/m² << 150 kN/m² zul.",
    "2. ROHRMITTENHÖHE (CENTERLINE): Gas-Prozessschienen A & B exakt auf Z = +800 mm über OKF. Rahmenhöhe HEB 200 = 200 mm, Rohrlager-/Sattelhöhe = 600 mm.",
    "3. TRANSPORTKONZEPT (StVZO): Längsteilung entlang Y=0 in 2 koppelbare Skid-Module: SKID-01A (8,80 x 2,40 m; 6,12 t) und SKID-01B (8,80 x 2,00 m; 5,38 t).",
    "   Beide Module <= 2,55 m LKW-Standardbreite (kein Sondertransport §70 StVZO). Baustellenkopplung: Rahmenverschraubung + 4 Flansch-Koppelstellen.",
    "4. LIEFERGRENZE WARMWASSER: Gegenflansch DN 100 PN 16 unmittelbar nach W-SAV SSV-201 (VL 90 °C) und SSV-202 (RL 70 °C) am Süd-Skidrand (Y = -2400 mm).",
    "   Wärmeträger: 40 Vol.-% Ethylenglykol / 60 Vol.-% VE-Wasser (Frostschutz bis -26,7 °C für Standort Rinchnach -20 °C, Schneelastzone 3: sk = 2,81 kN/m²).",
    "5. ATEX-ZONEN (DVGW G 491 / G 442): Außenaufstellung technisch dicht -> Zone 2 im Nahbereich (1 m) um Flansche/Armaturen; Zone 1 (r=1,5 m) / Zone 2 (r=3,0 m)",
    "   an Mündung Ausblasekamin (Z=+3800 mm). Feld-Schaltschrank JB-01 in II 3G Ex ec nC [ia Ga] IIC T4 Gc; alle Feldmessgeräte Ex ia IIC T4.",
    "6. PIPELINE-ANBINDUNG: Unterirdische Anbindung DN 200 PN 63 (Ein) / PN 40 (Aus) auf Z = -1200 mm über KKS-Isolierstücke IJ-101 / IJ-102 (R > 40 MOhm).",
]
for i, line_txt in enumerate(notes):
    draw_text(19, 91 - i * 9.0, line_txt, 2.2, "TITLEBLOCK", TextEntityAlignment.MIDDLE_LEFT)

# DIN EN ISO 7200 Title Block (bottom-right: x=392..580, y=14..108)
tx1, ty1, tx2, ty2 = 392.0, 14.0, 580.0, 108.0
draw_rect(tx1, ty1, tx2, ty2, "BORDER")
msp.add_line((tx1, 88), (tx2, 88), dxfattribs={"layer": "TITLEBLOCK"})
msp.add_line((tx1, 56), (tx2, 56), dxfattribs={"layer": "TITLEBLOCK"})
msp.add_line((tx1, 35), (tx2, 35), dxfattribs={"layer": "TITLEBLOCK"})
msp.add_line((486, 88), (486, ty2), dxfattribs={"layer": "TITLEBLOCK"})
msp.add_line((455, ty1), (455, 56), dxfattribs={"layer": "TITLEBLOCK"})
msp.add_line((518, ty1), (518, 56), dxfattribs={"layer": "TITLEBLOCK"})

draw_text(tx1 + 3, 103, "AUFTRAGGEBER:", 2.0, "TITLEBLOCK", TextEntityAlignment.MIDDLE_LEFT)
draw_text(tx1 + 3, 94,  "Bayerwald Gasnetz GmbH", 2.7, "TITLEBLOCK", TextEntityAlignment.MIDDLE_LEFT)
draw_text(489, 103, "PLANER / ANLAGENBAU:", 2.0, "TITLEBLOCK", TextEntityAlignment.MIDDLE_LEFT)
draw_text(489, 94,  "AlpenGas Anlagenbau GmbH", 2.7, "TITLEBLOCK", TextEntityAlignment.MIDDLE_LEFT)

draw_text(tx1 + 3, 82, "BENENNUNG:", 2.0, "TITLEBLOCK", TextEntityAlignment.MIDDLE_LEFT)
draw_text(tx1 + 3, 73, "GDRA 2 x 100 % Skidbauweise – 2D-Draufsicht", 3.2, "TITLEBLOCK", TextEntityAlignment.MIDDLE_LEFT)
draw_text(tx1 + 3, 63, "Standort Rinchnach | CL 800 mm | DVGW G 491 / G 499", 2.3, "TITLEBLOCK", TextEntityAlignment.MIDDLE_LEFT)

draw_text(tx1 + 3, 50, "PROJEKT-NR.", 1.9, "TITLEBLOCK", TextEntityAlignment.MIDDLE_LEFT)
draw_text(tx1 + 3, 42, "GDRA-RIN-2026-01", 2.5, "TITLEBLOCK", TextEntityAlignment.MIDDLE_LEFT)
draw_text(458, 50, "ZEICHNUNGS-NR.", 1.9, "TITLEBLOCK", TextEntityAlignment.MIDDLE_LEFT)
draw_text(458, 42, "GDRA-GA-001", 2.7, "GAS_HD", TextEntityAlignment.MIDDLE_LEFT)
draw_text(521, 50, "DATUM / REV.", 1.9, "TITLEBLOCK", TextEntityAlignment.MIDDLE_LEFT)
draw_text(521, 42, "2026-12-21 / A", 2.5, "TITLEBLOCK", TextEntityAlignment.MIDDLE_LEFT)

draw_text(tx1 + 3, 29, "ERSTELLT / GEPRÜFT", 1.9, "TITLEBLOCK", TextEntityAlignment.MIDDLE_LEFT)
draw_text(tx1 + 3, 21, "AI-Eng. / QA", 2.4, "TITLEBLOCK", TextEntityAlignment.MIDDLE_LEFT)
draw_text(458, 29, "MASSSTAB / FORMAT", 1.9, "TITLEBLOCK", TextEntityAlignment.MIDDLE_LEFT)
draw_text(458, 21, "1:25  |  ISO A2", 2.5, "TITLEBLOCK", TextEntityAlignment.MIDDLE_LEFT)
draw_text(521, 29, "BLATT", 1.9, "TITLEBLOCK", TextEntityAlignment.MIDDLE_LEFT)
draw_text(521, 21, "1 / 1 (ISO 7200)", 2.4, "TITLEBLOCK", TextEntityAlignment.MIDDLE_LEFT)

out_dir = ROOT / "05_zeichnungen_2d"
out_dir.mkdir(exist_ok=True)
out_dxf = out_dir / "draufsicht.dxf"
doc.saveas(out_dxf)
print(f"2D-Draufsicht DXF erstellt: {out_dxf}")
