#!/usr/bin/env python3
"""
GDRA Rinchnach - Basic Engineering
Generator für 2D-Aufstellungsplan (Draufsicht, Maßstab 1:25) + Querschnitt A-A (M 1:35)
auf ISO A1 Querformat nach DIN EN ISO 5457 / 7200 / 5455.
Exakt konsistent mit `01_auslegung/design_data.json` und 3D-CAD-Modell `04_cad_3d/gdra_skid.step`!
Erzeugt `05_zeichnungen_2d/draufsicht.dxf` (anschließend via CADCraft -> .dwg & .pdf).
"""

import json
import math
from pathlib import Path
from ezdxf.enums import TextEntityAlignment
from cad_common import setup_doc, add_text, add_rect, draw_iso5457_frame_and_titleblock

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "01_auslegung" / "design_data.json").read_text(encoding="utf-8"))


def draw_dim_h(msp, x1, x2, y_line, y_obj1, y_obj2, label: str, text_above=True):
    """Horizontale Maßkette mit sauberen Maßhilfslinien und 45°-Architektur-/ISO-Ticks."""
    # Maßhilfslinien
    s1 = 1.0 if y_line > y_obj1 else -1.0
    s2 = 1.0 if y_line > y_obj2 else -1.0
    msp.add_line((x1, y_obj1 + s1 * 1.5), (x1, y_line + s1 * 2.5), dxfattribs={"layer": "DIM"})
    msp.add_line((x2, y_obj2 + s2 * 1.5), (x2, y_line + s2 * 2.5), dxfattribs={"layer": "DIM"})
    # Maßlinie
    msp.add_line((x1 - 2.0, y_line), (x2 + 2.0, y_line), dxfattribs={"layer": "DIM"})
    # Schrägstriche (Ticks)
    for tx in (x1, x2):
        msp.add_line((tx - 1.5, y_line - 1.5), (tx + 1.5, y_line + 1.5), dxfattribs={"layer": "DIM"})
    dy = 3.0 if text_above else -3.5
    add_text(msp, label, 0.5 * (x1 + x2), y_line + dy, 2.5, "DIM", TextEntityAlignment.MIDDLE_CENTER, bold=True)


def draw_dim_v(msp, y1, y2, x_line, x_obj1, x_obj2, label: str, text_left=True):
    """Vertikale Maßkette mit 45°-Ticks."""
    s1 = 1.0 if x_line > x_obj1 else -1.0
    s2 = 1.0 if x_line > x_obj2 else -1.0
    msp.add_line((x_obj1 + s1 * 1.5, y1), (x_line + s1 * 2.5, y1), dxfattribs={"layer": "DIM"})
    msp.add_line((x_obj2 + s2 * 1.5, y2), (x_line + s2 * 2.5, y2), dxfattribs={"layer": "DIM"})
    msp.add_line((x_line, y1 - 2.0), (x_line, y2 + 2.0), dxfattribs={"layer": "DIM"})
    for ty in (y1, y2):
        msp.add_line((x_line - 1.5, ty - 1.5), (x_line + 1.5, ty + 1.5), dxfattribs={"layer": "DIM"})
    dx = -3.2 if text_left else 3.2
    add_text(msp, label, x_line + dx, 0.5 * (y1 + y2), 2.5, "DIM", TextEntityAlignment.MIDDLE_CENTER, bold=True, rotation=90.0)


def draw_north_arrow(msp, cx, cy, r=14.0):
    """Normgerechter Nordpfeil (Norden = +Y)."""
    msp.add_circle((cx, cy), radius=r, dxfattribs={"layer": "FRAME"})
    # Gefüllter/markierter Pfeil nach oben (+Y = Nord)
    msp.add_lwpolyline([(cx, cy + r), (cx - r * 0.42, cy - r * 0.65), (cx, cy - r * 0.30),
                        (cx + r * 0.42, cy - r * 0.65), (cx, cy + r)], dxfattribs={"layer": "FRAME"})
    msp.add_line((cx, cy + r), (cx, cy - r * 0.30), dxfattribs={"layer": "FRAME"})
    add_text(msp, "N", cx, cy + r + 4.5, 4.5, "TEXT_MAIN", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "Anlagen-Nord (+Y)", cx, cy - r - 4.5, 2.0, "TEXT_SUB", TextEntityAlignment.MIDDLE_CENTER)


def main():
    doc = setup_doc("A1")
    msp = doc.modelspace()

    ix0, iy0, ix1, iy1, tb_x0, tb_y1 = draw_iso5457_frame_and_titleblock(
        msp, "A1",
        doc_no="GDRA-RIN-GA-001",
        title_de="Aufstellungsplan (Draufsicht) & Schnitt A-A",
        subtitle_de="Modulare 2-Skid-GDRA Rinchnach | Fundament, ATEX-Zonen & Wartungsbereiche",
        doc_type="Aufstellungsplan",
        scale_str="1 : 25 / 1 : 35",
        norm_ref="DIN EN ISO 5457 / 5455",
    )

    lay = DATA["layout"]
    st = lay["stations_x_mm"]
    cy = lay["coordinates_y_mm"]
    fnd = lay["foundation"]

    # -----------------------------------------------------------------------
    # 1. DRAUFSICHT (TOP VIEW) im exakten Maßstab 1 : 25
    #    Anlagen-Ursprung (X=0, Y=0 mm) -> Papierkoordinaten (OX, OY)
    #    Gesamt-X: -2650 .. +13850 mm (16500 mm -> 660 mm im M 1:25!)
    #    Gesamt-Y: -400 .. +5900 mm (6300 mm -> 252 mm im M 1:25!)
    # -----------------------------------------------------------------------
    S = 1.0 / 25.0   # 1 mm Papier = 25 mm real
    OX = 162.0       # X_real = 0 -> X_sheet = 162 mm (sauberer Abstand zum linken Suchfeld-Rand!)
    OY = 280.0       # Y_real = 0 -> Y_sheet = 280 mm (Y=-400 -> 264 mm; Y=+5900 -> 516 mm!)

    def px(x_mm): return OX + x_mm * S
    def py(y_mm): return OY + y_mm * S
    def ds(d_mm): return d_mm * S

    add_text(msp, "DRAUFSICHT (M 1 : 25) — ALLE MASSE IN mm", 30.0, 566.0, 4.2, "TEXT_MAIN", bold=True)
    add_text(msp, "Gasfluss West -> Ost | Rohrmittenhöhe Gas CL = +800 mm über OKF | Modulbreite je 2.450 mm (<= 2.550 mm StVZO Standard-LKW)",
             30.0, 559.5, 2.4, "TEXT_SUB")

    # Nordpfeil oben rechts (X=795, Y=548)
    draw_north_arrow(msp, 795.0, 545.0, r=14.0)

    # 1.1 Betonfundamentplatte & Anbindungs-Sockel (OKF = ±0,000)
    add_rect(msp, px(fnd["x_min_mm"]), py(fnd["y_min_mm"]), px(fnd["x_max_mm"]), py(fnd["y_max_mm"]), "CIVIL")
    add_text(msp, "STAHLBETONFUNDAMENTPLATTE C30/37 (12.200 x 6.300 x 350 mm, Frostschürze 1.200 mm, OKF = +/-0,000)",
             px(5700), py(fnd["y_max_mm"]) - 4.0, 2.2, "CIVIL", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    # Sockel Eingang/Ausgang
    add_rect(msp, px(-1850), py(2150), px(-400), py(3350), "CIVIL")
    add_rect(msp, px(11800), py(2150), px(13050), py(3350), "CIVIL")

    # 1.2 Skid-Grundrahmen Modul A (Y=0..2450) & Modul B (Y=3050..5500)
    def draw_skid_plan(label: str, y0: float, y1: float):
        # Außenkontur HEB 200 Längsträger
        add_rect(msp, px(0), py(y0), px(11400), py(y1), "SKID_STEEL")
        add_rect(msp, px(0), py(y0), px(11400), py(y0 + 200), "SKID_STEEL")
        add_rect(msp, px(0), py(y1 - 200), px(11400), py(y1), "SKID_STEEL")
        # 10 Querträger HEB 160 (dünner gestrichelt/schmal angedeutet)
        for cx_mm in [100, 1180, 2250, 3400, 4800, 6200, 7500, 8800, 10184, 11300]:
            msp.add_line((px(cx_mm), py(y0 + 200)), (px(cx_mm), py(y1 - 200)), dxfattribs={"layer": "FRAME_THIN"})
        # 4 Hebeösen (X = 2200 & X = 9200, Bessel-Hubpunkte)
        for lx in [2200, 9200]:
            for ly in [y0 + 100, y1 - 100]:
                msp.add_circle((px(lx), py(ly)), radius=2.2, dxfattribs={"layer": "SAFETY"})
                add_text(msp, "H", px(lx), py(ly), 1.8, "SAFETY", TextEntityAlignment.MIDDLE_CENTER, bold=True)
        # Transport-Grenze Strichpunkt
        add_rect(msp, px(-50), py(y0 - 40), px(11450), py(y1 + 40), "SKID_BORDER")
        add_text(msp, label, px(2650), py(y0 + 100), 2.2, "SKID_BORDER", TextEntityAlignment.MIDDLE_LEFT, bold=True)

    draw_skid_plan("SKID-MODUL A (11.400 x 2.450 mm | Trocken 8.075 kg)", 0.0, 2450.0)
    draw_skid_plan("SKID-MODUL B (11.400 x 2.450 mm | Trocken 7.954 kg)", 3050.0, 5500.0)

    # Wartungs- & Fluchtweg im Mittelgang (Y=2050..3450, 1.600 mm licht!)
    add_rect(msp, px(850), py(2100), px(10600), py(3400), "MAINT_ZONE")
    add_text(msp, "FREIER WARTUNGS- & FLUCHTGANG (lichte Breite 1.600 mm | Lichte Höhe unter Brücken >= 2.100 mm)",
             px(5700), py(2750), 2.3, "MAINT_ZONE", TextEntityAlignment.MIDDLE_CENTER, bold=True)

    # Rohrbündel-Ziehbereiche (Wartungsfreiräume West/Ost oder Deckel-Ziehbereich Filter F-101)
    add_rect(msp, px(300), py(1050), px(3100), py(1850), "MAINT_ZONE")
    add_text(msp, "Wartungsbereich Filter / Bündel", px(1700), py(1930), 1.8, "MAINT_ZONE", TextEntityAlignment.MIDDLE_CENTER)

    # 1.3 Unterirdischer Gas-Eingang (West) & Ausgang (Ost) + Hauptarmaturen + KKS
    ym = cy["midline"]
    # Eingang Riser bei X=-2050
    msp.add_line((px(-2650), py(ym)), (px(-2050), py(ym)), dxfattribs={"layer": "GAS_HD", "linetype": "ISO_DASH"})
    msp.add_circle((px(-2050), py(ym)), radius=ds(177.5), dxfattribs={"layer": "CIVIL"})
    msp.add_circle((px(-2050), py(ym)), radius=ds(136.5), dxfattribs={"layer": "GAS_HD"})
    add_text(msp, "BL-GAS-IN (EL -1,20 m)", px(-2050), py(ym) + 12.0, 2.2, "GAS_HD", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "Erdübergang DN250", px(-2050), py(ym) + 8.5, 1.9, "TEXT_SUB", TextEntityAlignment.MIDDLE_CENTER)

    # IJ-101 (-1800..-1100) + XV-100 (-950..-163) + Verteiler V-101 (X=450)
    add_rect(msp, px(-1800), py(ym - 192), px(-1100), py(ym + 192), "EQUIP")
    add_text(msp, "IJ-101", px(-1450), py(ym) - 11.0, 2.2, "TEXT_MAIN", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    msp.add_line((px(-1100), py(ym)), (px(-950), py(ym)), dxfattribs={"layer": "GAS_HD"})
    add_rect(msp, px(-950), py(ym - 255), px(-163), py(ym + 255), "VALVES")
    add_text(msp, "XV-100", px(-556), py(ym) + 14.0, 2.3, "VALVES", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "DN250 Cl600", px(-556), py(ym) + 10.8, 1.8, "TEXT_SUB", TextEntityAlignment.MIDDLE_CENTER)

    # Eingangsverteiler V-101 (X=450, Y=1270..4230)
    msp.add_line((px(-163), py(ym)), (px(450), py(ym)), dxfattribs={"layer": "GAS_HD"})
    add_rect(msp, px(450 - 136.5), py(cy["train_A"] - 180), px(450 + 136.5), py(cy["train_B"] + 180), "GAS_HD")
    add_text(msp, "V-101", px(450) - 9.0, py(ym) + 12.0, 2.4, "GAS_HD", TextEntityAlignment.MIDDLE_RIGHT, bold=True)

    # 1.4 Beide Gas-Schienen A (Y=1450) & B (Y=4050) maßstabsgetreu!
    def draw_train_plan(suffix: str, y_mm: float):
        is_A = (suffix == "A")
        dir_out = -1.0 if is_A else 1.0
        lbl_dy = 17.5 if not is_A else -17.5  # Außen beschriften -> Mittelgang bleibt 100% sauber!

        # Gas-Mittellinie (CENTERLINE)
        msp.add_line((px(450), py(y_mm)), (px(10950), py(y_mm)), dxfattribs={"layer": "CENTERLINE"})

        # Rohr HD bis XV-101 (450..850)
        add_rect(msp, px(450 + 136.5), py(y_mm - 109.5), px(850), py(y_mm + 109.5), "GAS_HD")
        # XV-101 (850..1510)
        add_rect(msp, px(850), py(y_mm - 210), px(1510), py(y_mm + 210), "VALVES")
        add_text(msp, f"XV-101{suffix}", px(1180), py(y_mm) + lbl_dy * 0.72, 2.2, "VALVES", TextEntityAlignment.MIDDLE_CENTER, bold=True)

        # Spool + Filter F-101 (1800..2700, Ø508 / Deckel Ø640)
        add_rect(msp, px(1510), py(y_mm - 109.5), px(1800), py(y_mm + 109.5), "GAS_HD")
        msp.add_circle((px(2250), py(y_mm)), radius=ds(320), dxfattribs={"layer": "EQUIP"})
        msp.add_circle((px(2250), py(y_mm)), radius=ds(254), dxfattribs={"layer": "EQUIP"})
        add_rect(msp, px(1800), py(y_mm - 109.5), px(2700), py(y_mm + 109.5), "GAS_HD")
        add_text(msp, f"F-101{suffix}", px(2250), py(y_mm) + lbl_dy * 0.92, 2.4, "EQUIP", TextEntityAlignment.MIDDLE_CENTER, bold=True)

        # Spool + Rohrbündel-Vorwärmer E-101 (3100..6500, Mantel Ø508, Girth Flanges Ø660)
        add_rect(msp, px(2700), py(y_mm - 109.5), px(3100), py(y_mm + 109.5), "GAS_HD")
        add_rect(msp, px(3450), py(y_mm - 254), px(6150), py(y_mm + 254), "EQUIP")
        add_rect(msp, px(3370), py(y_mm - 330), px(3450), py(y_mm + 330), "EQUIP")
        add_rect(msp, px(6150), py(y_mm - 330), px(6230), py(y_mm + 330), "EQUIP")
        # Hauben
        msp.add_lwpolyline([(px(3100), py(y_mm - 110)), (px(3370), py(y_mm - 240)), (px(3370), py(y_mm + 240)),
                            (px(3100), py(y_mm + 110)), (px(3100), py(y_mm - 110))], dxfattribs={"layer": "EQUIP"})
        msp.add_lwpolyline([(px(6230), py(y_mm - 240)), (px(6500), py(y_mm - 110)), (px(6500), py(y_mm + 110)),
                            (px(6230), py(y_mm + 240)), (px(6230), py(y_mm - 240))], dxfattribs={"layer": "EQUIP"})
        add_text(msp, f"E-101{suffix} (900 kW, TEMA BES)", px(4800), py(y_mm), 2.3, "EQUIP", TextEntityAlignment.MIDDLE_CENTER, bold=True)

        # Reducer + Monitor/SAV M-PCV-101 (6850..7358) + Zwischenstück + Arbeitsregler PCV-101 (7658..8166)
        add_rect(msp, px(6500), py(y_mm - 84), px(6850), py(y_mm + 84), "GAS_HD")
        add_rect(msp, px(6850), py(y_mm - 178), px(7358), py(y_mm + 178), "SAFETY")
        msp.add_circle((px(7104), py(y_mm)), radius=ds(250), dxfattribs={"layer": "SAFETY"})
        add_text(msp, f"M-PCV/SAV{suffix}", px(7104), py(y_mm) + lbl_dy * 0.90, 2.1, "SAFETY", TextEntityAlignment.MIDDLE_CENTER, bold=True)

        add_rect(msp, px(7358), py(y_mm - 84), px(7658), py(y_mm + 84), "GAS_HD")
        add_rect(msp, px(7658), py(y_mm - 178), px(8166), py(y_mm + 178), "VALVES")
        msp.add_circle((px(7912), py(y_mm)), radius=ds(250), dxfattribs={"layer": "VALVES"})
        add_text(msp, f"PCV-101{suffix}", px(7912), py(y_mm) - lbl_dy * 0.72, 2.2, "VALVES", TextEntityAlignment.MIDDLE_CENTER, bold=True)

        # Expander + Beruhigungsstrecke MD DN 250 (8166..9900) + SBV (9350) + XV-102 (9900..10468) + Spool bis Sammler
        add_rect(msp, px(8166), py(y_mm - 136.5), px(9900), py(y_mm + 136.5), "GAS_MD")
        msp.add_circle((px(9350), py(y_mm)), radius=ds(65), dxfattribs={"layer": "SAFETY"})
        add_text(msp, f"PSV-101{suffix}", px(9350), py(y_mm) + lbl_dy * 0.72, 2.1, "SAFETY", TextEntityAlignment.MIDDLE_CENTER, bold=True)

        add_rect(msp, px(9900), py(y_mm - 222.5), px(10468), py(y_mm + 222.5), "VALVES")
        add_text(msp, f"XV-102{suffix}", px(10184), py(y_mm) + lbl_dy * 0.85, 2.2, "VALVES", TextEntityAlignment.MIDDLE_CENTER, bold=True)
        add_rect(msp, px(10468), py(y_mm - 136.5), px(10950 - 136.5), py(y_mm + 136.5), "GAS_MD")

        # Warmwasser-Stutzen, W-SAV (SDV-201/202), XV-201/202 & TCV-201 auf Außenseite jeder Schiene!
        y_noz_end = y_mm + dir_out * 454.0
        y_wsav_end = y_mm + dir_out * 654.0
        y_hdr = 280.0 if is_A else 5220.0
        y_tcv = 540.0 if is_A else 4960.0

        # W-SAV VL (X=5950) & RL (X=3650)
        msp.add_line((px(5950), py(y_mm + dir_out * 254)), (px(5950), py(y_hdr)), dxfattribs={"layer": "WW_VL"})
        add_rect(msp, px(5950 - 95), py(min(y_noz_end, y_wsav_end)), px(5950 + 95), py(max(y_noz_end, y_wsav_end)), "SAFETY")
        add_text(msp, f"SDV-201{suffix}", px(5950) - 4.5, py(0.5 * (y_noz_end + y_wsav_end)), 1.9, "SAFETY", TextEntityAlignment.MIDDLE_RIGHT, bold=True)

        msp.add_line((px(3650), py(y_mm + dir_out * 254)), (px(3650), py(y_tcv)), dxfattribs={"layer": "WW_RL"})
        add_rect(msp, px(3650 - 95), py(min(y_noz_end, y_wsav_end)), px(3650 + 95), py(max(y_noz_end, y_wsav_end)), "SAFETY")
        add_text(msp, f"SDV-202{suffix}", px(3650) - 4.5, py(0.5 * (y_noz_end + y_wsav_end)), 1.9, "SAFETY", TextEntityAlignment.MIDDLE_RIGHT, bold=True)

        # RL über TCV-201 (X=4325..4675, Y=y_tcv) nach X=5350 -> Header y_hdr -> Brücke X=6550
        msp.add_lwpolyline([(px(3650), py(y_tcv)), (px(5350), py(y_tcv)), (px(5350), py(y_hdr)), (px(6550), py(y_hdr))], dxfattribs={"layer": "WW_RL"})
        add_rect(msp, px(4325), py(y_tcv - 110), px(4675), py(y_tcv + 110), "VALVES")
        add_text(msp, f"TCV-201{suffix}", px(4500), py(y_tcv) + dir_out * 6.5, 2.0, "VALVES", TextEntityAlignment.MIDDLE_CENTER, bold=True)
        # VL entlang Header zur Brücke X=6250
        msp.add_line((px(5950), py(y_hdr)), (px(6250), py(y_hdr)), dxfattribs={"layer": "WW_VL"})

    draw_train_plan("A", cy["train_A"])
    draw_train_plan("B", cy["train_B"])

    # Warmwasser-Überkopfbrücke (X=6250 VL, X=6550 RL, gestrichelt/überkopf!)
    msp.add_line((px(6250), py(280)), (px(6250), py(5220)), dxfattribs={"layer": "WW_VL", "linetype": "ISO_DASH"})
    msp.add_line((px(6550), py(280)), (px(6550), py(5220)), dxfattribs={"layer": "WW_RL", "linetype": "ISO_DASH"})
    add_text(msp, "Überkopf-WW-Brücke (VL EL+2,45m / RL EL+2,65m)", px(6400), py(2980), 1.9, "SKID_BORDER", TextEntityAlignment.MIDDLE_CENTER, bold=True)

    # Liefergrenze Warmwasser Gegenflansche BL-WW-VL & BL-WW-RL (Südseite Skid A bei Y=-135)
    msp.add_line((px(5950), py(280)), (px(5950), py(-135)), dxfattribs={"layer": "WW_VL"})
    msp.add_line((px(5350), py(280)), (px(5350), py(-135)), dxfattribs={"layer": "WW_RL"})
    msp.add_line((px(5950 - 110), py(-135)), (px(5950 + 110), py(-135)), dxfattribs={"layer": "SAFETY"})
    msp.add_line((px(5350 - 110), py(-135)), (px(5350 + 110), py(-135)), dxfattribs={"layer": "SAFETY"})
    add_text(msp, "BL-WW-VL (DN100 PN16)", px(5950) + 4.0, py(-220), 2.1, "WW_VL", TextEntityAlignment.MIDDLE_LEFT, bold=True)
    add_text(msp, "BL-WW-RL (DN100 PN16)", px(5350) - 4.0, py(-220), 2.1, "WW_RL", TextEntityAlignment.MIDDLE_RIGHT, bold=True)

    # Ausgangssammler V-102 + XV-103 + KKS IJ-102 + Erdübergang Ausgang
    add_rect(msp, px(10950 - 136.5), py(cy["train_A"] - 180), px(10950 + 136.5), py(cy["train_B"] + 180), "GAS_MD")
    add_text(msp, "V-102", px(10950) + 8.5, py(ym) + 12.0, 2.4, "GAS_MD", TextEntityAlignment.MIDDLE_LEFT, bold=True)
    msp.add_line((px(10950 + 136.5), py(ym)), (px(11550), py(ym)), dxfattribs={"layer": "GAS_MD"})
    add_rect(msp, px(11550), py(ym - 222.5), px(12118), py(ym + 222.5), "VALVES")
    add_text(msp, "XV-103", px(11834), py(ym) + 13.5, 2.3, "VALVES", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    msp.add_line((px(12118), py(ym)), (px(12268), py(ym)), dxfattribs={"layer": "GAS_MD"})
    add_rect(msp, px(12268), py(ym - 190), px(12968), py(ym + 190), "EQUIP")
    add_text(msp, "IJ-102", px(12618), py(ym) - 11.0, 2.2, "TEXT_MAIN", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    msp.add_line((px(12968), py(ym)), (px(13250), py(ym)), dxfattribs={"layer": "GAS_MD"})
    msp.add_circle((px(13250), py(ym)), radius=ds(177.5), dxfattribs={"layer": "CIVIL"})
    msp.add_circle((px(13250), py(ym)), radius=ds(136.5), dxfattribs={"layer": "GAS_MD"})
    msp.add_line((px(13250), py(ym)), (px(13850), py(ym)), dxfattribs={"layer": "GAS_MD", "linetype": "ISO_DASH"})
    add_text(msp, "BL-GAS-OUT (EL -1,20 m)", px(13250), py(ym) + 12.0, 2.2, "GAS_MD", TextEntityAlignment.MIDDLE_CENTER, bold=True)

    # Ausbläser S-101 (Nord-Ost-Ecke Skid B: X=10950, Y=5200) + ATEX Zone 1 (R=1000) & Zone 2 (R=3000)
    msp.add_line((px(9350), py(cy["train_A"])), (px(9350), py(5200)), dxfattribs={"layer": "GAS_VENT"})
    msp.add_line((px(9350), py(5200)), (px(10950), py(5200)), dxfattribs={"layer": "GAS_VENT"})
    msp.add_circle((px(10950), py(5200)), radius=ds(90), dxfattribs={"layer": "SAFETY"})
    msp.add_circle((px(10950), py(5200)), radius=ds(1000), dxfattribs={"layer": "ATEX_Z1"})
    # ATEX Zone 2 gestrichelt um Ausbläser (R=2000 mm auf Blatt gut sichtbar, Note R=3,0m um Mündung +4,5m!)
    msp.add_circle((px(10950), py(5200)), radius=ds(1800), dxfattribs={"layer": "ATEX_Z2"})
    add_text(msp, "S-101 (OK +4,50 m)", px(10950) + 6.0, py(5200) + 4.0, 2.2, "SAFETY", bold=True)
    add_text(msp, "ATEX Zone 1 (R=1,0 m) / Z2 (R=3,0 m an Mündung)", px(10950) + 8.0, py(5200) + 16.0, 1.9, "ATEX_Z1")

    # Vor-Ort Ex-Klemmenkasten JB-101 (Süd-Ost Skid A: X=10000..10800, Y=200..500)
    add_rect(msp, px(10000), py(200), px(10800), py(500), "EQUIP")
    add_text(msp, "JB-101 (Ex e/i)", px(10400), py(350), 1.9, "EQUIP", TextEntityAlignment.MIDDLE_CENTER, bold=True)

    # 1.5 HAUPTMASSKETTEN (Draufsicht, exakt aus design_data.json!)
    # Obere Maßketten (Längen in X)
    draw_dim_h(msp, px(0), px(11400), py(fnd["y_max_mm"]) + 14.0, py(5500), py(5500), "SKID-LÄNGE = 11.400")
    draw_dim_h(msp, px(fnd["x_min_mm"]), px(fnd["x_max_mm"]), py(fnd["y_max_mm"]) + 24.0, py(fnd["y_max_mm"]), py(fnd["y_max_mm"]), "FUNDAMENTPLATTE = 12.200")
    draw_dim_h(msp, px(-2050), px(13250), py(fnd["y_max_mm"]) + 34.0, py(ym), py(ym), "ERDÜBERGANG EIN -> AUS = 15.300")

    # Untere Maßkette (X-Stationen / Hebeösen)
    draw_dim_h(msp, px(0), px(2200), py(fnd["y_min_mm"]) - 14.0, py(0), py(0), "2.200 (Hebeöse)", False)
    draw_dim_h(msp, px(2200), px(9200), py(fnd["y_min_mm"]) - 14.0, py(0), py(0), "7.000 (Hub-Spannweite)", False)
    draw_dim_h(msp, px(9200), px(11400), py(fnd["y_min_mm"]) - 14.0, py(0), py(0), "2.200", False)

    # Linke Maßketten (Breiten in Y: Modul A, Spalt, Modul B, Gesamt, Fundament)
    draw_dim_v(msp, py(0), py(2450), px(-2650) - 8.0, px(0), px(0), "2.450 (Mod. A)")
    draw_dim_v(msp, py(2450), py(3050), px(-2650) - 8.0, px(0), px(0), "600")
    draw_dim_v(msp, py(3050), py(5500), px(-2650) - 8.0, px(0), px(0), "2.450 (Mod. B)")
    draw_dim_v(msp, py(fnd["y_min_mm"]), py(fnd["y_max_mm"]), px(-2650) - 20.0, px(fnd["x_min_mm"]), px(fnd["x_min_mm"]), "FUNDAMENT = 6.300")

    # Rechte Maßkette (Schienenabstand 2.600 mm)
    draw_dim_v(msp, py(cy["train_A"]), py(cy["train_B"]), px(13850) + 12.0, px(10950), px(10950), "SCHIENENABSTAND = 2.600", False)
    draw_dim_v(msp, py(0), py(5500), px(13850) + 24.0, px(11400), px(11400), "GESAMTBREITE SKIDS = 5.500", False)

    # Schnittlinie A-A bei X=4800 (durch beide Vorwärmer & WW-Korridore!)
    msp.add_line((px(4800), py(-650)), (px(4800), py(6150)), dxfattribs={"layer": "SAFETY", "linetype": "ISO_DASHDOT"})
    add_text(msp, "A", px(4800) - 3.5, py(6150), 3.8, "SAFETY", TextEntityAlignment.MIDDLE_RIGHT, bold=True)
    add_text(msp, "A", px(4800) - 3.5, py(-650), 3.8, "SAFETY", TextEntityAlignment.MIDDLE_RIGHT, bold=True)

    # -----------------------------------------------------------------------
    # 2. QUERSCHNITT A-A (M 1 : 35) unten links (X=45..365, Y=24..225)
    #    Zeigt klar: OKF = 0, HEB 200 (Z=0..200), Rohrmittenhöhe Gas CL = +800 mm,
    #    Modul A (2.450) + Spalt (600) + Modul B (2.450), Überkopf-WW-Brücke (+2,45/+2,65 m),
    #    Ausbläser S-101 (+4,50 m) und LKW-Transportbreite 2.450 mm <= 2.550 mm!
    # -----------------------------------------------------------------------
    SC = 1.0 / 35.0
    SX0 = 115.0  # Y_real = 0 -> X_sheet = 115 mm (Y=-400..5900 -> 103..284 mm)
    SY0 = 60.0   # Z_real = 0 (OKF) -> Y_sheet = 60 mm (Z=-1200 -> 26 mm; Z=+4500 -> 189 mm)

    def sx(y_mm): return SX0 + y_mm * SC
    def sy(z_mm): return SY0 + z_mm * SC

    add_rect(msp, 28.0, 18.0, 355.0, 224.0, "FRAME_THIN")
    add_text(msp, "QUERSCHNITT A-A (M 1 : 35) — ROHRMITTENHÖHE CL +800 mm & MODULTRENNUNG",
             34.0, 216.0, 3.2, "TEXT_MAIN", bold=True)

    # Fundamentplatte (Z=-350..0, Y=-400..5900) + OKF-Linie
    add_rect(msp, sx(-400), sy(-350), sx(5900), sy(0), "CIVIL")
    msp.add_line((sx(-900), sy(0)), (sx(6400), sy(0)), dxfattribs={"layer": "CIVIL", "linetype": "ISO_DASHDOT"})
    add_text(msp, "OKF +/-0,000", sx(-880), sy(0) + 2.0, 2.0, "CIVIL", bold=True)
    # Unterirdische Leitung schematisch bei EL -1,200 m
    msp.add_circle((sx(2750), sy(-1200)), radius=136.5 * SC, dxfattribs={"layer": "GAS_HD", "linetype": "ISO_DASH"})
    add_text(msp, "Gas-Anschluss unterirdisch EL -1,200 m", sx(2750) + 8.0, sy(-1200), 1.9, "GAS_HD", TextEntityAlignment.MIDDLE_LEFT)

    # Skid-Rahmen A (0..2450, Z=0..200) & B (3050..5500, Z=0..200)
    add_rect(msp, sx(0), sy(0), sx(2450), sy(200), "SKID_STEEL")
    add_rect(msp, sx(3050), sy(0), sx(5500), sy(200), "SKID_STEEL")

    # Vorwärmer E-101A (Y=1450, Z=800, Ø508) & E-101B (Y=4050, Z=800, Ø508) + Sattelfüße
    for ym_t, tag_e in [(1450.0, "E-101A"), (4050.0, "E-101B")]:
        msp.add_circle((sx(ym_t), sy(800)), radius=254.0 * SC, dxfattribs={"layer": "EQUIP"})
        msp.add_circle((sx(ym_t), sy(800)), radius=109.5 * SC, dxfattribs={"layer": "GAS_HD"})
        add_rect(msp, sx(ym_t - 240), sy(200), sx(ym_t + 240), sy(546), "SKID_STEEL")
        add_text(msp, tag_e, sx(ym_t), sy(1160), 2.2, "EQUIP", TextEntityAlignment.MIDDLE_CENTER, bold=True)

    # Rohrmittenlinie CL = +800 mm
    msp.add_line((sx(-500), sy(800)), (sx(6100), sy(800)), dxfattribs={"layer": "CENTERLINE"})

    # W-SAV & WW-Leitungen außen an Skid A & B + Überkopf-WW-Brücke (+2450 / +2650)
    add_rect(msp, sx(796), sy(705), sx(996), sy(895), "SAFETY")   # W-SAV A
    add_rect(msp, sx(4504), sy(705), sx(4704), sy(895), "SAFETY") # W-SAV B
    msp.add_line((sx(280), sy(800)), (sx(280), sy(2450)), dxfattribs={"layer": "WW_VL"})
    msp.add_line((sx(280), sy(2450)), (sx(5220), sy(2450)), dxfattribs={"layer": "WW_VL"})
    msp.add_line((sx(5220), sy(2450)), (sx(5220), sy(800)), dxfattribs={"layer": "WW_VL"})
    msp.add_line((sx(280), sy(600)), (sx(280), sy(2650)), dxfattribs={"layer": "WW_RL"})
    msp.add_line((sx(280), sy(2650)), (sx(5220), sy(2650)), dxfattribs={"layer": "WW_RL"})
    msp.add_line((sx(5220), sy(2650)), (sx(5220), sy(600)), dxfattribs={"layer": "WW_RL"})
    # Portalträger WW-Brücke (Z=2280..2380)
    add_rect(msp, sx(25), sy(200), sx(125), sy(2380), "SKID_STEEL")
    add_rect(msp, sx(5375), sy(200), sx(5475), sy(2380), "SKID_STEEL")
    add_rect(msp, sx(25), sy(2280), sx(5475), sy(2380), "SKID_STEEL")
    add_text(msp, "WW-Brücke (VL +2,45m / RL +2,65m)", sx(2750), sy(2850), 2.1, "WW_VL", TextEntityAlignment.MIDDLE_CENTER, bold=True)

    # Ausbläser S-101 im Hintergrund angedeutet (Y=5200, OK +4500)
    msp.add_line((sx(5200), sy(200)), (sx(5200), sy(4500)), dxfattribs={"layer": "GAS_VENT"})
    add_text(msp, "S-101 OK +4.500", sx(5200) - 3.0, sy(4420), 2.0, "SAFETY", TextEntityAlignment.MIDDLE_RIGHT, bold=True)

    # Höhen- & Breitenmaße im Schnitt A-A
    draw_dim_v(msp, sy(0), sy(800), sx(-650), sx(0), sx(0), "CL = 800")
    draw_dim_v(msp, sy(200), sy(2280), sx(2750), sx(2450), sx(2450), "Lichte Höhe 2.080")
    draw_dim_v(msp, sy(0), sy(4500), sx(6150), sx(5200), sx(5200), "S-101 = 4.500", False)
    draw_dim_h(msp, sx(0), sx(2450), sy(-700), sy(0), sy(0), "2.450 (Mod. A)", False)
    draw_dim_h(msp, sx(3050), sx(5500), sy(-700), sy(0), sy(0), "2.450 (Mod. B)", False)

    # -----------------------------------------------------------------------
    # 3. STÜCK- / ECKDATEN- & FUNDAMENTLASTEN-TABELLE (unten Mitte, X=365..644, Y=18..224)
    # -----------------------------------------------------------------------
    bx0, by0, bx1, by1 = 365.0, 18.0, 644.0, 224.0
    add_rect(msp, bx0, by0, bx1, by1, "FRAME_THIN")
    add_text(msp, "STANDORT-, GEWICHTS-, TRANSPORT- & FUNDAMENTDATEN (RINCHNACH)", bx0 + 5.0, by1 - 8.0, 2.8, "TEXT_MAIN", bold=True)
    msp.add_line((bx0, by1 - 12.0), (bx1, by1 - 12.0), dxfattribs={"layer": "FRAME_THIN"})

    w = DATA["structural_and_loads"]["weights"]
    fl = DATA["structural_and_loads"]["foundation_loads"]
    cl = DATA["structural_and_loads"]["crane_lift_check_HEB200"]
    sd = DATA["structural_and_loads"]["site_data_rinchnach"]

    rows = [
        ("TRANSPORT- & MODULKONZEPT (StVZO <= 2,55 m):", "", True),
        ("  Modul A / Modul B (L x B x H_Transp):", "11,40 x 2,45 x 2,25 m (Standard-LKW!)", False),
        ("  Gesamtaufstellung (montiert inkl. 0,6 m Spalt):", "11,40 x 5,50 m | Max. Höhe S-101: 4,50 m", False),
        ("  Sondertransport / Begleitfahrzeug:", "NEIN (Breite 2,45 m <= 2,55 m, H_LKW 3,45 m)", False),
        ("GEWICHTSBILANZ & KRANHUB (4-Punkt, HEB 200):", "", True),
        ("  Skid-Modul A (Trocken / Betrieb / Hydrotest):", f"{w['module_A']['mass_dry_transport_kg']} / {w['module_A']['mass_operating_kg']} / {w['module_A']['mass_hydrotest_kg']} kg (CoG X={w['module_A']['cog_x_mm']} mm)", False),
        ("  Skid-Modul B (Trocken / Betrieb / Hydrotest):", f"{w['module_B']['mass_dry_transport_kg']} / {w['module_B']['mass_operating_kg']} / {w['module_B']['mass_hydrotest_kg']} kg (CoG X={w['module_B']['cog_x_mm']} mm)", False),
        ("  Gesamtanlage inkl. Feld/Lose (Trocken / Betrieb):", f"{w['total_dry_kg']} kg / {w['total_operating_kg']} kg (Hydrotest {w['total_hydrotest_kg']} kg)", False),
        ("  Hebeösen (4x/Modul bei X=2.200 & X=9.200 mm):", f"SWL >= 5,0 t/Öse | Durchbiegung {cl['deflection_mm']} mm (< L/500)", False),
        ("STANDORT- & FUNDAMENTLASTEN (94269 RINCHNACH):", "", True),
        ("  Höhe / Umgebung / Frosttiefe:", f"{sd['elevation_m_asl']:.0f} m ü. NN | -20 bis +35 °C | Frost {sd['frost_depth_mm']} mm", False),
        ("  Schneelast (Zone 3, Bay. Wald) / Wind (Zone 1):", f"s_k = {sd['s_k_design_conservative_kN_m2']:.2f} kN/m² ({fl['snow_load_total_kN']} kN) | qp = {sd['q_p_kN_m2']:.2f} kN/m²", False),
        ("  Fundamentplatte (bauseits AG):", f"12,20 x 6,30 x 0,35 m ({fl['foundation_area_m2']} m²), C30/37 XC4/XF3", False),
        ("  Mittl. Bodenpressung / Max. Ankerlast (16x M24):", f"{fl['avg_soil_bearing_pressure_kPa']} kN/m² (<< 100) | F_v,max = {fl['max_point_load_per_anchor_kN']} kN", False),
        ("SCHNITTSTELLEN & EXPLOSIONSSCHUTZ (ATEX):", "", True),
        ("  Gas Ein-/Ausgang:", "Unterirdisch DN 250 (EL -1,20 m) + KKS IJ-101/102", False),
        ("  Warmwasser (MEG 42%, 90/70 °C):", "Gegenflansch DN 100 PN 16 an Südseite Skid A", False),
        ("  ATEX-Zoneneinteilung (DVGW G 491):", "Zone 1: R=1m um S-101 | Zone 2: R=3m / Armaturen", False),
    ]
    ry = by1 - 20.0
    for k, v, is_hdr in rows:
        if is_hdr:
            add_text(msp, k, bx0 + 5.0, ry, 2.2, "EQUIP", bold=True)
        else:
            add_text(msp, k, bx0 + 5.0, ry, 2.0, "TEXT_MAIN")
            add_text(msp, v, bx1 - 5.0, ry, 2.0, "TEXT_MAIN", TextEntityAlignment.RIGHT, bold=True)
        ry -= 10.3

    out_dir = ROOT / "05_zeichnungen_2d"
    out_dir.mkdir(parents=True, exist_ok=True)
    dxf_path = out_dir / "draufsicht.dxf"
    doc.saveas(dxf_path)
    print(f"2D-Aufstellungsplan DXF erstellt: {dxf_path} ({len(list(msp))} Entities)")


if __name__ == "__main__":
    main()
