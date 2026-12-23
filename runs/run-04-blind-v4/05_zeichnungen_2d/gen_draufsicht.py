#!/usr/bin/env python3
"""
GDRA Rinchnach - Basic Engineering
Generator fuer bemassten 2D-Aufstellungsplan (Draufsicht + Laengsansicht Sued),
Massstab 1:25 auf DIN A1 Querformat (841 x 594 mm) nach DIN EN ISO 5457 / 7200.

Exakt aus den 3D-Koordinaten (01_auslegung/design_data.json & 04_cad_3d/build_gdra_skid.ts) abgeleitet!
"""

import json
import math
from pathlib import Path
import ezdxf
from ezdxf.enums import TextEntityAlignment

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "01_auslegung" / "design_data.json").read_text(encoding="utf-8"))
GEO = DATA["skid_and_loads"]["geometry"]
ST = GEO["stations_X_mm"]

# DIN A1 Querformat (mm)
W, H = 841.0, 594.0
M_L, M_R, M_T, M_B = 20.0, 10.0, 10.0, 10.0

# Massstab 1:25 (1 m Realitaet = 40 mm auf Blatt; 14.4 m Fundament = 576 mm auf Blatt!)
SCALE = 1.0 / 25.0
# Ursprung Draufsicht auf Blatt: Realitaet (X=-1400, Y=0) -> Papier (PX0, PY_PLAN)
PX_ORIGIN = 128.0   # Real X=0 liegt bei Papier X = 128 -> Real X=-1400 bei 72 mm, X=+13000 bei 648 mm!
PY_PLAN = 400.0     # Real Y=0 liegt bei Papier Y = 400 -> Real Y=-2950 bei 282 mm, Y=+2950 bei 518 mm!
PY_ELEV = 165.0     # Ansicht Sued: OKF (Z=0) liegt bei Papier Y = 165 mm -> Z=-1200 bei 117, Z=+3800 bei 317?
# Achtung! Z=+3800 bei 1:25 waere +152 mm -> 165+152 = 317 (ueberlappt Draufsicht Y=282)!
# Daher Ansicht Sued Massstab 1:40 (1 m = 25 mm): Z=-1200 -> -30 mm (Y=130), Z=+3800 -> +95 mm (Y=255 < 270)!
SCALE_ELEV = 1.0 / 40.0
PX_ELEV_0 = 140.0
PY_ELEV_OKF = 148.0


def px(x_mm):
    return PX_ORIGIN + x_mm * SCALE


def py(y_mm):
    return PY_PLAN + y_mm * SCALE


def ex(x_mm):
    return PX_ELEV_0 + x_mm * SCALE_ELEV


def ez(z_mm):
    return PY_ELEV_OKF + z_mm * SCALE_ELEV


def setup_doc():
    doc = ezdxf.new("R2010", setup=True)
    doc.units = ezdxf.units.MM
    msp = doc.modelspace()
    if "ISO_TXT" not in doc.styles:
        doc.styles.add("ISO_TXT", font="arial.ttf")

    layers = [
        ("BORDER", 7, 50, "CONTINUOUS"),
        ("GRID", 8, 15, "CONTINUOUS"),
        ("FOUND", 8, 30, "CONTINUOUS"),
        ("FOUND_HID", 8, 18, "DASHED"),
        ("SKID", 7, 30, "CONTINUOUS"),
        ("GAS_HP", 30, 50, "CONTINUOUS"),
        ("GAS_LP", 140, 50, "CONTINUOUS"),
        ("EQUIP", 7, 35, "CONTINUOUS"),
        ("SAFETY", 1, 35, "CONTINUOUS"),
        ("WW_VL", 1, 30, "CONTINUOUS"),
        ("WW_RL", 5, 30, "CONTINUOUS"),
        ("DIM", 7, 18, "CONTINUOUS"),
        ("ATEX_Z1", 1, 20, "DASHED"),
        ("ATEX_Z2", 30, 18, "DASHDOT"),
        ("MAINT", 3, 18, "DASHED"),
        ("BOUNDARY", 6, 30, "DASHDOT"),
        ("CENTER", 8, 13, "CENTER"),
        ("TEXT", 7, 18, "CONTINUOUS"),
        ("TITLE", 7, 25, "CONTINUOUS"),
    ]
    for name, color, lw, lt in layers:
        if name not in doc.layers:
            doc.layers.add(name, color=color, lineweight=lw, linetype=lt)
        else:
            lyr = doc.layers.get(name)
            lyr.color = color
            lyr.dxf.lineweight = lw
            lyr.dxf.linetype = lt

    doc.layers.get("FOUND").rgb = (100, 105, 110)
    doc.layers.get("FOUND_HID").rgb = (130, 135, 140)
    doc.layers.get("SKID").rgb = (65, 75, 85)
    doc.layers.get("GAS_HP").rgb = (180, 115, 0)
    doc.layers.get("GAS_LP").rgb = (0, 110, 120)
    doc.layers.get("SAFETY").rgb = (195, 20, 20)
    doc.layers.get("WW_VL").rgb = (195, 25, 25)
    doc.layers.get("WW_RL").rgb = (20, 85, 185)
    doc.layers.get("ATEX_Z1").rgb = (210, 25, 25)
    doc.layers.get("ATEX_Z2").rgb = (210, 120, 0)
    doc.layers.get("MAINT").rgb = (15, 135, 65)
    doc.layers.get("BOUNDARY").rgb = (145, 20, 145)
    return doc, msp


def txt(msp, s, x, y, h=2.5, layer="TEXT", align=TextEntityAlignment.MIDDLE_CENTER, rot=0.0):
    t = msp.add_text(s, dxfattribs={"layer": layer, "style": "ISO_TXT", "height": h, "rotation": rot})
    t.set_placement((x, y), align=align)
    return t


def rect(msp, x0, y0, x1, y1, layer="BORDER"):
    msp.add_lwpolyline([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], dxfattribs={"layer": layer})


def draw_dim_h(msp, x1, x2, y_dim, y_ext1, y_ext2, label, layer="DIM", tick=1.8):
    """Saubere horizontale Masskette (architektonisch/maschinenbaulich mit Schraegstrich-Enden)."""
    msp.add_line((x1, y_ext1), (x1, y_dim + (2.5 if y_dim > y_ext1 else -2.5)), dxfattribs={"layer": layer})
    msp.add_line((x2, y_ext2), (x2, y_dim + (2.5 if y_dim > y_ext2 else -2.5)), dxfattribs={"layer": layer})
    msp.add_line((x1, y_dim), (x2, y_dim), dxfattribs={"layer": layer})
    for x in (x1, x2):
        msp.add_line((x - tick, y_dim - tick), (x + tick, y_dim + tick), dxfattribs={"layer": layer})
    txt(msp, label, 0.5 * (x1 + x2), y_dim + 2.4, h=2.2, layer=layer)


def draw_dim_v(msp, y1, y2, x_dim, x_ext1, x_ext2, label, layer="DIM", tick=1.8):
    msp.add_line((x_ext1, y1), (x_dim + (2.5 if x_dim > x_ext1 else -2.5), y1), dxfattribs={"layer": layer})
    msp.add_line((x_ext2, y2), (x_dim + (2.5 if x_dim > x_ext2 else -2.5), y2), dxfattribs={"layer": layer})
    msp.add_line((x_dim, y1), (x_dim, y2), dxfattribs={"layer": layer})
    for y in (y1, y2):
        msp.add_line((x_dim - tick, y - tick), (x_dim + tick, y + tick), dxfattribs={"layer": layer})
    txt(msp, label, x_dim - 2.6, 0.5 * (y1 + y2), h=2.2, layer=layer, rot=90.0)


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
    txt(msp, "Standort: Rinchnach (94269, Bayern, 565 m ue. NN)  |  Aussenaufstellung", tx0 + 3, ty0 + 42.5, h=2.2, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "2D-AUFSTELLUNGSPLAN (DRAUFSICHT)", tx0 + 3, ty0 + 33.5, h=3.1, layer="TITLE", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "Abgeleitet aus 3D-CAD-Modell | inkl. Ansicht Sued & ATEX", tx0 + 3, ty0 + 27.5, h=1.95, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "Massstab:", tx0 + 138, ty0 + 34.5, h=2.0, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "1:25 / 1:40", tx0 + 157.5, ty0 + 28.5, h=2.6, layer="TITLE")

    txt(msp, "Erstellt: Basic Engineering", tx0 + 3, ty0 + 20.5, h=2.0, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "Datum: 23.12.2026", tx0 + 3, ty0 + 15.0, h=2.1, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "Normen: ISO 5457 / 7200", tx0 + 63, ty0 + 20.5, h=2.0, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "DVGW G 491 / G 499 / G 442", tx0 + 63, ty0 + 15.0, h=2.0, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "Format: A1 (841 x 594)", tx0 + 123, ty0 + 20.5, h=2.0, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "Blatt: 1 / 1", tx0 + 123, ty0 + 15.0, h=2.1, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)

    txt(msp, "Dokument-Nr.:", tx0 + 3, ty0 + 8.5, h=1.9, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "GDRA-RIN-05-LAY-001", tx0 + 3, ty0 + 3.5, h=2.6, layer="TITLE", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "Phase: Angebotsgrundlage", tx0 + 63, ty0 + 6.0, h=2.3, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "Rev.: 0", tx0 + 150, ty0 + 6.0, h=3.0, layer="TITLE")


def draw_plan_view(msp):
    # Titel Draufsicht
    txt(msp, "DRAUFSICHT (MASSSTAB 1 : 25) - ALLE MASSE IN mm", 30, 574, h=4.0, layer="TITLE", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "Rohrmittenhoehe (CL): +800 mm ue. OKF | Modulare 2-Skid-Bauweise (2 x 2.400 mm <= 2.550 mm StVZO) | Betonfundament 14.400 x 5.900 mm", 30, 567, h=2.4, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)

    # Nordpfeil oben rechts im Planfeld
    nx, ny = 790.0, 540.0
    msp.add_circle((nx, ny), 12, dxfattribs={"layer": "BORDER"})
    msp.add_lwpolyline([(nx, ny + 12), (nx - 5, ny - 6), (nx, ny - 2), (nx + 5, ny - 6), (nx, ny + 12)], dxfattribs={"layer": "TITLE"})
    txt(msp, "N (+Y)", nx, ny + 16, h=3.0, layer="TITLE")
    txt(msp, "O (+X)", nx + 18, ny, h=2.2, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)

    # 1) Betonfundament (14.400 x 5.900 mm) + Frostschuerze gestrichelt
    rect(msp, px(-1400), py(-2950), px(13000), py(2950), "FOUND")
    rect(msp, px(-1100), py(-2650), px(12700), py(2650), "FOUND_HID")
    txt(msp, "BETONFUNDAMENT 14.400 x 5.900 mm (OKF = +/-0,000 m, Frostschuerze -1,200 m)", px(5800), py(-2820), h=2.2, layer="FOUND")

    # 2) Skid-Rahmen A (Y=-2450..-50) & B (Y=+50..+2450), X=800..10800
    for name, y0, y1 in [("SKID-MODUL A (Schiene A - Betrieb)", -2450, -50), ("SKID-MODUL B (Schiene B - Reserve)", 50, 2450)]:
        rect(msp, px(800), py(y0), px(10800), py(y1), "SKID")
        # HEB 200 Innenkanten der Randtraeger
        msp.add_line((px(800), py(y0 + 200)), (px(10800), py(y0 + 200)), dxfattribs={"layer": "GRID"})
        msp.add_line((px(800), py(y1 - 200)), (px(10800), py(y1 - 200)), dxfattribs={"layer": "GRID"})
        # 9 Quertraeger
        for xb in [800, 1750, 2750, 4150, 5100, 6050, 7450, 8950, 10600]:
            msp.add_line((px(xb), py(y0 + 200)), (px(xb), py(y1 - 200)), dxfattribs={"layer": "GRID"})
            msp.add_line((px(xb + 200), py(y0 + 200)), (px(xb + 200), py(y1 - 200)), dxfattribs={"layer": "GRID"})
        # 4 Hebeoesen markieren
        for lx in [1590, 9990]:
            for ly in [y0 + 100, y1 - 100]:
                msp.add_circle((px(lx), py(ly)), 1.6, dxfattribs={"layer": "BOUNDARY"})

    # Modul-Trennfuge Y = 0 (Strich-Punkt-Linie)
    msp.add_line((px(500), py(0)), (px(11100), py(0)), dxfattribs={"layer": "BOUNDARY"})
    txt(msp, "MODUL-TRENNFUGE (100 mm Spalt, Vor-Ort-Verschraubung) | ZENTRALER BEDIENGANG (1.900 mm frei)", px(5800), py(0) + 2.8, h=2.0, layer="MAINT")
    # Wartungsbereich Zentraler Bediengang gestrichelt gruen
    rect(msp, px(1600), py(-800), px(10100), py(800), "MAINT")

    # 3) Gas-Eingang (TI-01 -> IS-001 -> HV-001 -> Verteiler X=1200)
    def pipe_rect(x0, x1, cy, od, lyr):
        rect(msp, px(x0), py(cy - od / 2), px(x1), py(cy + od / 2), lyr)

    # Unterirdische Zuleitung TI-01 (gestrichelt bis Riser X=-1000)
    msp.add_line((px(-1500), py(0)), (px(-1000), py(0)), dxfattribs={"layer": "FOUND_HID"})
    msp.add_circle((px(-1000), py(0)), 110 * SCALE, dxfattribs={"layer": "GAS_HP"})
    pipe_rect(-1000, -550, 0, 219.1, "GAS_HP")
    # KKS IS-001 (-550..50)
    pipe_rect(-550, 50, 0, 219.1, "EQUIP")
    pipe_rect(-360, -140, 0, 315, "EQUIP")
    pipe_rect(50, 170.5, 0, 219.1, "GAS_HP")
    # HV-001 (170.5..729.5)
    pipe_rect(170.5, 729.5, 0, 320, "EQUIP")
    msp.add_line((px(170.5), py(-215)), (px(170.5), py(215)), dxfattribs={"layer": "EQUIP"})
    msp.add_line((px(729.5), py(-215)), (px(729.5), py(215)), dxfattribs={"layer": "EQUIP"})
    pipe_rect(729.5, 1200, 0, 219.1, "GAS_HP")
    # Eingangs-Verteilerbalken X=1200, Y=-1250..+1250
    rect(msp, px(1200 - 109.5), py(-1250 - 109.5), px(1200 + 109.5), py(1250 + 109.5), "GAS_HP")
    # Transport-Trennflansche am Eingangsverteiler (Y=±150)
    msp.add_line((px(1200 - 215), py(-150)), (px(1200 + 215), py(-150)), dxfattribs={"layer": "BOUNDARY"})
    msp.add_line((px(1200 - 215), py(150)), (px(1200 + 215), py(150)), dxfattribs={"layer": "BOUNDARY"})

    # 4) Beide Gasschienen A (Y=-1250) & B (Y=+1250)
    for t, sy, idx, ww_idx in [("A", -1, "1", "3"), ("B", 1, "2", "4")]:
        y = sy * 1250.0
        # Gas-Zulauf bis HV-101/201
        pipe_rect(1200 + 109.5, 1520.5, y, 219.1, "GAS_HP")
        # HV-101/201 (1520.5..2079.5)
        pipe_rect(1520.5, 2079.5, y, 320, "EQUIP")
        msp.add_line((px(1520.5), py(y - 215)), (px(1520.5), py(y + 215)), dxfattribs={"layer": "EQUIP"})
        msp.add_line((px(2079.5), py(y - 215)), (px(2079.5), py(y + 215)), dxfattribs={"layer": "EQUIP"})
        pipe_rect(2079.5, 2300, y, 219.1, "GAS_HP")
        # Patronenfilter F-101/201 (X=2300..3200, Kreis OD 406.4)
        pipe_rect(2300, 3200, y, 219.1, "EQUIP")
        msp.add_circle((px(2750), py(y)), 203.2 * SCALE, dxfattribs={"layer": "EQUIP"})
        msp.add_circle((px(2750), py(y)), 235 * SCALE, dxfattribs={"layer": "EQUIP"})
        pipe_rect(3200, 3500, y, 219.1, "GAS_HP")
        # Gasvorwaermer W-101/201 (X=3500..6700, isoliert OD 577)
        pipe_rect(3500, 3750, y, 250, "EQUIP")
        pipe_rect(3750, 6450, y, 577, "EQUIP")
        pipe_rect(6450, 6700, y, 250, "EQUIP")
        # Entgaser-Kreis oben auf Vorwaermer
        msp.add_circle((px(5100), py(y)), 110 * SCALE, dxfattribs={"layer": "SAFETY"})
        # Reduzierung & HD-Rohr bis SAV
        pipe_rect(6700, 6924, y, 219.1, "GAS_HP")
        msp.add_lwpolyline([
            (px(6924), py(y - 109.5)), (px(7076), py(y - 57)),
            (px(7076), py(y + 57)), (px(6924), py(y + 109.5)), (px(6924), py(y - 109.5))
        ], dxfattribs={"layer": "GAS_HP"})
        pipe_rect(7076, 7174, y, 114.3, "GAS_HP")
        # SAV SDV-101/201 (7174..7526)
        pipe_rect(7174, 7526, y, 265, "SAFETY")
        pipe_rect(7526, 7674, y, 114.3, "GAS_HP")
        # Monitor PCV-101M/201M (7674..8026)
        pipe_rect(7674, 8026, y, 265, "EQUIP")
        pipe_rect(8026, 8225, y, 114.3, "GAS_HP")
        # Arbeitsregler PCV-101/201 (8225..8675, erweitert DN 100/200)
        msp.add_lwpolyline([
            (px(8225), py(y - 132)), (px(8675), py(y - 215)),
            (px(8675), py(y + 215)), (px(8225), py(y + 132)), (px(8225), py(y - 132))
        ], dxfattribs={"layer": "EQUIP"})
        # Inline-Schalldaempfer S-101/201 (8675..9100)
        pipe_rect(8675, 9100, y, 324, "EQUIP")
        # ND-Strecke akustisch gedaemmt (9100..9521.5 und 9978.5..10240)
        pipe_rect(9100, 9521.5, y, 319, "GAS_LP")
        # SBV & Ausblasekamin PSV-101/201 bei X=9300
        msp.add_circle((px(9300), py(y)), 100 * SCALE, dxfattribs={"layer": "SAFETY"})
        # HV-102/202 (9521.5..9978.5)
        pipe_rect(9521.5, 9978.5, y, 310, "EQUIP")
        pipe_rect(9978.5, 10240, y, 319, "GAS_LP")
        pipe_rect(10240, 10400 - 136.5, y, 219.1, "GAS_LP")

        # --- WARMWASSER-LEITUNGEN AUSSEN AUF SKID (Y = ±2120 VL, Y = ±1840 RL) ---
        yv = sy * 2120.0
        yr = sy * 1840.0
        # WW Vorlauf 90 C (rot): X=950 -> W-SAV (5670..5830) -> X=6250 -> hinein zu Vorwaermer
        pipe_rect(950, 5670, yv, 140, "WW_VL")
        pipe_rect(5670, 5830, yv, 230, "SAFETY")  # W-SAV VL
        pipe_rect(5830, 6250, yv, 95, "WW_VL")
        rect(msp, px(6250 - 45), py(min(y + sy * 288, yv)), px(6250 + 45), py(max(y + sy * 288, yv)), "WW_VL")
        # WW Ruecklauf 70 C (blau): Vorwaermer (3950) -> raus zu Y=yr -> W-SAV RL (3370..3530) -> TCV (2605..2895) -> Header (1350)
        rect(msp, px(3950 - 45), py(min(y + sy * 288, yr)), px(3950 + 45), py(max(y + sy * 288, yr)), "WW_RL")
        pipe_rect(3530, 3950, yr, 95, "WW_RL")
        pipe_rect(3370, 3530, yr, 230, "SAFETY")  # W-SAV RL
        pipe_rect(2895, 3370, yr, 130, "WW_RL")
        pipe_rect(2605, 2895, yr, 220, "MAINT")   # TCV-301/401
        pipe_rect(1350, 2605, yr, 130, "WW_RL")

        # Ex-Klemmkasten JB-01/02 bei X=1900, Y=±2360
        rect(msp, px(1700), py(sy * 2360 - 90), px(2100), py(sy * 2360 + 90), "EQUIP")

        # ATEX Zone 1 um Ausblasekamin PSV-101/201 (R = 3000 mm -> als dezenter gestrichelter Kreis!)
        msp.add_circle((px(9300), py(y)), 1200 * SCALE, dxfattribs={"layer": "ATEX_Z1"})  # Nahbereich schematisch + Hinweis R=3m in Hoehe +3,8m

        # Tag-Beschriftungen fuer Schiene A (unten) & B (oben) sauber ausserhalb der Konturen!
        y_lbl = py(y - 600) if sy < 0 else py(y + 600)
        # Schienen-Tags direkt sauber ueber/unter Gasachse
        y_tag_in = py(y + 390) if sy < 0 else py(y - 390)
        txt(msp, f"HV-{idx}01", px(1800), y_tag_in, h=2.0, layer="TITLE")
        txt(msp, f"F-{idx}01", px(2750), y_tag_in, h=2.2, layer="TITLE")
        txt(msp, f"W-{idx}01 (910 kW)", px(5100), y_tag_in, h=2.3, layer="TITLE")
        txt(msp, f"SDV-{idx}01", px(7350), y_tag_in, h=1.9, layer="SAFETY")
        txt(msp, f"PCV-{idx}01M", px(7850), py(y + 580) if sy < 0 else py(y - 580), h=1.9, layer="TITLE")
        txt(msp, f"PCV-{idx}01", px(8450), y_tag_in, h=2.0, layer="TITLE")
        txt(msp, f"S-{idx}01", px(8900), py(y + 580) if sy < 0 else py(y - 580), h=1.9, layer="TEXT")
        txt(msp, f"PSV-{idx}01", px(9300), y_tag_in, h=1.9, layer="SAFETY")
        txt(msp, f"HV-{idx}02", px(9750), py(y + 580) if sy < 0 else py(y - 580), h=2.0, layer="TITLE")

        # Warmwasser-Tags an Aussenseite
        y_w_lbl = py(sy * 2600)
        txt(msp, f"JB-0{idx}", px(1900), y_w_lbl, h=1.9, layer="TEXT")
        txt(msp, f"TCV-{ww_idx}01", px(2750), y_w_lbl, h=2.0, layer="MAINT")
        txt(msp, f"W-SAV {ww_idx}01B", px(3450), y_w_lbl, h=2.0, layer="SAFETY")
        txt(msp, f"W-SAV {ww_idx}01A", px(5750), y_w_lbl, h=2.0, layer="SAFETY")

    # 5) WW-Querverteiler (X=950 VL, X=1350 RL) & LIEFERGRENZE GEGENFLANSCHE TI-03 / TI-04 (Y = -2550)
    rect(msp, px(950 - 70), py(-2550), px(950 + 70), py(2120), "WW_VL")
    rect(msp, px(1350 - 70), py(-2550), px(1350 + 70), py(1840), "WW_RL")
    # Hervorgehobene Gegenflansche TI-03 & TI-04 an Suedkante Y=-2550
    msp.add_line((px(950 - 130), py(-2550)), (px(950 + 130), py(-2550)), dxfattribs={"layer": "BOUNDARY"})
    msp.add_line((px(1350 - 130), py(-2550)), (px(1350 + 130), py(-2550)), dxfattribs={"layer": "BOUNDARY"})
    # Callout-Pfeil fuer Liefergrenze Warmwasser
    msp.add_lwpolyline([(px(950), py(-2550)), (px(950), py(-3350)), (px(3200), py(-3350))], dxfattribs={"layer": "BOUNDARY"})
    msp.add_line((px(1350), py(-2550)), (px(1350), py(-3350)), dxfattribs={"layer": "BOUNDARY"})
    txt(msp, "LIEFERGRENZE WW: TI-03 VL 90 C (X=950) & TI-04 RL 70 C (X=1350) | DN 100 PN 16 GEGENFLANSCH NACH W-SAV", px(3250), py(-3350), h=2.1, layer="BOUNDARY", align=TextEntityAlignment.MIDDLE_LEFT)

    # 6) Ausgangssammler (X=10400), HV-002, IS-002, TI-02
    rect(msp, px(10400 - 136.5), py(-1250 - 136.5), px(10400 + 136.5), py(1250 + 136.5), "GAS_LP")
    msp.add_line((px(10400 - 225), py(-150)), (px(10400 + 225), py(-150)), dxfattribs={"layer": "BOUNDARY"})
    msp.add_line((px(10400 - 225), py(150)), (px(10400 + 225), py(150)), dxfattribs={"layer": "BOUNDARY"})
    pipe_rect(10400 + 136.5, 10866, 0, 273.0, "GAS_LP")
    pipe_rect(10866, 11434, 0, 390, "EQUIP")
    pipe_rect(11434, 11550, 0, 273.0, "GAS_LP")
    pipe_rect(11550, 12150, 0, 273.0, "EQUIP")
    pipe_rect(11740, 11960, 0, 370, "EQUIP")
    pipe_rect(12150, 12600, 0, 273.0, "GAS_LP")
    msp.add_circle((px(12600), py(0)), 136.5 * SCALE, dxfattribs={"layer": "GAS_LP"})
    msp.add_line((px(12600), py(0)), (px(13100), py(0)), dxfattribs={"layer": "FOUND_HID"})

    # Ein-/Ausgangs-Tags
    txt(msp, "TI-01 EIN", px(-1000), py(520), h=2.2, layer="GAS_HP")
    txt(msp, "IS-001", px(-250), py(-480), h=2.1, layer="TITLE")
    txt(msp, "HV-001", px(450), py(520), h=2.2, layer="TITLE")
    txt(msp, "HV-002", px(11150), py(550), h=2.2, layer="TITLE")
    txt(msp, "IS-002", px(11850), py(-520), h=2.1, layer="TITLE")
    txt(msp, "TI-02 AUS", px(12600), py(550), h=2.2, layer="GAS_LP")

    # 7) ATEX Zone 2 Umhuellende um den Gas-Skid (gestrichelt-gepunktet orange)
    rect(msp, px(-1200), py(-2850), px(12850), py(2850), "ATEX_Z2")
    txt(msp, "ATEX EX-ZONE 2 (konzeptionell, R = 2,0 m um gasfuehrende Flansche/Armaturen)", px(10200), py(2720), h=2.0, layer="ATEX_Z2")

    # 8) BEMASSUNGEN (MASSKETTEN OBEN, UNTEN & RECHTS)
    # Obere Massketten (Gesamtlaenge Fundament & Skid-Laenge & Hauptstationen)
    draw_dim_h(msp, px(-1400), px(13000), 548, py(2950), py(2950), "14.400 (Betonfundament)")
    draw_dim_h(msp, px(800), px(10800), 535, py(2450), py(2450), "10.000 (Skid-Laenge Modul A & B)")
    draw_dim_h(msp, px(-1400), px(800), 535, py(2950), py(2450), "2.200")
    draw_dim_h(msp, px(10800), px(13000), 535, py(2450), py(2950), "2.200")

    # Rechte vertikale Massketten (Fundamentbreite, Skid-Module 2.400 + 100 + 2.400, Schienenabstand 2.500)
    draw_dim_v(msp, py(-2950), py(2950), 695, px(13000), px(13000), "5.900 (Fundament)")
    draw_dim_v(msp, py(-2450), py(2450), 678, px(10800), px(10800), "4.900 (Skid ges.)")
    draw_dim_v(msp, py(-2450), py(-50), 662, px(10800), px(10800), "2.400 (Mod. A <=2,55m)")
    draw_dim_v(msp, py(50), py(2450), 662, px(10800), px(10800), "2.400 (Mod. B <=2,55m)")
    draw_dim_v(msp, py(-1250), py(1250), 50, px(1200), px(1200), "2.500 (Schienen A-B)")


def draw_elevation_view(msp):
    """Ansicht Sued (Massstab 1:40) unten links - weist Rohrmittenhoehe CL +800 mm, OKF +/-0,000, Fundament & Abblasehoehe +3.800 mm nach!"""
    txt(msp, "ANSICHT SUED / LAENGSSCHNITT (MASSSTAB 1 : 40) - HOEHENKOTEN & ROHRMITTENHOEHE", 30, 250, h=3.2, layer="TITLE", align=TextEntityAlignment.MIDDLE_LEFT)

    # OKF-Bezugslinie (+/- 0,000 m) & Gas-Centerline (+0,800 m)
    msp.add_line((ex(-1900), ez(0)), (ex(13600), ez(0)), dxfattribs={"layer": "CENTER"})
    txt(msp, "OKF +/-0,000", ex(-1950), ez(0), h=2.0, layer="TITLE", align=TextEntityAlignment.MIDDLE_RIGHT)
    msp.add_line((ex(-1500), ez(800)), (ex(13300), ez(800)), dxfattribs={"layer": "CENTER"})
    txt(msp, "CL +0,800 m", ex(-1550), ez(800), h=2.1, layer="GAS_HP", align=TextEntityAlignment.MIDDLE_RIGHT)

    # Betonfundament (Z=-400..0) + Frostschuerzen (-1200..-400)
    rect(msp, ex(-1400), ez(-400), ex(13000), ez(0), "FOUND")
    rect(msp, ex(-1400), ez(-1200), ex(-1100), ez(-400), "FOUND")
    rect(msp, ex(12700), ez(-1200), ex(13000), ez(-400), "FOUND")
    txt(msp, "Betonfundament C30/37 (t = 400 mm, Frostschuerze -1.200 mm)", ex(5800), ez(-200), h=2.0, layer="FOUND")

    # Skid-Rahmen HEB 200 (X=800..10800, Z=0..200)
    rect(msp, ex(800), ez(0), ex(10800), ez(200), "SKID")

    # Unterirdischer Gaseingang TI-01 & Ausgang TI-02 (Z=-1200 -> Z=+800)
    rect(msp, ex(-1500), ez(-1310), ex(-890), ez(-1090), "GAS_HP")
    rect(msp, ex(-1110), ez(-1200), ex(-890), ez(910), "GAS_HP")
    rect(msp, ex(-1000), ez(690), ex(1520), ez(910), "GAS_HP")
    # KKS IS-001 & HV-001
    rect(msp, ex(-550), ez(640), ex(50), ez(960), "EQUIP")
    rect(msp, ex(170), ez(600), ex(730), ez(1000), "EQUIP")

    # Hauptkomponenten Schiene A auf CL +800 mm
    rect(msp, ex(1520), ez(600), ex(2080), ez(1000), "EQUIP")        # HV-101
    rect(msp, ex(2080), ez(690), ex(2300), ez(910), "GAS_HP")
    rect(msp, ex(2547), ez(200), ex(2953), ez(1750), "EQUIP")       # Filter F-101
    # Filter-Patronen-Ausbauhoehe gestrichelt (+900 mm -> Z=2650)
    rect(msp, ex(2580), ez(1750), ex(2920), ez(2650), "MAINT")
    txt(msp, "Filter-Ausbau (+2,65 m)", ex(2750), ez(2820), h=1.8, layer="MAINT")
    rect(msp, ex(3500), ez(511), ex(6700), ez(1089), "EQUIP")       # Vorwaermer W-101
    rect(msp, ex(4150), ez(200), ex(4350), ez(511), "SKID")         # Sattel 1
    rect(msp, ex(5850), ez(200), ex(6050), ez(511), "SKID")         # Sattel 2
    rect(msp, ex(4990), ez(1089), ex(5210), ez(1680), "SAFETY")     # Entgaser + WW-PSV
    rect(msp, ex(6700), ez(690), ex(7174), ez(910), "GAS_HP")
    rect(msp, ex(7174), ez(660), ex(7526), ez(1150), "SAFETY")      # SAV
    rect(msp, ex(7674), ez(660), ex(8026), ez(1150), "EQUIP")       # Monitor
    rect(msp, ex(8225), ez(630), ex(8675), ez(1190), "EQUIP")       # Arbeitsregler
    rect(msp, ex(8675), ez(638), ex(9100), ez(962), "EQUIP")        # Schalldaempfer
    rect(msp, ex(9100), ez(640), ex(10400), ez(960), "GAS_LP")      # ND-Rohr + HV-102
    rect(msp, ex(9521), ez(610), ex(9979), ez(990), "EQUIP")
    # SBV + Ausblasekamin bis Z=+3800 mm (mit Transport-Trennflansch Z=+2000 mm!)
    rect(msp, ex(9255), ez(960), ex(9345), ez(3800), "SAFETY")
    msp.add_line((ex(9150), ez(2000)), (ex(9450), ez(2000)), dxfattribs={"layer": "BOUNDARY"})
    txt(msp, "Transport-Flansch +2,00 m", ex(9550), ez(2000), h=1.8, layer="BOUNDARY", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "Ausblasekamin TI-05 (+3,80 m)", ex(9100), ez(3760), h=1.9, layer="SAFETY", align=TextEntityAlignment.MIDDLE_RIGHT)
    # Transport-Hoehengrenze +2.150 mm
    msp.add_line((ex(800), ez(2150)), (ex(10800), ez(2150)), dxfattribs={"layer": "MAINT"})
    txt(msp, "Max. Transporthoehe Skid (2.150 mm, ohne oberen Kamin)", ex(5800), ez(2250), h=1.8, layer="MAINT")

    # Ausgangsleitung & TI-02
    rect(msp, ex(10400), ez(664), ex(12736), ez(936), "GAS_LP")
    rect(msp, ex(10866), ez(580), ex(11434), ez(1020), "EQUIP")
    rect(msp, ex(11550), ez(620), ex(12150), ez(980), "EQUIP")
    rect(msp, ex(12464), ez(-1200), ex(12736), ez(936), "GAS_LP")
    rect(msp, ex(12464), ez(-1336), ex(13100), ez(-1064), "GAS_LP")

    # WW-Leitungen im Aufriss (rot Z=520, blau Z=380)
    rect(msp, ex(950), ez(450), ex(6250), ez(590), "WW_VL")
    rect(msp, ex(1350), ez(315), ex(3950), ez(445), "WW_RL")

    # Hoehen-Massketten rechts neben Ansicht Sued
    draw_dim_v(msp, ez(0), ez(800), ex(13550), ex(13000), ex(12600), "800 (CL)")
    draw_dim_v(msp, ez(-1200), ez(0), ex(13550), ex(13000), ex(13000), "1.200")
    draw_dim_v(msp, ez(0), ez(3800), ex(14150), ex(13000), ex(9345), "3.800 (Kamin)")

    # =========================================================================
    # HINWEIS- & LEGENDE-BOX (UNTEN MITTE-RECHTS, x = 490..645, y = 16..245)
    # =========================================================================
    # Achtung: Ansicht Sued geht bis ex(14150) = 140 + 14150/40 = 493.75 mm!
    # Also Box rechts ab x = 515..645 (links vom Schriftfeld x=651) bzw. x = 515..825 ueber Schriftfeld (y=72..245)!
    rect(msp, 515, 72, 825, 245, "BORDER")
    msp.add_line((515, 235), (825, 235), dxfattribs={"layer": "BORDER"})
    txt(msp, "AUFSTELLUNGS-, TRANSPORT-, WARTUNGS- & ATEX-HINWEISE", 670, 240, h=2.6, layer="TITLE")

    info_lines = [
        ("1. SKID- & TRANSPORTKONZEPT (StVZO-KONFORM):", "TITLE"),
        ("   - 2 vorgefertigte Skid-Module (HEB 200, S355J2+N, feuerverzinkt + C4):", "TEXT"),
        ("     Modul A: 10.000 x 2.400 x 2.150 mm | Transportmasse trocken: 8.559 kg", "TEXT"),
        ("     Modul B: 10.000 x 2.400 x 2.150 mm | Transportmasse trocken: 8.468 kg", "TEXT"),
        ("   - Modulbreite 2,40 m <= 2,55 m: Standard-LKW-Transport ohne Sondergenehmigung!", "MAINT"),
        ("   - Loselieferung: Sammler-/Erduebergangs-Spools & obere Kaminschuesse (2.265 kg)", "TEXT"),
        ("2. FUNDAMENT & STANDORTLASTEN RINCHNACH (565 m ue. NN):", "TITLE"),
        ("   - Flaches Betonfundament C30/37: 14,40 x 5,90 x 0,40 m, Frostschuerze -1,20 m", "TEXT"),
        ("   - Betriebsgewicht gesamt: 19.992 kg (196,1 kN) | Hydrotest: 21.452 kg (210,4 kN)", "TEXT"),
        ("   - Schneelast Zone 3: s_k = 2,81 kN/m2 | Wind Zone 1: q_p = 0,65 kN/m2", "TEXT"),
        ("   - Char. Bodenpressung: 17,3 kN/m2 << 150 kN/m2 | 16 x Schwerlastanker M20 A4", "TEXT"),
        ("3. LIEFERGRENZEN (BATTERY LIMITS) & SCHNITTSTELLEN:", "TITLE"),
        ("   - Gas Ein (TI-01): BW DN 200 PN 100 (-1,20 m) | Gas Aus (TI-02): BW DN 250 PN 40", "TEXT"),
        ("   - Warmwasser (TI-03 VL 90 C / TI-04 RL 70 C): DN 100 PN 16 GEGENFLANSCH nach W-SAV", "BOUNDARY"),
        ("   - EMSR (TI-07): Ex-Klemmkaesten JB-01/02 am Skid-Rand | Erdung (TI-08): 4x M12", "TEXT"),
        ("4. WARTUNG & ATEX-ZONEN (DVGW G 491 / G 442 / TRGS 720):", "TITLE"),
        ("   - Freier zentraler Bediengang 1.900 mm; Filterpatrone vertikal (+0,9 m) ziehbar", "TEXT"),
        ("   - Ex-Zone 1: R = 3,0 m um Ausblasekamine (+3,8 m) & R = 1,0 m an Kondensatablass", "ATEX_Z1"),
        ("   - Ex-Zone 2: R = 2,0 m um gasfuehrende Flansche/Armaturen (gesamter Skid-Umgriff)", "ATEX_Z2"),
    ]
    for i, (line, lyr) in enumerate(info_lines):
        txt(msp, line, 520, 229 - i * 8.4, h=2.0, layer=lyr, align=TextEntityAlignment.MIDDLE_LEFT)


def build_draufsicht():
    doc, msp = setup_doc()
    draw_frame_and_titleblock(msp)
    draw_plan_view(msp)
    draw_elevation_view(msp)
    out_dxf = ROOT / "05_zeichnungen_2d" / "draufsicht.dxf"
    doc.saveas(out_dxf)
    print(f"[OK] DXF erstellt: {out_dxf}")
    return out_dxf


if __name__ == "__main__":
    build_draufsicht()
