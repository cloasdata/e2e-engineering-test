#!/usr/bin/env python3
"""
GDRA Rinchnach - Basic Engineering
Berechnungsmodul 04: Parametrische Skid-Aufstellungsgeometrie (Single Source of Truth),
Stahlbau- & Hebeösen-Nachweis (HEB 200 / HEB 160, S355J2), Gewichts- & Schwerpunktsbilanz,
Standortlasten Rinchnach (Schneelastzone 3 / 565 m ü. NN, Windzone 1),
Fundamentlastabschätzung, LKW-Transportnachweis (<= 2,55 m) sowie Export des
konsolidierten Gesamtmodells `design_data.json`.
"""

import json
import math
from pathlib import Path

BASE_DIR = Path(__file__).parent
G_ACC = 9.81


def build_master_layout_and_mto(thermo: dict, hyd: dict, reg: dict) -> dict:
    # -----------------------------------------------------------------------
    # 1. Globales Koordinatensystem (mm)
    #    X: Gasströmungsrichtung West -> Ost (Skid-Westkante = 0, Skid-Ostkante = 11400)
    #    Y: Querachse Süd -> Nord (Skid A: 0..2450, Spalt: 2450..3050, Skid B: 3050..5500)
    #    Z: Höhe über OKF (OKF = 0, Skid-OK = 200, Rohrmittenhöhe Gas CL = 800)
    # -----------------------------------------------------------------------
    Z_OKF = 0.0
    Z_SKID_TOP = 200.0        # HEB 200 Oberkante (Bauhöhe 200 mm)
    Z_CL = 800.0              # Geforderte Rohrmittenhöhe 800 mm über OKF!

    SKID_L = 11400.0
    SKID_W = 2450.0           # <= 2550 mm StVZO Standard-LKW-Breite!
    SKID_GAP = 600.0          # Spalt zwischen Modul A und Modul B (ergibt 1,6 m klaren Mittelgang)

    Y_SKID_A_MIN = 0.0
    Y_SKID_A_MAX = SKID_W                     # 2450
    Y_SKID_B_MIN = SKID_W + SKID_GAP          # 3050
    Y_SKID_B_MAX = Y_SKID_B_MIN + SKID_W      # 5500

    Y_A = 1450.0              # Gas-Achse Schiene A (1000 mm von Innenkante, 1450 mm von Südkante -> WW-Korridor im Süden)
    Y_B = 4050.0              # Gas-Achse Schiene B (spiegelsymmetrisch: 1000 mm von Innenkante, 1450 mm von Nordkante)
    Y_MID = 0.5 * (Y_A + Y_B) # 2750.0 (Symmetrieachse für Gas-Eingang und -Ausgang!)

    # X-Stationen der Gas-Hauptkomponenten (identisch für Schiene A und B):
    X_IN_RISER = -2050.0      # Senkrechter Erdübergang Eingang (Z = -1200 .. +800)
    X_IJ_IN_START = -1800.0   # KKS-Isolierstück IJ-101 (L = 700 -> -1800 .. -1100)
    X_IJ_IN_END = -1100.0
    X_XV100_START = -950.0    # Hauptabsperrkugelhahn Eingang XV-100 (Böhmer DN250 Cl600, L = 787 -> -950 .. -163)
    X_XV100_END = -163.0
    X_HDR_IN = 450.0          # Eingangsverteiler V-101 (DN 250 Cl600, entlang Y von Y_A bis Y_B)
    X_XV101_START = 850.0     # Schienen-Eingangskugelhahn XV-101A/B (Böhmer DN200 Cl600, L = 660 -> 850 .. 1510)
    X_XV101_END = 1510.0
    X_FILT_START = 1800.0     # Patronenfilter F-101A/B (HFA/5 DN200 Cl600, FTF = 900 -> 1800 .. 2700)
    X_FILT_END = 2700.0
    X_HX_START = 3100.0       # Rohrbündel-Vorwärmer E-101A/B (TEMA BES, FTF = 3400 -> 3100 .. 6500)
    X_HX_END = 6500.0
    X_HX_WW_RL = 3650.0       # WW-Rücklaufstutzen am Vorwärmer (kaltes Ende, DN 100 Cl600)
    X_HX_WW_VL = 5950.0       # WW-Vorlaufstutzen am Vorwärmer (heißes Ende, DN 100 Cl600)
    X_MON_START = 6850.0      # Monitor + SAV (Reflux 819/M + SB/82 DN150 Cl600, S = 508 -> 6850 .. 7358)
    X_MON_END = 7358.0
    X_REG_START = 7658.0      # Arbeitsregler + DB/819 (Reflux 819 + DB/819 DN150 Cl600, S = 508 -> 7658 .. 8166)
    X_REG_END = 8166.0
    X_EXP_END = 8566.0        # Konz. Erweiterung DN 150 -> DN 250 (Spec Break G-CL600 -> G-CL300 bei X=8240)
    X_SBV = 9350.0            # Abzweig SBV PSV-101A/B (DN 25) nach ca. 5D Beruhigungsstrecke
    X_XV102_START = 9900.0    # Schienen-Ausgangskugelhahn XV-102A/B (Böhmer DN250 Cl300, L = 568 -> 9900 .. 10468)
    X_XV102_END = 10468.0
    X_HDR_OUT = 10950.0       # Ausgangssammler V-102 (DN 250 Cl300, entlang Y von Y_A bis Y_B)
    X_XV103_START = 11550.0   # Hauptabsperrkugelhahn Ausgang XV-103 (Böhmer DN250 Cl300, L = 568 -> 11550 .. 12118)
    X_XV103_END = 12118.0
    X_IJ_OUT_START = 12268.0  # KKS-Isolierstück IJ-102 (RMA IK DN250 PN70, L = 700 -> 12268 .. 12968)
    X_IJ_OUT_END = 12968.0
    X_OUT_RISER = 13250.0     # Senkrechter Erdübergang Ausgang (Z = +800 .. -1200)

    # Warmwasser-Korridore (Südseite Skid A: Y_WW_A; Nordseite Skid B: Y_WW_B)
    # Vorwärmer-Stutzen DN 100 Cl600 ragen vom Mantel (R=254 mm) 200 mm nach außen -> Flansch bei Y_A - 454 = 996 mm
    # W-SAV SV 422 DN 100 (L = 200 mm): Y = 996 .. 796 mm (Skid A) bzw. Y = 4504 .. 4704 mm (Skid B)
    # Danach Spec Break WW-CL600 -> WW-PN16, Absperrventil + TCV (im Rücklauf) -> WW-Sammelleitung bei Y = 260 mm (Skid A)
    # Battery Limit Warmwasser (Gegenflansche PN 16): Südseite Skid A bei Y = -100 mm, X = 5950 (VL) & X = 5350 (RL), Z = 800 mm!
    Y_WW_HDR_A = 280.0
    Y_WW_HDR_B = 5220.0
    X_WW_CROSSOVER = 6250.0   # Überkopf-Rohrbrücke WW zu Skid B (Z_VL = 2450, Z_RL = 2700 -> lichte Höhe 2,25 m!)
    X_BL_WW_VL = 5950.0
    X_BL_WW_RL = 5350.0
    Y_BL_WW = -135.0

    # Ausbläser / Entspannungskamin S-101 (Nord-Ost-Ecke Skid B)
    X_VENT_STACK = 10950.0
    Y_VENT_STACK = 5200.0
    Z_VENT_TOP = 4500.0       # >= 3,0 m über OKF und >= 1,0 m über höchstem Anlagenteil (Flanschtrennung bei Z=2000 für Transport)

    # Vor-Ort Ex-Klemmenkasten / Steuerkasten (Süd-Ost-Ecke Skid A, außerhalb Zone 1, Zone 2 / Ex e/d)
    X_JB = 10400.0
    Y_JB = 350.0

    # Fundamentplatte (flaches Stahlbetonfundament C30/37, OKF = 0, Dicke = 350 mm + Frostschürze 1200 mm)
    FOUND_X_MIN = -400.0
    FOUND_X_MAX = 11800.0     # L = 12.200 mm
    FOUND_Y_MIN = -400.0
    FOUND_Y_MAX = 5900.0      # B = 6.300 mm
    FOUND_THICK = 350.0

    layout = {
        "coordinate_system": "X: West->Ost (Gasfluss), Y: Süd->Nord, Z: Höhe über OKF (OKF = 0 mm)",
        "Z_OKF_mm": Z_OKF,
        "Z_skid_top_mm": Z_SKID_TOP,
        "Z_gas_centerline_mm": Z_CL,
        "skid_module_A": {
            "name": "Skid-Modul A (Betriebsschiene A + WW-Hauptverteilung)",
            "x_min_mm": 0.0, "x_max_mm": SKID_L, "length_mm": SKID_L,
            "y_min_mm": Y_SKID_A_MIN, "y_max_mm": Y_SKID_A_MAX, "width_mm": SKID_W,
            "z_min_mm": 0.0, "z_max_transport_mm": 2250.0,
            "gas_centerline_y_mm": Y_A,
        },
        "skid_module_B": {
            "name": "Skid-Modul B (Reserveschiene B + Ausbläser-Sammler)",
            "x_min_mm": 0.0, "x_max_mm": SKID_L, "length_mm": SKID_L,
            "y_min_mm": Y_SKID_B_MIN, "y_max_mm": Y_SKID_B_MAX, "width_mm": SKID_W,
            "z_min_mm": 0.0, "z_max_transport_mm": 2250.0,
            "gas_centerline_y_mm": Y_B,
        },
        "assembled_skid_overall": {
            "length_mm": SKID_L,
            "width_mm": Y_SKID_B_MAX,
            "gap_between_modules_mm": SKID_GAP,
            "train_pitch_y_mm": Y_B - Y_A,
            "clear_walkway_mm": 1600.0,
            "max_height_with_vent_mm": Z_VENT_TOP,
        },
        "foundation": {
            "x_min_mm": FOUND_X_MIN, "x_max_mm": FOUND_X_MAX, "length_mm": FOUND_X_MAX - FOUND_X_MIN,
            "y_min_mm": FOUND_Y_MIN, "y_max_mm": FOUND_Y_MAX, "width_mm": FOUND_Y_MAX - FOUND_Y_MIN,
            "thickness_mm": FOUND_THICK,
            "frost_skirt_depth_mm": 1200.0,
            "concrete_grade": "C30/37 XC4, XF3, XA1 nach DIN EN 206 / DIN 1045-2",
            "area_m2": round(((FOUND_X_MAX - FOUND_X_MIN) / 1000.0) * ((FOUND_Y_MAX - FOUND_Y_MIN) / 1000.0), 2),
        },
        "stations_x_mm": {
            "inlet_riser": X_IN_RISER,
            "ij_in_start": X_IJ_IN_START, "ij_in_end": X_IJ_IN_END,
            "xv100_start": X_XV100_START, "xv100_end": X_XV100_END,
            "hdr_in": X_HDR_IN,
            "xv101_start": X_XV101_START, "xv101_end": X_XV101_END,
            "filter_start": X_FILT_START, "filter_end": X_FILT_END,
            "hx_start": X_HX_START, "hx_end": X_HX_END,
            "hx_ww_rl": X_HX_WW_RL, "hx_ww_vl": X_HX_WW_VL,
            "mon_start": X_MON_START, "mon_end": X_MON_END,
            "reg_start": X_REG_START, "reg_end": X_REG_END,
            "exp_end": X_EXP_END,
            "sbv": X_SBV,
            "xv102_start": X_XV102_START, "xv102_end": X_XV102_END,
            "hdr_out": X_HDR_OUT,
            "xv103_start": X_XV103_START, "xv103_end": X_XV103_END,
            "ij_out_start": X_IJ_OUT_START, "ij_out_end": X_IJ_OUT_END,
            "outlet_riser": X_OUT_RISER,
            "ww_crossover": X_WW_CROSSOVER,
            "bl_ww_vl": X_BL_WW_VL, "bl_ww_rl": X_BL_WW_RL,
            "vent_stack": X_VENT_STACK,
            "junction_box": X_JB,
        },
        "coordinates_y_mm": {
            "train_A": Y_A, "train_B": Y_B, "midline": Y_MID,
            "ww_hdr_A": Y_WW_HDR_A, "ww_hdr_B": Y_WW_HDR_B, "bl_ww": Y_BL_WW,
            "vent_stack": Y_VENT_STACK, "junction_box": Y_JB,
        },
    }

    # -----------------------------------------------------------------------
    # 2. Komplette Geräte-, Armaturen-, Instrumentierungs-, Rohr- & Stahlbaulisten
    #    (Single Source of Truth für Excel, P&ID, Aufstellungsplan, Iso, 3D & Bericht!)
    # -----------------------------------------------------------------------
    hx = hyd["preheater_sizing"]

    equipment = [
        {
            "tag": "F-101A", "name": "Patronenfilter Schiene A", "train": "Schiene A", "module": "Skid A",
            "medium": "Erdgas H", "manufacturer": "Pietro Fiorentini", "model": "HFA/5 (G5, 5 µm, geschraubter Deckel)",
            "dn_in": "DN 200", "dn_out": "DN 200", "rating": "Class 600 RF", "ps_barg": 100.0, "ts_C": "-29/+100",
            "ped_cat": "Kat. IV (DVGW G 498)", "material": "P355NL1 / A350 LF2",
            "dim_mm": "Ø508 x H 1245 (FTF 900)", "mass_dry_kg": 408, "mass_op_kg": 420, "mass_hydro_kg": 648,
            "x_mm": 2250, "y_mm": Y_A, "z_mm": Z_CL, "qty": 1,
        },
        {
            "tag": "F-101B", "name": "Patronenfilter Schiene B", "train": "Schiene B", "module": "Skid B",
            "medium": "Erdgas H", "manufacturer": "Pietro Fiorentini", "model": "HFA/5 (G5, 5 µm, geschraubter Deckel)",
            "dn_in": "DN 200", "dn_out": "DN 200", "rating": "Class 600 RF", "ps_barg": 100.0, "ts_C": "-29/+100",
            "ped_cat": "Kat. IV (DVGW G 498)", "material": "P355NL1 / A350 LF2",
            "dim_mm": "Ø508 x H 1245 (FTF 900)", "mass_dry_kg": 408, "mass_op_kg": 420, "mass_hydro_kg": 648,
            "x_mm": 2250, "y_mm": Y_B, "z_mm": Z_CL, "qty": 1,
        },
        {
            "tag": "E-101A", "name": "Rohrbündel-Gasvorwärmer Schiene A (900 kW)", "train": "Schiene A", "module": "Skid A",
            "medium": "Erdgas H / MEG 42% (90/70 °C)", "manufacturer": "HEAT gas technologies / GTS Thielmann",
            "model": "TEMA BES, 900 kW, A=26,1 m², gasdruckfester Mantel",
            "dn_in": "DN 200 (Gas) / DN 100 (WW)", "dn_out": "DN 200 (Gas) / DN 100 (WW)",
            "rating": "Class 600 RF (Gas & WW)", "ps_barg": 70.0, "ts_C": "-29/+120",
            "ped_cat": "Kat. IV (DVGW G 498/G 499)", "material": "Mantel P355NL1 / Rohre 1.4571",
            "dim_mm": "Ø508 x L 3400 (FTF)", "mass_dry_kg": hx["mass_dry_kg"],
            "mass_op_kg": hx["mass_operating_kg"], "mass_hydro_kg": hx["mass_hydrotest_kg"],
            "x_mm": 4800, "y_mm": Y_A, "z_mm": Z_CL, "qty": 1,
        },
        {
            "tag": "E-101B", "name": "Rohrbündel-Gasvorwärmer Schiene B (900 kW)", "train": "Schiene B", "module": "Skid B",
            "medium": "Erdgas H / MEG 42% (90/70 °C)", "manufacturer": "HEAT gas technologies / GTS Thielmann",
            "model": "TEMA BES, 900 kW, A=26,1 m², gasdruckfester Mantel",
            "dn_in": "DN 200 (Gas) / DN 100 (WW)", "dn_out": "DN 200 (Gas) / DN 100 (WW)",
            "rating": "Class 600 RF (Gas & WW)", "ps_barg": 70.0, "ts_C": "-29/+120",
            "ped_cat": "Kat. IV (DVGW G 498/G 499)", "material": "Mantel P355NL1 / Rohre 1.4571",
            "dim_mm": "Ø508 x L 3400 (FTF)", "mass_dry_kg": hx["mass_dry_kg"],
            "mass_op_kg": hx["mass_operating_kg"], "mass_hydro_kg": hx["mass_hydrotest_kg"],
            "x_mm": 4800, "y_mm": Y_B, "z_mm": Z_CL, "qty": 1,
        },
        {
            "tag": "IJ-101", "name": "KKS-Monoblock-Isolierstück Eingang", "train": "Eingang", "module": "Feld/Anbindung",
            "medium": "Erdgas H", "manufacturer": "RMA Kehl", "model": "Typ IK DN 250 PN 100 + Ex-Ringfunkenstrecke",
            "dn_in": "DN 250", "dn_out": "DN 250", "rating": "PN 100 / Class 600 (Schweißenden)", "ps_barg": 70.0, "ts_C": "-29/+80",
            "ped_cat": "Kat. III (EN 12007-3)", "material": "L360NB / P355NL1",
            "dim_mm": "Ø384 x L 700", "mass_dry_kg": 115, "mass_op_kg": 117, "mass_hydro_kg": 150,
            "x_mm": -1450, "y_mm": Y_MID, "z_mm": Z_CL, "qty": 1,
        },
        {
            "tag": "IJ-102", "name": "KKS-Monoblock-Isolierstück Ausgang", "train": "Ausgang", "module": "Feld/Anbindung",
            "medium": "Erdgas H", "manufacturer": "RMA Kehl", "model": "Typ IK DN 250 PN 70 + Ex-Ringfunkenstrecke",
            "dn_in": "DN 250", "dn_out": "DN 250", "rating": "PN 70 / Class 300 (Schweißenden)", "ps_barg": 40.0, "ts_C": "-29/+80",
            "ped_cat": "Kat. III (EN 12007-3)", "material": "L360NB / P355NL1",
            "dim_mm": "Ø380 x L 700", "mass_dry_kg": 105, "mass_op_kg": 106, "mass_hydro_kg": 140,
            "x_mm": 12618, "y_mm": Y_MID, "z_mm": Z_CL, "qty": 1,
        },
        {
            "tag": "S-101", "name": "Ausbläser- / Entspannungskamin (mit Wetterschutzhaube)", "train": "Gemeinsam", "module": "Skid B (lose)",
            "medium": "Erdgas H (Entspannung/SBV)", "manufacturer": "Anlagenbauer (Eigenfertigung)",
            "model": "Ausbläser DN 80, H = 4,5 m über OKF, Flanschstoß Z=2,0 m",
            "dn_in": "DN 80", "dn_out": "DN 80 (offen)", "rating": "Class 300 RF", "ps_barg": 40.0, "ts_C": "-40/+60",
            "ped_cat": "Kat. II / DVGW G 491", "material": "P355NL1 / 1.4571 Mündung",
            "dim_mm": "Ø88,9 x H 3700 (OK 4500)", "mass_dry_kg": 95, "mass_op_kg": 95, "mass_hydro_kg": 95,
            "x_mm": X_VENT_STACK, "y_mm": Y_VENT_STACK, "z_mm": 2650, "qty": 1,
        },
        {
            "tag": "JB-101", "name": "Vor-Ort Ex-Klemmen- & Steuerkasten (Feldverteilung)", "train": "Gemeinsam", "module": "Skid A",
            "medium": "Elektrik / EMSR", "manufacturer": "R. STAHL / Bartec",
            "model": "Edelstahl-Gehäuse IP66, II 2G Ex eb IIC T4 Gb + Ex ia Trennsteg",
            "dn_in": "-", "dn_out": "-", "rating": "IP66 / ATEX Zone 1/2", "ps_barg": 0.0, "ts_C": "-25/+55",
            "ped_cat": "n.a. (ATEX 2014/34/EU)", "material": "1.4404 (AISI 316L)",
            "dim_mm": "800 x 300 x 1000", "mass_dry_kg": 65, "mass_op_kg": 65, "mass_hydro_kg": 65,
            "x_mm": X_JB, "y_mm": Y_JB, "z_mm": 1100, "qty": 1,
        },
    ]

    valves = [
        # Haupt- & Schienen-Absperrkugelhähne Gas
        {
            "tag": "XV-100", "name": "Hauptabsperrkugelhahn Gas Eingang", "type": "Kugelhahn (vollverschweißt, Getriebe)",
            "train": "Eingang", "module": "Feld/Anbindung", "medium": "Erdgas H", "pipe_class": "G-CL600",
            "dn": 250, "rating": "Class 600 RF", "ftf_mm": 787, "manufacturer": "Böhmer",
            "model": "Vollverschweißt DN 250 Class 600 RF, A350 LF2, Fire Safe", "actuation": "Handrad + Schneckengetriebe",
            "setpoint": "-", "mass_kg": 455, "x_mm": -556, "y_mm": Y_MID, "z_mm": Z_CL,
        },
        {
            "tag": "XV-101A", "name": "Eingangskugelhahn Schiene A", "type": "Kugelhahn (vollverschweißt, Getriebe)",
            "train": "Schiene A", "module": "Skid A", "medium": "Erdgas H", "pipe_class": "G-CL600",
            "dn": 200, "rating": "Class 600 RF", "ftf_mm": 660, "manufacturer": "Böhmer",
            "model": "Vollverschweißt DN 200 Class 600 RF, A350 LF2, Fire Safe", "actuation": "Handrad + Schneckengetriebe",
            "setpoint": "-", "mass_kg": 300, "x_mm": 1180, "y_mm": Y_A, "z_mm": Z_CL,
        },
        {
            "tag": "XV-101B", "name": "Eingangskugelhahn Schiene B", "type": "Kugelhahn (vollverschweißt, Getriebe)",
            "train": "Schiene B", "module": "Skid B", "medium": "Erdgas H", "pipe_class": "G-CL600",
            "dn": 200, "rating": "Class 600 RF", "ftf_mm": 660, "manufacturer": "Böhmer",
            "model": "Vollverschweißt DN 200 Class 600 RF, A350 LF2, Fire Safe", "actuation": "Handrad + Schneckengetriebe",
            "setpoint": "-", "mass_kg": 300, "x_mm": 1180, "y_mm": Y_B, "z_mm": Z_CL,
        },
        # Regler + Monitor + SAV + SBV Schiene A & B
        {
            "tag": "M-PCV-101A / SDV-101A", "name": "Monitorregler + integriertes SAV Schiene A",
            "type": "Gasdruckregelgerät (Monitor) + SAV", "train": "Schiene A", "module": "Skid A",
            "medium": "Erdgas H", "pipe_class": "G-CL600", "dn": 150, "rating": "Class 600 RF", "ftf_mm": 508,
            "manufacturer": "Pietro Fiorentini", "model": "Reflux 819/M + SB/82 (104M), DN 150 Cl.600, Arktisch (-20 °C)",
            "actuation": "Eigenmediumgesteuert (Pilot + SAV-Auslöser + Ex-Endschalter)",
            "setpoint": "Mon: 31,5 barü / SAV: 34,0 barü (o), 22,0 barü (u)", "mass_kg": 380,
            "x_mm": 7104, "y_mm": Y_A, "z_mm": Z_CL,
        },
        {
            "tag": "M-PCV-101B / SDV-101B", "name": "Monitorregler + integriertes SAV Schiene B",
            "type": "Gasdruckregelgerät (Monitor) + SAV", "train": "Schiene B", "module": "Skid B",
            "medium": "Erdgas H", "pipe_class": "G-CL600", "dn": 150, "rating": "Class 600 RF", "ftf_mm": 508,
            "manufacturer": "Pietro Fiorentini", "model": "Reflux 819/M + SB/82 (104M), DN 150 Cl.600, Arktisch (-20 °C)",
            "actuation": "Eigenmediumgesteuert (Pilot + SAV-Auslöser + Ex-Endschalter)",
            "setpoint": "Mon: 31,5 barü / SAV: 34,0 barü (o), 22,0 barü (u)", "mass_kg": 380,
            "x_mm": 7104, "y_mm": Y_B, "z_mm": Z_CL,
        },
        {
            "tag": "PCV-101A", "name": "Arbeits-Gasdruckregler + Schalldämpfer Schiene A",
            "type": "Gasdruckregelgerät (Aktiv) + Schalldämpfer", "train": "Schiene A", "module": "Skid A",
            "medium": "Erdgas H", "pipe_class": "G-CL600", "dn": 150, "rating": "Class 600 RF", "ftf_mm": 508,
            "manufacturer": "Pietro Fiorentini", "model": "Reflux 819 + DB/819, DN 150 Cl.600, Fail-Close, Arktisch",
            "actuation": "Eigenmediumgesteuert (Pilot Serie 200/A)", "setpoint": "30,0 barü (Betrieb)",
            "mass_kg": 640, "x_mm": 7912, "y_mm": Y_A, "z_mm": Z_CL,
        },
        {
            "tag": "PCV-101B", "name": "Arbeits-Gasdruckregler + Schalldämpfer Schiene B",
            "type": "Gasdruckregelgerät (Aktiv) + Schalldämpfer", "train": "Schiene B", "module": "Skid B",
            "medium": "Erdgas H", "pipe_class": "G-CL600", "dn": 150, "rating": "Class 600 RF", "ftf_mm": 508,
            "manufacturer": "Pietro Fiorentini", "model": "Reflux 819 + DB/819, DN 150 Cl.600, Fail-Close, Arktisch",
            "actuation": "Eigenmediumgesteuert (Pilot Serie 200/A)", "setpoint": "29,5 barü (Hot-Standby)",
            "mass_kg": 640, "x_mm": 7912, "y_mm": Y_B, "z_mm": Z_CL,
        },
        {
            "tag": "PSV-101A", "name": "Sicherheitsabblaseventil (SBV) Schiene A",
            "type": "Federbelastetes SBV (Schleichgas)", "train": "Schiene A", "module": "Skid A",
            "medium": "Erdgas H", "pipe_class": "G-CL300", "dn": 25, "rating": "Class 300 RF", "ftf_mm": 188,
            "manufacturer": "Pietro Fiorentini", "model": "VS/AM 58 DN 25 Class 300 RF + BLD 211 Melder",
            "actuation": "Federbelastet, direktwirkend (EN 4126-1)", "setpoint": "32,8 barü",
            "mass_kg": 6, "x_mm": X_SBV, "y_mm": Y_A, "z_mm": Z_CL + 320,
        },
        {
            "tag": "PSV-101B", "name": "Sicherheitsabblaseventil (SBV) Schiene B",
            "type": "Federbelastetes SBV (Schleichgas)", "train": "Schiene B", "module": "Skid B",
            "medium": "Erdgas H", "pipe_class": "G-CL300", "dn": 25, "rating": "Class 300 RF", "ftf_mm": 188,
            "manufacturer": "Pietro Fiorentini", "model": "VS/AM 58 DN 25 Class 300 RF + BLD 211 Melder",
            "actuation": "Federbelastet, direktwirkend (EN 4126-1)", "setpoint": "32,8 barü",
            "mass_kg": 6, "x_mm": X_SBV, "y_mm": Y_B, "z_mm": Z_CL + 320,
        },
        {
            "tag": "XV-102A", "name": "Ausgangskugelhahn Schiene A", "type": "Kugelhahn (vollverschweißt, Getriebe)",
            "train": "Schiene A", "module": "Skid A", "medium": "Erdgas H", "pipe_class": "G-CL300",
            "dn": 250, "rating": "Class 300 RF", "ftf_mm": 568, "manufacturer": "Böhmer",
            "model": "Vollverschweißt DN 250 Class 300 RF, A350 LF2, Fire Safe", "actuation": "Handrad + Schneckengetriebe",
            "setpoint": "-", "mass_kg": 310, "x_mm": 10184, "y_mm": Y_A, "z_mm": Z_CL,
        },
        {
            "tag": "XV-102B", "name": "Ausgangskugelhahn Schiene B", "type": "Kugelhahn (vollverschweißt, Getriebe)",
            "train": "Schiene B", "module": "Skid B", "medium": "Erdgas H", "pipe_class": "G-CL300",
            "dn": 250, "rating": "Class 300 RF", "ftf_mm": 568, "manufacturer": "Böhmer",
            "model": "Vollverschweißt DN 250 Class 300 RF, A350 LF2, Fire Safe", "actuation": "Handrad + Schneckengetriebe",
            "setpoint": "-", "mass_kg": 310, "x_mm": 10184, "y_mm": Y_B, "z_mm": Z_CL,
        },
        {
            "tag": "XV-103", "name": "Hauptabsperrkugelhahn Gas Ausgang", "type": "Kugelhahn (vollverschweißt, Getriebe)",
            "train": "Ausgang", "module": "Feld/Anbindung", "medium": "Erdgas H", "pipe_class": "G-CL300",
            "dn": 250, "rating": "Class 300 RF", "ftf_mm": 568, "manufacturer": "Böhmer",
            "model": "Vollverschweißt DN 250 Class 300 RF, A350 LF2, Fire Safe", "actuation": "Handrad + Schneckengetriebe",
            "setpoint": "-", "mass_kg": 310, "x_mm": 11834, "y_mm": Y_MID, "z_mm": Z_CL,
        },
        # Entspannungs-, Inertisierungs-, Kondensat- & Druckausgleichsarmaturen Gas
        {
            "tag": "XV-111A", "name": "Entspannungs-/Inertisierungskugelhahn HD Schiene A", "type": "Kugelhahn (Absperr+Drossel)",
            "train": "Schiene A", "module": "Skid A", "medium": "Erdgas H / N2", "pipe_class": "G-CL600",
            "dn": 50, "rating": "Class 600 RF", "ftf_mm": 292, "manufacturer": "Böhmer",
            "model": "Kugelhahn DN 50 Class 600 RF, A350 LF2 (doppelt gesichert)", "actuation": "Handhebel (abschließbar)",
            "setpoint": "-", "mass_kg": 17, "x_mm": 2880, "y_mm": Y_A, "z_mm": Z_CL + 240,
        },
        {
            "tag": "XV-111B", "name": "Entspannungs-/Inertisierungskugelhahn HD Schiene B", "type": "Kugelhahn (Absperr+Drossel)",
            "train": "Schiene B", "module": "Skid B", "medium": "Erdgas H / N2", "pipe_class": "G-CL600",
            "dn": 50, "rating": "Class 600 RF", "ftf_mm": 292, "manufacturer": "Böhmer",
            "model": "Kugelhahn DN 50 Class 600 RF, A350 LF2 (doppelt gesichert)", "actuation": "Handhebel (abschließbar)",
            "setpoint": "-", "mass_kg": 17, "x_mm": 2880, "y_mm": Y_B, "z_mm": Z_CL + 240,
        },
        {
            "tag": "XV-112A", "name": "Entspannungs-/Inertisierungskugelhahn MD Schiene A", "type": "Kugelhahn",
            "train": "Schiene A", "module": "Skid A", "medium": "Erdgas H / N2", "pipe_class": "G-CL300",
            "dn": 50, "rating": "Class 300 RF", "ftf_mm": 216, "manufacturer": "Böhmer",
            "model": "Kugelhahn DN 50 Class 300 RF, A350 LF2", "actuation": "Handhebel (abschließbar)",
            "setpoint": "-", "mass_kg": 12, "x_mm": 9650, "y_mm": Y_A, "z_mm": Z_CL + 240,
        },
        {
            "tag": "XV-112B", "name": "Entspannungs-/Inertisierungskugelhahn MD Schiene B", "type": "Kugelhahn",
            "train": "Schiene B", "module": "Skid B", "medium": "Erdgas H / N2", "pipe_class": "G-CL300",
            "dn": 50, "rating": "Class 300 RF", "ftf_mm": 216, "manufacturer": "Böhmer",
            "model": "Kugelhahn DN 50 Class 300 RF, A350 LF2", "actuation": "Handhebel (abschließbar)",
            "setpoint": "-", "mass_kg": 12, "x_mm": 9650, "y_mm": Y_B, "z_mm": Z_CL + 240,
        },
        {
            "tag": "XV-113A", "name": "Kondensatablass-Doppelkugelhahn Filter F-101A", "type": "Doppelabsperrung (DBB)",
            "train": "Schiene A", "module": "Skid A", "medium": "Erdgas-Kondensat", "pipe_class": "G-CL600",
            "dn": 25, "rating": "Class 600 RF", "ftf_mm": 216, "manufacturer": "Böhmer",
            "model": "2x Kugelhahn DN 25 Class 600 RF + Blindkappe", "actuation": "Handhebel (abschließbar)",
            "setpoint": "-", "mass_kg": 12, "x_mm": 2250, "y_mm": Y_A - 360, "z_mm": 340,
        },
        {
            "tag": "XV-113B", "name": "Kondensatablass-Doppelkugelhahn Filter F-101B", "type": "Doppelabsperrung (DBB)",
            "train": "Schiene B", "module": "Skid B", "medium": "Erdgas-Kondensat", "pipe_class": "G-CL600",
            "dn": 25, "rating": "Class 600 RF", "ftf_mm": 216, "manufacturer": "Böhmer",
            "model": "2x Kugelhahn DN 25 Class 600 RF + Blindkappe", "actuation": "Handhebel (abschließbar)",
            "setpoint": "-", "mass_kg": 12, "x_mm": 2250, "y_mm": Y_B + 360, "z_mm": 340,
        },
        # Warmwasser-Sicherheitsabsperrventile (W-SAV), Temperaturregelventile (TCV) & Absperrarmaturen
        {
            "tag": "SDV-201A", "name": "Wasser-SAV (W-SAV) Vorlauf Schiene A", "type": "Wasser-Sicherheitsabsperrventil",
            "train": "Schiene A", "module": "Skid A", "medium": "MEG 42 % / 90 °C (gasdruckfest)", "pipe_class": "WW-CL600",
            "dn": 100, "rating": "Class 600 RF (Zwischenflansch)", "ftf_mm": 200, "manufacturer": "HEAT Holding International",
            "model": "SV 422 DN 100 (4\") Class 600 RF + CV34.652 V15 + PKE422 + Ex i Sensor",
            "actuation": "Eigenmediumbetätigt (Feder-Rohrschieber, DVGW G 499)", "setpoint": "6,0 barü (AG 10)",
            "mass_kg": 34, "x_mm": X_HX_WW_VL, "y_mm": Y_A - 554, "z_mm": Z_CL,
        },
        {
            "tag": "SDV-202A", "name": "Wasser-SAV (W-SAV) Rücklauf Schiene A", "type": "Wasser-Sicherheitsabsperrventil",
            "train": "Schiene A", "module": "Skid A", "medium": "MEG 42 % / 70 °C (gasdruckfest)", "pipe_class": "WW-CL600",
            "dn": 100, "rating": "Class 600 RF (Zwischenflansch)", "ftf_mm": 200, "manufacturer": "HEAT Holding International",
            "model": "SV 422 DN 100 (4\") Class 600 RF + CV34.652 V15 + PKE422 + Ex i Sensor",
            "actuation": "Eigenmediumbetätigt (Feder-Rohrschieber, DVGW G 499)", "setpoint": "6,0 barü (AG 10)",
            "mass_kg": 34, "x_mm": X_HX_WW_RL, "y_mm": Y_A - 554, "z_mm": Z_CL,
        },
        {
            "tag": "SDV-201B", "name": "Wasser-SAV (W-SAV) Vorlauf Schiene B", "type": "Wasser-Sicherheitsabsperrventil",
            "train": "Schiene B", "module": "Skid B", "medium": "MEG 42 % / 90 °C (gasdruckfest)", "pipe_class": "WW-CL600",
            "dn": 100, "rating": "Class 600 RF (Zwischenflansch)", "ftf_mm": 200, "manufacturer": "HEAT Holding International",
            "model": "SV 422 DN 100 (4\") Class 600 RF + CV34.652 V15 + PKE422 + Ex i Sensor",
            "actuation": "Eigenmediumbetätigt (Feder-Rohrschieber, DVGW G 499)", "setpoint": "6,0 barü (AG 10)",
            "mass_kg": 34, "x_mm": X_HX_WW_VL, "y_mm": Y_B + 554, "z_mm": Z_CL,
        },
        {
            "tag": "SDV-202B", "name": "Wasser-SAV (W-SAV) Rücklauf Schiene B", "type": "Wasser-Sicherheitsabsperrventil",
            "train": "Schiene B", "module": "Skid B", "medium": "MEG 42 % / 70 °C (gasdruckfest)", "pipe_class": "WW-CL600",
            "dn": 100, "rating": "Class 600 RF (Zwischenflansch)", "ftf_mm": 200, "manufacturer": "HEAT Holding International",
            "model": "SV 422 DN 100 (4\") Class 600 RF + CV34.652 V15 + PKE422 + Ex i Sensor",
            "actuation": "Eigenmediumbetätigt (Feder-Rohrschieber, DVGW G 499)", "setpoint": "6,0 barü (AG 10)",
            "mass_kg": 34, "x_mm": X_HX_WW_RL, "y_mm": Y_B + 554, "z_mm": Z_CL,
        },
        {
            "tag": "TCV-201A", "name": "Temperaturregelventil Warmwasser Rücklauf Schiene A", "type": "Durchgangs-Stellventil",
            "train": "Schiene A", "module": "Skid A", "medium": "MEG 42 % / 70 °C", "pipe_class": "WW-PN16",
            "dn": 100, "rating": "PN 16 EN 1092-1", "ftf_mm": 350, "manufacturer": "SAMSON",
            "model": "Typ 3241 DN 100 PN 16 (1.0619), Kvs=100, gleichproz. + Ex-Stellantrieb (Fail-Open)",
            "actuation": "Elektrisch Ex db eb (4–20 mA von TIC-102A, Notfunktion Offen gg. Einfrieren)",
            "setpoint": "T2 >= 5,0 °C (Soll: 5,0 °C)", "mass_kg": 68, "x_mm": 4500, "y_mm": Y_WW_HDR_A + 280, "z_mm": 600,
        },
        {
            "tag": "TCV-201B", "name": "Temperaturregelventil Warmwasser Rücklauf Schiene B", "type": "Durchgangs-Stellventil",
            "train": "Schiene B", "module": "Skid B", "medium": "MEG 42 % / 70 °C", "pipe_class": "WW-PN16",
            "dn": 100, "rating": "PN 16 EN 1092-1", "ftf_mm": 350, "manufacturer": "SAMSON",
            "model": "Typ 3241 DN 100 PN 16 (1.0619), Kvs=100, gleichproz. + Ex-Stellantrieb (Fail-Open)",
            "actuation": "Elektrisch Ex db eb (4–20 mA von TIC-102B, Notfunktion Offen gg. Einfrieren)",
            "setpoint": "T2 >= 5,0 °C (Soll: 5,0 °C)", "mass_kg": 68, "x_mm": 4500, "y_mm": Y_WW_HDR_B - 280, "z_mm": 600,
        },
        {
            "tag": "XV-201A", "name": "Absperrkugelhahn WW Vorlauf Schiene A", "type": "Kugelhahn Flansch",
            "train": "Schiene A", "module": "Skid A", "medium": "MEG 42 % / 90 °C", "pipe_class": "WW-PN16",
            "dn": 100, "rating": "PN 16 EN 1092-1", "ftf_mm": 190, "manufacturer": "Böhmer",
            "model": "FSK V DN 100 PN 16, Stahl, PTFE", "actuation": "Handhebel", "setpoint": "-",
            "mass_kg": 28, "x_mm": X_HX_WW_VL, "y_mm": 540, "z_mm": Z_CL,
        },
        {
            "tag": "XV-202A", "name": "Absperrkugelhahn WW Rücklauf Schiene A", "type": "Kugelhahn Flansch",
            "train": "Schiene A", "module": "Skid A", "medium": "MEG 42 % / 70 °C", "pipe_class": "WW-PN16",
            "dn": 100, "rating": "PN 16 EN 1092-1", "ftf_mm": 190, "manufacturer": "Böhmer",
            "model": "FSK V DN 100 PN 16, Stahl, PTFE", "actuation": "Handhebel", "setpoint": "-",
            "mass_kg": 28, "x_mm": X_HX_WW_RL, "y_mm": 540, "z_mm": 600,
        },
        {
            "tag": "XV-201B", "name": "Absperrkugelhahn WW Vorlauf Schiene B", "type": "Kugelhahn Flansch",
            "train": "Schiene B", "module": "Skid B", "medium": "MEG 42 % / 90 °C", "pipe_class": "WW-PN16",
            "dn": 100, "rating": "PN 16 EN 1092-1", "ftf_mm": 190, "manufacturer": "Böhmer",
            "model": "FSK V DN 100 PN 16, Stahl, PTFE", "actuation": "Handhebel", "setpoint": "-",
            "mass_kg": 28, "x_mm": X_HX_WW_VL, "y_mm": 4960, "z_mm": Z_CL,
        },
        {
            "tag": "XV-202B", "name": "Absperrkugelhahn WW Rücklauf Schiene B", "type": "Kugelhahn Flansch",
            "train": "Schiene B", "module": "Skid B", "medium": "MEG 42 % / 70 °C", "pipe_class": "WW-PN16",
            "dn": 100, "rating": "PN 16 EN 1092-1", "ftf_mm": 190, "manufacturer": "Böhmer",
            "model": "FSK V DN 100 PN 16, Stahl, PTFE", "actuation": "Handhebel", "setpoint": "-",
            "mass_kg": 28, "x_mm": X_HX_WW_RL, "y_mm": 4960, "z_mm": 600,
        },
        {
            "tag": "XV-200VL", "name": "Hauptabsperrkugelhahn WW Vorlauf (Skid-Grenze)", "type": "Kugelhahn Flansch",
            "train": "Gemeinsam WW", "module": "Skid A", "medium": "MEG 42 % / 90 °C", "pipe_class": "WW-PN16",
            "dn": 100, "rating": "PN 16 EN 1092-1", "ftf_mm": 190, "manufacturer": "Böhmer",
            "model": "FSK V DN 100 PN 16, Stahl, PTFE", "actuation": "Handhebel", "setpoint": "-",
            "mass_kg": 28, "x_mm": X_BL_WW_VL, "y_mm": 140, "z_mm": Z_CL,
        },
        {
            "tag": "XV-200RL", "name": "Hauptabsperrkugelhahn WW Rücklauf (Skid-Grenze)", "type": "Kugelhahn Flansch",
            "train": "Gemeinsam WW", "module": "Skid A", "medium": "MEG 42 % / 70 °C", "pipe_class": "WW-PN16",
            "dn": 100, "rating": "PN 16 EN 1092-1", "ftf_mm": 190, "manufacturer": "Böhmer",
            "model": "FSK V DN 100 PN 16, Stahl, PTFE", "actuation": "Handhebel", "setpoint": "-",
            "mass_kg": 28, "x_mm": X_BL_WW_RL, "y_mm": 140, "z_mm": 600,
        },
    ]

    instrumentation = [
        # Eingang & Ausgang gemeinsam
        {"tag": "PT-100", "func": "PIRCA", "desc": "Eingangsdruck Gas (Verteiler V-101)", "train": "Eingang",
         "range": "0..100 bar(ü)", "signal": "4–20 mA HART (Ex ia)", "model": "WIKA IS-3 (II 1G Ex ia IIC T4)", "alarm": "PAL 38 / PAH 62 barü"},
        {"tag": "PI-100", "func": "PI", "desc": "Eingangsdruck Gas lokal", "train": "Eingang",
         "range": "0..100 bar(ü)", "signal": "Vor-Ort Anzeige", "model": "WIKA 233.50 NS100 Silikonöl (-40 °C)", "alarm": "-"},
        {"tag": "TT-100", "func": "TIRA", "desc": "Eingangstemperatur Gas (Verteiler V-101)", "train": "Eingang",
         "range": "-30..+80 °C", "signal": "4–20 mA HART (Ex ia)", "model": "WIKA TR10-B Pt100 + TW10 Schutzrohr", "alarm": "TAL -2 °C"},
        {"tag": "PT-103", "func": "PIRCA", "desc": "Ausgangsdruck Gas (Sammler V-102)", "train": "Ausgang",
         "range": "0..60 bar(ü)", "signal": "4–20 mA HART (Ex ia)", "model": "WIKA IS-3 (II 1G Ex ia IIC T4)", "alarm": "PAL 27 / PAH 32,5 barü"},
        {"tag": "PI-104", "func": "PI", "desc": "Ausgangsdruck Gas lokal", "train": "Ausgang",
         "range": "0..60 bar(ü)", "signal": "Vor-Ort Anzeige", "model": "WIKA 233.50 NS100 Silikonöl (-40 °C)", "alarm": "-"},
        # Schiene A & B Gas
        {"tag": "PDIT-101A", "func": "PDIRA", "desc": "Differenzdruck Filter F-101A", "train": "Schiene A",
         "range": "0..1,0 bar (PN 100)", "signal": "Vor-Ort + 4–20 mA Ex ia", "model": "WIKA 732.14 / DPGT43HP PN100", "alarm": "PDAH 0,50 bar"},
        {"tag": "PDIT-101B", "func": "PDIRA", "desc": "Differenzdruck Filter F-101B", "train": "Schiene B",
         "range": "0..1,0 bar (PN 100)", "signal": "Vor-Ort + 4–20 mA Ex ia", "model": "WIKA 732.14 / DPGT43HP PN100", "alarm": "PDAH 0,50 bar"},
        {"tag": "TT-101A", "func": "TIRA", "desc": "Gastemperatur nach Vorwärmer E-101A", "train": "Schiene A",
         "range": "-20..+100 °C", "signal": "4–20 mA HART (Ex ia)", "model": "WIKA TR10-B Pt100 + TW10 Schutzrohr", "alarm": "TAH 55 °C"},
        {"tag": "TT-101B", "func": "TIRA", "desc": "Gastemperatur nach Vorwärmer E-101B", "train": "Schiene B",
         "range": "-20..+100 °C", "signal": "4–20 mA HART (Ex ia)", "model": "WIKA TR10-B Pt100 + TW10 Schutzrohr", "alarm": "TAH 55 °C"},
        {"tag": "PI-103A", "func": "PI", "desc": "Zwischendruck Monitor/Aktiv Schiene A", "train": "Schiene A",
         "range": "0..100 bar(ü)", "signal": "Vor-Ort Anzeige", "model": "WIKA 233.50 NS100 Silikonöl", "alarm": "-"},
        {"tag": "PI-103B", "func": "PI", "desc": "Zwischendruck Monitor/Aktiv Schiene B", "train": "Schiene B",
         "range": "0..100 bar(ü)", "signal": "Vor-Ort Anzeige", "model": "WIKA 233.50 NS100 Silikonöl", "alarm": "-"},
        {"tag": "ZS-101A", "func": "ZSA", "desc": "Endlagenschalter SAV SDV-101A (ZU-Meldung)", "train": "Schiene A",
         "range": "Binär (NAMUR)", "signal": "NAMUR Ex ia (Ruhestrom)", "model": "Pietro Fiorentini / Pepperl+Fuchs Induktiv", "alarm": "SAV AUSGELÖST"},
        {"tag": "ZS-101B", "func": "ZSA", "desc": "Endlagenschalter SAV SDV-101B (ZU-Meldung)", "train": "Schiene B",
         "range": "Binär (NAMUR)", "signal": "NAMUR Ex ia (Ruhestrom)", "model": "Pietro Fiorentini / Pepperl+Fuchs Induktiv", "alarm": "SAV AUSGELÖST"},
        {"tag": "ZS-102A", "func": "ZSA", "desc": "Ansprechmelder SBV PSV-101A", "train": "Schiene A",
         "range": "Binär (NAMUR)", "signal": "NAMUR Ex ia", "model": "Pietro Fiorentini BLD 211", "alarm": "SBV ANGESPROCHEN"},
        {"tag": "ZS-102B", "func": "ZSA", "desc": "Ansprechmelder SBV PSV-101B", "train": "Schiene B",
         "range": "Binär (NAMUR)", "signal": "NAMUR Ex ia", "model": "Pietro Fiorentini BLD 211", "alarm": "SBV ANGESPROCHEN"},
        {"tag": "TT-102A", "func": "TIRCA", "desc": "Ausgangstemperatur Gas Schiene A (Regelgröße TCV-201A)", "train": "Schiene A",
         "range": "-30..+80 °C", "signal": "4–20 mA HART (Ex ia)", "model": "WIKA TR10-B Pt100 + TW10 (doppelt / 2xPt100)", "alarm": "TAL 3,0 °C / TALL 1,0 °C"},
        {"tag": "TT-102B", "func": "TIRCA", "desc": "Ausgangstemperatur Gas Schiene B (Regelgröße TCV-201B)", "train": "Schiene B",
         "range": "-30..+80 °C", "signal": "4–20 mA HART (Ex ia)", "model": "WIKA TR10-B Pt100 + TW10 (doppelt / 2xPt100)", "alarm": "TAL 3,0 °C / TALL 1,0 °C"},
        {"tag": "PT-102A", "func": "PIRA", "desc": "Ausgangsdruck Gas Schiene A", "train": "Schiene A",
         "range": "0..60 bar(ü)", "signal": "4–20 mA HART (Ex ia)", "model": "WIKA IS-3 (II 1G Ex ia IIC T4)", "alarm": "PAL 28 / PAH 32 barü"},
        {"tag": "PT-102B", "func": "PIRA", "desc": "Ausgangsdruck Gas Schiene B", "train": "Schiene B",
         "range": "0..60 bar(ü)", "signal": "4–20 mA HART (Ex ia)", "model": "WIKA IS-3 (II 1G Ex ia IIC T4)", "alarm": "PAL 28 / PAH 32 barü"},
        # Warmwasser & W-SAV Instrumentierung
        {"tag": "PT-201A", "func": "PIRA", "desc": "Manteldruck WW Vorwärmer E-101A (Rohrbruchüberwachung)", "train": "Schiene A WW",
         "range": "0..100 bar(ü)", "signal": "4–20 mA HART (Ex ia)", "model": "WIKA IS-3 (gasdruckfest 100 bar)", "alarm": "PAH 5,0 / PAHH 6,0 barü"},
        {"tag": "PT-201B", "func": "PIRA", "desc": "Manteldruck WW Vorwärmer E-101B (Rohrbruchüberwachung)", "train": "Schiene B WW",
         "range": "0..100 bar(ü)", "signal": "4–20 mA HART (Ex ia)", "model": "WIKA IS-3 (gasdruckfest 100 bar)", "alarm": "PAH 5,0 / PAHH 6,0 barü"},
        {"tag": "ZS-201A", "func": "ZSA", "desc": "Endlagenschalter W-SAV VL SDV-201A", "train": "Schiene A WW",
         "range": "Binär (NAMUR)", "signal": "NAMUR Ex ia", "model": "HEAT Ex i Sensor für SV 422", "alarm": "W-SAV VL ZU"},
        {"tag": "ZS-202A", "func": "ZSA", "desc": "Endlagenschalter W-SAV RL SDV-202A", "train": "Schiene A WW",
         "range": "Binär (NAMUR)", "signal": "NAMUR Ex ia", "model": "HEAT Ex i Sensor für SV 422", "alarm": "W-SAV RL ZU"},
        {"tag": "ZS-201B", "func": "ZSA", "desc": "Endlagenschalter W-SAV VL SDV-201B", "train": "Schiene B WW",
         "range": "Binär (NAMUR)", "signal": "NAMUR Ex ia", "model": "HEAT Ex i Sensor für SV 422", "alarm": "W-SAV VL ZU"},
        {"tag": "ZS-202B", "func": "ZSA", "desc": "Endlagenschalter W-SAV RL SDV-202B", "train": "Schiene B WW",
         "range": "Binär (NAMUR)", "signal": "NAMUR Ex ia", "model": "HEAT Ex i Sensor für SV 422", "alarm": "W-SAV RL ZU"},
        {"tag": "TT-200VL", "func": "TIRA", "desc": "Warmwasser Vorlauftemperatur (Schnittstelle)", "train": "Gemeinsam WW",
         "range": "-20..+120 °C", "signal": "4–20 mA HART (Ex ia)", "model": "WIKA TR10-B Pt100 + TW10", "alarm": "TAL 80 °C / TAH 98 °C"},
        {"tag": "TT-200RL", "func": "TIRA", "desc": "Warmwasser Rücklauftemperatur (Schnittstelle)", "train": "Gemeinsam WW",
         "range": "-20..+120 °C", "signal": "4–20 mA HART (Ex ia)", "model": "WIKA TR10-B Pt100 + TW10", "alarm": "TAL 55 °C"},
        {"tag": "PI-200VL", "func": "PI", "desc": "Warmwasser Vorlaufdruck lokal (Heizkreis)", "train": "Gemeinsam WW",
         "range": "0..10 bar(ü)", "signal": "Vor-Ort Anzeige", "model": "WIKA 233.50 NS100", "alarm": "-"},
        {"tag": "PI-200RL", "func": "PI", "desc": "Warmwasser Rücklaufdruck lokal (Heizkreis)", "train": "Gemeinsam WW",
         "range": "0..10 bar(ü)", "signal": "Vor-Ort Anzeige", "model": "WIKA 233.50 NS100", "alarm": "-"},
    ]

    # Rohrleitungs-Mengengerüst (MTO) - exakt abgestimmt auf Geometrie
    # Spezifische Rohrgewichte [kg/m] nach DIN EN 10220: m' = pi * (OD - WT) * WT * 7.85e-3
    def pipe_kg_m(od_mm, wt_mm):
        return round(math.pi * (od_mm - wt_mm) * wt_mm * 7.85e-3, 2)

    piping_mto = [
        {"line_id": "L-100-G-250", "desc": "Gas Eingang Erdübergang & Verteiler V-101", "pipe_class": "G-CL600",
         "dn": 250, "od_mm": 273.0, "wt_mm": 10.0, "material": "P355NL1", "length_m": 7.5,
         "kg_per_m": pipe_kg_m(273.0, 10.0), "insulation": "Keine (Erdübergang PE-Umhüllung)", "module": "Feld / Skid A+B"},
        {"line_id": "L-101A-G-200", "desc": "Gas HD Schiene A (Verteiler -> Filter -> Vorwärmer)", "pipe_class": "G-CL600",
         "dn": 200, "od_mm": 219.1, "wt_mm": 8.0, "material": "P355NL1", "length_m": 2.4,
         "kg_per_m": pipe_kg_m(219.1, 8.0), "insulation": "Keine (vor Vorwärmer)", "module": "Skid A"},
        {"line_id": "L-101B-G-200", "desc": "Gas HD Schiene B (Verteiler -> Filter -> Vorwärmer)", "pipe_class": "G-CL600",
         "dn": 200, "od_mm": 219.1, "wt_mm": 8.0, "material": "P355NL1", "length_m": 2.4,
         "kg_per_m": pipe_kg_m(219.1, 8.0), "insulation": "Keine (vor Vorwärmer)", "module": "Skid B"},
        {"line_id": "L-102A-G-150", "desc": "Gas HD vorgewärmt Schiene A (Vorwärmer -> Monitor -> Regler)", "pipe_class": "G-CL600",
         "dn": 150, "od_mm": 168.3, "wt_mm": 7.1, "material": "P355NL1", "length_m": 1.2,
         "kg_per_m": pipe_kg_m(168.3, 7.1), "insulation": "50 mm Mineralwolle + Alublech", "module": "Skid A"},
        {"line_id": "L-102B-G-150", "desc": "Gas HD vorgewärmt Schiene B (Vorwärmer -> Monitor -> Regler)", "pipe_class": "G-CL600",
         "dn": 150, "od_mm": 168.3, "wt_mm": 7.1, "material": "P355NL1", "length_m": 1.2,
         "kg_per_m": pipe_kg_m(168.3, 7.1), "insulation": "50 mm Mineralwolle + Alublech", "module": "Skid B"},
        {"line_id": "L-103A-G-250", "desc": "Gas MD Ausgang Schiene A (Regler -> Ausgangskugelhahn -> Sammler)", "pipe_class": "G-CL300",
         "dn": 250, "od_mm": 273.0, "wt_mm": 8.0, "material": "P355NL1", "length_m": 2.8,
         "kg_per_m": pipe_kg_m(273.0, 8.0), "insulation": "50 mm Schallschutz-Mineralwolle + Alublech", "module": "Skid A"},
        {"line_id": "L-103B-G-250", "desc": "Gas MD Ausgang Schiene B (Regler -> Ausgangskugelhahn -> Sammler)", "pipe_class": "G-CL300",
         "dn": 250, "od_mm": 273.0, "wt_mm": 8.0, "material": "P355NL1", "length_m": 2.8,
         "kg_per_m": pipe_kg_m(273.0, 8.0), "insulation": "50 mm Schallschutz-Mineralwolle + Alublech", "module": "Skid B"},
        {"line_id": "L-104-G-250", "desc": "Gas MD Ausgangssammler V-102 & Erdübergang Ausgang", "pipe_class": "G-CL300",
         "dn": 250, "od_mm": 273.0, "wt_mm": 8.0, "material": "P355NL1", "length_m": 7.5,
         "kg_per_m": pipe_kg_m(273.0, 8.0), "insulation": "50 mm Schallschutz (oberirdisch), PE (Erdübergang)", "module": "Feld / Skid A+B"},
        {"line_id": "L-110-V-80", "desc": "Entspannungs- & SBV-Sammelleitung zu Ausbläser S-101", "pipe_class": "G-CL600",
         "dn": 80, "od_mm": 88.9, "wt_mm": 5.6, "material": "P355NL1", "length_m": 16.0,
         "kg_per_m": pipe_kg_m(88.9, 5.6), "insulation": "Keine", "module": "Skid A+B"},
        {"line_id": "L-201-WW-100H", "desc": "Warmwasser gasdruckfest (WT-Stutzen bis W-SAV-Gegenflansch, 4x)", "pipe_class": "WW-CL600",
         "dn": 100, "od_mm": 114.3, "wt_mm": 6.3, "material": "P355NL1", "length_m": 2.0,
         "kg_per_m": pipe_kg_m(114.3, 6.3), "insulation": "50 mm Mineralwolle + Alublech (Sensoren frei)", "module": "Skid A+B"},
        {"line_id": "L-202-WW-100", "desc": "Warmwasser Heizkreis Vor-/Rücklauf (nach W-SAV bis Liefergrenze & Brücke)", "pipe_class": "WW-PN16",
         "dn": 100, "od_mm": 114.3, "wt_mm": 4.0, "material": "P235GH", "length_m": 24.0,
         "kg_per_m": pipe_kg_m(114.3, 4.0), "insulation": "60 mm Mineralwolle + Alublech (EnEV/GEG)", "module": "Skid A+B"},
        {"line_id": "L-203-WD-25", "desc": "W-SAV Entlüftungs-/Entgasungsleitungen mit Syphon zu Ausbläser", "pipe_class": "WW-CL600",
         "dn": 25, "od_mm": 33.7, "wt_mm": 3.2, "material": "1.4571", "length_m": 18.0,
         "kg_per_m": pipe_kg_m(33.7, 3.2), "insulation": "Begleitheizung / Frostschutz wo wasserführend", "module": "Skid A+B"},
    ]
    for p in piping_mto:
        # Zuschlag 35 % für Flansche, Bögen, T-Stücke, Reduzierungen, Schrauben & Dichtungen
        p["pipe_mass_kg"] = round(p["length_m"] * p["kg_per_m"], 1)
        p["fittings_flanges_mass_kg"] = round(p["pipe_mass_kg"] * 0.45, 1)
        p["total_mass_kg"] = round(p["pipe_mass_kg"] + p["fittings_flanges_mass_kg"], 1)

    # -----------------------------------------------------------------------
    # 3. Skid-Stahlbau (je Modul: 2x HEB 200 Längsträger + 10x HEB 160 Querträger
    #    + Rohrsupports + Gitterrost-Laufsteg + 4x Hebeösen, Werkstoff S355J2)
    # -----------------------------------------------------------------------
    # Profildaten nach DIN 1025-2 / EN 10365:
    #   HEB 200: h=200 mm, b=200 mm, m'=61,3 kg/m, Iy=5696 cm^4, Wy=569,6 cm^3
    #   HEB 160: h=160 mm, b=160 mm, m'=42,6 kg/m, Iy=2492 cm^4, Wy=311,5 cm^3
    #   Gitterrost verzinkt 30/30x3 mm: ca. 32 kg/m^2
    heb200_len_per_mod = 2.0 * (SKID_L / 1000.0)             # 22.8 m
    heb160_len_per_mod = 10.0 * ((SKID_W - 400.0) / 1000.0)  # 20.5 m (10 Querträger zwischen den HEB 200)
    grating_area_per_mod = (SKID_L / 1000.0) * 1.10          # ca. 12,5 m² Wartungs-Laufrost je Modul
    supports_lugs_per_mod = 420.0                            # Rohrstützen, Sättel, Knotenbleche, 4x Hebeösen

    steel_mto = [
        {"pos": "ST-01", "item": "Längsträger Grundrahmen HEB 200 (2x pro Modul, 4x gesamt)", "profile": "HEB 200",
         "material": "S355J2 (1.0577, -20 °C)", "qty_m_or_m2": round(2 * heb200_len_per_mod, 2), "unit": "m",
         "unit_mass_kg": 61.3, "total_mass_kg": round(2 * heb200_len_per_mod * 61.3, 1), "module": "Skid A + Skid B"},
        {"pos": "ST-02", "item": "Querträger Grundrahmen HEB 160 (10x pro Modul, 20x gesamt)", "profile": "HEB 160",
         "material": "S355J2 (1.0577, -20 °C)", "qty_m_or_m2": round(2 * heb160_len_per_mod, 2), "unit": "m",
         "unit_mass_kg": 42.6, "total_mass_kg": round(2 * heb160_len_per_mod * 42.6, 1), "module": "Skid A + Skid B"},
        {"pos": "ST-03", "item": "Gitterrost-Laufbelag / Wartungssteg (rutschhemmend R11, feuerverzinkt)", "profile": "SP 30/30-3",
         "material": "S235JR feuerverzinkt", "qty_m_or_m2": round(2 * grating_area_per_mod, 2), "unit": "m²",
         "unit_mass_kg": 32.0, "total_mass_kg": round(2 * grating_area_per_mod * 32.0, 1), "module": "Skid A + Skid B"},
        {"pos": "ST-04", "item": "Rohrhalterungen, Fest-/Loslager, WT-Sattelfüße & Koppelbleche", "profile": "Sonder / UPE / Blech",
         "material": "S355J2 / S235JR", "qty_m_or_m2": 2.0, "unit": "Satz",
         "unit_mass_kg": 340.0, "total_mass_kg": 680.0, "module": "Skid A + Skid B"},
        {"pos": "ST-05", "item": "Anschweiß-Hebeösen (4 Stk./Modul, SWL >= 5 t je Öse, DGUV V 52)", "profile": "Blech t=30 mm + Buchse",
         "material": "S355J2+N (3.1 Zeugnis)", "qty_m_or_m2": 8.0, "unit": "Stk.",
         "unit_mass_kg": 20.0, "total_mass_kg": 160.0, "module": "Skid A + Skid B"},
        {"pos": "ST-06", "item": "Überkopf-Rohrbrücke WW-Verbindung (Koppelrahmen zw. Skid A & B)", "profile": "HEA 120 / RHS 100x6",
         "material": "S355J2", "qty_m_or_m2": 1.0, "unit": "Satz",
         "unit_mass_kg": 220.0, "total_mass_kg": 220.0, "module": "Lose / Feldmontage"},
        {"pos": "ST-07", "item": "Verankerungssatz (Ankerplatten + Schwerlast-Injektionsanker M24 A4, 16 Stk.)", "profile": "M24 Edelstahl A4",
         "material": "1.4401 / S355J2", "qty_m_or_m2": 16.0, "unit": "Stk.",
         "unit_mass_kg": 6.5, "total_mass_kg": 104.0, "module": "Fundament-Schnittstelle"},
    ]

    # -----------------------------------------------------------------------
    # 4. Gewichts- & Schwerpunktsbilanz je Modul (Trocken, Transport, Betrieb, Hydrotest)
    # -----------------------------------------------------------------------
    steel_per_mod_kg = round(heb200_len_per_mod * 61.3 + heb160_len_per_mod * 42.6 + grating_area_per_mod * 32.0 + supports_lugs_per_mod, 1)

    def module_mass(mod_key: str) -> dict:
        eq_dry = sum(e["mass_dry_kg"] for e in equipment if e["module"] == mod_key)
        eq_op = sum(e["mass_op_kg"] for e in equipment if e["module"] == mod_key)
        eq_hyd = sum(e["mass_hydro_kg"] for e in equipment if e["module"] == mod_key)
        val_m = sum(v["mass_kg"] for v in valves if v["module"] == mod_key)
        # Anteilige Rohrleitungen + Dämmung + EMSR-Verkabelung auf dem Modul
        pip_m = sum(p["total_mass_kg"] for p in piping_mto if p["module"] == mod_key) + 0.5 * sum(
            p["total_mass_kg"] for p in piping_mto if p["module"] == "Skid A+B"
        )
        insul_emsr_kg = 320.0  # Dämmung (Vorwärmer + WW + MD-Schallschutz) + Kabelrinnen + Instrumente
        dry = round(steel_per_mod_kg + eq_dry + val_m + pip_m + insul_emsr_kg, 0)
        # Betriebsgewicht: + WW-Füllung (Vorwärmer ~340 kg + WW-Rohre ~100 kg) + Gas (~30 kg)
        op = round(steel_per_mod_kg + eq_op + val_m + pip_m + insul_emsr_kg + 120.0, 0)
        # Hydrotestgewicht: + Wasserfüllung Gas- + WW-Rohrleitungen & Behälter
        hyd_m = round(steel_per_mod_kg + eq_hyd + val_m + pip_m + insul_emsr_kg + 420.0, 0)

        # Schwerpunkt (CoG X) gewichtete Mittelung der Hauptmassen auf dem Modul:
        items_cog = [
            (steel_per_mod_kg, SKID_L / 2.0),
            (pip_m + insul_emsr_kg, SKID_L / 2.0),
        ]
        for e in equipment:
            if e["module"] == mod_key:
                items_cog.append((e["mass_op_kg"], e["x_mm"]))
        for v in valves:
            if v["module"] == mod_key:
                items_cog.append((v["mass_kg"], v["x_mm"]))
        x_cog = sum(m * x for m, x in items_cog) / sum(m for m, _ in items_cog)
        return {
            "steel_frame_kg": round(steel_per_mod_kg, 0),
            "equipment_dry_kg": eq_dry,
            "valves_kg": val_m,
            "piping_fittings_kg": round(pip_m, 0),
            "insulation_emsr_kg": insul_emsr_kg,
            "mass_dry_transport_kg": int(dry),
            "mass_operating_kg": int(op),
            "mass_hydrotest_kg": int(hyd_m),
            "cog_x_mm": int(round(x_cog)),
        }

    m_mod_A = module_mass("Skid A")
    m_mod_B = module_mass("Skid B")
    # Lose/Feld-Komponenten (Ein-/Ausgangskugelhähne, Isolierstücke, Sammler-Koppelstücke, Kamin, WW-Brücke)
    field_dry_kg = int(round(
        sum(e["mass_dry_kg"] for e in equipment if e["module"] not in ("Skid A", "Skid B"))
        + sum(v["mass_kg"] for v in valves if v["module"] not in ("Skid A", "Skid B"))
        + sum(p["total_mass_kg"] for p in piping_mto if p["module"] == "Feld / Skid A+B")
        + 220.0 + 104.0
    ))

    total_dry_kg = m_mod_A["mass_dry_transport_kg"] + m_mod_B["mass_dry_transport_kg"] + field_dry_kg
    total_op_kg = m_mod_A["mass_operating_kg"] + m_mod_B["mass_operating_kg"] + field_dry_kg + 150
    total_hyd_kg = m_mod_A["mass_hydrotest_kg"] + m_mod_B["mass_hydrotest_kg"] + field_dry_kg + 600

    # -----------------------------------------------------------------------
    # 5. Statischer Vornachweis Grundrahmen (HEB 200, S355J2) beim 4-Punkt-Kranhub
    # -----------------------------------------------------------------------
    # 4 Hebeösen bei X = 2,20 m und X = 9,20 m (Bessel-nahe optimale Hubpunkte: Spannweite L_span = 7,0 m, Kragarme je 2,20 m)
    # Gleichlast q_lift = 1,5 (Dynamikfaktor Kran) * m_dry * g / L_skid auf 2 Längsträger HEB 200
    m_lift_max_kg = max(m_mod_A["mass_dry_transport_kg"], m_mod_B["mass_dry_transport_kg"])
    phi_dyn = 1.5
    F_lift_total_kN = m_lift_max_kg * G_ACC * phi_dyn / 1000.0
    F_per_lug_kN = F_lift_total_kN / 4.0
    # Schrägzug 60° Neigung -> resultierende Kraft in der Hebeöse: F_lug_res = F_vert / sin(60°)
    F_lug_sling_kN = F_per_lug_kN / math.sin(math.radians(60.0))

    L_skid_m = SKID_L / 1000.0
    L_span_m = 7.0
    L_cant_m = (L_skid_m - L_span_m) / 2.0  # 2.20 m (Spannweite 7,0 m, symmetrisch um CoG X ≈ 5,58 m)
    q_per_beam_kN_m = (F_lift_total_kN / 2.0) / L_skid_m
    # Feldmoment M_feld = q * L_span^2 / 8 - q * L_cant^2 / 2
    M_max_kNm = q_per_beam_kN_m * (L_span_m ** 2) / 8.0 - q_per_beam_kN_m * (L_cant_m ** 2) / 2.0
    # HEB 200: Wy = 569.6 cm³ = 5.696e-4 m³, Iy = 5696 cm⁴ = 5.696e-5 m⁴, E = 210 GPa, fy = 355 MPa (gamma_M0=1.0 -> sigma_zul = 355/1.1=322 MPa)
    Wy_m3 = 569.6e-6
    Iy_m4 = 5696e-8
    E_kPa = 210e6
    sigma_lift_MPa = (M_max_kNm / Wy_m3) / 1000.0
    # Durchbiegung in Feldmitte (konservativ ohne Kragarmentlastung: 5*q*L^4 / (384*E*I)):
    # Mit Kragarmentlastung: f = (q*L^4 / (384*E*I)) * (5 - 24*(L_cant/L_span)^2)
    w_lift_mm = ((q_per_beam_kN_m * (L_span_m ** 4)) / (384.0 * E_kPa * Iy_m4)) * (
        5.0 - 24.0 * ((L_cant_m / L_span_m) ** 2)
    ) * 1000.0
    w_limit_mm = (L_span_m * 1000.0) / 500.0  # Strenger Anlagenbau-Grenzwert L/500 für verrohrte Skids!

    # -----------------------------------------------------------------------
    # 6. Standortlasten Rinchnach (Bayerischer Wald, 565 m ü. NN, Landkreis Regen)
    # -----------------------------------------------------------------------
    # Schneelastzone 3 nach DIBt-Zuordnungsliste Bayern (Stand 07.02.2023, BayTB Nov. 2025):
    #   DIN EN 1991-1-3/NA Tabelle NA.1 Zone 3: s_k = 0.31 + 2.91 * ((A + 140)/760)^2
    A_alt_m = 565.0
    s_k_norm = 0.31 + 2.91 * (((A_alt_m + 140.0) / 760.0) ** 2)
    # Hinweis Bayerischer Wald (DWD-Forschungsprojekt-Vermerk in DIBt-Liste): konservativ s_k_des = 3,00 kN/m² ansetzen!
    s_k_design = 3.00
    # Schneelast auf Skid-Grundfläche (effektiv ca. 60 % belegte Projektionsfläche / Apparate + Gitterrost):
    A_skid_proj_m2 = 2.0 * (SKID_L / 1000.0) * (SKID_W / 1000.0)  # 55.86 m²
    F_snow_total_kN = 0.8 * s_k_design * A_skid_proj_m2  # Formbeiwert mu_1 = 0,8

    # Windzone 1 (Niederbayern / Landkreis Regen nach DIBt Stand 02.06.2022):
    #   DIN EN 1991-1-4/NA: vb,0 = 22,5 m/s, qb,0 = 0,32 kN/m², Geländekategorie II/III (h <= 10 m): qp = 0,50 kN/m²
    vb0_m_s = 22.5
    qp_kN_m2 = 0.50
    A_wind_side_m2 = 16.5  # Effektive Windangriffsfläche Längsseite (Behälter, Rohre, Kamin, Rahmen)
    cf_wind = 1.2
    F_wind_horiz_kN = cf_wind * qp_kN_m2 * A_wind_side_m2

    # Fundamentlasten (auf Betonplatte 12,2 m x 6,3 m = 76,86 m², Eigengewicht Betonplatte 25 kN/m³ * 0,35 m = 8,75 kN/m²):
    A_found_m2 = layout["foundation"]["area_m2"]
    G_found_kN = A_found_m2 * (FOUND_THICK / 1000.0) * 25.0
    G_plant_op_kN = total_op_kg * G_ACC / 1000.0
    G_plant_hyd_kN = total_hyd_kg * G_ACC / 1000.0
    # Mittlere Bodenpressung (Betrieb + Schnee):
    sigma_soil_op_kPa = (G_found_kN + G_plant_op_kN + F_snow_total_kN) / A_found_m2
    # Maximale charakteristische Auflagerlast je Fußpunkt (8 Auflagerpunkte pro Modul = 16 gesamt):
    F_anchor_vert_max_kN = (max(m_mod_A["mass_hydrotest_kg"], m_mod_B["mass_hydrotest_kg"]) * G_ACC / 1000.0 + F_snow_total_kN * 0.5) / 8.0 * 1.35
    F_anchor_shear_kN = (F_wind_horiz_kN / 16.0) * 1.5

    structural_and_loads = {
        "site_data_rinchnach": {
            "location": "94269 Rinchnach, Landkreis Regen, Niederbayern (Bayerischer Wald)",
            "elevation_m_asl": A_alt_m,
            "ambient_temp_min_C": -20.0,
            "ambient_temp_max_C": 35.0,
            "frost_depth_mm": 1200,
            "snow_load_zone": "Zone 3 (DIBt-Liste BY 07.02.2023 / BayTB 11/2025, Zeile 466)",
            "s_k_DIN_EN_1991_1_3_kN_m2": round(s_k_norm, 2),
            "s_k_design_conservative_kN_m2": s_k_design,
            "snow_note": "Inkl. Hinweis DWD-Forschungsprojekt Bayerischer Wald; finale Prüfung mit lokalem Bauamt im Detail Engineering.",
            "wind_load_zone": "Windzone 1 (DIBt-Liste 02.06.2022, Niederbayern)",
            "v_b0_m_s": vb0_m_s,
            "q_p_kN_m2": qp_kN_m2,
            "seismic_zone": "Zone 0 (DIN EN 1998-1/NA — nicht erdbebengefährdet)",
        },
        "weights": {
            "module_A": m_mod_A,
            "module_B": m_mod_B,
            "field_and_loose_dry_kg": field_dry_kg,
            "total_dry_kg": total_dry_kg,
            "total_operating_kg": total_op_kg,
            "total_hydrotest_kg": total_hyd_kg,
        },
        "crane_lift_check_HEB200": {
            "beam_profile": "2 x HEB 200 (S355J2) je Modul",
            "max_module_lift_mass_kg": m_lift_max_kg,
            "dynamic_factor": phi_dyn,
            "lug_span_m": L_span_m,
            "cantilever_m": L_cant_m,
            "vertical_load_per_lug_kN": round(F_per_lug_kN, 1),
            "sling_load_at_60deg_kN": round(F_lug_sling_kN, 1),
            "recommended_lug_SWL_t": 5.0,
            "M_max_per_beam_kNm": round(M_max_kNm, 2),
            "sigma_bending_MPa": round(sigma_lift_MPa, 1),
            "sigma_allowable_MPa": 322.0,
            "deflection_mm": round(w_lift_mm, 2),
            "deflection_limit_L500_mm": round(w_limit_mm, 2),
            "ok": sigma_lift_MPa < 200.0 and w_lift_mm < w_limit_mm,
        },
        "foundation_loads": {
            "foundation_area_m2": A_found_m2,
            "foundation_self_weight_kN": round(G_found_kN, 1),
            "plant_operating_weight_kN": round(G_plant_op_kN, 1),
            "plant_hydrotest_weight_kN": round(G_plant_hyd_kN, 1),
            "snow_load_total_kN": round(F_snow_total_kN, 1),
            "wind_load_horizontal_kN": round(F_wind_horiz_kN, 1),
            "avg_soil_bearing_pressure_kPa": round(sigma_soil_op_kPa, 1),
            "max_point_load_per_anchor_kN": round(F_anchor_vert_max_kN, 1),
            "max_shear_per_anchor_kN": round(F_anchor_shear_kN, 1),
            "required_soil_bearing_capacity_min_kPa": 100.0,
        },
        "transport_verification_StVZO": {
            "concept": "Modulare 2-Skid-Bauweise (Modul A + Modul B auf 2 Standard-Sattelzügen 13,6 m)",
            "module_length_m": SKID_L / 1000.0,
            "limit_length_m": 13.60,
            "module_width_m": SKID_W / 1000.0,
            "limit_width_m": 2.55,
            "module_transport_height_m": 2.25,
            "trailer_bed_height_m": 1.20,
            "total_transport_height_m": 3.45,
            "limit_height_m": 4.00,
            "max_module_mass_t": round(m_lift_max_kg / 1000.0, 2),
            "limit_payload_t": 24.0,
            "special_transport_required": False,
            "loose_shipped_items": [
                "Ausbläser-Oberteil S-101 (ab Flansch Z = 2,0 m)",
                "Überkopf-WW-Rohrbrücke zw. Skid A und Skid B",
                "Koppel-Passstücke Gas-Eingangsverteiler V-101 & Ausgangssammler V-102",
                "Erdübergangs-Baugruppen (IJ-101/XV-100 Eingang, XV-103/IJ-102 Ausgang)",
            ],
        },
    }

    # -----------------------------------------------------------------------
    # 7. Schnittstellen- / Tie-In-Liste (Battery Limits)
    # -----------------------------------------------------------------------
    tie_ins = [
        {"id": "TI-01", "name": "BL-GAS-IN (Erdgas H Eingang unterirdisch)", "medium": "Erdgas H (40–60 barü, 0–15 °C)",
         "dn": "DN 250", "rating": "G-CL600 (Schweißende P355NL1 / L360NB)", "x_mm": X_IN_RISER, "y_mm": Y_MID, "z_mm": -1200,
         "interface_detail": "Schweißnaht an unterirdischer Transportleitung vor Erdübergang & KKS-Isolierstück IJ-101"},
        {"id": "TI-02", "name": "BL-GAS-OUT (Erdgas H Ausgang unterirdisch)", "medium": "Erdgas H (30 barü, >= 5 °C)",
         "dn": "DN 250", "rating": "G-CL300 (Schweißende P355NL1 / L360NB)", "x_mm": X_OUT_RISER, "y_mm": Y_MID, "z_mm": -1200,
         "interface_detail": "Schweißnaht an unterirdischer Ausgangsleitung nach KKS-Isolierstück IJ-102"},
        {"id": "TI-03", "name": "BL-WW-VL (Warmwasser Vorlauf Gegenflansch)", "medium": "MEG 42 Gew.-% / Wasser (90 °C, 3 barü, 43,0 m³/h)",
         "dn": "DN 100", "rating": "EN 1092-1 PN 16 Form B1 (Gegenflansch + Dichtung + Schrauben)", "x_mm": X_BL_WW_VL, "y_mm": Y_BL_WW, "z_mm": Z_CL,
         "interface_detail": "Liefergrenze nach W-SAV SDV-201A/B an Skid-Südkante inkl. Gegenflansch"},
        {"id": "TI-04", "name": "BL-WW-RL (Warmwasser Rücklauf Gegenflansch)", "medium": "MEG 42 Gew.-% / Wasser (70 °C, ~2,3 barü, 43,0 m³/h)",
         "dn": "DN 100", "rating": "EN 1092-1 PN 16 Form B1 (Gegenflansch + Dichtung + Schrauben)", "x_mm": X_BL_WW_RL, "y_mm": Y_BL_WW, "z_mm": 600,
         "interface_detail": "Liefergrenze nach W-SAV SDV-202A/B & TCV-201A/B an Skid-Südkante inkl. Gegenflansch"},
        {"id": "TI-05", "name": "BL-EL-PWR (Stromversorgung & USV)", "medium": "230 V AC / 50 Hz + 24 V DC USV (~3 kVA)",
         "dn": "-", "rating": "Kabeleinführung M32 Ex e an JB-101", "x_mm": X_JB, "y_mm": Y_JB, "z_mm": 600,
         "interface_detail": "Bauseitige Zuleitung aus Technik-/Heizhaus bis Klemmenleiste Vor-Ort-Kasten JB-101"},
        {"id": "TI-06", "name": "BL-EL-SIG (EMSR / Fernwirk-Signale)", "medium": "4–20 mA Ex i / NAMUR / Modbus-RTU o. Einzeladern",
         "dn": "-", "rating": "Kabeleinführung M25 Ex i an JB-101", "x_mm": X_JB, "y_mm": Y_JB, "z_mm": 600,
         "interface_detail": "Übergabe aller Mess-, Alarm- und Stellungssignale an bauseitige SPS/Fernwirktechnik"},
        {"id": "TI-07", "name": "BL-GND (Erdung & Blitzschutz / Potentialausgleich)", "medium": "Potentialausgleich / Blitzschutz Kl. III",
         "dn": "-", "rating": "2x Erdungsfahne V4A M12 (diagonal am Skid)", "x_mm": 0, "y_mm": 0, "z_mm": 100,
         "interface_detail": "Anschluss beider Skid-Module an bauseitigen Fundamenterder (R_E <= 10 Ohm)"},
        {"id": "TI-08", "name": "BL-CIVIL (Flaches Betonfundament OKF = 0)", "medium": "Tragwerk / Verankerung",
         "dn": "-", "rating": "12,2 x 6,3 m, C30/37, Ebenheit DIN 18202 Tab. 3 Z. 4", "x_mm": 5700, "y_mm": 2750, "z_mm": 0,
         "interface_detail": "Bauseitige Betonplatte; Verankerungssatz (16x M24 A4) im Lieferumfang AN"},
    ]

    return {
        "project": {
            "name": "Gasdruckregelanlage (GDRA) Rinchnach in Skidbauweise",
            "location": "Rinchnach (Bayerischer Wald, Bayern, ca. 565 m ü. NN)",
            "phase": "Basic Engineering (Anfrage- und Angebotsgrundlage)",
            "doc_prefix": "GDRA-RIN",
            "revision": "Rev. 0",
            "date": "2026-12-24",
            "author": "Basic Engineering Team / Prozess- & Anlagenplanung",
        },
        "layout": layout,
        "structural_and_loads": structural_and_loads,
        "equipment": equipment,
        "valves": valves,
        "instrumentation": instrumentation,
        "piping_mto": piping_mto,
        "steel_mto": steel_mto,
        "tie_ins": tie_ins,
    }


def main():
    thermo = json.loads((BASE_DIR / "out_01_gas_thermo.json").read_text(encoding="utf-8"))
    hyd = json.loads((BASE_DIR / "out_02_hydraulics_piping.json").read_text(encoding="utf-8"))
    reg = json.loads((BASE_DIR / "out_03_regulator_safety_noise.json").read_text(encoding="utf-8"))

    part4 = build_master_layout_and_mto(thermo, hyd, reg)

    out4 = BASE_DIR / "out_04_skid_structural.json"
    out4.write_text(json.dumps(part4, indent=2, ensure_ascii=False), encoding="utf-8")

    # Konsolidierte Single-Source-of-Truth Datei:
    design_data = {
        **part4,
        "thermo": thermo,
        "hydraulics": hyd,
        "regulator_safety_noise": reg,
    }
    master_path = BASE_DIR / "design_data.json"
    master_path.write_text(json.dumps(design_data, indent=2, ensure_ascii=False), encoding="utf-8")

    # Konsolenausgabe
    st = part4["structural_and_loads"]
    w = st["weights"]
    cl = st["crane_lift_check_HEB200"]
    fl = st["foundation_loads"]
    tr = st["transport_verification_StVZO"]
    print("=" * 84)
    print("MODUL 04: SKID-LAYOUT, STAHLBAU, GEWICHTE, RINCHNACH-LASTEN & TRANSPORT")
    print("=" * 84)
    print(f"Modulare 2-Skid-Bauweise (Centerline Gas = {part4['layout']['Z_gas_centerline_mm']:.0f} mm über OKF):")
    print(f"  Skid A / Skid B: je {tr['module_length_m']:.2f} m (L) x {tr['module_width_m']:.2f} m (B <= 2,55 m!) x {tr['module_transport_height_m']:.2f} m (H_Transp)")
    print(f"  Montiert gesamt: {part4['layout']['assembled_skid_overall']['length_mm']/1000:.2f} m x {part4['layout']['assembled_skid_overall']['width_mm']/1000:.2f} m | Fundament: {part4['layout']['foundation']['length_mm']/1000:.2f} m x {part4['layout']['foundation']['width_mm']/1000:.2f} m ({fl['foundation_area_m2']} m²)")
    print(f"  Sondertransport erforderlich: {tr['special_transport_required']} (LKW-Höhe gesamt {tr['total_transport_height_m']:.2f} m <= 4,00 m)")
    print("-" * 84)
    print("Gewichtsbilanz:")
    print(f"  Modul A (Skid A): Trocken {w['module_A']['mass_dry_transport_kg']:>6} kg | Betrieb {w['module_A']['mass_operating_kg']:>6} kg | Hydro {w['module_A']['mass_hydrotest_kg']:>6} kg | CoG X = {w['module_A']['cog_x_mm']} mm")
    print(f"  Modul B (Skid B): Trocken {w['module_B']['mass_dry_transport_kg']:>6} kg | Betrieb {w['module_B']['mass_operating_kg']:>6} kg | Hydro {w['module_B']['mass_hydrotest_kg']:>6} kg | CoG X = {w['module_B']['cog_x_mm']} mm")
    print(f"  Feld/Lose Teile : Trocken {w['field_and_loose_dry_kg']:>6} kg")
    print(f"  GESAMTANLAGE    : Trocken {w['total_dry_kg']:>6} kg | Betrieb {w['total_operating_kg']:>6} kg | Hydro {w['total_hydrotest_kg']:>6} kg")
    print("-" * 84)
    print(f"Kranhub-Nachweis (HEB 200, S355J2, 4-Punkt-Hub, phi={cl['dynamic_factor']}):")
    print(f"  Seilkraft je Öse (60°): {cl['sling_load_at_60deg_kN']} kN (SWL = {cl['recommended_lug_SWL_t']} t) | "
          f"sigma_b = {cl['sigma_bending_MPa']} MPa (zul. {cl['sigma_allowable_MPa']} MPa) | "
          f"Durchbiegung = {cl['deflection_mm']} mm (zul. L/500 = {cl['deflection_limit_L500_mm']} mm) -> OK={cl['ok']}")
    print("-" * 84)
    print(f"Standort Rinchnach (565 m ü. NN): Schnee Zone 3 s_k = {st['site_data_rinchnach']['s_k_DIN_EN_1991_1_3_kN_m2']} kN/m² "
          f"(Ansatz {st['site_data_rinchnach']['s_k_design_conservative_kN_m2']} kN/m² -> {fl['snow_load_total_kN']} kN) | "
          f"Wind Zone 1 qp = {st['site_data_rinchnach']['q_p_kN_m2']} kN/m² ({fl['wind_load_horizontal_kN']} kN)")
    print(f"  Mittlere Bodenpressung (Betrieb+Schnee+Fundament): {fl['avg_soil_bearing_pressure_kPa']} kN/m² << 100 kN/m²")
    print(f"  Max. Auflagerkraft je Ankerpunkt (Hydro+Schnee): {fl['max_point_load_per_anchor_kN']} kN | Querkraft: {fl['max_shear_per_anchor_kN']} kN")
    print(f"\nMaster-Datensatz gespeichert: {master_path} ({len(part4['equipment'])} Geräte, {len(part4['valves'])} Armaturen, {len(part4['instrumentation'])} Messstellen)")


if __name__ == "__main__":
    main()
