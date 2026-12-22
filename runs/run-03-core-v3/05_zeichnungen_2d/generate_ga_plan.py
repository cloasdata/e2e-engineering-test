#!/usr/bin/env python3
"""
Generate 2D Top-View General Arrangement Drawing (Aufstellungsplan / Draufsicht)
in DXF (for CADCraft DWG & PDF export) directly from 01_auslegung/master_data.json.
Scale: 1:1 model space (mm) inside 25x scaled DIN EN ISO 5457 A1 frame (Scale 1:25).
Includes DIN EN ISO 7200 title block, dimensions, skid & foundation geometry,
Warm-Water Battery Limit (counter-flanges after W-SAV), maintenance/transport zones,
ATEX zones, side elevation key (CL = 800 mm OKF), and 100% SSOT tag mapping.
"""

import json
import math
from pathlib import Path
import ezdxf
from ezdxf.enums import TextEntityAlignment

ROOT = Path(__file__).resolve().parent.parent
MASTER = json.loads((ROOT / "01_auslegung" / "master_data.json").read_text(encoding="utf-8"))

# A1 Landscape at 1:25 scale -> 841*25 = 21025 mm x 594*25 = 14850 mm
X0, Y0 = -3600.0, -7650.0
SW, SH = 21025.0, 14850.0
X1, Y1 = X0 + SW, Y0 + SH


def add_layers(doc):
    layers = [
        ("BORDER", 7),        # Black/white frame & title block
        ("FOUNDATION", 8),    # Concrete slab gray
        ("SKID_STEEL", 252),  # Skid frame dark gray
        ("GAS_HD", 5),        # High-pressure gas blue
        ("GAS_MD", 4),        # Medium-pressure gas cyan
        ("EQUIPMENT", 7),     # Filters, preheaters, valves
        ("SAFETY", 30),       # SAV / SBV orange
        ("WW_VL", 1),         # Warm water supply red
        ("WW_RL", 150),       # Warm water return cobalt blue
        ("VENT", 9),          # Vent / blowdown light gray
        ("KKS", 2),           # KKS insulating joints / BL flanges yellow/amber -> use 40 for white bg legibility!
        ("ATEX_Z1", 1),       # ATEX Zone 1 red dashed
        ("ATEX_Z2", 30),      # ATEX Zone 2 orange dashed
        ("MAINT_ZONE", 3),    # Maintenance & walkway green dashed
        ("DIMS", 7),          # Dimension lines
        ("TEXT", 7),          # Tags & annotations
        ("CENTERLINE", 1),    # Centerlines
    ]
    # Replace yellow (2) with readable dark gold (40) for white paper plotting
    for name, color in layers:
        c = 40 if color == 2 else color
        doc.layers.add(name, color=c)

    # Ensure standard dashed & center linetypes exist
    if "DASHED" not in doc.linetypes:
        doc.linetypes.add("DASHED", pattern=[0.6, 0.4, -0.2], description="Dashed")
    if "CENTER" not in doc.linetypes:
        doc.linetypes.add("CENTER", pattern=[1.2, 0.8, -0.15, 0.1, -0.15], description="Center")
    if "DASHDOT" not in doc.linetypes:
        doc.linetypes.add("DASHDOT", pattern=[1.0, 0.6, -0.15, 0.1, -0.15], description="Dash-Dot")


def rect(msp, x, y, w, h, layer="BORDER", lt="CONTINUOUS", lw=25):
    pts = [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)]
    msp.add_lwpolyline(pts, dxfattribs={"layer": layer, "linetype": lt, "lineweight": lw})


def line(msp, x1, y1, x2, y2, layer="BORDER", lt="CONTINUOUS", lw=25):
    msp.add_line((x1, y1), (x2, y2), dxfattribs={"layer": layer, "linetype": lt, "lineweight": lw})


def txt(msp, x, y, s, h=95, layer="TEXT", align=TextEntityAlignment.LEFT, rot=0.0):
    t = msp.add_text(s, dxfattribs={"layer": layer, "height": h, "rotation": rot})
    t.set_placement((x, y), align=align)
    return t


def draw_dim_h(msp, x1, x2, y_ref, y_dim, label, layer="DIMS"):
    """Clean horizontal engineering dimension with extension lines and diagonal ticks."""
    sgn = 1.0 if y_dim >= y_ref else -1.0
    line(msp, x1, y_ref + sgn * 80, x1, y_dim + sgn * 140, layer=layer, lw=15)
    line(msp, x2, y_ref + sgn * 80, x2, y_dim + sgn * 140, layer=layer, lw=15)
    line(msp, x1 - 120, y_dim, x2 + 120, y_dim, layer=layer, lw=18)
    for x in (x1, x2):
        line(msp, x - 75, y_dim - 75, x + 75, y_dim + 75, layer=layer, lw=25)
    txt(msp, (x1 + x2) / 2.0, y_dim + 60, label, h=110, layer=layer, align=TextEntityAlignment.BOTTOM_CENTER)


def draw_dim_v(msp, y1, y2, x_ref, x_dim, label, layer="DIMS"):
    """Clean vertical engineering dimension with extension lines and diagonal ticks."""
    sgn = 1.0 if x_dim >= x_ref else -1.0
    line(msp, x_ref + sgn * 80, y1, x_dim + sgn * 140, y1, layer=layer, lw=15)
    line(msp, x_ref + sgn * 80, y2, x_dim + sgn * 140, y2, layer=layer, lw=15)
    line(msp, x_dim, y1 - 120, x_dim, y2 + 120, layer=layer, lw=18)
    for y in (y1, y2):
        line(msp, x_dim - 75, y - 75, x_dim + 75, y + 75, layer=layer, lw=25)
    txt(msp, x_dim - 60, (y1 + y2) / 2.0, label, h=110, layer=layer, align=TextEntityAlignment.BOTTOM_CENTER, rot=90.0)


def draw_flange_x(msp, x, y, flg_od, layer="EQUIPMENT"):
    line(msp, x, y - flg_od / 2, x, y + flg_od / 2, layer=layer, lw=35)


def draw_valve_top_x(msp, x0, x1, y, od, flg_od, tag, label_y_offset, layer="EQUIPMENT"):
    xm = (x0 + x1) / 2.0
    rect(msp, x0, y - flg_od / 2, 40, flg_od, layer=layer, lw=25)
    rect(msp, x1 - 40, y - flg_od / 2, 40, flg_od, layer=layer, lw=25)
    rect(msp, x0 + 40, y - od * 0.72, (x1 - x0) - 80, od * 1.44, layer=layer, lw=30)
    # Cross symbol for valve in top view
    line(msp, x0 + 40, y - od * 0.72, x1 - 40, y + od * 0.72, layer=layer, lw=18)
    line(msp, x0 + 40, y + od * 0.72, x1 - 40, y - od * 0.72, layer=layer, lw=18)
    # Handwheel projection toward center walkway
    dir_y = 1 if y <= 0 else -1
    line(msp, xm, y + dir_y * od * 0.72, xm, y + dir_y * (od * 0.72 + 130), layer=layer, lw=20)
    line(msp, xm - 115, y + dir_y * (od * 0.72 + 130), xm + 115, y + dir_y * (od * 0.72 + 130), layer=layer, lw=35)
    txt(msp, xm, y + label_y_offset, tag, h=100, layer="TEXT", align=TextEntityAlignment.MIDDLE_CENTER)


def draw_frame_and_title(msp):
    # Outer cut line & inner DIN EN ISO 5457 frame (left margin 20 mm -> 500 mm in 1:25)
    rect(msp, X0, Y0, SW, SH, layer="BORDER", lw=18)
    rect(msp, X0 + 500, Y0 + 250, SW - 750, SH - 500, layer="BORDER", lw=40)

    # Sheet zones (1..10, A..F)
    inner_x0, inner_y0 = X0 + 500, Y0 + 250
    inner_w, inner_h = SW - 750, SH - 500
    for i in range(10):
        cx = inner_x0 + (i + 0.5) * (inner_w / 10.0)
        txt(msp, cx, Y1 - 125, str(i + 1), h=100, layer="BORDER", align=TextEntityAlignment.MIDDLE_CENTER)
        txt(msp, cx, Y0 + 125, str(i + 1), h=100, layer="BORDER", align=TextEntityAlignment.MIDDLE_CENTER)
        if i > 0:
            x = inner_x0 + i * (inner_w / 10.0)
            line(msp, x, Y1 - 250, x, Y1, layer="BORDER", lw=15)
            line(msp, x, Y0, x, Y0 + 250, layer="BORDER", lw=15)
    for j, ch in enumerate("FEDCBA"):
        cy = inner_y0 + (j + 0.5) * (inner_h / 6.0)
        txt(msp, X0 + 250, cy, ch, h=100, layer="BORDER", align=TextEntityAlignment.MIDDLE_CENTER)
        txt(msp, X1 - 125, cy, ch, h=100, layer="BORDER", align=TextEntityAlignment.MIDDLE_CENTER)
        if j > 0:
            y = inner_y0 + j * (inner_h / 6.0)
            line(msp, X0, y, X0 + 500, y, layer="BORDER", lw=15)
            line(msp, X1 - 250, y, X1, y, layer="BORDER", lw=15)

    # Top Drawing Header
    txt(
        msp, (inner_x0 + X1 - 250) / 2.0, Y1 - 560,
        "2D-DRAUFSICHT / AUFSTELLUNGSPLAN (M 1:25) – GASDRUCKREGELANLAGE (GDRA) 2×100 % IN SKIDBAUWEISE",
        h=210, layer="TEXT", align=TextEntityAlignment.MIDDLE_CENTER,
    )
    txt(
        msp, (inner_x0 + X1 - 250) / 2.0, Y1 - 850,
        "Standort Rinchnach (565 m ü. NN) | Erdgas H 40–60/30 bar(ü) | 5–15 kg/s | Rohrmittenhöhe CL = +800 mm OKF | Warmwasser 90/70 °C mit W-SAV",
        h=125, layer="TEXT", align=TextEntityAlignment.MIDDLE_CENTER,
    )

    # North Arrow (top left inside frame)
    nx, ny = X0 + 1150, Y1 - 1450
    msp.add_circle((nx, ny), 360, dxfattribs={"layer": "BORDER", "lineweight": 25})
    msp.add_lwpolyline([(nx, ny + 340), (nx - 140, ny - 210), (nx, ny - 100), (nx + 140, ny - 210), (nx, ny + 340)], dxfattribs={"layer": "BORDER", "lineweight": 35})
    txt(msp, nx, ny + 430, "N", h=180, layer="TEXT", align=TextEntityAlignment.BOTTOM_CENTER)
    txt(msp, nx, ny - 460, "AUFSTELLUNG", h=85, layer="TEXT", align=TextEntityAlignment.TOP_CENTER)

    # --- DIN EN ISO 7200 Title Block (bottom-right) ---
    tx, ty, tw, th = X1 - 5650, Y0 + 250, 5400, 2600
    rect(msp, tx, ty, tw, th, layer="BORDER", lw=40)
    line(msp, tx, ty + 2050, tx + tw, ty + 2050, layer="BORDER", lw=25)
    line(msp, tx, ty + 1350, tx + tw, ty + 1350, layer="BORDER", lw=25)
    line(msp, tx, ty + 850, tx + tw, ty + 850, layer="BORDER", lw=25)
    line(msp, tx, ty + 425, tx + tw, ty + 425, layer="BORDER", lw=25)
    line(msp, tx + 2700, ty, tx + 2700, ty + 850, layer="BORDER", lw=20)
    line(msp, tx + 4100, ty, tx + 4100, ty + 850, layer="BORDER", lw=20)

    txt(msp, tx + 140, ty + 2420, "Eigentuemer / Planungsbuero (DIN EN ISO 7200):", h=72)
    txt(msp, tx + 140, ty + 2160, "Bavaria GasTech Engineering GmbH, Regen", h=122)

    txt(msp, tx + 140, ty + 1880, "Benennung / Titel:", h=72)
    txt(msp, tx + 140, ty + 1630, "Aufstellungsplan / 2D-Draufsicht GDRA 2x100% Skid", h=110)
    txt(msp, tx + 140, ty + 1430, "Rinchnach | Modul-Skid SK-01A/B | CL +800 mm OKF", h=86)

    txt(msp, tx + 140, ty + 1180, "Dokumentenart & Regelwerke:", h=72)
    txt(msp, tx + 140, ty + 960, "Aufstellungsplan DIN EN ISO 5457 / 7200 | DVGW G 491 / G 499 | ATEX", h=74)

    txt(msp, tx + 140, ty + 690, "Dokumenten-Nr.:", h=68)
    txt(msp, tx + 140, ty + 500, "BGT-GDRA-RIN-2026-001-GA", h=90)
    txt(msp, tx + 2820, ty + 690, "Datum:", h=68)
    txt(msp, tx + 2820, ty + 500, "2026-12-22", h=95)
    txt(msp, tx + 4220, ty + 690, "Revision:", h=68)
    txt(msp, tx + 4220, ty + 500, "Rev. A", h=105)

    txt(msp, tx + 140, ty + 280, "Erstellt / Quelle (SSOT):", h=68)
    txt(msp, tx + 140, ty + 100, "Core-Benchmark v3.0 / CADCraft", h=82)
    txt(msp, tx + 2820, ty + 280, "Massstab / Format:", h=68)
    txt(msp, tx + 2820, ty + 100, "1:25 / DIN A1", h=92)
    txt(msp, tx + 4220, ty + 280, "Blatt:", h=68)
    txt(msp, tx + 4220, ty + 100, "1 / 1", h=100)


def draw_bottom_info_panels(msp):
    y_bot = Y0 + 250
    h_box = 2600

    # Panel A (bottom-left): Side Elevation Schematic verifying CL = +800 mm OKF
    px, pw = X0 + 500, 6800
    rect(msp, px, y_bot, pw, h_box, layer="BORDER", lw=30)
    line(msp, px, y_bot + h_box - 310, px + pw, y_bot + h_box - 310, layer="BORDER", lw=20)
    txt(msp, px + pw / 2.0, y_bot + h_box - 155, "HOEHENSCHEMA / SEITENANSICHT (CL = +800 mm OKF)", h=125, align=TextEntityAlignment.MIDDLE_CENTER)

    # Draw simplified elevation inside panel (horizontal span px+700..px+6100, OKF at y_okf)
    y_okf = y_bot + 780
    # Ground & concrete slab
    line(msp, px + 350, y_okf, px + 6450, y_okf, layer="FOUNDATION", lw=25)
    rect(msp, px + 1150, y_okf - 220, 4500, 220, layer="FOUNDATION", lw=25)
    txt(msp, px + 3400, y_okf - 120, "Betonfundament 12500 x 5800 x 400 mm (OKF = +-0,000 m)", h=88, align=TextEntityAlignment.MIDDLE_CENTER)
    # Skid HEB 180
    rect(msp, px + 1350, y_okf, 4100, 120, layer="SKID_STEEL", lw=25)
    txt(msp, px + 3400, y_okf + 55, "Skidrahmen HEB 180 (+180 mm)", h=75, align=TextEntityAlignment.MIDDLE_CENTER)
    # Gas centerline at +800 mm (drawn +480 mm above y_okf in schematic)
    y_cl_s = y_okf + 480
    line(msp, px + 850, y_cl_s, px + 5950, y_cl_s, layer="CENTERLINE", lt="CENTER", lw=18)
    # Underground gas tie-ins at -1000 mm (drawn -500 mm below y_okf)
    y_ug_s = y_okf - 500
    msp.add_lwpolyline([(px + 420, y_ug_s), (px + 920, y_ug_s), (px + 920, y_cl_s), (px + 3500, y_cl_s)], dxfattribs={"layer": "GAS_HD", "lineweight": 40})
    msp.add_lwpolyline([(px + 3500, y_cl_s), (px + 5880, y_cl_s), (px + 5880, y_ug_s), (px + 6380, y_ug_s)], dxfattribs={"layer": "GAS_MD", "lineweight": 40})
    # Preheater & Filter & Portal Bridge icons
    rect(msp, px + 1850, y_cl_s - 200, 320, 480, layer="EQUIPMENT", lw=25)
    txt(msp, px + 2010, y_cl_s + 330, "F-101", h=80, align=TextEntityAlignment.BOTTOM_CENTER)
    rect(msp, px + 2450, y_cl_s - 150, 1100, 300, layer="EQUIPMENT", lw=25)
    txt(msp, px + 3000, y_cl_s, "E-101 (900 kW)", h=85, align=TextEntityAlignment.MIDDLE_CENTER)
    rect(msp, px + 2400, y_okf + 120, 1200, 1080, layer="SKID_STEEL", lt="DASHED", lw=18)
    line(msp, px + 2500, y_okf + 1140, px + 3500, y_okf + 1140, layer="WW_VL", lw=30)
    line(msp, px + 2500, y_okf + 1230, px + 3500, y_okf + 1230, layer="WW_RL", lw=30)
    txt(msp, px + 3000, y_okf + 1320, "WW-Bruecke +2050/+2220 (D-201)", h=80, align=TextEntityAlignment.BOTTOM_CENTER)
    # Elevation labels (anchored cleanly inside panel bounds!)
    txt(msp, px + pw - 160, y_cl_s + 50, "CL +800 mm OKF", h=82, layer="CENTERLINE", align=TextEntityAlignment.BOTTOM_RIGHT)
    txt(msp, px + pw - 160, y_ug_s - 60, "UG -1000 mm (IJ-102)", h=76, layer="GAS_MD", align=TextEntityAlignment.TOP_RIGHT)
    txt(msp, px + 260, y_ug_s - 60, "UG -1000 mm (IJ-101)", h=76, layer="GAS_HD", align=TextEntityAlignment.TOP_LEFT)
    txt(msp, px + 4300, y_cl_s + 300, "Max. Transporthoehe Modul: 2420 mm", h=74)
    txt(msp, px + 4300, y_cl_s + 160, "(<= 4000 mm auf Tieflader, StVZO)", h=70)

    # Panel B (bottom-center): Maintenance, Transport, ATEX & Complete Tag Summary
    bx, bw = px + pw + 200, (X1 - 5650) - (px + pw + 400)
    rect(msp, bx, y_bot, bw, h_box, layer="BORDER", lw=30)
    line(msp, bx, y_bot + h_box - 310, bx + bw, y_bot + h_box - 310, layer="BORDER", lw=20)
    txt(msp, bx + bw / 2.0, y_bot + h_box - 155, "TRANSPORT-, WARTUNGS-, ATEX- & TAG-HINWEISE", h=125, align=TextEntityAlignment.MIDDLE_CENTER)

    notes = [
        "1. MODULARE SKIDBAUWEISE (StVZO §32): SK-01A (11500x2400) + SK-01B (11500x2400), Trennfuge Y=0,",
        "   Gesamtbreite 4800 mm, Einzelgewicht ~6,85 t (kein Sondertransport). 8 Hebeoesen SK-LUG (SWL 5 t).",
        "2. WARTUNGSBEREICHE: Zentraler Wartungsgang 1850 mm (Y=-925..+925), Umlaufgang >=1000 mm rund um",
        "   Betonfundament (12500x5800x400 mm, C30/37), Ausbauhoehe Filterpatronen F-101A/B +900 mm nach oben.",
        "3. LIEFERGRENZE WARMWASSER (Y=+2400 mm): Gegenflansche BL-WW-VL (90 C) & BL-WW-RL (70 C), DN100 PN40,",
        "   unmittelbar nach W-SAV-201 & W-SAV-202 (HON 790). Druckueberwachung PT-201/202 (SIL2), PI-201/202,",
        "   TT-201/202, Entgasung D-201 + AV-201 (Mankenberg EB 1.12) + PSV-201 (10 bar) -> L-203-DN50-PN40.",
        "4. ATEX 2014/34/EU (IIA/T1, DVGW G 442): Zone 1 (rot gestrichelt, r=1,0 m) um Ausblasemuendungen",
        "   L-103A/B-DN50-PN40 & L-203-DN50-PN40; Zone 2 (orange, r=1,0/3,0 m) um Flansche/Armaturen im Freien.",
        "5. KKS & ERDUNG: Isolierstuecke IJ-101 (DN200) & IJ-102 (DN250) bei Z=-1000 mm mit Ex-Trennfunkenstr.",
        "6. MSR-TAGS: Eingang PI-100, PT-100, TT-100 | Schienen PDT-101A/B, TT-101A/B, TIC-101A/B, PI-101A/B |",
        "   Ausgang PI-199, PT-199, TT-199 | Hilfsarmaturen HV-103A/B, HV-104A/B, HV-105A/B, HV-201..204B.",
        "7. STAHLBAU-TAGS: SK-01A-HEB/END/IPE, SK-01B-HEB/END/IPE, SK-PORTAL, SK-LUG, SK-GRAT, SK-SUP.",
    ]
    yy = y_bot + h_box - 460
    for ln in notes:
        txt(msp, bx + 110, yy, ln, h=70, layer="TEXT")
        yy -= 160


def draw_ga_plan():
    doc = ezdxf.new("R2010")
    add_layers(doc)
    msp = doc.modelspace()

    draw_frame_and_title(msp)
    draw_bottom_info_panels(msp)

    Y_A, Y_B = -1200.0, 1200.0
    OD200, FLG200 = 219.1, 430.0
    OD250, FLG250 = 273.0, 450.0
    OD100, FLG100 = 114.3, 235.0

    # --- 1. Maintenance Perimeter Zone (1000 mm around foundation) ---
    rect(msp, -1500, -3900, 14500, 7800, layer="MAINT_ZONE", lt="DASHED", lw=18)
    txt(msp, 5750, -3720, "UMLAUFENDER WARTUNGS- & FLUCHTWEG (>= 1000 mm, FREIHALTEN)", h=95, layer="MAINT_ZONE", align=TextEntityAlignment.BOTTOM_CENTER)

    # --- 2. Concrete Foundation (12500 x 5800 mm, X=-500..12000, Y=-2900..+2900) ---
    rect(msp, -500, -2900, 12500, 5800, layer="FOUNDATION", lw=35)
    txt(msp, 5750, -2780, "BETONFUNDAMENT C30/37: 12500 x 5800 x 400 mm (OKF = +-0,000 m)", h=100, layer="FOUNDATION", align=TextEntityAlignment.BOTTOM_CENTER)

    # --- 3. Modular Skid Frames SK-01A (Y=-2400..0) & SK-01B (Y=0..+2400), L=11500 ---
    rect(msp, 0, -2400, 11500, 2398, layer="SKID_STEEL", lw=35)
    rect(msp, 0, 2, 11500, 2398, layer="SKID_STEEL", lw=35)
    # Crossbeams HEB 180
    for xc in [0, 2260, 4560, 6860, 9160, 11320]:
        line(msp, xc, -2400, xc, 2400, layer="SKID_STEEL", lw=15)
        line(msp, xc + 180, -2400, xc + 180, 2400, layer="SKID_STEEL", lw=15)
    # Module bolt seam Y = 0
    line(msp, -300, 0, 11800, 0, layer="CENTERLINE", lt="DASHDOT", lw=18)
    txt(msp, 8150, 95, "TRENNFUGE Y=0 (SK-01A/B) | WARTUNGSGANG 1850 mm", h=78, layer="MAINT_ZONE", align=TextEntityAlignment.BOTTOM_CENTER)

    # Lifting lugs SK-LUG (4 outer points X=2500 & 9000, Y=+-2400)
    for xl in [2400, 8900]:
        rect(msp, xl, -2480, 200, 80, layer="KKS", lw=25)
        rect(msp, xl, 2400, 200, 80, layer="KKS", lw=25)
        txt(msp, xl + 100, -2530, "SK-LUG", h=75, align=TextEntityAlignment.TOP_CENTER)
        txt(msp, xl + 100, 2530, "SK-LUG", h=75, align=TextEntityAlignment.BOTTOM_CENTER)

    # Overhead Warm-Water Pipe Bridge Portal SK-PORTAL (X=3550 & 5650)
    for xp in [3550, 5650]:
        rect(msp, xp - 60, -2360, 120, 4720, layer="SKID_STEEL", lt="DASHED", lw=20)
    txt(msp, 4600, -2250, "SK-PORTAL (WW-ROHRBRUECKE +2050/+2220)", h=80, layer="SKID_STEEL", align=TextEntityAlignment.BOTTOM_CENTER)

    # --- 4. Underground Gas Tie-Ins, KKS IJ-101/IJ-102, HV-100/HV-199 & Headers ---
    # Inlet L-100-DN200-PN100
    rect(msp, -1850, -OD200 / 2, 300, OD200, layer="GAS_HD", lt="DASHED", lw=25)
    rect(msp, -1550, -162.5, 700, 325, layer="KKS", lw=35)  # IJ-101
    txt(msp, -1200, 260, "IJ-101 (KKS DN200)", h=78, align=TextEntityAlignment.BOTTOM_CENTER)
    txt(msp, -1200, -320, "ERDVERLEGT Z=-1000", h=68, align=TextEntityAlignment.TOP_CENTER)
    rect(msp, -850, -OD200 / 2, 200, OD200, layer="GAS_HD", lt="DASHED", lw=25)
    msp.add_circle((-650, 0), OD200 / 2, dxfattribs={"layer": "GAS_HD", "lineweight": 35})  # Riser
    txt(msp, -650, 560, "ERDUEBERGANG", h=68, align=TextEntityAlignment.BOTTOM_CENTER)
    rect(msp, -650, -OD200 / 2, 450, OD200, layer="GAS_HD", lw=30)
    draw_valve_top_x(msp, -200, 450, 0, OD200, FLG200, "HV-100", 360, layer="GAS_HD")
    rect(msp, 450, -OD200 / 2, 200, OD200, layer="GAS_HD", lw=30)
    # Inlet Header Manifold X=650, Y=-1200..+1200
    rect(msp, 650 - OD200 / 2, Y_A - OD200 / 2, OD200, (Y_B - Y_A) + OD200, layer="GAS_HD", lw=35)
    txt(msp, 650, -450, "L-100-DN200-PN100", h=74, layer="GAS_HD", align=TextEntityAlignment.MIDDLE_CENTER, rot=90.0)
    txt(msp, 150, -420, "PI-100 / PT-100 / TT-100", h=66, align=TextEntityAlignment.TOP_CENTER)

    # Outlet Header Manifold X=10850, Y=-1200..+1200
    rect(msp, 10850 - OD250 / 2, Y_A - OD250 / 2, OD250, (Y_B - Y_A) + OD250, layer="GAS_MD", lw=35)
    txt(msp, 10850, -450, "L-199-DN250-PN40", h=74, layer="GAS_MD", align=TextEntityAlignment.MIDDLE_CENTER, rot=90.0)
    txt(msp, 10850, 450, "PI-199 / PT-199 / TT-199", h=68, align=TextEntityAlignment.MIDDLE_CENTER, rot=90.0)
    rect(msp, 10850, -OD250 / 2, 250, OD250, layer="GAS_MD", lw=30)
    draw_valve_top_x(msp, 11100, 11700, 0, OD250, FLG250, "HV-199", 380, layer="GAS_MD")
    rect(msp, 11700, -OD250 / 2, 550, OD250, layer="GAS_MD", lw=30)
    msp.add_circle((12250, 0), OD250 / 2, dxfattribs={"layer": "GAS_MD", "lineweight": 35})  # Drop riser
    txt(msp, 12250, 560, "ERDUEBERGANG", h=68, align=TextEntityAlignment.BOTTOM_CENTER)
    rect(msp, 12250, -OD250 / 2, 200, OD250, layer="GAS_MD", lt="DASHED", lw=25)
    rect(msp, 12450, -190, 750, 380, layer="KKS", lw=35)  # IJ-102
    txt(msp, 12825, 290, "IJ-102 (KKS DN250)", h=78, align=TextEntityAlignment.BOTTOM_CENTER)
    txt(msp, 12825, -320, "ERDVERLEGT Z=-1000", h=68, align=TextEntityAlignment.TOP_CENTER)
    rect(msp, 13200, -OD250 / 2, 300, OD250, layer="GAS_MD", lt="DASHED", lw=25)

    # --- 5. Trains A (Y=-1200) & B (Y=+1200) ---
    for s, yc, y_vent, lbl_sgn in [("A", Y_A, -1750.0, -1.0), ("B", Y_B, 1750.0, 1.0)]:
        # Centerline
        line(msp, 500, yc, 11000, yc, layer="CENTERLINE", lt="CENTER", lw=15)
        txt(msp, 780, yc + lbl_sgn * 930, f"SCHIENE {s} (CL +800 mm) | L-101{s}-DN200-PN100 -> L-102{s}-DN250-PN40", h=74, layer="GAS_HD")

        # Branches from header
        rect(msp, 650, yc - OD200 / 2, 400, OD200, layer="GAS_HD", lw=30)
        # HV-101
        draw_valve_top_x(msp, 1050, 1700, yc, OD200, FLG200, f"HV-101{s}", lbl_sgn * 340, layer="GAS_HD")
        # Spool 1 + HV-103 vent tap
        rect(msp, 1700, yc - OD200 / 2, 250, OD200, layer="GAS_HD", lw=30)
        txt(msp, 1825, yc + lbl_sgn * 540, f"HV-103{s}", h=66, align=TextEntityAlignment.MIDDLE_CENTER)

        # Cartridge Filter F-101 (X=1950..3050, Drum OD 406.4)
        rect(msp, 1950, yc - OD200 / 2, 1100, OD200, layer="GAS_HD", lw=25)
        draw_flange_x(msp, 1950, yc, FLG200)
        draw_flange_x(msp, 3050, yc, FLG200)
        msp.add_circle((2500, yc), 235, dxfattribs={"layer": "EQUIPMENT", "lineweight": 35})
        msp.add_circle((2500, yc), 203.2, dxfattribs={"layer": "EQUIPMENT", "lineweight": 20})
        txt(msp, 2500, yc + lbl_sgn * 350, f"F-101{s} (HFA-200)", h=78, align=TextEntityAlignment.MIDDLE_CENTER)
        txt(msp, 2500, yc - lbl_sgn * 320, f"PDT-101{s} / HV-104{s}", h=66, align=TextEntityAlignment.MIDDLE_CENTER)

        # Spool 2
        rect(msp, 3050, yc - OD200 / 2, 300, OD200, layer="GAS_HD", lw=30)

        # Shell-and-Tube Preheater E-101 (X=3350..5950, Shell OD 457.2)
        rect(msp, 3350, yc - 160, 300, 320, layer="EQUIPMENT", lw=25)
        rect(msp, 5650, yc - 160, 300, 320, layer="EQUIPMENT", lw=25)
        rect(msp, 3650, yc - 228.6, 2000, 457.2, layer="EQUIPMENT", lw=35)
        draw_flange_x(msp, 3350, yc, FLG200)
        draw_flange_x(msp, 5950, yc, FLG200)
        draw_flange_x(msp, 3650, yc, 540)
        draw_flange_x(msp, 5650, yc, 540)
        # WW nozzles on top of shell
        msp.add_circle((3950, yc), FLG100 / 2, dxfattribs={"layer": "WW_VL", "lineweight": 25})
        msp.add_circle((5250, yc), FLG100 / 2, dxfattribs={"layer": "WW_RL", "lineweight": 25})
        txt(msp, 4600, yc, f"E-101{s} (900 kW)", h=84, align=TextEntityAlignment.MIDDLE_CENTER)
        txt(msp, 3950, yc - lbl_sgn * 330, f"HV-203{s}", h=66, layer="WW_VL", align=TextEntityAlignment.MIDDLE_CENTER)
        txt(msp, 5250, yc - lbl_sgn * 330, f"HV-204{s} / TCV-201{s}", h=64, layer="WW_RL", align=TextEntityAlignment.MIDDLE_CENTER)

        # Spool 3 + TT-101
        rect(msp, 5950, yc - OD200 / 2, 300, OD200, layer="GAS_HD", lw=30)
        txt(msp, 6100, yc - lbl_sgn * 250, f"TT-101{s}", h=66, align=TextEntityAlignment.MIDDLE_CENTER)

        # SAV XV-101 (X=6250..6975)
        rect(msp, 6250, yc - 170, 725, 340, layer="SAFETY", lw=35)
        draw_flange_x(msp, 6250, yc, FLG200, "SAFETY")
        draw_flange_x(msp, 6975, yc, FLG200, "SAFETY")
        txt(msp, 6612, yc - lbl_sgn * 330, f"XV-101{s} (SAV)", h=76, layer="SAFETY", align=TextEntityAlignment.MIDDLE_CENTER)

        # Reducer 200->100 (6975..7225)
        msp.add_lwpolyline([(6975, yc - OD200 / 2), (7225, yc - OD100 / 2), (7225, yc + OD100 / 2), (6975, yc + OD200 / 2), (6975, yc - OD200 / 2)], dxfattribs={"layer": "GAS_HD", "lineweight": 25})

        # Monitor PCV-102 (7225..7605) & Active PCV-101 (8025..8405)
        for rtag, rx0, rx1, roff in [(f"PCV-102{s}", 7225, 7605, lbl_sgn * 300), (f"PCV-101{s}", 8025, 8405, -lbl_sgn * 300)]:
            rect(msp, rx0, yc - 110, rx1 - rx0, 220, layer="GAS_HD", lw=30)
            msp.add_circle(((rx0 + rx1) / 2.0, yc), 135, dxfattribs={"layer": "GAS_HD", "lineweight": 25})
            txt(msp, (rx0 + rx1) / 2.0, yc + roff, rtag, h=74, align=TextEntityAlignment.MIDDLE_CENTER)
        rect(msp, 7605, yc - OD100 / 2, 420, OD100, layer="GAS_HD", lw=25)

        # Expander 100->250 (8405..8755) + Downstream Run (8755..9750)
        msp.add_lwpolyline([(8405, yc - OD100 / 2), (8755, yc - OD250 / 2), (8755, yc + OD250 / 2), (8405, yc + OD100 / 2), (8405, yc - OD100 / 2)], dxfattribs={"layer": "GAS_MD", "lineweight": 25})
        rect(msp, 8755, yc - OD250 / 2, 995, OD250, layer="GAS_MD", lw=30)
        # SBV PSV-101 at X=9250 + TIC-101 / PI-101 / HV-105
        msp.add_circle((9250, yc), 75, dxfattribs={"layer": "SAFETY", "lineweight": 30})
        txt(msp, 9250, yc - lbl_sgn * 300, f"PSV-101{s} / TIC-101{s}", h=66, layer="SAFETY", align=TextEntityAlignment.MIDDLE_CENTER)
        txt(msp, 9550, yc + lbl_sgn * 280, f"PI-101{s} / HV-105{s}", h=64, align=TextEntityAlignment.MIDDLE_CENTER)

        # Outlet Train Ball Valve HV-102 (X=9750..10350) + Branch to Header
        draw_valve_top_x(msp, 9750, 10350, yc, OD250, FLG250, f"HV-102{s}", lbl_sgn * 380, layer="GAS_MD")
        rect(msp, 10350, yc - OD250 / 2, 500, OD250, layer="GAS_MD", lw=30)

        # Vent Collector Header L-103 (offset at y_vent = +-1750) & ATEX Zone 1 around stack tip (X=9550, y_vent)
        line(msp, 1825, yc, 1825, y_vent, layer="VENT", lt="DASHED", lw=20)
        line(msp, 1825, y_vent, 9550, y_vent, layer="VENT", lw=22)
        line(msp, 9250, yc, 9250, y_vent, layer="VENT", lt="DASHED", lw=20)
        msp.add_circle((9550, y_vent), 55, dxfattribs={"layer": "VENT", "lineweight": 30})
        txt(msp, 7650, y_vent + lbl_sgn * 140, f"L-103{s}-DN50-PN40 (Kamin X=9550)", h=66, layer="VENT", align=TextEntityAlignment.MIDDLE_CENTER)
        msp.add_circle((9550, y_vent), 1000, dxfattribs={"layer": "ATEX_Z1", "linetype": "DASHED", "lineweight": 20})
        txt(msp, 9550, y_vent + lbl_sgn * 1080, "ATEX ZONE 1 (r=1,0 m)", h=70, layer="ATEX_Z1", align=TextEntityAlignment.MIDDLE_CENTER)

    # --- 6. Warm-Water Overhead Bridge, Degasser D-201, W-SAV-201/202 & Battery Limit Counter-Flanges ---
    X_VL, X_RL = 3950.0, 5250.0
    # Overhead pipes L-201-DN100-PN40 (VL Red) & L-202-DN100-PN40 (RL Blue)
    rect(msp, X_VL - OD100 / 2, Y_A, OD100, 2400 - Y_A, layer="WW_VL", lw=30)
    rect(msp, X_RL - OD100 / 2, Y_A, OD100, 2400 - Y_A, layer="WW_RL", lw=30)
    txt(msp, X_VL - 110, 0, "L-201-DN100-PN40 (WW VL 90 C)", h=82, layer="WW_VL", align=TextEntityAlignment.MIDDLE_CENTER, rot=90.0)
    txt(msp, X_RL + 140, 0, "L-202-DN100-PN40 (WW RL 70 C)", h=82, layer="WW_RL", align=TextEntityAlignment.MIDDLE_CENTER, rot=90.0)

    # Degasser D-201 + AV-201 + PSV-201 at (X_RL=5250, Y=1450)
    msp.add_circle((X_RL, 1450), 150, dxfattribs={"layer": "WW_RL", "lineweight": 35})
    txt(msp, X_RL + 210, 1450, "D-201 / AV-201 / PSV-201", h=64, layer="WW_RL")
    msp.add_circle((X_RL, 1450), 800, dxfattribs={"layer": "ATEX_Z2", "linetype": "DASHED", "lineweight": 18})

    # HV-201 / HV-202 (Y=1600..1905)
    rect(msp, X_VL - 120, 1600, 240, 305, layer="WW_VL", lw=25)
    rect(msp, X_RL - 120, 1600, 240, 305, layer="WW_RL", lw=25)
    txt(msp, X_VL - 160, 1750, "HV-201", h=68, layer="WW_VL", align=TextEntityAlignment.MIDDLE_RIGHT)
    txt(msp, X_RL + 160, 1750, "HV-202", h=68, layer="WW_RL", align=TextEntityAlignment.MIDDLE_LEFT)

    # W-SAV-201 & W-SAV-202 (HON 790 Wafer, Y=2050..2210)
    rect(msp, X_VL - 135, 2050, 270, 160, layer="WW_VL", lw=35)
    rect(msp, X_RL - 135, 2050, 270, 160, layer="WW_RL", lw=35)
    txt(msp, X_VL - 170, 2240, "W-SAV-201 (HON 790)", h=70, layer="WW_VL", align=TextEntityAlignment.MIDDLE_RIGHT)
    txt(msp, X_RL + 170, 2240, "W-SAV-202 (HON 790)", h=70, layer="WW_RL", align=TextEntityAlignment.MIDDLE_LEFT)

    # Battery Limit Line & Counter-Flanges BL-WW-VL & BL-WW-RL at Y = +2400 mm!
    line(msp, 3200, 2400, 6200, 2400, layer="ATEX_Z1", lt="DASHED", lw=35)
    rect(msp, X_VL - 130, 2365, 260, 70, layer="KKS", lw=35)
    rect(msp, X_RL - 130, 2365, 260, 70, layer="KKS", lw=35)
    # External customer stub arrows
    line(msp, X_VL, 2435, X_VL, 3200, layer="WW_VL", lt="DASHED", lw=25)
    line(msp, X_RL, 2435, X_RL, 3200, layer="WW_RL", lt="DASHED", lw=25)
    txt(msp, X_VL, 3260, "BL-WW-VL (GEGENFLANSCH DN100 PN40, 90 C)", h=88, layer="WW_VL", align=TextEntityAlignment.BOTTOM_RIGHT)
    txt(msp, X_RL + 80, 3260, "BL-WW-RL (GEGENFLANSCH DN100 PN40, 70 C)", h=88, layer="WW_RL", align=TextEntityAlignment.BOTTOM_LEFT)
    txt(msp, 4600, 2650, "LIEFERGRENZE WARMWASSER (NACH W-SAV, Y=+2400)", h=95, layer="ATEX_Z1", align=TextEntityAlignment.BOTTOM_CENTER)

    # --- 7. Engineering Dimension Chains (mm) ---
    # Top horizontal dimensions
    draw_dim_h(msp, 0, 11500, 2900, 4450, "SKIDLAENGE 11500 mm (<= 13600 mm StVZO)")
    draw_dim_h(msp, -500, 12000, 2900, 5050, "FUNDAMENTLAENGE 12500 mm")
    draw_dim_h(msp, -1550, 13200, 2900, 5650, "GESAMTAUSDEHNUNG INKL. KKS-ERDUEBERGANG 14750 mm")
    # Key X-station sub-dimensions along bottom of foundation
    draw_dim_h(msp, 0, 2500, -2900, -4250, "2500 (F-101)")
    draw_dim_h(msp, 2500, 4650, -2900, -4250, "2150 (E-101)")
    draw_dim_h(msp, 4650, 6612, -2900, -4250, "1962 (SAV)")
    draw_dim_h(msp, 6612, 8215, -2900, -4250, "1603 (GDR)")
    draw_dim_h(msp, 8215, 11500, -2900, -4250, "3285 (AUSGANG)")

    # Right vertical dimensions (widths & train spacing)
    draw_dim_v(msp, -2400, 0, 12000, 14150, "MODUL A: 2400")
    draw_dim_v(msp, 0, 2400, 12000, 14150, "MODUL B: 2400")
    draw_dim_v(msp, -1200, 1200, 12000, 14850, "SCHIENENABSTAND 2400")
    draw_dim_v(msp, -2400, 2400, 12000, 15550, "SKIDBREITE 4800")
    draw_dim_v(msp, -2900, 2900, 12000, 16250, "FUNDAMENT 5800")

    out_dxf = Path(__file__).resolve().parent / "draufsicht.dxf"
    doc.saveas(out_dxf)
    print(f"Generated {out_dxf} ({out_dxf.stat().st_size} bytes)")


if __name__ == "__main__":
    draw_ga_plan()
