#!/usr/bin/env python3
"""
Generate DIN EN ISO 6412-2 Piping Isometric Drawing for Gas Train A (Strang Schiene A)
in DXF (for CADCraft DWG & PDF export) strictly from 01_auslegung/master_data.json.
Format: DIN EN ISO 5457 A2 Landscape (594 x 420 mm), Unscaled (o. M.) per ISO 6412-2,
Right-handed 30-deg isometric axes (+X East = up-right 30 deg, +Y North = up-left 150 deg, +Z Up).
Includes North Arrow, Elevations (OKF +-0.000, CL +0.800, UG -1.000), True Dimensions,
Weld Callouts (W01..W24, Shop vs Field), Spec Break PN100|PN40, Equipment/Valve/Instrument Tags,
Complete Material Take-Off (MTO), and DIN EN ISO 7200 Title Block.
"""

import json
import math
from pathlib import Path
import ezdxf
from ezdxf.enums import TextEntityAlignment

ROOT = Path(__file__).resolve().parent.parent
MASTER = json.loads((ROOT / "01_auslegung" / "master_data.json").read_text(encoding="utf-8"))

W, H = 594.0, 420.0  # DIN A2 Landscape in mm

COS30 = math.cos(math.radians(30.0))  # 0.866025
SIN30 = math.sin(math.radians(30.0))  # 0.500000


def iso_pt(x: float, y: float, z: float, ox: float = 95.0, oy: float = 178.0, sc: float = 0.72) -> tuple[float, float]:
    """
    Right-handed 30-degree isometric projection:
      +X (East, gas flow) -> (+cos30, +sin30)
      +Y (North, Skid B)  -> (-cos30, +sin30)
      +Z (Up)             -> (0, +1)
    Inputs x, y, z are schematic drawing units scaled by sc to sit cleanly between
    North arrow (top-left), Notes box (bottom-left), and MTO table (right x=416).
    """
    px = ox + sc * (x * COS30 - y * COS30)
    py = oy + sc * (x * SIN30 + y * SIN30 + z)
    return (px, py)


def add_layers(doc):
    layers = [
        ("BORDER", 7),
        ("GAS_HD", 5),
        ("GAS_MD", 4),
        ("VENT", 8),
        ("WW_VL", 1),
        ("WW_RL", 150),
        ("VALVES", 7),
        ("SAFETY", 30),
        ("KKS", 40),
        ("WELDS", 1),
        ("DIMS", 7),
        ("TEXT", 7),
        ("MTO", 7),
        ("AUX", 9),
    ]
    for name, color in layers:
        doc.layers.add(name, color=color)
    if "DASHED" not in doc.linetypes:
        doc.linetypes.add("DASHED", pattern=[0.6, 0.4, -0.2], description="Dashed")
    if "CENTER" not in doc.linetypes:
        doc.linetypes.add("CENTER", pattern=[1.2, 0.8, -0.15, 0.1, -0.15], description="Center")


def rect(msp, x, y, w, h, layer="BORDER", lt="CONTINUOUS", lw=25):
    msp.add_lwpolyline([(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)],
                       dxfattribs={"layer": layer, "linetype": lt, "lineweight": lw})


def line(msp, p1, p2, layer="BORDER", lt="CONTINUOUS", lw=25):
    msp.add_line(p1, p2, dxfattribs={"layer": layer, "linetype": lt, "lineweight": lw})


def txt(msp, x, y, s, h=2.6, layer="TEXT", align=TextEntityAlignment.LEFT, rot=0.0):
    t = msp.add_text(s, dxfattribs={"layer": layer, "height": h, "rotation": rot})
    t.set_placement((x, y), align=align)
    return t


def iso_pipe(msp, p1_3d, p2_3d, layer="GAS_HD", lw=50, lt="CONTINUOUS"):
    p1 = iso_pt(*p1_3d)
    p2 = iso_pt(*p2_3d)
    line(msp, p1, p2, layer=layer, lw=lw, lt=lt)
    return p1, p2


def iso_flange(msp, pt_3d, axis="X", size=4.2, layer="VALVES"):
    """Draw a flange pair perpendicular to the pipe axis in isometric projection."""
    x, y, z = pt_3d
    if axis == "X":
        # Tick along Z
        p_a = iso_pt(x, y, z - size)
        p_b = iso_pt(x, y, z + size)
    elif axis == "Y":
        p_a = iso_pt(x, y, z - size)
        p_b = iso_pt(x, y, z + size)
    else:  # Z
        p_a = iso_pt(x - size, y, z)
        p_b = iso_pt(x + size, y, z)
    line(msp, p_a, p_b, layer=layer, lw=35)


def iso_valve_x(msp, x_mid, y, z, half_l, tag, sub="", layer="VALVES", kind="BALL", lbl_dz=13.0):
    """Draw ISO 6412-2 isometric bowtie valve symbol along +X axis."""
    p_l = iso_pt(x_mid - half_l, y, z)
    p_r = iso_pt(x_mid + half_l, y, z)
    p_m = iso_pt(x_mid, y, z)
    h = 4.2
    # Bowtie triangles along X-Z plane
    p_lt = iso_pt(x_mid - half_l, y, z + h)
    p_lb = iso_pt(x_mid - half_l, y, z - h)
    p_rt = iso_pt(x_mid + half_l, y, z + h)
    p_rb = iso_pt(x_mid + half_l, y, z - h)
    msp.add_lwpolyline([p_lt, p_lb, p_rt, p_rb, p_lt], dxfattribs={"layer": layer, "lineweight": 35})
    # Flanges at both ends
    iso_flange(msp, (x_mid - half_l - 1.2, y, z), "X", 4.8, layer)
    iso_flange(msp, (x_mid + half_l + 1.2, y, z), "X", 4.8, layer)
    # Actuator symbol
    p_top = iso_pt(x_mid, y, z + 8.5)
    line(msp, p_m, p_top, layer=layer, lw=25)
    if kind == "BALL":
        msp.add_circle(p_m, 2.0, dxfattribs={"layer": layer, "lineweight": 25})
        line(msp, (p_top[0] - 3.5, p_top[1]), (p_top[0] + 3.5, p_top[1]), layer=layer, lw=30)
    elif kind == "SAV":
        rect(msp, p_top[0] - 4.2, p_top[1], 8.4, 4.5, layer="SAFETY", lw=30)
        txt(msp, p_top[0], p_top[1] + 2.2, "SAV", h=2.0, layer="SAFETY", align=TextEntityAlignment.MIDDLE_CENTER)
    elif kind in ("GDR", "MON"):
        msp.add_arc(p_top, 4.2, 0, 180, dxfattribs={"layer": layer, "lineweight": 30})
        line(msp, (p_top[0] - 4.2, p_top[1]), (p_top[0] + 4.2, p_top[1]), layer=layer, lw=25)
        txt(msp, p_top[0], p_top[1] + 2.0, kind, h=1.8, layer=layer, align=TextEntityAlignment.MIDDLE_CENTER)

    # Tag callout with leader
    pt_lbl = iso_pt(x_mid, y, z + lbl_dz)
    if abs(lbl_dz) > 10:
        sign = 1 if lbl_dz > 0 else -1
        line(msp, iso_pt(x_mid, y, z + sign * 5.0), (pt_lbl[0], pt_lbl[1] - sign * 2.0), layer="AUX", lw=13)
    txt(msp, pt_lbl[0], pt_lbl[1], tag, h=2.3, layer="TEXT", align=TextEntityAlignment.BOTTOM_CENTER)
    if sub:
        txt(msp, pt_lbl[0], pt_lbl[1] - 2.9, sub, h=1.8, layer="AUX", align=TextEntityAlignment.BOTTOM_CENTER)


def iso_weld(msp, pt_3d, w_id: str, dx=0.0, dy=-6.5, field=False):
    """Draw ISO 6412-2 butt-weld dot and numbered weld callout (WS/FW)."""
    p = iso_pt(*pt_3d)
    msp.add_circle(p, 1.35, dxfattribs={"layer": "WELDS", "lineweight": 35})
    msp.add_circle(p, 0.65, dxfattribs={"layer": "WELDS", "lineweight": 35})
    lx, ly = p[0] + dx, p[1] + dy
    line(msp, p, (lx, ly), layer="WELDS", lw=13)
    if field:
        # Diamond / square for Field Weld (FW)
        rect(msp, lx - 4.2, ly - 2.0, 8.4, 4.0, layer="WELDS", lw=18)
    else:
        # Pill/circle for Shop Weld (WS)
        msp.add_circle((lx, ly), 2.8, dxfattribs={"layer": "WELDS", "lineweight": 15})
    txt(msp, lx, ly, w_id, h=1.85, layer="WELDS", align=TextEntityAlignment.MIDDLE_CENTER)


def iso_dim(msp, p1_3d, p2_3d, dz_off: float, label: str, dy_off: float = 0.0):
    """Draw an isometric dimension line parallel to segment p1->p2 offset by (0, dy_off, dz_off)."""
    a0 = iso_pt(*p1_3d)
    b0 = iso_pt(*p2_3d)
    a1 = iso_pt(p1_3d[0], p1_3d[1] + dy_off, p1_3d[2] + dz_off)
    b1 = iso_pt(p2_3d[0], p2_3d[1] + dy_off, p2_3d[2] + dz_off)
    line(msp, a0, a1, layer="DIMS", lw=13)
    line(msp, b0, b1, layer="DIMS", lw=13)
    line(msp, a1, b1, layer="DIMS", lw=18)
    # Ticks
    for p in (a1, b1):
        line(msp, (p[0] - 1.5, p[1] - 1.5), (p[0] + 1.5, p[1] + 1.5), layer="DIMS", lw=25)
    mx, my = (a1[0] + b1[0]) / 2.0, (a1[1] + b1[1]) / 2.0
    ang = math.degrees(math.atan2(b1[1] - a1[1], b1[0] - a1[0]))
    if ang > 90 or ang < -90:
        ang += 180
    txt(msp, mx, my + 2.2, label, h=2.3, layer="DIMS", align=TextEntityAlignment.BOTTOM_CENTER, rot=ang)


def draw_frame_mto_title(msp):
    # Outer A2 border & DIN EN ISO 5457 inner frame
    rect(msp, 0, 0, W, H, layer="BORDER", lw=18)
    rect(msp, 20, 10, W - 30, H - 20, layer="BORDER", lw=35)

    # Top title banner
    txt(msp, 212, H - 18, "ROHRISOMETRIE (DIN EN ISO 6412-2) – GASDRUCKREGELANLAGE RINCHNACH – STRANG SCHIENE A", h=4.4, align=TextEntityAlignment.MIDDLE_CENTER)
    txt(msp, 212, H - 25, "Leitungen: L-100-DN200-PN100 -> L-101A-DN200-PN100 -> L-102A-DN250-PN40 -> L-199-DN250-PN40 | Abblase: L-103A-DN50-PN40 | Werkstoff: P355NL1", h=2.5, align=TextEntityAlignment.MIDDLE_CENTER)

    # Isometric North Arrow (top-left inside frame: +Y = North = up-left 150 deg!)
    nx, ny = 52.0, H - 54.0
    msp.add_circle((nx, ny), 13.0, dxfattribs={"layer": "BORDER", "lineweight": 20})
    # Triad axes: N (+Y up-left), E (+X up-right), UP (+Z)
    n_tip = (nx - 11.0 * COS30, ny + 11.0 * SIN30)
    e_tip = (nx + 9.0 * COS30, ny + 9.0 * SIN30)
    z_tip = (nx, ny + 10.0)
    line(msp, (nx, ny), n_tip, layer="BORDER", lw=40)
    line(msp, (nx, ny), e_tip, layer="AUX", lw=18)
    line(msp, (nx, ny), z_tip, layer="AUX", lw=18)
    txt(msp, n_tip[0] - 2.5, n_tip[1] + 1.5, "N (+Y)", h=3.2, align=TextEntityAlignment.BOTTOM_RIGHT)
    txt(msp, e_tip[0] + 2.0, e_tip[1] + 1.0, "O (+X)", h=2.4, layer="AUX", align=TextEntityAlignment.BOTTOM_LEFT)
    txt(msp, z_tip[0], z_tip[1] + 2.0, "+Z", h=2.2, layer="AUX", align=TextEntityAlignment.BOTTOM_CENTER)
    txt(msp, nx, ny - 16.5, "UNMASSSTAEBLICH (o. M.)", h=2.1, align=TextEntityAlignment.TOP_CENTER)

    # Weld & Symbol Legend (bottom-left)
    lx, ly, lw_b, lh_b = 24.0, 14.0, 185.0, 62.0
    rect(msp, lx, ly, lw_b, lh_b, layer="BORDER", lw=25)
    line(msp, (lx, ly + lh_b - 7.5), (lx + lw_b, ly + lh_b - 7.5), layer="BORDER", lw=18)
    txt(msp, lx + lw_b / 2.0, ly + lh_b - 3.8, "SCHWEISSNAHT-, PRUEF- & PROZESSDATEN (STRANG A)", h=2.5, align=TextEntityAlignment.MIDDLE_CENTER)

    info_lines = [
        "Werkstoff Druckleitungen: P355NL1 (1.0566, EN 10216-3), MDMT = -40 C",
        "HD-Teil (L-100/L-101A): DN200 (219,1x8,0) / DN100 (114,3x6,3), DP=70 bar, STP=100,1 bar",
        "MD-Teil (L-102A/L-199): DN250 (273,0x6,3), DP=MOPd=40 bar, MIPd=44 bar, STP=57,2 bar",
        "Abblaseleitung L-103A:  DN50 (60,3x3,6), DP=40 bar | Isolierung MD: 80 mm Schallschutz",
        "Schweissnaehte: Kreis = Werkstattnaht (WS, W01..W24) | Rechteck = Montagenaht (FW)",
        "ZfP (EN 13480-5, z=1,0): 100 % VT + 100 % RT/UT auf alle Rundnaehte; DGRL Kat. III/IV",
        "Rohrmittenhoehe (CL): exakt +800 mm ueber OKF (+-0,000 m) | Erduebergang: -1000 mm",
        "Betriebsdaten: Erdgas H, 40-60 -> 30 bar(ue), 5-15 kg/s, T2 >= 5 C, v_max = 14,26 m/s",
    ]
    yy = ly + lh_b - 12.0
    for s in info_lines:
        txt(msp, lx + 3.0, yy, s, h=2.15)
        yy -= 6.1

    # --- Material Take-Off (MTO / Stueckliste) Panel on Right (x=416..582, y=94..408) ---
    mx, my, mw, mh = 416.0, 94.0, 166.0, 314.0
    rect(msp, mx, my, mw, mh, layer="BORDER", lw=30)
    line(msp, (mx, my + mh - 9.0), (mx + mw, my + mh - 9.0), layer="BORDER", lw=22)
    txt(msp, mx + mw / 2.0, my + mh - 4.5, "STUECKLISTE / MTO – STRANG SCHIENE A", h=3.0, align=TextEntityAlignment.MIDDLE_CENTER)

    # Table header
    hdr_y = my + mh - 16.0
    line(msp, (mx, hdr_y), (mx + mw, hdr_y), layer="BORDER", lw=18)
    cols = [mx, mx + 12, mx + 86, mx + 114, mx + 144, mx + mw]
    for cx in cols[1:-1]:
        line(msp, (cx, my), (cx, my + mh - 9.0), layer="MTO", lw=13)
    txt(msp, mx + 6, hdr_y + 3.5, "Pos", h=2.2, align=TextEntityAlignment.MIDDLE_CENTER)
    txt(msp, mx + 14, hdr_y + 3.5, "Benennung / Tag / Norm", h=2.2, align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, mx + 100, hdr_y + 3.5, "DN / PN", h=2.2, align=TextEntityAlignment.MIDDLE_CENTER)
    txt(msp, mx + 129, hdr_y + 3.5, "Werkstoff", h=2.2, align=TextEntityAlignment.MIDDLE_CENTER)
    txt(msp, mx + 155, hdr_y + 3.5, "Menge", h=2.2, align=TextEntityAlignment.MIDDLE_CENTER)

    mto_rows = [
        ("01", "Nahtl. Rohr 219,1x8,0 (L-100/101A)", "DN200 PN100", "P355NL1", "6,8 m"),
        ("02", "Nahtl. Rohr 114,3x6,3 (Reglerspool)", "DN100 PN100", "P355NL1", "0,5 m"),
        ("03", "Nahtl. Rohr 273,0x6,3 (L-102A/199)", "DN250 PN40", "P355NL1", "6,3 m"),
        ("04", "Nahtl. Rohr 60,3x3,6 (L-103A Abbl.)", "DN50 PN40", "P355NL1", "4,2 m"),
        ("05", "Rohrbogen 90 deg R=1,5D EN 10253", "DN200 PN100", "P355NL1", "3 Stk"),
        ("06", "Rohrbogen 90 deg R=1,5D EN 10253", "DN250 PN40", "P355NL1", "3 Stk"),
        ("07", "T-Stueck gleich (Sammler L-100/199)", "DN200/250", "P355NL1", "2 Stk"),
        ("08", "Reduzierung kon. EN 10253-2", "200x100 PN100", "P355NL1", "1 Stk"),
        ("09", "Erweiterung kon. EN 10253-2", "100x250 PN40", "P355NL1", "1 Stk"),
        ("10", "Vorschweissflansch EN 1092-1 T.11", "DN200 PN100", "P355NL1", "12 Stk"),
        ("11", "Vorschweissflansch EN 1092-1 T.11", "DN100 PN100", "P355NL1", "4 Stk"),
        ("12", "Vorschweissflansch EN 1092-1 T.11", "DN250 PN40", "P355NL1", "6 Stk"),
        ("13", "Spiraldicht. + Schraubenbolzen 8.8", "DN100-250", "1.4571/Gra.", "11 Satz"),
        ("14", "KKS-Isolierstueck IJ-101 (RMA IK)", "DN200 PN100", "L360NB", "1 Stk"),
        ("15", "KKS-Isolierstueck IJ-102 (RMA IK)", "DN250 PN40", "L360NB", "1 Stk"),
        ("16", "Kugelhahn HV-100 / HV-101A (RMA)", "DN200 PN100", "Stahl FS", "2 Stk"),
        ("17", "Patronenfilter F-101A (HFA-200)", "DN200 PN100", "P355NL1", "1 Stk"),
        ("18", "Gasvorwaermer E-101A (Funke 900kW)", "DN200/100", "1.4571/P355", "1 Stk"),
        ("19", "SAV XV-101A (HON 711 S2, 36,5 bar)", "DN200 PN100", "Stahl", "1 Stk"),
        ("20", "Monitor PCV-102A (HON 512, 32,5b)", "DN100 PN100", "Stahl LN", "1 Stk"),
        ("21", "Regler PCV-101A (HON 512, 30,0b)", "DN100 PN100", "Stahl LN", "1 Stk"),
        ("22", "SBV PSV-101A (LESER 441, 34,0b)", "DN25/40 PN40", "1.0619", "1 Stk"),
        ("23", "Kugelhahn HV-102A / HV-199 (RMA)", "DN250 PN40", "Stahl FS", "2 Stk"),
        ("24", "Hilfs-KH HV-103A/104A/105A (KHA)", "DN25 PN40/100", "1.0619", "3 Stk"),
        ("25", "MSR: PDT-101A, TT-101A, TIC-101A", "Ex ia SIL2", "E+H / WIKA", "4 Stk"),
        ("26", "WW-Anschluss E-101A (HV-203/204A)", "DN100 PN40", "TCV-201A", "1 Satz"),
        ("27", "Schweissnaehte (20 WS + 4 FW)", "100% RT/UT", "EN 13480-5", "24 Stk"),
    ]
    ry = hdr_y - 5.2
    step = 10.6
    for pos, desc, dnpn, mat, qty in mto_rows:
        line(msp, (mx, ry - 5.2), (mx + mw, ry - 5.2), layer="AUX", lw=9)
        txt(msp, mx + 6, ry, pos, h=2.0, align=TextEntityAlignment.MIDDLE_CENTER)
        txt(msp, mx + 13.5, ry, desc, h=1.95, align=TextEntityAlignment.MIDDLE_LEFT)
        txt(msp, mx + 100, ry, dnpn, h=1.9, align=TextEntityAlignment.MIDDLE_CENTER)
        txt(msp, mx + 129, ry, mat, h=1.9, align=TextEntityAlignment.MIDDLE_CENTER)
        txt(msp, mx + 155, ry, qty, h=2.0, align=TextEntityAlignment.MIDDLE_CENTER)
        ry -= step

    # --- DIN EN ISO 7200 Title Block (bottom-right: x=416..582, y=10..92) ---
    tx, ty, tw, th = 416.0, 10.0, 166.0, 82.0
    rect(msp, tx, ty, tw, th, layer="BORDER", lw=35)
    line(msp, (tx, ty + 64), (tx + tw, ty + 64), layer="BORDER", lw=20)
    line(msp, (tx, ty + 42), (tx + tw, ty + 42), layer="BORDER", lw=20)
    line(msp, (tx, ty + 28), (tx + tw, ty + 28), layer="BORDER", lw=20)
    line(msp, (tx, ty + 14), (tx + tw, ty + 14), layer="BORDER", lw=20)
    line(msp, (tx + 86, ty), (tx + 86, ty + 28), layer="BORDER", lw=18)
    line(msp, (tx + 130, ty), (tx + 130, ty + 28), layer="BORDER", lw=18)

    txt(msp, tx + 3, ty + 76, "Eigentuemer / Planungsbuero (DIN EN ISO 7200):", h=2.1)
    txt(msp, tx + 3, ty + 67.5, "Bavaria GasTech Engineering GmbH, Regen", h=3.8)

    txt(msp, tx + 3, ty + 58, "Benennung / Titel:", h=2.1)
    txt(msp, tx + 3, ty + 50.5, "Rohrisometrie Strang Schiene A (GDRA Skid)", h=3.6)
    txt(msp, tx + 3, ty + 44.5, "Standort Rinchnach | CL +800 mm OKF | 2x100 %", h=2.5)

    txt(msp, tx + 3, ty + 37, "Normen / Dokumentenart:", h=2.0)
    txt(msp, tx + 3, ty + 30.5, "Rohrisometrie nach DIN EN ISO 6412-2 | EN 13480 | DVGW G 491", h=2.3)

    txt(msp, tx + 3, ty + 23.5, "Dokumenten-Nr.:", h=2.0)
    txt(msp, tx + 3, ty + 17.0, "BGT-GDRA-RIN-2026-001-ISO-A", h=2.9)
    txt(msp, tx + 89, ty + 23.5, "Datum:", h=2.0)
    txt(msp, tx + 89, ty + 17.0, "2026-12-22", h=2.8)
    txt(msp, tx + 133, ty + 23.5, "Revision:", h=2.0)
    txt(msp, tx + 133, ty + 17.0, "Rev. A", h=3.0)

    txt(msp, tx + 3, ty + 9.5, "Erstellt (SSOT):", h=2.0)
    txt(msp, tx + 3, ty + 3.2, "Core-Benchmark v3.0 / CADCraft", h=2.5)
    txt(msp, tx + 89, ty + 9.5, "Massstab / Format:", h=2.0)
    txt(msp, tx + 89, ty + 3.2, "o. M. / DIN A2", h=2.8)
    txt(msp, tx + 133, ty + 9.5, "Blatt:", h=2.0)
    txt(msp, tx + 133, ty + 3.2, "1 / 1", h=2.9)


def draw_isometric():
    doc = ezdxf.new("R2010")
    add_layers(doc)
    msp = doc.modelspace()
    draw_frame_mto_title(msp)

    # Schematic unscaled 3D coordinates (mm on sheet) projected with right-handed 30-deg iso_pt!
    # Origin shifted cleanly so whole train sweeps diagonally from bottom-left (55, 100) to top-right (395, 345)
    # Z levels (schematic): Z_UG = -26, Z_OKF = 0, Z_CL = +28, Z_VENT = +66, Z_WW = +62
    Z_UG, Z_OKF, Z_CL, Z_VENT, Z_WW = -26.0, 0.0, 28.0, 68.0, 66.0
    Y_HDR = 0.0
    Y_A = -42.0   # Train A offset along -Y (down-right in iso! Wait: -Y maps to (+cos30, -sin30) = down-right!)

    # --- 1. Underground Inlet (X = -65 .. -24, Y=0, Z=Z_UG) + KKS IJ-101 + Riser to Z_CL ---
    iso_pipe(msp, (-65, Y_HDR, Z_UG), (-52, Y_HDR, Z_UG), "GAS_HD", lw=45, lt="DASHED")
    iso_pipe(msp, (-52, Y_HDR, Z_UG), (-38, Y_HDR, Z_UG), "KKS", lw=65)
    p_ij1 = iso_pt(-45, Y_HDR, Z_UG)
    rect(msp, p_ij1[0] - 3.0, p_ij1[1] - 3.0, 6.0, 6.0, layer="KKS", lw=25)
    txt(msp, p_ij1[0] - 3, p_ij1[1] - 7, "IJ-101 (KKS DN200)", h=2.3, align=TextEntityAlignment.TOP_CENTER)
    txt(msp, p_ij1[0] - 3, p_ij1[1] - 10.5, "EL -1.000 m (ERDVERLEGT)", h=1.9, layer="AUX", align=TextEntityAlignment.TOP_CENTER)
    iso_weld(msp, (-52, Y_HDR, Z_UG), "W01", dx=-6, dy=7, field=True)
    iso_weld(msp, (-38, Y_HDR, Z_UG), "W02", dx=5, dy=-6, field=True)

    iso_pipe(msp, (-38, Y_HDR, Z_UG), (-24, Y_HDR, Z_UG), "GAS_HD", lw=45)
    # Riser (-24, 0, Z_UG -> Z_CL) through OKF
    iso_pipe(msp, (-24, Y_HDR, Z_UG), (-24, Y_HDR, Z_CL), "GAS_HD", lw=50)
    iso_weld(msp, (-24, Y_HDR, Z_UG + 5), "W03", dx=8, dy=-3, field=False)
    # Ground / OKF symbol at Z=0
    p_okf1 = iso_pt(-24, Y_HDR, Z_OKF)
    line(msp, (p_okf1[0] - 8, p_okf1[1]), (p_okf1[0] + 8, p_okf1[1]), layer="KKS", lw=25, lt="DASHED")
    txt(msp, p_okf1[0] - 10, p_okf1[1], "OKF +-0.000", h=2.1, layer="KKS", align=TextEntityAlignment.MIDDLE_RIGHT)
    iso_dim(msp, (-24, Y_HDR, Z_UG), (-24, Y_HDR, Z_CL), 0.0, "1800", dy_off=14.0)

    # Horizontal to HV-100 & Inlet Header (X=-24..+18, Y=0, Z=Z_CL)
    iso_pipe(msp, (-24, Y_HDR, Z_CL), (-14, Y_HDR, Z_CL), "GAS_HD", lw=50)
    iso_weld(msp, (-18, Y_HDR, Z_CL), "W04", dx=-5, dy=8)
    iso_valve_x(msp, -6, Y_HDR, Z_CL, 6.5, "HV-100", "DN200 PN100", "VALVES", "BALL", lbl_dz=18.0)
    iso_pipe(msp, (2, Y_HDR, Z_CL), (18, Y_HDR, Z_CL), "GAS_HD", lw=50)
    iso_weld(msp, (9, Y_HDR, Z_CL), "W05", dx=-4, dy=9)

    # Inlet header instruments PI-100 / PT-100 / TT-100 callout
    p_i100 = iso_pt(14, Y_HDR, Z_CL)
    line(msp, p_i100, (p_i100[0] - 5, p_i100[1] + 15), layer="AUX", lw=14)
    txt(msp, p_i100[0] - 6, p_i100[1] + 16, "PI-100 / PT-100 / TT-100", h=2.2, align=TextEntityAlignment.BOTTOM_RIGHT)

    # Continuation stub to Train B (+Y) & Branch to Train A (-Y = -42)
    iso_pipe(msp, (18, Y_HDR, Z_CL), (18, 16, Z_CL), "GAS_HD", lw=35, lt="DASHED")
    p_tb = iso_pt(18, 18, Z_CL)
    txt(msp, p_tb[0] - 2, p_tb[1] + 2, "ZU SCHIENE B (+Y 1200)", h=2.1, layer="AUX", align=TextEntityAlignment.BOTTOM_RIGHT)
    iso_pipe(msp, (18, Y_HDR, Z_CL), (18, Y_A, Z_CL), "GAS_HD", lw=50)
    iso_weld(msp, (18, Y_A + 6, Z_CL), "W06", dx=7, dy=4)
    iso_dim(msp, (18, Y_HDR, Z_CL), (18, Y_A, Z_CL), -14.0, "1200 (Y_A)")

    # --- 2. TRAIN A MAIN RUN (Y = Y_A = -42, Z = Z_CL = +28, X = 18 .. 285) ---
    p_cl = iso_pt(22, Y_A, Z_CL)
    txt(msp, p_cl[0] + 6, p_cl[1] - 11, "ROHRMITTENHOEHE CL = +800 mm UEBER OKF", h=2.4, layer="GAS_HD")

    # Branch spool X=18..34 -> HV-101A (X=34..48)
    iso_pipe(msp, (18, Y_A, Z_CL), (34, Y_A, Z_CL), "GAS_HD", lw=50)
    iso_weld(msp, (28, Y_A, Z_CL), "W07", dx=2, dy=-7)
    iso_valve_x(msp, 41, Y_A, Z_CL, 6.5, "HV-101A", "DN200 (650)", "VALVES", "BALL", lbl_dz=22.0)

    # Spool X=49..64 + HD Vent HV-103A at X=56
    iso_pipe(msp, (49, Y_A, Z_CL), (64, Y_A, Z_CL), "GAS_HD", lw=50)
    iso_weld(msp, (53, Y_A, Z_CL), "W08", dx=4, dy=-7)
    iso_pipe(msp, (57, Y_A, Z_CL), (57, Y_A, Z_VENT), "VENT", lw=25)
    p_v103 = iso_pt(57, Y_A, Z_CL + 24)
    msp.add_circle(p_v103, 1.8, dxfattribs={"layer": "VENT", "lineweight": 25})
    txt(msp, p_v103[0] - 3, p_v103[1] + 1, "HV-103A", h=1.9, layer="VENT", align=TextEntityAlignment.MIDDLE_RIGHT)

    # Cartridge Filter F-101A (X=64..86)
    iso_flange(msp, (64, Y_A, Z_CL), "X", 4.6, "VALVES")
    iso_flange(msp, (86, Y_A, Z_CL), "X", 4.6, "VALVES")
    iso_pipe(msp, (64, Y_A, Z_CL), (86, Y_A, Z_CL), "GAS_HD", lw=40)
    pf = iso_pt(75, Y_A, Z_CL)
    rect(msp, pf[0] - 4.8, pf[1] - 8.0, 9.6, 18.0, layer="VALVES", lw=32)
    line(msp, (pf[0], pf[1] - 6), (pf[0], pf[1] + 8), layer="GAS_HD", lw=16, lt="DASHED")
    txt(msp, pf[0] - 3, pf[1] + 18, "F-101A (HFA-200)", h=2.3, align=TextEntityAlignment.BOTTOM_CENTER)
    txt(msp, pf[0] - 3, pf[1] + 14.8, "L=1100 | PDT-101A", h=1.8, layer="AUX", align=TextEntityAlignment.BOTTOM_CENTER)
    line(msp, (pf[0], pf[1] + 10), (pf[0] - 2, pf[1] + 14.5), layer="AUX", lw=12)
    line(msp, (pf[0], pf[1] - 8), (pf[0], pf[1] - 16), layer="VENT", lw=18)
    txt(msp, pf[0] + 2, pf[1] - 15.5, "HV-104A", h=1.8, layer="VENT")
    iso_weld(msp, (61, Y_A, Z_CL), "W09", dx=4, dy=-7)
    iso_weld(msp, (90, Y_A, Z_CL), "W10", dx=4, dy=-7)

    # Spool X=86..102 -> Gas Preheater E-101A (X=102..146, L=2600 mm)
    iso_pipe(msp, (86, Y_A, Z_CL), (102, Y_A, Z_CL), "GAS_HD", lw=50)
    iso_flange(msp, (102, Y_A, Z_CL), "X", 4.8, "VALVES")
    iso_flange(msp, (146, Y_A, Z_CL), "X", 4.8, "VALVES")
    e1 = iso_pt(106, Y_A, Z_CL + 6.0)
    e2 = iso_pt(142, Y_A, Z_CL + 6.0)
    e3 = iso_pt(142, Y_A, Z_CL - 6.0)
    e4 = iso_pt(106, Y_A, Z_CL - 6.0)
    msp.add_lwpolyline([e1, e2, e3, e4, e1], dxfattribs={"layer": "VALVES", "lineweight": 35})
    iso_pipe(msp, (102, Y_A, Z_CL), (106, Y_A, Z_CL), "GAS_HD", lw=50)
    iso_pipe(msp, (142, Y_A, Z_CL), (146, Y_A, Z_CL), "GAS_HD", lw=50)
    pe = iso_pt(124, Y_A, Z_CL)
    txt(msp, pe[0] + 4, pe[1] - 11.0, "E-101A (FUNKE 900 kW)", h=2.3, align=TextEntityAlignment.TOP_CENTER)
    txt(msp, pe[0] + 4, pe[1] - 14.2, "L=2600 | DN200/DN100", h=1.8, layer="AUX", align=TextEntityAlignment.TOP_CENTER)
    iso_weld(msp, (98, Y_A, Z_CL), "W11", dx=4, dy=-7)
    iso_weld(msp, (150, Y_A, Z_CL), "W12", dx=4, dy=-7)

    # Warm-Water Tie-In Stubs on top of E-101A
    iso_pipe(msp, (114, Y_A, Z_CL + 6.0), (114, Y_A, Z_WW + 12), "WW_VL", lw=32)
    iso_flange(msp, (114, Y_A, Z_CL + 14), "Z", 3.0, "WW_VL")
    p_vl = iso_pt(114, Y_A, Z_WW + 12)
    txt(msp, p_vl[0] - 2, p_vl[1] + 1.5, "WW VL 90C (HV-203A, EL +2.050)", h=1.9, layer="WW_VL", align=TextEntityAlignment.BOTTOM_RIGHT)
    iso_pipe(msp, (134, Y_A, Z_CL + 6.0), (134, Y_A, Z_WW + 4), "WW_RL", lw=32)
    iso_flange(msp, (134, Y_A, Z_CL + 14), "Z", 3.0, "WW_RL")
    p_rl = iso_pt(134, Y_A, Z_WW + 4)
    txt(msp, p_rl[0] - 2, p_rl[1] + 1.5, "WW RL 70C (HV-204A/TCV-201A, +2.220)", h=1.9, layer="WW_RL", align=TextEntityAlignment.BOTTOM_RIGHT)

    # Spool X=146..162 + TT-101A -> SAV XV-101A (X=162..178)
    iso_pipe(msp, (146, Y_A, Z_CL), (162, Y_A, Z_CL), "GAS_HD", lw=50)
    p_tt1 = iso_pt(154, Y_A, Z_CL)
    line(msp, p_tt1, (p_tt1[0] - 4, p_tt1[1] + 13), layer="AUX", lw=14)
    txt(msp, p_tt1[0] - 4, p_tt1[1] + 14, "TT-101A", h=2.2, align=TextEntityAlignment.BOTTOM_RIGHT)
    iso_valve_x(msp, 170, Y_A, Z_CL, 7.0, "XV-101A", "HON 711 (725 mm)", "SAFETY", "SAV", lbl_dz=20.0)
    iso_weld(msp, (159, Y_A, Z_CL), "W13", dx=5, dy=-8)
    iso_weld(msp, (181, Y_A, Z_CL), "W14", dx=5, dy=-8)

    # Concentric Reducer 200 -> 100 (X=183..191)
    r1 = iso_pt(183, Y_A, Z_CL + 4.5)
    r2 = iso_pt(191, Y_A, Z_CL + 2.4)
    r3 = iso_pt(191, Y_A, Z_CL - 2.4)
    r4 = iso_pt(183, Y_A, Z_CL - 4.5)
    msp.add_lwpolyline([r1, r2, r3, r4, r1], dxfattribs={"layer": "GAS_HD", "lineweight": 35})
    txt(msp, (r1[0] + r3[0]) / 2, r4[1] - 5, "RED 200x100", h=1.9, layer="GAS_HD", align=TextEntityAlignment.TOP_CENTER)
    iso_pipe(msp, (178, Y_A, Z_CL), (183, Y_A, Z_CL), "GAS_HD", lw=50)

    # Monitor PCV-102A (X=193..205) + Spool (205..215) + Active PCV-101A (X=215..227)
    iso_valve_x(msp, 199, Y_A, Z_CL, 5.5, "PCV-102A", "HON 512 (32,5b)", "GAS_HD", "MON", lbl_dz=21.0)
    iso_pipe(msp, (206, Y_A, Z_CL), (214, Y_A, Z_CL), "GAS_HD", lw=38)
    iso_weld(msp, (210, Y_A, Z_CL), "W15", dx=4, dy=-8)
    iso_valve_x(msp, 221, Y_A, Z_CL, 5.5, "PCV-101A", "HON 512 (30,0b)", "GAS_HD", "GDR", lbl_dz=-16.0)

    # Expander 100 -> 250 (X=229..239) + SPEC BREAK PN 100 | PN 40
    x1 = iso_pt(229, Y_A, Z_CL + 2.4)
    x2 = iso_pt(239, Y_A, Z_CL + 5.0)
    x3 = iso_pt(239, Y_A, Z_CL - 5.0)
    x4 = iso_pt(229, Y_A, Z_CL - 2.4)
    msp.add_lwpolyline([x1, x2, x3, x4, x1], dxfattribs={"layer": "GAS_MD", "lineweight": 35})
    p_sb = iso_pt(234, Y_A, Z_CL)
    line(msp, (p_sb[0], p_sb[1] - 9), (p_sb[0], p_sb[1] + 15), layer="WELDS", lw=22, lt="DASHED")
    txt(msp, p_sb[0], p_sb[1] + 16, "PN100 | PN40", h=2.3, layer="WELDS", align=TextEntityAlignment.BOTTOM_CENTER)
    iso_weld(msp, (242, Y_A, Z_CL), "W16", dx=5, dy=-8)

    # Downstream Sensing Run MD DN 250 (X=239..272) + TIC-101A + PSV-101A + PI-101A + HV-105A
    iso_pipe(msp, (239, Y_A, Z_CL), (272, Y_A, Z_CL), "GAS_MD", lw=55)
    p_tic = iso_pt(247, Y_A, Z_CL)
    line(msp, p_tic, (p_tic[0] + 3, p_tic[1] - 11), layer="AUX", lw=14)
    txt(msp, p_tic[0] + 3, p_tic[1] - 12, "TIC-101A (T2>=5C)", h=2.1, align=TextEntityAlignment.TOP_LEFT)

    # SBV PSV-101A rising into Vent Header L-103A (X=255)
    iso_pipe(msp, (255, Y_A, Z_CL), (255, Y_A, Z_VENT), "VENT", lw=28)
    p_sbv = iso_pt(255, Y_A, Z_CL + 15)
    rect(msp, p_sbv[0] - 3.0, p_sbv[1] - 2.5, 6.0, 5.0, layer="SAFETY", lw=28)
    txt(msp, p_sbv[0] - 4.5, p_sbv[1] + 1, "PSV-101A (34b)", h=2.2, layer="SAFETY", align=TextEntityAlignment.MIDDLE_RIGHT)

    # Vent Collector Header L-103A-DN50-PN40 (X=57..264, Z=Z_VENT -> Stack tip Z_VENT+18)
    iso_pipe(msp, (57, Y_A, Z_VENT), (264, Y_A, Z_VENT), "VENT", lw=28)
    iso_pipe(msp, (264, Y_A, Z_CL), (264, Y_A, Z_VENT + 18), "VENT", lw=28)
    p_v105 = iso_pt(264, Y_A, Z_CL + 16)
    msp.add_circle(p_v105, 2.0, dxfattribs={"layer": "VENT", "lineweight": 22})
    txt(msp, p_v105[0] + 3.5, p_v105[1], "HV-105A / PI-101A", h=2.0, layer="VENT")
    p_st = iso_pt(264, Y_A, Z_VENT + 19)
    txt(msp, p_st[0], p_st[1] + 2, "L-103A-DN50-PN40 -> ATM (EL +2.400 m, EX ZONE 1)", h=2.2, layer="VENT", align=TextEntityAlignment.BOTTOM_RIGHT)
    iso_weld(msp, (255, Y_A, Z_VENT), "W17", dx=-5, dy=6)

    # Outlet Train Ball Valve HV-102A (X=272..286)
    iso_weld(msp, (269, Y_A, Z_CL), "W18", dx=5, dy=-8)
    iso_valve_x(msp, 279, Y_A, Z_CL, 6.5, "HV-102A", "DN250 (600 mm)", "GAS_MD", "BALL", lbl_dz=-16.0)
    iso_weld(msp, (290, Y_A, Z_CL), "W19", dx=5, dy=-8)

    # --- 3. Outlet Header Branch (+Y back to Y=0), HV-199, Drop & Underground IJ-102 ---
    iso_pipe(msp, (287, Y_A, Z_CL), (298, Y_A, Z_CL), "GAS_MD", lw=55)
    iso_pipe(msp, (298, Y_A, Z_CL), (298, Y_HDR, Z_CL), "GAS_MD", lw=55)
    iso_pipe(msp, (298, Y_HDR, Z_CL), (298, 16, Z_CL), "GAS_MD", lw=35, lt="DASHED")
    p_ob = iso_pt(298, 18, Z_CL)
    txt(msp, p_ob[0] - 2, p_ob[1] + 2, "VON SCHIENE B (+Y 1200)", h=2.1, layer="AUX", align=TextEntityAlignment.BOTTOM_RIGHT)
    iso_weld(msp, (298, Y_A + 8, Z_CL), "W20", dx=7, dy=-3)

    # HV-199 (X=306..320, Y=0, Z=Z_CL)
    iso_pipe(msp, (298, Y_HDR, Z_CL), (306, Y_HDR, Z_CL), "GAS_MD", lw=55)
    iso_valve_x(msp, 313, Y_HDR, Z_CL, 6.5, "HV-199", "DN250 PN40", "GAS_MD", "BALL", lbl_dz=19.0)
    iso_pipe(msp, (321, Y_HDR, Z_CL), (334, Y_HDR, Z_CL), "GAS_MD", lw=55)
    iso_weld(msp, (327, Y_HDR, Z_CL), "W21", dx=-4, dy=9)

    # Vertical Drop (334, 0, Z_CL -> Z_UG) + OKF line + IJ-102
    iso_pipe(msp, (334, Y_HDR, Z_CL), (334, Y_HDR, Z_UG), "GAS_MD", lw=55)
    p_okf2 = iso_pt(334, Y_HDR, Z_OKF)
    line(msp, (p_okf2[0] - 7, p_okf2[1]), (p_okf2[0] + 7, p_okf2[1]), layer="KKS", lw=22, lt="DASHED")
    txt(msp, p_okf2[0] + 8, p_okf2[1], "OKF +-0.000", h=1.9, layer="KKS")
    iso_weld(msp, (334, Y_HDR, Z_UG + 6), "W22", dx=-7, dy=-2)
    iso_pipe(msp, (334, Y_HDR, Z_UG), (344, Y_HDR, Z_UG), "GAS_MD", lw=50)
    iso_pipe(msp, (344, Y_HDR, Z_UG), (358, Y_HDR, Z_UG), "KKS", lw=65)
    p_ij2 = iso_pt(351, Y_HDR, Z_UG)
    rect(msp, p_ij2[0] - 3.0, p_ij2[1] - 3.0, 6.0, 6.0, layer="KKS", lw=22)
    txt(msp, p_ij2[0], p_ij2[1] - 7.5, "IJ-102 (KKS DN250)", h=2.2, align=TextEntityAlignment.TOP_CENTER)
    txt(msp, p_ij2[0], p_ij2[1] - 11.0, "EL -1.000 m", h=1.9, layer="AUX", align=TextEntityAlignment.TOP_CENTER)
    iso_weld(msp, (344, Y_HDR, Z_UG), "W23", dx=-4, dy=7, field=True)
    iso_weld(msp, (358, Y_HDR, Z_UG), "W24", dx=4, dy=7, field=True)
    iso_pipe(msp, (358, Y_HDR, Z_UG), (368, Y_HDR, Z_UG), "GAS_MD", lw=45, lt="DASHED")

    # --- 4. Isometric Running Dimension Chain below Train A (Real SSOT lengths in mm!) ---
    iso_dim(msp, (18, Y_A, Z_CL), (64, Y_A, Z_CL), -36.0, "1300 (HV-101A)")
    iso_dim(msp, (64, Y_A, Z_CL), (102, Y_A, Z_CL), -36.0, "1400 (F-101A)")
    iso_dim(msp, (102, Y_A, Z_CL), (162, Y_A, Z_CL), -36.0, "2900 (E-101A)")
    iso_dim(msp, (162, Y_A, Z_CL), (239, Y_A, Z_CL), -36.0, "2505 (SAV+GDR)")
    iso_dim(msp, (239, Y_A, Z_CL), (298, Y_A, Z_CL), -36.0, "2095 (MD+HV-102A)")
    iso_dim(msp, (18, Y_A, Z_CL), (298, Y_A, Z_CL), -54.0, "GESAMTLAENGE SCHIENE A (SAMMLER-SAMMLER): 10200 mm")

    out_dxf = Path(__file__).resolve().parent / "isometrie_strang_a.dxf"
    doc.saveas(out_dxf)
    print(f"Generated {out_dxf} ({out_dxf.stat().st_size} bytes)")


if __name__ == "__main__":
    draw_isometric()
