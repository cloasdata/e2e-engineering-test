"""
Erzeugt das SolidCraft-Kommandoskript (JSON) fuer die 3D-Konstruktion
der Gasdruckregelanlage (GDRA) Rinchnach 2 x 100 %.

Alle Koordinaten und Hauptabmessungen entsprechen 1:1 dem Single-Source-of-Truth
aus 01_auslegung/rahmendaten.md und 03_komponenten/komponentenrecherche.md:
- Betonfundament: 12.000 x 6.500 x 400 mm (X = 0..12000, Y = 0..6500, Z = -400..0)
- Centerline (Rohrmittenhoehe): Z = +800 mm ueber OKF
- Schiene A (Betrieb): Y = 1.850 mm | Schiene B (Reserve): Y = 4.650 mm
- Hauptein-/-ausgang: Y = 3.250 mm, unterirdisch Z = -1.200 mm
"""

import json
import os

cmds = []
body_groups = {
    "concrete": [],
    "pipe_hd": [],
    "pipe_md": [],
    "pipe_vent": [],
    "flange": [],
    "valve_body": [],
    "valve_wheel": [],
    "filter": [],
    "preheater_cladding": [],
    "preheater_accent": [],
    "ssv": [],
    "pcv": [],
    "psv": [],
    "kks": [],
    "kks_ring": [],
    "steel_support": [],
    "cabinet": [],
    "instrument": [],
}

_counter = {}
def unique_name(prefix):
    _counter[prefix] = _counter.get(prefix, 0) + 1
    return f"{prefix}_{_counter[prefix]}" if _counter[prefix] > 1 else prefix

def add_box(name, group, corner, length, width, height):
    bname = unique_name(name)
    cmds.append({
        "command": "solid.box",
        "params": {
            "body_name": bname,
            "corner": [round(v, 2) for v in corner],
            "length": round(length, 2),
            "width": round(width, 2),
            "height": round(height, 2),
            "operation": "new",
        }
    })
    body_groups[group].append(bname)
    return bname

def add_cyl(name, group, base, diameter, height, axis="Z"):
    if height <= 0.1:
        return None
    bname = unique_name(name)
    cmds.append({
        "command": "solid.cylinder",
        "params": {
            "body_name": bname,
            "base": [round(v, 2) for v in base],
            "diameter": round(diameter, 2),
            "height": round(height, 2),
            "axis": axis,
            "operation": "new",
        }
    })
    body_groups[group].append(bname)
    return bname

def add_cone(name, group, base, d_bottom, d_top, height, axis="X"):
    bname = unique_name(name)
    cmds.append({
        "command": "solid.cone",
        "params": {
            "body_name": bname,
            "base": [round(v, 2) for v in base],
            "diameter": round(d_bottom, 2),
            "top_diameter": round(d_top, 2),
            "height": round(height, 2),
            "axis": axis,
            "operation": "new",
        }
    })
    body_groups[group].append(bname)
    return bname

def add_sphere(name, group, center, diameter):
    bname = unique_name(name)
    cmds.append({
        "command": "solid.sphere",
        "params": {
            "body_name": bname,
            "center": [round(v, 2) for v in center],
            "diameter": round(diameter, 2),
            "operation": "new",
        }
    })
    body_groups[group].append(bname)
    return bname

# Konstanten (mm)
Z_CL = 800.0
Z_UG = -1200.0
Y_MID = 3250.0
Y_A = 1850.0
Y_B = 4650.0

D_DN200 = 219.1
D_DN250 = 273.0
D_DN150 = 168.3
D_DN80 = 88.9
D_DN50 = 60.3

FL_DN200_D = 420.0
FL_DN200_T = 56.0
FL_DN250_D = 445.0
FL_DN250_T = 48.0
FL_DN150_D = 355.0
FL_DN150_T = 48.0

def add_pipe_support(tag, x, y, pipe_d):
    """Stahl-Rohrstuetze von OKF (Z=0) bis Unterkante Rohr."""
    h_col = Z_CL - pipe_d / 2.0
    # Fussplatte auf Fundament
    add_box(f"{tag}_Base", "steel_support", [x - 160, y - 160, 0], 320, 320, 25)
    # Stuetzrohr
    add_cyl(f"{tag}_Post", "steel_support", [x, y, 25], 114.3, h_col - 55, "Z")
    # Sattelplatte
    add_box(f"{tag}_Saddle", "steel_support", [x - 120, y - pipe_d*0.42, h_col - 30], 240, pipe_d*0.84, 30)

def add_ball_valve(tag, x_start, length, y, fl_d, fl_t, body_d):
    """Kugelhahn mit Flanschen, Koerper, Schneckengetriebe und Handrad."""
    # Ein- und Auslassflansch
    add_cyl(f"{tag}_Fl1", "flange", [x_start, y, Z_CL], fl_d, fl_t, "X")
    add_cyl(f"{tag}_Fl2", "flange", [x_start + length - fl_t, y, Z_CL], fl_d, fl_t, "X")
    # Ventilkoerper
    add_cyl(f"{tag}_Body", "valve_body", [x_start + fl_t, y, Z_CL], body_d, length - 2*fl_t, "X")
    # Hals & Schneckengetriebe
    xm = x_start + length / 2.0
    add_cyl(f"{tag}_Stem", "valve_body", [xm, y, Z_CL + body_d/2.0], 110, 180, "Z")
    add_box(f"{tag}_Gear", "valve_body", [xm - 110, y - 110, Z_CL + body_d/2.0 + 180], 220, 220, 150)
    # Handrad-Welle & Handrad (seitlich bedienbar Richtung -Y oder +Y)
    wy_dir = -1.0 if y <= Y_MID else 1.0
    wheel_y = y + wy_dir * 230
    add_cyl(f"{tag}_Shaft", "steel_support", [xm, min(y, wheel_y), Z_CL + body_d/2.0 + 255], 36, 230, "Y")
    add_cyl(f"{tag}_Wheel", "valve_wheel", [xm, wheel_y - 20, Z_CL + body_d/2.0 + 255], 380, 40, "Y")

def add_flange_pair(tag, x, y, fl_d, fl_t):
    add_cyl(f"{tag}_Fl", "flange", [x - fl_t/2.0, y, Z_CL], fl_d, fl_t, "X")

# ===========================================================================
# 1. FUNDAMENT & SCHALTSCHRANK
# ===========================================================================
add_box("Fundament_Beton", "concrete", [0, 0, -400], 12000, 6500, 400)
# Fundament-Sockelstreifen / Ablaufkante (optisches Detail)
add_box("Fundament_Kante_S", "steel_support", [0, -25, -40], 12000, 25, 40)
add_box("Fundament_Kante_N", "steel_support", [0, 6500, -40], 12000, 25, 40)

# ATEX-Feld-Schaltschrank / Messwarte am Nordrand des Fundaments
add_box("Schaltschrank_Sockel", "steel_support", [5350, 5680, 0], 1300, 520, 150)
add_box("Schaltschrank_ATEX", "cabinet", [5400, 5700, 150], 1200, 480, 1650)
add_box("Schaltschrank_Dach", "steel_support", [5360, 5640, 1800], 1280, 600, 50)

# ===========================================================================
# 2. EINGANG UNTERIRDISCH + KKS IJ-101 + XV-101 + SAMMLER H-101
# ===========================================================================
# Unterirdische Eingangspipeline (West -> X=600)
add_cyl("Pipe_In_UG", "pipe_hd", [-800, Y_MID, Z_UG], D_DN200, 1400, "X")
add_sphere("Elbow_In_UG", "pipe_hd", [600, Y_MID, Z_UG], D_DN200)
# Senkrechter Erduebergang bis Z = -200
add_cyl("Pipe_In_Riser_Low", "pipe_hd", [600, Y_MID, Z_UG], D_DN200, 1000, "Z")
# KKS Monoblock-Isolierstueck IJ-101 (Z = -200..+600, L=800 mm)
add_cyl("IJ_101_Body", "kks", [600, Y_MID, -200], 310, 800, "Z")
add_cyl("IJ_101_Ring", "kks_ring", [600, Y_MID, 160], 330, 80, "Z")
# Oberer Teil Steigleitung & 90-deg Bogen auf Centerline Z=800
add_cyl("Pipe_In_Riser_Top", "pipe_hd", [600, Y_MID, 600], D_DN200, 200, "Z")
add_sphere("Elbow_In_Top", "pipe_hd", [600, Y_MID, Z_CL], D_DN200)
# Horizontal bis XV-101
add_cyl("Pipe_In_Horiz", "pipe_hd", [600, Y_MID, Z_CL], D_DN200, 200, "X")

# Eingangsmesstechnik PT-101 / TT-101
add_cyl("PT_101_Stem", "instrument", [720, Y_MID, Z_CL + D_DN200/2.0], 28, 220, "Z")
add_cyl("PT_101_Head", "instrument", [720, Y_MID, Z_CL + D_DN200/2.0 + 220], 95, 130, "Z")

# Eingangs-Hauptkugelhahn XV-101 (X = 800..1460)
add_ball_valve("XV_101", 800, 660, Y_MID, FL_DN200_D, FL_DN200_T, 360)
add_pipe_support("Sup_In", 1550, Y_MID, D_DN200)
add_cyl("Pipe_XV101_H101", "pipe_hd", [1460, Y_MID, Z_CL], D_DN200, 190, "X")

# Eingangssammler H-101 (X = 1650, Y = 1850..4650, DN 200)
add_cyl("H_101_Header", "pipe_hd", [1650, Y_A, Z_CL], D_DN200, Y_B - Y_A, "Y")
add_sphere("H_101_Cap_A", "pipe_hd", [1650, Y_A, Z_CL], D_DN200)
add_sphere("H_101_Cap_B", "pipe_hd", [1650, Y_B, Z_CL], D_DN200)
add_pipe_support("Sup_H101_A", 1650, Y_A + 400, D_DN200)
add_pipe_support("Sup_H101_B", 1650, Y_B - 400, D_DN200)

# ===========================================================================
# 3. ZWEI PARALLELE 100 %-SCHIENEN (A: Y=1850, B: Y=4650)
# ===========================================================================
for suf, y in [("A", Y_A), ("B", Y_B)]:
    # Sammler -> XV-102
    add_cyl(f"Pipe_H101_XV102_{suf}", "pipe_hd", [1650, y, Z_CL], D_DN200, 350, "X")
    add_ball_valve(f"XV_102{suf}", 2000, 660, y, FL_DN200_D, FL_DN200_T, 360)
    add_cyl(f"Pipe_XV102_F101_{suf}", "pipe_hd", [2660, y, Z_CL], D_DN200, 240, "X")

    # Patronenfilter F-101 (X = 2900..4000, Mitte X = 3450)
    xf = 3450.0
    add_cyl(f"F_101{suf}_Fl1", "flange", [2900, y, Z_CL], FL_DN200_D, FL_DN200_T, "X")
    add_cyl(f"F_101{suf}_Noz1", "filter", [2900 + FL_DN200_T, y, Z_CL], D_DN200, 550 - FL_DN200_T, "X")
    add_cyl(f"F_101{suf}_Vessel", "filter", [xf, y, 280], 508, 1460, "Z")
    add_cyl(f"F_101{suf}_Closure", "flange", [xf, y, 1740], 580, 110, "Z")
    add_cyl(f"F_101{suf}_Noz2", "filter", [xf, y, Z_CL], D_DN200, 550 - FL_DN200_T, "X")
    add_cyl(f"F_101{suf}_Fl2", "flange", [4000 - FL_DN200_T, y, Z_CL], FL_DN200_D, FL_DN200_T, "X")
    # Filter-Standfuss / Zarge auf Fundament
    add_cyl(f"F_101{suf}_Skirt", "steel_support", [xf, y, 0], 460, 280, "Z")
    add_cyl(f"F_101{suf}_BasePl", "steel_support", [xf, y, 0], 620, 30, "Z")
    # Differenzdruckmanometer PDI-101 seitlich/oben am Filter
    add_cyl(f"PDI_101{suf}_Gauge", "instrument", [xf, y - 310, 1450], 110, 50, "Y")

    # Leitung Filter -> Vorwaermer (X = 4000..4400) + HD-Entspannung XV-106 bei X = 4200
    add_cyl(f"Pipe_F101_E101_{suf}", "pipe_hd", [4000, y, Z_CL], D_DN200, 400, "X")
    add_cyl(f"Vent_HD_Stack_{suf}", "pipe_vent", [4200, y, Z_CL], D_DN50, 2400, "Z")
    add_cyl(f"XV_106{suf}_Body", "valve_body", [4200, y, Z_CL + 320], 130, 180, "Z")
    add_cone(f"Vent_HD_Cap_{suf}", "pipe_vent", [4200, y, 3240], 140, 20, 60, "Z")

    # Indirekter Gasvorwaermer E-101 (X = 4400..7000, 1.000 kW)
    add_cyl(f"E_101{suf}_Fl1", "flange", [4400, y, Z_CL], FL_DN200_D, FL_DN200_T, "X")
    add_cyl(f"E_101{suf}_Noz1", "pipe_hd", [4400 + FL_DN200_T, y, Z_CL], D_DN200, 200 - FL_DN200_T, "X")
    # Isolierter Waermetauscher-Mantel (Ø 780 mm, L = 2200 mm, X = 4600..6800)
    add_cyl(f"E_101{suf}_Shell", "preheater_cladding", [4600, y, Z_CL], 780, 2200, "X")
    add_cyl(f"E_101{suf}_EndL", "preheater_accent", [4560, y, Z_CL], 810, 40, "X")
    add_cyl(f"E_101{suf}_EndR", "preheater_accent", [6800, y, Z_CL], 810, 40, "X")
    add_cyl(f"E_101{suf}_Noz2", "pipe_hd", [6840, y, Z_CL], D_DN200, 160 - FL_DN200_T, "X")
    add_cyl(f"E_101{suf}_Fl2", "flange", [7000 - FL_DN200_T, y, Z_CL], FL_DN200_D, FL_DN200_T, "X")
    # Ausdehnungsdom oben auf Vorwaermer (Wasser-Glykol-Bad)
    add_cyl(f"E_101{suf}_DomeLeg1", "preheater_accent", [5250, y, Z_CL + 350], 140, 220, "Z")
    add_cyl(f"E_101{suf}_DomeLeg2", "preheater_accent", [6150, y, Z_CL + 350], 140, 220, "Z")
    add_cyl(f"E_101{suf}_Dome", "preheater_cladding", [5050, y, Z_CL + 720], 420, 1300, "X")
    # Brenner- / Heizmodul seitlich aussen (Schiene A -> -Y, Schiene B -> +Y)
    b_y = (y - 390 - 480) if suf == "A" else (y + 390)
    add_box(f"E_101{suf}_BurnerBox", "preheater_accent", [5100, b_y, 180], 1100, 480, 820)
    # Abgaskamin des indirekten Gasbrenners (ueber Kopfhöhe Z = 3400 mm)
    chim_y = (y - 630) if suf == "A" else (y + 630)
    add_cyl(f"E_101{suf}_Chimney", "steel_support", [5650, chim_y, 1000], 200, 2400, "Z")
    # 2 schwere Sattelfuesse auf Fundament
    add_box(f"E_101{suf}_Saddle1", "steel_support", [4950, y - 340, 0], 260, 680, Z_CL - 340)
    add_box(f"E_101{suf}_Saddle2", "steel_support", [6190, y - 340, 0], 260, 680, Z_CL - 340)

    # Leitung Vorwaermer -> SAV (X = 7000..7400) + TT-102
    add_cyl(f"Pipe_E101_SSV_{suf}", "pipe_hd", [7000, y, Z_CL], D_DN200, 400, "X")
    add_cyl(f"TT_102{suf}_Head", "instrument", [7200, y, Z_CL + D_DN200/2.0], 80, 260, "Z")

    # Sicherheitsabsperrventil SAV SSV-101 (Honeywell HON 711, X = 7400..8000)
    add_cyl(f"SSV_101{suf}_Fl1", "flange", [7400, y, Z_CL], FL_DN200_D, FL_DN200_T, "X")
    add_cyl(f"SSV_101{suf}_Body", "ssv", [7400 + FL_DN200_T, y, Z_CL], 390, 600 - 2*FL_DN200_T, "X")
    add_cyl(f"SSV_101{suf}_Fl2", "flange", [8000 - FL_DN200_T, y, Z_CL], FL_DN200_D, FL_DN200_T, "X")
    add_box(f"SSV_101{suf}_Actuator", "ssv", [7560, y - 140, Z_CL + 195], 280, 280, 320)

    # Konzentrische Reduzierung DN 200 -> DN 150 (X = 8000..8200)
    add_cone(f"Red_200_150_{suf}", "pipe_hd", [8000, y, Z_CL], D_DN200, D_DN150, 200, "X")

    # Gasdruckregelgeraet PCV-101 (Honeywell HON 512 DN 150, X = 8200..8700)
    add_cyl(f"PCV_101{suf}_Fl1", "flange", [8200, y, Z_CL], FL_DN150_D, FL_DN150_T, "X")
    add_cyl(f"PCV_101{suf}_Body", "pcv", [8200 + FL_DN150_T, y, Z_CL], 320, 500 - 2*FL_DN150_T, "X")
    add_cyl(f"PCV_101{suf}_Fl2", "flange", [8700 - FL_DN150_T, y, Z_CL], FL_DN150_D, FL_DN150_T, "X")
    # Membranantrieb & Pilot HON 650
    add_cyl(f"PCV_101{suf}_Neck", "pcv", [8450, y, Z_CL + 160], 110, 140, "Z")
    add_cyl(f"PCV_101{suf}_Dome", "pcv", [8450, y, Z_CL + 300], 340, 160, "Z")
    add_box(f"PCV_101{suf}_Pilot", "instrument", [8350, y - 240, Z_CL + 220], 200, 140, 180)
    add_pipe_support(f"Sup_Reg_{suf}", 8450, y, 320)

    # Diffusor / Erweiterung DN 150 -> DN 250 (X = 8700..9000)
    add_cone(f"Exp_150_250_{suf}", "pipe_md", [8700, y, Z_CL], D_DN150, D_DN250, 300, "X")

    # MD-Rohrleitung nach Diffusor (X = 9000..9550, DN 250)
    add_cyl(f"Pipe_Diff_XV103_{suf}", "pipe_md", [9000, y, Z_CL], D_DN250, 550, "X")

    # Sicherheitsabblaseventil SBV PSV-101 (X = 9250, DN 50/80, Ausblaseleitung bis Z = 3200)
    add_cyl(f"PSV_101{suf}_Inlet", "pipe_md", [9250, y, Z_CL + D_DN250/2.0], D_DN50, 180, "Z")
    add_cyl(f"PSV_101{suf}_Body", "psv", [9250, y, Z_CL + D_DN250/2.0 + 180], 180, 360, "Z")
    add_cyl(f"PSV_101{suf}_OutH", "pipe_vent", [9250, y, Z_CL + D_DN250/2.0 + 260], D_DN80, 220, "X")
    add_sphere(f"PSV_101{suf}_Elb", "pipe_vent", [9470, y, Z_CL + D_DN250/2.0 + 260], D_DN80)
    add_cyl(f"PSV_101{suf}_Stack", "pipe_vent", [9470, y, Z_CL + D_DN250/2.0 + 260], D_DN80, 3200 - (Z_CL + D_DN250/2.0 + 260), "Z")
    add_cone(f"PSV_101{suf}_Cap", "pipe_vent", [9470, y, 3240], 180, 20, 70, "Z")

    # Ausgangs-Schienenkugelhahn XV-103 (DN 250 Class 300, X = 9550..10118)
    add_ball_valve(f"XV_103{suf}", 9550, 568, y, FL_DN250_D, FL_DN250_T, 390)
    add_cyl(f"Pipe_XV103_H102_{suf}", "pipe_md", [10118, y, Z_CL], D_DN250, 332, "X")

# ===========================================================================
# 4. AUSGANGSSAMMLER H-102 + XV-104 + KKS IJ-102 + AUSGANG UNTERIRDISCH
# ===========================================================================
add_cyl("H_102_Header", "pipe_md", [10450, Y_A, Z_CL], D_DN250, Y_B - Y_A, "Y")
add_sphere("H_102_Cap_A", "pipe_md", [10450, Y_A, Z_CL], D_DN250)
add_sphere("H_102_Cap_B", "pipe_md", [10450, Y_B, Z_CL], D_DN250)
add_pipe_support("Sup_H102_A", 10450, Y_A + 400, D_DN250)
add_pipe_support("Sup_H102_B", 10450, Y_B - 400, D_DN250)

add_cyl("Pipe_H102_XV104", "pipe_md", [10450, Y_MID, Z_CL], D_DN250, 200, "X")
add_ball_valve("XV_104", 10650, 568, Y_MID, FL_DN250_D, FL_DN250_T, 390)
add_cyl("Pipe_XV104_Out", "pipe_md", [11218, Y_MID, Z_CL], D_DN250, 282, "X")

# Ausgangsmesstechnik PT-102 / TT-103
add_cyl("PT_102_Stem", "instrument", [11350, Y_MID, Z_CL + D_DN250/2.0], 28, 220, "Z")
add_cyl("PT_102_Head", "instrument", [11350, Y_MID, Z_CL + D_DN250/2.0 + 220], 95, 130, "Z")

# 90-deg Bogen nach unten + KKS IJ-102 + unterirdischer Ausgang
add_sphere("Elbow_Out_Top", "pipe_md", [11500, Y_MID, Z_CL], D_DN250)
add_cyl("Pipe_Out_Drop_Top", "pipe_md", [11500, Y_MID, 600], D_DN250, 200, "Z")
add_cyl("IJ_102_Body", "kks", [11500, Y_MID, -200], 365, 800, "Z")
add_cyl("IJ_102_Ring", "kks_ring", [11500, Y_MID, 160], 385, 80, "Z")
add_cyl("Pipe_Out_Drop_Low", "pipe_md", [11500, Y_MID, Z_UG], D_DN250, 1000, "Z")
add_sphere("Elbow_Out_UG", "pipe_md", [11500, Y_MID, Z_UG], D_DN250)
add_cyl("Pipe_Out_UG", "pipe_md", [11500, Y_MID, Z_UG], D_DN250, 1300, "X")

# ===========================================================================
# 5. MATERIALIEN & PBR-FARBEN ZUWEISEN (Industriestandard)
# ===========================================================================
PALETTE = {
    "concrete":           ("#b5b8bc", {"metallic": 0.0,  "roughness": 0.90, "dielectric_ior": 1.5}),
    "pipe_hd":            ("#e2b714", {"metallic": 0.25, "roughness": 0.42, "dielectric_ior": 1.5}),  # RAL 1021 Gas-Gelb (HD)
    "pipe_md":            ("#f0c829", {"metallic": 0.25, "roughness": 0.42, "dielectric_ior": 1.5}),  # Gas-Gelb hell (MD)
    "pipe_vent":          ("#6b7280", {"metallic": 0.65, "roughness": 0.38, "dielectric_ior": 1.5}),  # Verzinkter Stahl
    "flange":             ("#374151", {"metallic": 0.75, "roughness": 0.40, "dielectric_ior": 1.5}),  # Dunkelstahl Flansch
    "valve_body":         ("#1f4e79", {"metallic": 0.35, "roughness": 0.38, "dielectric_ior": 1.5}),  # Industrie-Blau Armaturen
    "valve_wheel":        ("#111827", {"metallic": 0.20, "roughness": 0.50, "dielectric_ior": 1.5}),  # Handrad Anthrazit
    "filter":             ("#0f5c8a", {"metallic": 0.30, "roughness": 0.35, "dielectric_ior": 1.5}),  # Filter-Blau
    "preheater_cladding": ("#d1d5db", {"metallic": 0.80, "roughness": 0.28, "dielectric_ior": 1.5}),  # Alu-Blechmantel Isolierung
    "preheater_accent":   ("#334155", {"metallic": 0.45, "roughness": 0.45, "dielectric_ior": 1.5}),  # Brenner / Endringe
    "ssv":                ("#b91c1c", {"metallic": 0.25, "roughness": 0.38, "dielectric_ior": 1.5}),  # Signalrot SAV
    "pcv":                ("#1d4ed8", {"metallic": 0.30, "roughness": 0.36, "dielectric_ior": 1.5}),  # Regler-Blau HON 512
    "psv":                ("#d97706", {"metallic": 0.35, "roughness": 0.38, "dielectric_ior": 1.5}),  # Sicherheits-Orange SBV
    "kks":                ("#1e3a5f", {"metallic": 0.15, "roughness": 0.55, "dielectric_ior": 1.5}),  # PUR-Beschichtung KKS
    "kks_ring":           ("#dc2626", {"metallic": 0.10, "roughness": 0.45, "dielectric_ior": 1.5}),  # Isolierring
    "steel_support":      ("#4b5563", {"metallic": 0.65, "roughness": 0.45, "dielectric_ior": 1.5}),  # Stahlbau verzinkt/grau
    "cabinet":            ("#cbd5e1", {"metallic": 0.70, "roughness": 0.30, "dielectric_ior": 1.5}),  # Edelstahl Schaltschrank
    "instrument":         ("#0284c7", {"metallic": 0.30, "roughness": 0.35, "dielectric_ior": 1.5}),  # E+H Instrumentenblau
}

for grp, bodies in body_groups.items():
    if bodies:
        color, pbr = PALETTE[grp]
        cmds.append({
            "command": "appearance.assign",
            "params": {
                "bodies": bodies,
                "color": color,
                "opacity": 1.0,
                "pbr": pbr,
            }
        })

os.makedirs("04_cad_3d", exist_ok=True)
script_path = "04_cad_3d/gdra_solidcraft_script.json"
with open(script_path, "w", encoding="utf-8") as f:
    json.dump({"commands": cmds}, f, indent=2)

total_bodies = sum(len(v) for v in body_groups.values())
print(f"Wrote {script_path}: {len(cmds)} commands, {total_bodies} named bodies.")
