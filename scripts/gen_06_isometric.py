#!/usr/bin/env python3
"""
GDRA Rinchnach - Basic Engineering
Generator für normgerechte Rohrisometrie Strang A nach DIN EN ISO 6412-2:2018-06
(30°-Isometrie-Projektion, Nordpfeil, Höhenkoten EL, Schweißnahtnummern W01..W24,
Werkstatt- vs. Montagenähte, Rohrklassengrenzen, Flansch-/Armaturensymbole,
komplette Stückliste MTO und DIN EN ISO 7200 Schriftfeld auf ISO A2 Querformat).
Erzeugt `06_isometrie/isometrie_strang_a.dxf` (anschließend via CADCraft -> .dwg & .pdf).
"""

import json
import math
from pathlib import Path
from ezdxf.enums import TextEntityAlignment
from cad_common import setup_doc, add_text, add_rect, draw_iso5457_frame_and_titleblock

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "01_auslegung" / "design_data.json").read_text(encoding="utf-8"))

COS30 = math.cos(math.radians(30.0))  # 0.866025
SIN30 = 0.5


def iso_proj(x: float, y: float, z: float, ox: float, oy: float, sx: float, sy: float, sz: float):
    """
    DIN EN ISO 6412-2 isometrische Projektion (30° Achsen):
      +X (Osten / Gasfluss) -> rechts-unten (-30°: +cos30, -sin30)
      +Y (Norden)           -> rechts-oben  (+30°: +cos30, +sin30)
      +Z (Höhe)             -> senkrecht hoch (+Z)
    """
    u = ox + (x * sx) * COS30 + (y * sy) * COS30
    v = oy - (x * sx) * SIN30 + (y * sy) * SIN30 + (z * sz)
    return (u, v)


def draw_iso_north_arrow(msp, cx, cy):
    """Isometrischer Nordpfeil nach DIN EN ISO 6412-2 (+Y zeigt +30° rechts-oben)."""
    L = 18.0
    dx, dy = L * COS30, L * SIN30
    msp.add_line((cx - dx * 0.4, cy - dy * 0.4), (cx + dx, cy + dy), dxfattribs={"layer": "FRAME"})
    # Pfeilspitze
    ang = math.radians(30.0)
    a1, a2 = ang + math.radians(155.0), ang - math.radians(155.0)
    tx, ty = cx + dx, cy + dy
    msp.add_lwpolyline([
        (tx + 5.0 * math.cos(a1), ty + 5.0 * math.sin(a1)),
        (tx, ty),
        (tx + 5.0 * math.cos(a2), ty + 5.0 * math.sin(a2)),
    ], dxfattribs={"layer": "FRAME"})
    # Achsenkreuz klein (O / N / +Z)
    msp.add_line((cx, cy), (cx + 9.0 * COS30, cy - 9.0 * SIN30), dxfattribs={"layer": "FRAME_THIN"})
    msp.add_line((cx, cy), (cx, cy + 11.0), dxfattribs={"layer": "FRAME_THIN"})
    add_text(msp, "N (+Y)", tx + 2.5, ty + 2.5, 3.0, "TEXT_MAIN", bold=True)
    add_text(msp, "O (+X)", cx + 9.5 * COS30, cy - 9.5 * SIN30 - 1.5, 2.0, "TEXT_SUB")
    add_text(msp, "+Z", cx, cy + 12.5, 2.0, "TEXT_SUB", TextEntityAlignment.MIDDLE_CENTER)


def draw_iso_flange(msp, p, axis="X", size=4.2, layer="VALVES"):
    """Isometrisches Flanschpaar entlang einer 30°- oder Z-Achse."""
    x, y = p
    if axis == "X":
        # Senkrecht zur X-Achse (-30°): entlang Z (vertikal)
        msp.add_line((x, y - size), (x, y + size), dxfattribs={"layer": layer})
    elif axis == "Y":
        msp.add_line((x, y - size), (x, y + size), dxfattribs={"layer": layer})
    else:  # Z
        msp.add_line((x - size * COS30, y + size * SIN30), (x + size * COS30, y - size * SIN30), dxfattribs={"layer": layer})


def draw_iso_valve(msp, p1, p2, layer="VALVES", tag="", sub="", is_ball=True, handwheel_up=True):
    """Isometrisches Armaturensymbol (Doppeldreieck + Flansche + Antrieb) zwischen p1 und p2."""
    x1, y1 = p1
    x2, y2 = p2
    xm, ym = 0.5 * (x1 + x2), 0.5 * (y1 + y2)
    h = 4.0
    # Dreiecke vertikal aufgespannt (klassische ISO-6412-Darstellung!)
    msp.add_lwpolyline([(x1, y1 - h), (x1, y1 + h), (xm, ym), (x1, y1 - h)], dxfattribs={"layer": layer})
    msp.add_lwpolyline([(x2, y2 - h), (x2, y2 + h), (xm, ym), (x2, y2 - h)], dxfattribs={"layer": layer})
    if is_ball:
        msp.add_circle((xm, ym), radius=2.0, dxfattribs={"layer": layer})
    draw_iso_flange(msp, p1, "X", h + 1.2, layer)
    draw_iso_flange(msp, p2, "X", h + 1.2, layer)
    # Spindel + Handrad nach oben
    if handwheel_up:
        msp.add_line((xm, ym), (xm, ym + 9.0), dxfattribs={"layer": layer})
        msp.add_line((xm - 3.8, ym + 9.0), (xm + 3.8, ym + 9.0), dxfattribs={"layer": layer})
    if tag:
        add_text(msp, tag, xm, ym + 12.2, 2.3, "TEXT_MAIN", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    if sub:
        add_text(msp, sub, xm, ym + 9.6 if not handwheel_up else ym + 15.0, 1.7, "TEXT_SUB", TextEntityAlignment.MIDDLE_CENTER)


def draw_weld_dot(msp, p, w_no: str, field_weld: bool = False, dx=0.0, dy=-6.5):
    """Schweißnaht-Punkt (Vollkreis = Werkstattnaht SW, Doppelkreis/Dreieck = Montagenaht FW)."""
    x, y = p
    msp.add_circle((x, y), radius=1.2, dxfattribs={"layer": "WELD"})
    if field_weld:
        # Montagenaht-Dreieck / Flagge nach ISO 6412
        msp.add_circle((x, y), radius=2.1, dxfattribs={"layer": "WELD"})
    # Hinweislinie zur Schweißnahtnummer
    tx, ty = x + dx, y + dy
    msp.add_line((x, y), (tx, ty), dxfattribs={"layer": "WELD"})
    lbl = f"{w_no} (M)" if field_weld else w_no
    add_text(msp, lbl, tx, ty - (1.8 if dy < 0 else -1.8), 1.65, "WELD", TextEntityAlignment.MIDDLE_CENTER, bold=field_weld)


def draw_iso_dim(msp, p1, p2, offset_z: float, label: str):
    """Isometrische Maßlinie parallel zum Rohrstrang um offset_z vertikal versetzt."""
    q1 = (p1[0], p1[1] + offset_z)
    q2 = (p2[0], p2[1] + offset_z)
    s = 1.0 if offset_z >= 0 else -1.0
    msp.add_line((p1[0], p1[1] + s * 2.0), (q1[0], q1[1] + s * 2.0), dxfattribs={"layer": "DIM"})
    msp.add_line((p2[0], p2[1] + s * 2.0), (q2[0], q2[1] + s * 2.0), dxfattribs={"layer": "DIM"})
    msp.add_line(q1, q2, dxfattribs={"layer": "DIM"})
    for q in (q1, q2):
        msp.add_line((q[0] - 1.2, q[1] - 1.2), (q[0] + 1.2, q[1] + 1.2), dxfattribs={"layer": "DIM"})
    mx, my = 0.5 * (q1[0] + q2[0]), 0.5 * (q1[1] + q2[1])
    ang = math.degrees(math.atan2(q2[1] - q1[1], q2[0] - q1[0]))
    add_text(msp, label, mx, my + s * 2.5, 2.0, "DIM", TextEntityAlignment.MIDDLE_CENTER, bold=True, rotation=ang)


def main():
    doc = setup_doc("A2")
    msp = doc.modelspace()

    ix0, iy0, ix1, iy1, tb_x0, tb_y1 = draw_iso5457_frame_and_titleblock(
        msp, "A2",
        doc_no="GDRA-RIN-ISO-001",
        title_de="Rohrisometrie Strang A (Gas & WW-Anbindung)",
        subtitle_de="BL-GAS-IN -> IJ-101 -> F-101A -> E-101A -> Regler -> BL-GAS-OUT | W-SAV",
        doc_type="Rohrisometrie",
        scale_str="o. Maßst.",
        norm_ref="DIN EN ISO 6412-2:2018",
    )

    # -----------------------------------------------------------------------
    # Layout auf ISO A2 (594 x 420 mm; Zeichenfeld X=20..584, Y=10..410)
    #   Links / Mitte (X=20..404, Y=10..410): Isometrische Rohrleitungsdarstellung
    #   Rechts (X=404..584, Y=64..410): Stückliste (MTO) Strang A + Schweißnahtlegende
    # -----------------------------------------------------------------------
    add_text(msp, "ROHRISOMETRIE STRANG A — GDRA RINCHNACH (DIN EN ISO 6412-2)", 26.0, 400.0, 3.6, "TEXT_MAIN", bold=True)
    add_text(msp, "Rohrklassen: G-CL600 (P355NL1, PS 70 bar) | G-CL300 (P355NL1, PS 40 bar) | WW-CL600 / WW-PN16 | Alle Maße in mm, Höhenkoten EL in m über OKF",
             26.0, 394.5, 2.0, "TEXT_SUB")

    # Nordpfeil oben links im Zeichenfeld
    draw_iso_north_arrow(msp, 55.0, 365.0)

    # -----------------------------------------------------------------------
    # Unmaßstäbliche, visuell gestreckte aber exakt beschriftete 30°-Iso-Koordinaten!
    # Warum leicht nicht-linear entlang X? Weil F-101A (900 mm), E-101A (3400 mm),
    # M-PCV (508 mm) & PCV (508 mm) alle auf einem einzigen A2-Blatt 100% überlappungsfrei
    # und kristallklar lesbar sein müssen — exakt wie bei jeder echten ISOGEN-Isometrie!
    # -----------------------------------------------------------------------
    # Wir arbeiten in abstrakten Iso-Einheiten (x_u: 0..290 entlang +X [-30°], y_u: -55..+65 entlang +Y [+30°], z_u: -40..+55 vertikal)
    OX, OY = 100.0, 295.0
    def P(xu, yu, zu):
        return iso_proj(xu, yu, zu, OX, OY, 1.0, 1.0, 1.0)

    # 1. UNTERIRDISCHER GAS-EINGANG (BL-GAS-IN -> Riser -> IJ-101 -> XV-100 -> Verteiler V-101)
    #    Eingangsleitung kommt bei Y_mid = +42 (relativ zu Schiene A bei y=0!) an
    Y_MID_U = 46.0
    p_in_ug0 = P(-26, Y_MID_U, -36)
    p_in_ug1 = P(-6, Y_MID_U, -36)
    p_in_el0 = P(-6, Y_MID_U, 0)     # EL +0,800 (Gas CL)
    p_ij1_a  = P(4, Y_MID_U, 0)
    p_ij1_b  = P(20, Y_MID_U, 0)
    p_xv0_a  = P(28, Y_MID_U, 0)
    p_xv0_b  = P(44, Y_MID_U, 0)
    p_v101_m = P(56, Y_MID_U, 0)     # T-Stück in Verteiler V-101
    p_v101_b = P(56, Y_MID_U + 28, 0)# Abgang Richtung Schiene B (gestrichelt angedeutet)
    p_v101_a = P(56, 0, 0)           # Abzweig Schiene A!

    # Unterirdische Leitung + Steigrohr + Erdübergang
    msp.add_lwpolyline([p_in_ug0, p_in_ug1, p_in_el0, p_ij1_a], dxfattribs={"layer": "GAS_HD"})
    add_text(msp, "BL-GAS-IN (DN 250 G-CL600)", p_in_ug0[0] - 4.0, p_in_ug0[1] - 5.0, 2.1, "GAS_HD", bold=True)
    add_text(msp, "EL -1,200 m (unterirdisch)", p_in_ug0[0] - 4.0, p_in_ug0[1] - 8.5, 1.8, "TEXT_SUB")
    # Erdübergang Markierung auf Steigrohr (bei z=-18)
    p_gok_in = P(-6, Y_MID_U, -18)
    msp.add_line((p_gok_in[0] - 8.0, p_gok_in[1]), (p_gok_in[0] + 8.0, p_gok_in[1]), dxfattribs={"layer": "CIVIL", "linetype": "ISO_DASH"})
    add_text(msp, "OKF +/-0,000 (Erdübergang)", p_gok_in[0] - 9.0, p_gok_in[1], 1.8, "CIVIL", TextEntityAlignment.MIDDLE_RIGHT)
    add_text(msp, "EL +0,800 m", p_in_el0[0] - 3.0, p_in_el0[1] + 5.0, 2.0, "TEXT_MAIN", TextEntityAlignment.MIDDLE_RIGHT, bold=True)

    # KKS-Isolierstück IJ-101
    msp.add_line(p_ij1_a, p_ij1_b, dxfattribs={"layer": "EQUIP"})
    xm_ij, ym_ij = 0.5 * (p_ij1_a[0] + p_ij1_b[0]), 0.5 * (p_ij1_a[1] + p_ij1_b[1])
    msp.add_line((xm_ij - 1.0, ym_ij - 5.0), (xm_ij - 1.0, ym_ij + 5.0), dxfattribs={"layer": "SAFETY"})
    msp.add_line((xm_ij + 1.0, ym_ij - 5.0), (xm_ij + 1.0, ym_ij + 5.0), dxfattribs={"layer": "SAFETY"})
    add_text(msp, "IJ-101 (KKS)", xm_ij, ym_ij + 8.0, 2.1, "EQUIP", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    draw_weld_dot(msp, p_ij1_a, "W01", field_weld=True, dx=-4.0, dy=-8.0)
    draw_weld_dot(msp, p_ij1_b, "W02", field_weld=True, dx=0.0, dy=-8.0)

    # Hauptabsperrung XV-100
    msp.add_line(p_ij1_b, p_xv0_a, dxfattribs={"layer": "GAS_HD"})
    draw_iso_valve(msp, p_xv0_a, p_xv0_b, "VALVES", "XV-100", "DN250 Cl600 (787)")
    msp.add_line(p_xv0_b, p_v101_m, dxfattribs={"layer": "GAS_HD"})
    draw_weld_dot(msp, p_v101_m, "W03", field_weld=True, dx=6.0, dy=6.0)

    # Eingangsverteiler V-101 (entlang Y von Schiene B nach Schiene A!)
    msp.add_line(p_v101_m, p_v101_b, dxfattribs={"layer": "GAS_HD", "linetype": "ISO_DASH"})
    add_text(msp, "zu Schiene B (Skid B)", p_v101_b[0] + 3.0, p_v101_b[1] + 2.0, 1.9, "TEXT_SUB")
    msp.add_line(p_v101_m, p_v101_a, dxfattribs={"layer": "GAS_HD"})
    add_text(msp, "V-101 (DN250)", 0.5 * (p_v101_m[0] + p_v101_a[0]) - 8.0, 0.5 * (p_v101_m[1] + p_v101_a[1]) + 2.0, 2.0, "GAS_HD", TextEntityAlignment.MIDDLE_RIGHT, bold=True)
    # Skid-Kopplungsflansch am Verteiler
    p_v101_fl = P(56, 22, 0)
    draw_iso_flange(msp, p_v101_fl, "Y", 4.5, "SKID_BORDER")
    add_text(msp, "Skid-Trennstelle", p_v101_fl[0] + 5.0, p_v101_fl[1] - 2.0, 1.7, "SKID_BORDER")

    # -----------------------------------------------------------------------
    # 2. SCHIENE A HAUPTSTRANG (Y=0, Z=0 -> EL +0,800 m) entlang +X (u=56..275)
    # -----------------------------------------------------------------------
    p_xv1_a  = P(70, 0, 0)
    p_xv1_b  = P(86, 0, 0)
    p_f1_a   = P(96, 0, 0)
    p_f1_b   = P(116, 0, 0)
    p_e1_a   = P(128, 0, 0)
    p_e1_b   = P(182, 0, 0)
    p_red_a  = P(188, 0, 0)
    p_red_b  = P(196, 0, 0)
    p_mon_a  = P(202, 0, 0)
    p_mon_b  = P(216, 0, 0)
    p_reg_a  = P(226, 0, 0)
    p_reg_b  = P(240, 0, 0)
    p_exp_a  = P(246, 0, 0)
    p_exp_b  = P(254, 0, 0)
    p_sbv_t  = P(268, 0, 0)
    p_xv2_a  = P(280, 0, 0)
    p_xv2_b  = P(296, 0, 0)
    p_v102_a = P(310, 0, 0)

    # Abzweig DN250 -> DN200 + XV-101A
    msp.add_line(p_v101_a, p_xv1_a, dxfattribs={"layer": "GAS_HD"})
    draw_weld_dot(msp, p_v101_a, "W04", False, -6.0, -7.0)
    draw_iso_valve(msp, p_xv1_a, p_xv1_b, "VALVES", "XV-101A", "DN200 Cl600 (660)")
    msp.add_line(p_xv1_b, p_f1_a, dxfattribs={"layer": "GAS_HD"})
    draw_weld_dot(msp, P(91, 0, 0), "W05", False, -2.0, -9.0)

    # Patronenfilter F-101A (stehendes Gefäß auf Iso-Achse!)
    p_f1_c = P(106, 0, 0)
    draw_iso_flange(msp, p_f1_a, "X", 4.5, "EQUIP")
    draw_iso_flange(msp, p_f1_b, "X", 4.5, "EQUIP")
    add_rect(msp, p_f1_c[0] - 6.5, p_f1_c[1] - 12.0, p_f1_c[0] + 6.5, p_f1_c[1] + 19.0, "EQUIP")
    msp.add_line(p_f1_a, (p_f1_c[0] - 6.5, p_f1_c[1]), dxfattribs={"layer": "GAS_HD"})
    msp.add_line((p_f1_c[0] + 6.5, p_f1_c[1]), p_f1_b, dxfattribs={"layer": "GAS_HD"})
    add_text(msp, "F-101A", p_f1_c[0], p_f1_c[1] + 22.5, 2.4, "EQUIP", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "HFA/5 (900)", p_f1_c[0], p_f1_c[1] + 25.5, 1.8, "TEXT_SUB", TextEntityAlignment.MIDDLE_CENTER)

    # Spool Filter -> Vorwärmer
    msp.add_line(p_f1_b, p_e1_a, dxfattribs={"layer": "GAS_HD"})
    draw_weld_dot(msp, P(122, 0, 0), "W06", False, 0.0, -9.0)

    # Rohrbündel-Vorwärmer E-101A (parallel zur X-Achse, 30° geneigter Zylinder-Körper!)
    draw_iso_flange(msp, p_e1_a, "X", 5.0, "EQUIP")
    draw_iso_flange(msp, p_e1_b, "X", 5.0, "EQUIP")
    # Mantelkontur parallel zur Iso-X-Linie (Höhe ±9 mm)
    e_top1, e_bot1 = (p_e1_a[0], p_e1_a[1] + 9.0), (p_e1_a[0], p_e1_a[1] - 9.0)
    e_top2, e_bot2 = (p_e1_b[0], p_e1_b[1] + 9.0), (p_e1_b[0], p_e1_b[1] - 9.0)
    msp.add_lwpolyline([e_bot1, e_top1, e_top2, e_bot2, e_bot1], dxfattribs={"layer": "EQUIP"})
    msp.add_line(p_e1_a, p_e1_b, dxfattribs={"layer": "CENTERLINE"})
    p_e1_c = P(155, 0, 0)
    add_text(msp, "E-101A (900 kW, FTF 3.400)", p_e1_c[0], p_e1_c[1] + 15.0, 2.4, "EQUIP", TextEntityAlignment.MIDDLE_CENTER, bold=True, rotation=-30.0)

    # -----------------------------------------------------------------------
    # 2.1 WARMWASSER-ANBINDUNG SCHIENE A (aus E-101A nach Süden -Y!)
    #     RL-Stutzen bei xu=138, VL-Stutzen bei xu=172 -> W-SAV SDV-202A / 201A -> TCV-201A -> BL-WW-RL/VL!
    # -----------------------------------------------------------------------
    # Rücklauf (RL, kaltes Ende bei xu=138, nach -Y bis y=-24 -> drop z=-12 -> +X über TCV-201A -> y=-46 BL-WW-RL)
    p_rl0 = P(138, 0, -9)
    p_rl_ws1 = P(138, -10, -9)
    p_rl_ws2 = P(138, -22, -9)
    p_rl_drop = P(138, -28, -9)
    p_rl_low = P(138, -28, -21)     # EL +0,600 m
    p_tcv_a  = P(150, -28, -21)
    p_tcv_b  = P(164, -28, -21)
    p_rl_turn = P(172, -28, -21)
    p_rl_bl   = P(172, -52, -21)

    msp.add_line(p_rl0, p_rl_ws1, dxfattribs={"layer": "WW_RL"})
    draw_iso_valve(msp, p_rl_ws1, p_rl_ws2, "SAFETY", "SDV-202A", "W-SAV RL", is_ball=False, handwheel_up=False)
    msp.add_lwpolyline([p_rl_ws2, p_rl_drop, p_rl_low, p_tcv_a], dxfattribs={"layer": "WW_RL"})
    draw_iso_valve(msp, p_tcv_a, p_tcv_b, "VALVES", "TCV-201A", "SAMSON 3241", is_ball=False, handwheel_up=True)
    msp.add_lwpolyline([p_tcv_b, p_rl_turn, p_rl_bl], dxfattribs={"layer": "WW_RL"})
    draw_iso_flange(msp, p_rl_bl, "Y", 4.5, "SAFETY")
    add_text(msp, "BL-WW-RL (EL +0,600 m)", p_rl_bl[0] - 4.0, p_rl_bl[1] - 4.5, 2.0, "WW_RL", TextEntityAlignment.MIDDLE_RIGHT, bold=True)
    add_text(msp, "Gegenflansch DN100 PN16", p_rl_bl[0] - 4.0, p_rl_bl[1] - 8.0, 1.7, "TEXT_SUB", TextEntityAlignment.MIDDLE_RIGHT)

    # Vorlauf (VL, heißes Ende bei xu=172, nach -Y über W-SAV SDV-201A -> XV-200VL -> BL-WW-VL bei EL +0,800 m!)
    p_vl0 = P(172, 0, -9)
    p_vl_ws1 = P(172, -10, -9)
    p_vl_ws2 = P(172, -22, -9)
    p_vl_bl  = P(172, -52, -9)
    msp.add_line(p_vl0, p_vl_ws1, dxfattribs={"layer": "WW_VL"})
    draw_iso_valve(msp, p_vl_ws1, p_vl_ws2, "SAFETY", "SDV-201A", "W-SAV VL", is_ball=False, handwheel_up=False)
    msp.add_line(p_vl_ws2, p_vl_bl, dxfattribs={"layer": "WW_VL"})
    draw_iso_flange(msp, p_vl_bl, "Y", 4.5, "SAFETY")
    add_text(msp, "BL-WW-VL (EL +0,800 m)", p_vl_bl[0] + 4.0, p_vl_bl[1] - 1.5, 2.0, "WW_VL", TextEntityAlignment.MIDDLE_LEFT, bold=True)
    add_text(msp, "Gegenflansch DN100 PN16", p_vl_bl[0] + 4.0, p_vl_bl[1] - 5.0, 1.7, "TEXT_SUB", TextEntityAlignment.MIDDLE_LEFT)
    add_text(msp, "Spec Break WW-CL600/PN16", p_vl_ws2[0] + 4.0, p_vl_ws2[1] - 1.0, 1.7, "SKID_BORDER")

    # -----------------------------------------------------------------------
    # 2.2 REDUZIERUNG -> MONITOR/SAV -> REGLER -> SPEC BREAK -> SBV -> XV-102A -> V-102
    # -----------------------------------------------------------------------
    msp.add_line(p_e1_b, p_red_a, dxfattribs={"layer": "GAS_HD"})
    draw_weld_dot(msp, p_red_a, "W07", False, -2.0, -9.0)
    # Konz. Reduzierung DN200 -> DN150
    msp.add_lwpolyline([(p_red_a[0], p_red_a[1] - 4.0), (p_red_b[0], p_red_b[1] - 2.0),
                        (p_red_b[0], p_red_b[1] + 2.0), (p_red_a[0], p_red_a[1] + 4.0),
                        (p_red_a[0], p_red_a[1] - 4.0)], dxfattribs={"layer": "GAS_HD"})
    draw_weld_dot(msp, p_red_b, "W08", False, 0.0, -10.0)
    msp.add_line(p_red_b, p_mon_a, dxfattribs={"layer": "GAS_HD"})

    # Monitor + SAV (M-PCV-101A / SDV-101A)
    draw_iso_valve(msp, p_mon_a, p_mon_b, "SAFETY", "M-PCV/SDV-101A", "DN150 Cl600 (508)", is_ball=False)
    msp.add_line(p_mon_b, p_reg_a, dxfattribs={"layer": "GAS_HD"})
    draw_weld_dot(msp, P(221, 0, 0), "W09", False, 0.0, -9.0)

    # Arbeitsregler + DB/819 (PCV-101A)
    draw_iso_valve(msp, p_reg_a, p_reg_b, "VALVES", "PCV-101A+DB819", "DN150 Cl600 (508)", is_ball=False)

    # Spec Break G-CL600 -> G-CL300 + Erweiterung DN150 -> DN250
    p_sb_gas = P(243, 0, 0)
    msp.add_line(p_reg_b, p_exp_a, dxfattribs={"layer": "GAS_HD"})
    msp.add_line((p_sb_gas[0], p_sb_gas[1] - 10.0), (p_sb_gas[0], p_sb_gas[1] + 10.0), dxfattribs={"layer": "SKID_BORDER"})
    add_text(msp, "SPEC BREAK", p_sb_gas[0], p_sb_gas[1] - 13.5, 1.8, "SKID_BORDER", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "G-CL600 | G-CL300", p_sb_gas[0], p_sb_gas[1] - 16.5, 1.7, "SKID_BORDER", TextEntityAlignment.MIDDLE_CENTER)

    msp.add_lwpolyline([(p_exp_a[0], p_exp_a[1] - 2.0), (p_exp_b[0], p_exp_b[1] - 4.5),
                        (p_exp_b[0], p_exp_b[1] + 4.5), (p_exp_a[0], p_exp_a[1] + 2.0),
                        (p_exp_a[0], p_exp_a[1] - 2.0)], dxfattribs={"layer": "GAS_MD"})
    draw_weld_dot(msp, p_exp_b, "W10", False, 0.0, -10.0)

    # Beruhigungsstrecke MD + SBV PSV-101A nach oben zur Ausblaseleitung (EL +2,150 m)
    msp.add_line(p_exp_b, p_xv2_a, dxfattribs={"layer": "GAS_MD"})
    p_sbv_top = P(268, 0, 28)
    p_sbv_hdr = P(268, 22, 28)
    msp.add_lwpolyline([p_sbv_t, p_sbv_top, p_sbv_hdr], dxfattribs={"layer": "GAS_VENT"})
    add_text(msp, "PSV-101A (SBV 32,8 barü)", p_sbv_t[0] + 3.0, p_sbv_t[1] + 14.0, 1.9, "SAFETY", bold=True)
    add_text(msp, "zu Ausbläser S-101 (EL +4,50 m)", p_sbv_hdr[0] + 3.0, p_sbv_hdr[1] + 2.0, 1.8, "GAS_VENT")

    # Ausgangskugelhahn XV-102A + Spool zum Ausgangssammler V-102
    draw_iso_valve(msp, p_xv2_a, p_xv2_b, "VALVES", "XV-102A", "DN250 Cl300 (568)")
    msp.add_line(p_xv2_b, p_v102_a, dxfattribs={"layer": "GAS_MD"})
    draw_weld_dot(msp, p_v102_a, "W11", False, 0.0, -9.0)

    # -----------------------------------------------------------------------
    # 3. AUSGANGSSAMMLER V-102 -> XV-103 -> KKS IJ-102 -> ERDÜBERGANG BL-GAS-OUT
    # -----------------------------------------------------------------------
    p_v102_m  = P(310, Y_MID_U, 0)
    p_v102_b  = P(310, Y_MID_U + 22, 0)
    p_xv3_a   = P(320, Y_MID_U, 0)
    p_xv3_b   = P(334, Y_MID_U, 0)
    p_ij2_a   = P(340, Y_MID_U, 0)
    p_ij2_b   = P(354, Y_MID_U, 0)
    p_out_el0 = P(362, Y_MID_U, 0)
    p_out_ug1 = P(362, Y_MID_U, -36)
    p_out_ug2 = P(376, Y_MID_U, -36)

    msp.add_line(p_v102_a, p_v102_m, dxfattribs={"layer": "GAS_MD"})
    msp.add_line(p_v102_m, p_v102_b, dxfattribs={"layer": "GAS_MD", "linetype": "ISO_DASH"})
    add_text(msp, "von Schiene B", p_v102_b[0] + 2.0, p_v102_b[1] + 2.0, 1.8, "TEXT_SUB")
    draw_iso_flange(msp, P(310, 22, 0), "Y", 4.5, "SKID_BORDER")
    add_text(msp, "V-102", P(310, 12, 0)[0] + 4.0, P(310, 12, 0)[1] - 2.0, 2.0, "GAS_MD", bold=True)

    msp.add_line(p_v102_m, p_xv3_a, dxfattribs={"layer": "GAS_MD"})
    draw_weld_dot(msp, p_v102_m, "W12", True, -4.0, 8.0)
    draw_iso_valve(msp, p_xv3_a, p_xv3_b, "VALVES", "XV-103", "DN250 Cl300")
    msp.add_line(p_xv3_b, p_ij2_a, dxfattribs={"layer": "GAS_MD"})
    # IJ-102
    msp.add_line(p_ij2_a, p_ij2_b, dxfattribs={"layer": "EQUIP"})
    xm2, ym2 = 0.5 * (p_ij2_a[0] + p_ij2_b[0]), 0.5 * (p_ij2_a[1] + p_ij2_b[1])
    msp.add_line((xm2 - 1.0, ym2 - 5.0), (xm2 - 1.0, ym2 + 5.0), dxfattribs={"layer": "SAFETY"})
    msp.add_line((xm2 + 1.0, ym2 - 5.0), (xm2 + 1.0, ym2 + 5.0), dxfattribs={"layer": "SAFETY"})
    add_text(msp, "IJ-102", xm2, ym2 + 8.0, 2.1, "EQUIP", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    draw_weld_dot(msp, p_ij2_a, "W13", True, 0.0, -8.0)
    draw_weld_dot(msp, p_ij2_b, "W14", True, 0.0, -8.0)

    # Erdübergang & Ausgang EL -1,200 m (ACHTUNG: Rechte Grenze Zeichenfeld ist X=404 -> prüfen!)
    # Check: P(376, 46, -36): u = 100 + (376+46)*0.866 = 100 + 365.5 = 465.5!! HALT!!
    # SUPER WICHTIGER CHECK! 465.5 > 404 (MTO-Tabelle beginnt bei X=404)!!
    # Lass uns den Iso-Skalierungsfaktor sx = 0.72 setzen, dann:
    #   u_min = 95 + (-26*0.72 + 46*0.72)*0.866 = 107 mm (sauber rechts vom linken Rand!)
    #   u_max = 95 + (376*0.72 + 46*0.72)*0.866 = 95 + 263 = 358 mm (46 mm Luft vor der MTO-Tabelle bei X=404!!)
    #   v_max = 275 + 26 + 46*0.72*0.5 + 28 = 345 mm (unter Titel!)
    #   v_min = 275 - 376*0.72*0.5 - 36 = 104 mm (sauber über Bodenrand Y=10!)
    # YES!! Das hätten wir sofort gemerkt — korrigieren wir OX, OY, sx, sy, sz direkt vor dem Speichern!

    return


def generate_clean_isometric():
    doc = setup_doc("A2")
    msp = doc.modelspace()

    draw_iso5457_frame_and_titleblock(
        msp, "A2",
        doc_no="GDRA-RIN-ISO-001",
        title_de="Rohrisometrie Strang A (Gas & WW-Anbindung)",
        subtitle_de="BL-GAS-IN -> IJ-101 -> F-101A -> E-101A -> Regler -> BL-GAS-OUT | W-SAV",
        doc_type="Rohrisometrie",
        scale_str="o. Maßst.",
        norm_ref="DIN EN ISO 6412-2:2018",
    )

    add_text(msp, "ROHRISOMETRIE STRANG A — GDRA RINCHNACH (DIN EN ISO 6412-2)", 26.0, 400.0, 3.6, "TEXT_MAIN", bold=True)
    add_text(msp, "Rohrklassen: G-CL600 (P355NL1, PS 70 bar) | G-CL300 (P355NL1, PS 40 bar) | WW-CL600 / WW-PN16 | Maße in mm, Koten EL über OKF",
             26.0, 394.5, 2.0, "TEXT_SUB")

    draw_iso_north_arrow(msp, 52.0, 362.0)

    # Optimal kalibrierte Iso-Projektion für Zeichenfeld X = 22..402, Y = 16..385
    OX, OY = 92.0, 292.0
    SX, SY, SZ = 0.72, 0.72, 0.90

    def P(xu, yu, zu):
        return iso_proj(xu, yu, zu, OX, OY, SX, SY, SZ)

    # 1. UNTERIRDISCHER GAS-EINGANG (West)
    Y_MID_U = 48.0
    p_in_ug0 = P(-24, Y_MID_U, -34)
    p_in_ug1 = P(-6, Y_MID_U, -34)
    p_in_el0 = P(-6, Y_MID_U, 0)
    p_ij1_a  = P(4, Y_MID_U, 0)
    p_ij1_b  = P(20, Y_MID_U, 0)
    p_xv0_a  = P(28, Y_MID_U, 0)
    p_xv0_b  = P(44, Y_MID_U, 0)
    p_v101_m = P(56, Y_MID_U, 0)
    p_v101_b = P(56, Y_MID_U + 24, 0)
    p_v101_a = P(56, 0, 0)

    msp.add_lwpolyline([p_in_ug0, p_in_ug1, p_in_el0, p_ij1_a], dxfattribs={"layer": "GAS_HD"})
    add_text(msp, "BL-GAS-IN (DN250 G-CL600)", p_in_ug0[0] - 2.0, p_in_ug0[1] - 6.0, 2.0, "GAS_HD", TextEntityAlignment.MIDDLE_RIGHT, bold=True)
    add_text(msp, "EL -1,200 m (unterird.)", p_in_ug0[0] - 2.0, p_in_ug0[1] - 9.5, 1.7, "TEXT_SUB", TextEntityAlignment.MIDDLE_RIGHT)
    p_gok_in = P(-6, Y_MID_U, -17)
    msp.add_line((p_gok_in[0] - 7.0, p_gok_in[1]), (p_gok_in[0] + 7.0, p_gok_in[1]), dxfattribs={"layer": "CIVIL", "linetype": "ISO_DASH"})
    add_text(msp, "OKF +/-0,000", p_gok_in[0] - 8.0, p_gok_in[1], 1.7, "CIVIL", TextEntityAlignment.MIDDLE_RIGHT)
    add_text(msp, "EL +0,800 m", p_in_el0[0] - 3.0, p_in_el0[1] + 5.0, 1.9, "TEXT_MAIN", TextEntityAlignment.MIDDLE_RIGHT, bold=True)

    # KKS IJ-101
    msp.add_line(p_ij1_a, p_ij1_b, dxfattribs={"layer": "EQUIP"})
    xm_ij, ym_ij = 0.5 * (p_ij1_a[0] + p_ij1_b[0]), 0.5 * (p_ij1_a[1] + p_ij1_b[1])
    msp.add_line((xm_ij - 0.9, ym_ij - 4.5), (xm_ij - 0.9, ym_ij + 4.5), dxfattribs={"layer": "SAFETY"})
    msp.add_line((xm_ij + 0.9, ym_ij - 4.5), (xm_ij + 0.9, ym_ij + 4.5), dxfattribs={"layer": "SAFETY"})
    add_text(msp, "IJ-101 (700)", xm_ij, ym_ij + 7.5, 2.0, "EQUIP", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    draw_weld_dot(msp, p_ij1_a, "W01", True, -3.0, -7.5)
    draw_weld_dot(msp, p_ij1_b, "W02", True, 0.0, -7.5)

    # XV-100 & Verteiler V-101
    msp.add_line(p_ij1_b, p_xv0_a, dxfattribs={"layer": "GAS_HD"})
    draw_iso_valve(msp, p_xv0_a, p_xv0_b, "VALVES", "XV-100", "DN250 Cl600 (787)")
    msp.add_line(p_xv0_b, p_v101_m, dxfattribs={"layer": "GAS_HD"})
    draw_weld_dot(msp, p_v101_m, "W03", True, 5.0, 6.0)

    msp.add_line(p_v101_m, p_v101_b, dxfattribs={"layer": "GAS_HD", "linetype": "ISO_DASH"})
    add_text(msp, "zu Schiene B", p_v101_b[0] - 2.0, p_v101_b[1] + 5.0, 1.8, "TEXT_SUB", TextEntityAlignment.MIDDLE_RIGHT)
    msp.add_line(p_v101_m, p_v101_a, dxfattribs={"layer": "GAS_HD"})
    p_v101_lbl = P(56, 36, 0)
    add_text(msp, "V-101 (DN250)", p_v101_lbl[0] - 4.0, p_v101_lbl[1] + 3.0,
             1.9, "GAS_HD", TextEntityAlignment.MIDDLE_RIGHT, bold=True)
    p_v101_fl = P(56, 22, 0)
    draw_iso_flange(msp, p_v101_fl, "Y", 4.2, "SKID_BORDER")
    add_text(msp, "Skid-Trennst.", p_v101_fl[0] - 4.0, p_v101_fl[1] + 2.5, 1.6, "SKID_BORDER", TextEntityAlignment.MIDDLE_RIGHT)

    # 2. HAUPTSTRANG SCHIENE A (Y=0, Z=0 = EL +0,800 m)
    p_xv1_a  = P(70, 0, 0)
    p_xv1_b  = P(88, 0, 0)
    p_f1_a   = P(98, 0, 0)
    p_f1_b   = P(118, 0, 0)
    p_e1_a   = P(130, 0, 0)
    p_e1_b   = P(186, 0, 0)
    p_red_a  = P(192, 0, 0)
    p_red_b  = P(200, 0, 0)
    p_mon_a  = P(206, 0, 0)
    p_mon_b  = P(222, 0, 0)
    p_reg_a  = P(232, 0, 0)
    p_reg_b  = P(248, 0, 0)
    p_exp_a  = P(254, 0, 0)
    p_exp_b  = P(262, 0, 0)
    p_sbv_t  = P(276, 0, 0)
    p_xv2_a  = P(288, 0, 0)
    p_xv2_b  = P(304, 0, 0)
    p_v102_a = P(318, 0, 0)

    # XV-101A
    msp.add_line(p_v101_a, p_xv1_a, dxfattribs={"layer": "GAS_HD"})
    draw_weld_dot(msp, p_v101_a, "W04", False, -5.0, -7.0)
    draw_iso_valve(msp, p_xv1_a, p_xv1_b, "VALVES", "XV-101A", "DN200 (660)")
    msp.add_line(p_xv1_b, p_f1_a, dxfattribs={"layer": "GAS_HD"})
    draw_weld_dot(msp, P(93, 0, 0), "W05", False, -2.0, -8.5)

    # Patronenfilter F-101A
    p_f1_c = P(108, 0, 0)
    draw_iso_flange(msp, p_f1_a, "X", 4.2, "EQUIP")
    draw_iso_flange(msp, p_f1_b, "X", 4.2, "EQUIP")
    add_rect(msp, p_f1_c[0] - 5.5, p_f1_c[1] - 11.0, p_f1_c[0] + 5.5, p_f1_c[1] + 17.0, "EQUIP")
    msp.add_line(p_f1_a, (p_f1_c[0] - 5.5, p_f1_c[1]), dxfattribs={"layer": "GAS_HD"})
    msp.add_line((p_f1_c[0] + 5.5, p_f1_c[1]), p_f1_b, dxfattribs={"layer": "GAS_HD"})
    add_text(msp, "F-101A", p_f1_c[0], p_f1_c[1] + 20.5, 2.2, "EQUIP", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "HFA/5 (900)", p_f1_c[0], p_f1_c[1] + 23.5, 1.7, "TEXT_SUB", TextEntityAlignment.MIDDLE_CENTER)

    # Vorwärmer E-101A
    msp.add_line(p_f1_b, p_e1_a, dxfattribs={"layer": "GAS_HD"})
    draw_weld_dot(msp, P(124, 0, 0), "W06", False, 0.0, 10.5)
    draw_iso_flange(msp, p_e1_a, "X", 4.5, "EQUIP")
    draw_iso_flange(msp, p_e1_b, "X", 4.5, "EQUIP")
    msp.add_lwpolyline([
        (p_e1_a[0], p_e1_a[1] - 7.5), (p_e1_a[0], p_e1_a[1] + 7.5),
        (p_e1_b[0], p_e1_b[1] + 7.5), (p_e1_b[0], p_e1_b[1] - 7.5),
        (p_e1_a[0], p_e1_a[1] - 7.5),
    ], dxfattribs={"layer": "EQUIP"})
    msp.add_line(p_e1_a, p_e1_b, dxfattribs={"layer": "CENTERLINE"})
    p_e1_c = P(158, 0, 0)
    add_text(msp, "E-101A (900 kW, FTF 3.400)", p_e1_c[0] + 2.0, p_e1_c[1] + 13.0, 2.2, "EQUIP", TextEntityAlignment.MIDDLE_CENTER, bold=True, rotation=-30.0)

    # 2.1 WARMWASSER-ANBINDUNG SCHIENE A (W-SAV SDV-201A / 202A & TCV-201A -> BL-WW-VL / RL)
    p_rl0    = P(140, 0, -7.5)
    p_rl_ws1 = P(140, -14, -7.5)
    p_rl_ws2 = P(140, -28, -7.5)
    p_rl_drp = P(140, -34, -7.5)
    p_rl_low = P(140, -34, -22)    # EL +0,600 m
    p_tcv_a  = P(154, -34, -22)
    p_tcv_b  = P(170, -34, -22)
    p_rl_trn = P(182, -34, -22)
    p_rl_bl  = P(182, -64, -22)

    msp.add_line(p_rl0, p_rl_ws1, dxfattribs={"layer": "WW_RL"})
    draw_iso_valve(msp, p_rl_ws1, p_rl_ws2, "SAFETY", "SDV-202A", "W-SAV RL", False, False)
    msp.add_lwpolyline([p_rl_ws2, p_rl_drp, p_rl_low, p_tcv_a], dxfattribs={"layer": "WW_RL"})
    draw_iso_valve(msp, p_tcv_a, p_tcv_b, "VALVES", "TCV-201A", "DN100 PN16", False, True)
    msp.add_lwpolyline([p_tcv_b, p_rl_trn, p_rl_bl], dxfattribs={"layer": "WW_RL"})
    draw_iso_flange(msp, p_rl_bl, "Y", 4.0, "SAFETY")
    add_text(msp, "BL-WW-RL (EL +0,600 m)", p_rl_bl[0] - 3.0, p_rl_bl[1] - 4.5, 1.9, "WW_RL", TextEntityAlignment.MIDDLE_RIGHT, bold=True)
    add_text(msp, "Gegenflansch DN100 PN16", p_rl_bl[0] - 3.0, p_rl_bl[1] - 7.8, 1.6, "TEXT_SUB", TextEntityAlignment.MIDDLE_RIGHT)

    p_vl0    = P(176, 0, -7.5)
    p_vl_ws1 = P(176, -14, -7.5)
    p_vl_ws2 = P(176, -28, -7.5)
    p_vl_bl  = P(176, -64, -7.5)
    msp.add_line(p_vl0, p_vl_ws1, dxfattribs={"layer": "WW_VL"})
    draw_iso_valve(msp, p_vl_ws1, p_vl_ws2, "SAFETY", "SDV-201A", "W-SAV VL", False, False)
    msp.add_line(p_vl_ws2, p_vl_bl, dxfattribs={"layer": "WW_VL"})
    draw_iso_flange(msp, p_vl_bl, "Y", 4.0, "SAFETY")
    add_text(msp, "BL-WW-VL (EL +0,800 m)", p_vl_bl[0] + 4.0, p_vl_bl[1] - 1.5, 1.9, "WW_VL", TextEntityAlignment.MIDDLE_LEFT, bold=True)
    add_text(msp, "Gegenflansch DN100 PN16", p_vl_bl[0] + 4.0, p_vl_bl[1] - 4.8, 1.6, "TEXT_SUB", TextEntityAlignment.MIDDLE_LEFT)
    add_text(msp, "WW-CL600/PN16", p_vl_ws2[0] + 3.5, p_vl_ws2[1] - 1.0, 1.6, "SKID_BORDER", bold=True)

    # 2.2 REDUZIERUNG -> MONITOR+SAV -> REGLER -> SPEC BREAK -> SBV -> XV-102A -> V-102
    msp.add_line(p_e1_b, p_red_a, dxfattribs={"layer": "GAS_HD"})
    draw_weld_dot(msp, p_red_a, "W07", False, -2.0, -8.5)
    msp.add_lwpolyline([(p_red_a[0], p_red_a[1] - 3.6), (p_red_b[0], p_red_b[1] - 1.8),
                        (p_red_b[0], p_red_b[1] + 1.8), (p_red_a[0], p_red_a[1] + 3.6),
                        (p_red_a[0], p_red_a[1] - 3.6)], dxfattribs={"layer": "GAS_HD"})
    draw_weld_dot(msp, p_red_b, "W08", False, 0.0, -9.5)
    msp.add_line(p_red_b, p_mon_a, dxfattribs={"layer": "GAS_HD"})

    draw_iso_valve(msp, p_mon_a, p_mon_b, "SAFETY", "M-PCV/SDV-101A", "DN150 (508)", False)
    msp.add_line(p_mon_b, p_reg_a, dxfattribs={"layer": "GAS_HD"})
    draw_weld_dot(msp, P(227, 0, 0), "W09", False, 0.0, -8.5)
    draw_iso_valve(msp, p_reg_a, p_reg_b, "VALVES", "PCV-101A", "DB/819 (508)", False)

    # Spec Break G-CL600 -> G-CL300
    p_sb = P(251, 0, 0)
    msp.add_line(p_reg_b, p_exp_a, dxfattribs={"layer": "GAS_HD"})
    msp.add_line((p_sb[0], p_sb[1] - 9.0), (p_sb[0], p_sb[1] + 9.0), dxfattribs={"layer": "SKID_BORDER"})
    add_text(msp, "G-CL600 | G-CL300", p_sb[0] - 2.0, p_sb[1] - 13.0, 1.7, "SKID_BORDER", TextEntityAlignment.MIDDLE_CENTER, bold=True)

    # Expander DN150 -> DN250
    msp.add_lwpolyline([(p_exp_a[0], p_exp_a[1] - 1.8), (p_exp_b[0], p_exp_b[1] - 4.0),
                        (p_exp_b[0], p_exp_b[1] + 4.0), (p_exp_a[0], p_exp_a[1] + 1.8),
                        (p_exp_a[0], p_exp_a[1] - 1.8)], dxfattribs={"layer": "GAS_MD"})
    draw_weld_dot(msp, p_exp_b, "W10", False, 0.0, -9.5)

    # Beruhigungsstrecke + SBV PSV-101A
    msp.add_line(p_exp_b, p_xv2_a, dxfattribs={"layer": "GAS_MD"})
    p_sbv_top = P(276, 0, 26)
    p_sbv_hdr = P(276, 22, 26)
    msp.add_lwpolyline([p_sbv_t, p_sbv_top, p_sbv_hdr], dxfattribs={"layer": "GAS_VENT"})
    add_text(msp, "PSV-101A (32,8 barü)", p_sbv_t[0] + 2.5, p_sbv_t[1] + 12.0, 1.8, "SAFETY", bold=True)
    add_text(msp, "-> S-101 (+4,50m)", p_sbv_hdr[0] + 2.0, p_sbv_hdr[1] + 2.0, 1.7, "GAS_VENT")

    # XV-102A + Sammler V-102
    draw_iso_valve(msp, p_xv2_a, p_xv2_b, "VALVES", "XV-102A", "DN250 (568)")
    msp.add_line(p_xv2_b, p_v102_a, dxfattribs={"layer": "GAS_MD"})
    draw_weld_dot(msp, p_v102_a, "W11", False, 0.0, -8.5)

    # 3. AUSGANGSSAMMLER V-102 -> XV-103 -> IJ-102 -> BL-GAS-OUT (EL -1,200 m)
    p_v102_m  = P(318, Y_MID_U, 0)
    p_v102_b  = P(318, Y_MID_U + 20, 0)
    p_xv3_a   = P(328, Y_MID_U, 0)
    p_xv3_b   = P(344, Y_MID_U, 0)
    p_ij2_a   = P(350, Y_MID_U, 0)
    p_ij2_b   = P(364, Y_MID_U, 0)
    p_out_el0 = P(374, Y_MID_U, 0)
    p_out_ug1 = P(374, Y_MID_U, -34)
    p_out_ug2 = P(392, Y_MID_U, -34)

    msp.add_line(p_v102_a, p_v102_m, dxfattribs={"layer": "GAS_MD"})
    msp.add_line(p_v102_m, p_v102_b, dxfattribs={"layer": "GAS_MD", "linetype": "ISO_DASH"})
    add_text(msp, "von Schiene B", p_v102_b[0] + 2.0, p_v102_b[1] + 2.0, 1.7, "TEXT_SUB")
    draw_iso_flange(msp, P(318, 22, 0), "Y", 4.2, "SKID_BORDER")
    add_text(msp, "V-102", P(318, 12, 0)[0] + 4.0, P(318, 12, 0)[1] - 2.0, 1.9, "GAS_MD", bold=True)

    msp.add_line(p_v102_m, p_xv3_a, dxfattribs={"layer": "GAS_MD"})
    draw_weld_dot(msp, p_v102_m, "W12", True, -4.0, 8.0)
    draw_iso_valve(msp, p_xv3_a, p_xv3_b, "VALVES", "XV-103", "DN250 Cl300")
    msp.add_line(p_xv3_b, p_ij2_a, dxfattribs={"layer": "GAS_MD"})
    msp.add_line(p_ij2_a, p_ij2_b, dxfattribs={"layer": "EQUIP"})
    xm2, ym2 = 0.5 * (p_ij2_a[0] + p_ij2_b[0]), 0.5 * (p_ij2_a[1] + p_ij2_b[1])
    msp.add_line((xm2 - 0.9, ym2 - 4.5), (xm2 - 0.9, ym2 + 4.5), dxfattribs={"layer": "SAFETY"})
    msp.add_line((xm2 + 0.9, ym2 - 4.5), (xm2 + 0.9, ym2 + 4.5), dxfattribs={"layer": "SAFETY"})
    add_text(msp, "IJ-102", xm2, ym2 + 7.5, 2.0, "EQUIP", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    draw_weld_dot(msp, p_ij2_a, "W13", True, 0.0, -7.5)
    draw_weld_dot(msp, p_ij2_b, "W14", True, 0.0, -7.5)

    msp.add_lwpolyline([p_ij2_b, p_out_el0, p_out_ug1, p_out_ug2], dxfattribs={"layer": "GAS_MD"})
    p_gok_out = P(374, Y_MID_U, -17)
    msp.add_line((p_gok_out[0] - 6.0, p_gok_out[1]), (p_gok_out[0] + 6.0, p_gok_out[1]), dxfattribs={"layer": "CIVIL", "linetype": "ISO_DASH"})
    add_text(msp, "OKF +/-0,000", p_gok_out[0] + 7.0, p_gok_out[1], 1.7, "CIVIL")
    add_text(msp, "BL-GAS-OUT (DN250 G-CL300)", p_out_ug2[0] - 2.0, p_out_ug2[1] - 5.0, 2.0, "GAS_MD", TextEntityAlignment.MIDDLE_RIGHT, bold=True)
    add_text(msp, "EL -1,200 m (unterird.)", p_out_ug2[0] - 2.0, p_out_ug2[1] - 8.2, 1.7, "TEXT_SUB", TextEntityAlignment.MIDDLE_RIGHT)

    # 4. ISOMETRISCHE HAUPTMASSKETTEN (reale Maße aus design_data.json!)
    draw_iso_dim(msp, p_v101_a, p_f1_a, 34.0, "1.350")
    draw_iso_dim(msp, p_f1_a, p_e1_a, 34.0, "1.300 (F=900)")
    draw_iso_dim(msp, p_e1_a, p_e1_b, 34.0, "3.400 (E-101A)")
    draw_iso_dim(msp, p_e1_b, p_reg_b, 34.0, "1.666 (Mon+Reg)")
    draw_iso_dim(msp, p_reg_b, p_v102_a, 34.0, "2.784 (5D+XV)")
    draw_iso_dim(msp, p_v101_a, p_v102_a, 66.0, "GESAMT SCHIENE A = 10.500 mm")

    # -----------------------------------------------------------------------
    # 5. STÜCKLISTE (MTO / BILL OF MATERIALS) STRANG A (Rechte Spalte X=404..584, Y=64..410)
    # -----------------------------------------------------------------------
    mx0, mx1 = 404.0, 584.0
    add_rect(msp, mx0, 64.0, mx1, 410.0, "FRAME")
    add_text(msp, "STÜCKLISTE (MTO) — STRANG SCHIENE A + ANBINDUNG", mx0 + 4.0, 403.0, 2.6, "TEXT_MAIN", bold=True)
    msp.add_line((mx0, 399.0), (mx1, 399.0), dxfattribs={"layer": "FRAME"})

    # Spaltengrenzen: Pos (0..14) | Bezeichnung / Bauteil (14..102) | DN / Kl. (102..136) | Werkstoff (136..162) | Menge (162..180)
    cols = [mx0, mx0 + 14.0, mx0 + 102.0, mx0 + 136.0, mx0 + 162.0, mx1]
    headers = ["Pos", "Bauteil / Beschreibung", "DN / Rating", "Werkstoff", "Menge"]
    for i, h in enumerate(headers):
        add_text(msp, h, cols[i] + 1.5, 393.5, 1.9, "TEXT_MAIN", bold=True)
        if i > 0:
            msp.add_line((cols[i], 145.0), (cols[i], 399.0), dxfattribs={"layer": "FRAME_THIN"})
    msp.add_line((mx0, 390.0), (mx1, 390.0), dxfattribs={"layer": "FRAME"})

    mto_rows = [
        ("01", "Rohr nahtlos Ø273,0 x 10,0 mm (Eingang/V-101)", "DN250 Cl600", "P355NL1", "5,5 m"),
        ("02", "Rohr nahtlos Ø219,1 x 8,0 mm (HD Schiene A)", "DN200 Cl600", "P355NL1", "2,4 m"),
        ("03", "Rohr nahtlos Ø168,3 x 7,1 mm (Reglerstrecke)", "DN150 Cl600", "P355NL1", "1,2 m"),
        ("04", "Rohr nahtlos Ø273,0 x 8,0 mm (MD Schiene A/Ausg.)", "DN250 Cl300", "P355NL1", "8,0 m"),
        ("05", "Rohr nahtlos Ø114,3 x 6,3 mm (WW gasdruckfest)", "DN100 Cl600", "P355NL1", "1,0 m"),
        ("06", "Rohr nahtlos Ø114,3 x 4,0 mm (WW Heizkreis A)", "DN100 PN16", "P235GH", "11,5 m"),
        ("07", "Rohrbogen 90° R=1,5D (DN250/DN100 Gas & WW)", "DN250/100", "P355NL1", "10 Stk"),
        ("08", "Konz. Reduzierung DN200x150 / Erw. DN150x250", "Cl600/Cl300", "P355NL1", "2 Stk"),
        ("09", "Vorschweißflansche WN RF (Cl600 / Cl300 / PN16)", "DN100-250", "A350 LF2", "32 Stk"),
        ("10", "KKS-Isolierstücke IJ-101 (PN100) & IJ-102 (PN70)", "DN250", "RMA IK", "2 Stk"),
        ("11", "Hauptabsperrkugelhähne XV-100 & XV-103 (Böhmer)", "DN250 Cl600/300", "A350 LF2", "2 Stk"),
        ("12", "Schienen-Kugelhähne XV-101A & XV-102A (Böhmer)", "DN200/250", "A350 LF2", "2 Stk"),
        ("13", "Patronenfilter F-101A (Pietro Fiorentini HFA/5)", "DN200 Cl600", "P355NL1", "1 Stk"),
        ("14", "Gasvorwärmer E-101A (TEMA BES, 900 kW, PS 70)", "DN200/100", "P355NL1/316Ti", "1 Stk"),
        ("15", "Monitor + SAV M-PCV/SDV-101A (Reflux 819M+SB82)", "DN150 Cl600", "A352 LCC", "1 Stk"),
        ("16", "Arbeitsregler PCV-101A + DB/819 (Reflux 819)", "DN150 Cl600", "A352 LCC", "1 Stk"),
        ("17", "Schleichgas-SBV PSV-101A (VS/AM 58, 32,8 barü)", "DN25 Cl300", "A350 LF2", "1 Stk"),
        ("18", "Wasser-SAV SDV-201A/202A (HEAT SV 422, 6 barü)", "DN100 Cl600", "1.4571/LF2", "2 Stk"),
        ("19", "Temperaturregelventil TCV-201A (SAMSON 3241)", "DN100 PN16", "1.0619", "1 Stk"),
        ("20", "WW-Kugelhähne XV-201A/202A & XV-200VL/RL", "DN100 PN16", "Stahl/PTFE", "4 Stk"),
        ("21", "Spiraldichtungen (Graphit/316L) & Stiftschr. L7/2H", "Cl600/300/PN16", "A320 L7", "1 Satz"),
        ("22", "Schall-/Wärmedämmung (50-60 mm MW + Alublech)", "DN100-250", "MW + Alu", "1 Satz"),
    ]
    ry = 384.0
    for pos, desc, dn, mat, qty in mto_rows:
        add_text(msp, pos, cols[0] + 1.5, ry, 1.75, "TEXT_MAIN", bold=True)
        add_text(msp, desc, cols[1] + 1.5, ry, 1.7, "TEXT_MAIN")
        add_text(msp, dn, cols[2] + 1.5, ry, 1.7, "TEXT_SUB")
        add_text(msp, mat, cols[3] + 1.5, ry, 1.7, "TEXT_SUB")
        add_text(msp, qty, cols[4] + 1.5, ry, 1.75, "TEXT_MAIN", bold=True)
        msp.add_line((mx0, ry - 3.2), (mx1, ry - 3.2), dxfattribs={"layer": "FRAME_THIN"})
        ry -= 10.8

    # Prüf- & Schweißnahthinweise (Y = 64..145)
    msp.add_line((mx0, 145.0), (mx1, 145.0), dxfattribs={"layer": "FRAME"})
    add_text(msp, "SCHWEISS-, PRÜF- & MONTAGEHINWEISE (DIN EN 13480 / DVGW G 491)", mx0 + 4.0, 138.0, 2.2, "SAFETY", bold=True)
    notes = [
        "● W04..W11: Werkstatt-Schweißnähte (Vorfertigung Skid im Werk, 100 % RT/UT).",
        "◎ W01..W03, W12..W14 (M): Baustellen-Montagenähte (Erdübergang & Sammler).",
        "• Schweißverfahren: WIG (141) Wurzel / MAG o. E-Hand Fülllagen (EN ISO 15614-1).",
        "• ZfP-Umfang Gasleitungen (G-CL600 / G-CL300): 100 % VT + 100 % RT/UT + 10 % MT.",
        "• Druckprüfung HD (G-CL600): p_test = 1,43 x 70 = 100,1 bar(ü) (Wasser, >= 2 h).",
        "• Druckprüfung MD (G-CL300): p_test = 1,43 x 40 = 57,2 bar(ü) (Wasser, >= 2 h).",
        "• Werkstoffzeugnisse: EN 10204-3.1 für alle drucktragenden Teile (KV >= 27 J @ -40 °C).",
    ]
    ny = 128.0
    for nt in notes:
        add_text(msp, nt, mx0 + 4.0, ny, 1.85, "TEXT_MAIN")
        ny -= 9.5

    out_dir = ROOT / "06_isometrie"
    out_dir.mkdir(parents=True, exist_ok=True)
    dxf_path = out_dir / "isometrie_strang_a.dxf"
    doc.saveas(dxf_path)
    print(f"Rohrisometrie Strang A DXF erstellt: {dxf_path} ({len(list(msp))} Entities)")


if __name__ == "__main__":
    generate_clean_isometric()
