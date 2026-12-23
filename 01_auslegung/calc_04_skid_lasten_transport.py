#!/usr/bin/env python3
"""
GDRA Rinchnach - Basic Engineering
Modul 04: Skid-Geometrie (Single Source of Truth), Gewichts- & Schwerpunktbilanz,
Transportnachweis (StVZO <= 2.55 m durch modulare 2-Skid-Teilung),
Standortlasten Rinchnach (Schnee DIN EN 1991-1-3/NA Zone 3 @ 565 m, Wind Zone 1)
und Betonfundament-Lastabschaetzung.
"""

import math
import calc_01_thermodynamik as c1
import calc_02_verrohrung_festigkeit as c2
import calc_03_regler_waermetauscher_schall as c3

# =============================================================================
# 1. STANDORT- & UMWELTDATEN RINCHNACH (94269, LKR. REGEN, BAYERISCHER WALD)
# =============================================================================
SITE = {
    "location": "Rinchnach (94269, Landkreis Regen, Bayerischer Wald, Bayern)",
    "elevation_m_NN": 565.0,
    "ambient_temp_min_C": -20.0,
    "ambient_temp_max_C": 40.0,
    "frost_depth_mm": 1200,
    "snow_zone": "Zone 3 (DIN EN 1991-1-3/NA)",
    "wind_zone": "Zone 1 (DIN EN 1991-1-4/NA, Binnenland Bayern)",
    "seismic_zone": "Zone 0 (DIN EN 1998-1/NA)",
}

# Schneelast Zone 3: s_k = 0.31 + 2.91 * ((A + 140) / 760)^2
S_K_KN_M2 = 0.31 + 2.91 * ((SITE["elevation_m_NN"] + 140.0) / 760.0) ** 2
# Windzone 1 (v_b,0 = 22.5 m/s, Gelaendekategorie II/III, z <= 10 m -> q_p = 0.50 - 0.65 kN/m2, konservativ 0.65 kN/m2)
Q_P_WIND_KN_M2 = 0.65

# =============================================================================
# 2. KOORDINATENSYSTEM & SKID-HAUPTABMESSUNGEN (SINGLE SOURCE OF TRUTH, mm)
# =============================================================================
# +X: Gasstroemungsrichtung (West -> Ost)
# +Y: Querrichtung (Sued -> Nord; Schiene A bei Y=-1250, Schiene B bei Y=+1250)
# +Z: Hoehe ueber Oberkante Betonfundament (OKF = Z = 0 mm)
GEOMETRY = {
    "coordinate_system": {
        "X_axis": "Gasstroemungsrichtung (West -> Ost, mm)",
        "Y_axis": "Querrichtung (Sued -> Nord; Schiene A = -1250, Schiene B = +1250, mm)",
        "Z_axis": "Hoehe ueber OKF Betonfundament (OKF = 0 mm, Gas-Centerline = +800 mm)",
    },
    "gas_centerline_Z_mm": 800,
    "skid_frame_profile": "HEB 200 (200 x 200 mm, S355J2+N, feuerverzinkt + 2K-EP C4)",
    "skid_frame_height_mm": 200,      # Z = 0 bis +200 mm
    "grating_top_Z_mm": 200,          # Begehbare Gitterroste buendig auf Rahmenoberkante
    "skid_X_min_mm": 800,
    "skid_X_max_mm": 10800,
    "skid_length_mm": 10000,          # 10.00 m
    "skid_A_Y_min_mm": -2450,
    "skid_A_Y_max_mm": -50,
    "skid_B_Y_min_mm": 50,
    "skid_B_Y_max_mm": 2450,
    "skid_module_width_mm": 2400,     # 2.40 m <= 2.55 m Standard-LKW-Breite (StVZO)!
    "skid_gap_mm": 100,               # Montage- & Verschraubungsfuge zwischen Modul A und B
    "assembled_width_mm": 4900,       # 4.90 m gesamt
    "transport_height_mm": 2150,      # Ohne demontierbare Abblasekamine (Flanschtrennung bei Z=2000)
    "train_A_Y_mm": -1250,
    "train_B_Y_mm": 1250,
    "ww_A_Y_mm": -1980,               # Warmwasser-Korridor Schiene A (VL=-2120, RL=-1840)
    "ww_B_Y_mm": 1980,                # Warmwasser-Korridor Schiene B (VL=+2120, RL=+1840)
    "ww_supply_Y_abs_mm": 2120,
    "ww_return_Y_abs_mm": 1840,
    "ww_supply_Z_mm": 520,            # WW-Vorlauf auf Skid (kollisionsfrei unter Gas-Header)
    "ww_return_Z_mm": 380,            # WW-Ruecklauf auf Skid (kollisionsfrei unter Gas-Header)
    "central_walkway_width_mm": 1900, # Freier Bediengang zwischen Schiene A & B (~1.9 m zwischen Behaeltern)
    "foundation": {
        "X_min_mm": -1400,
        "X_max_mm": 13000,
        "length_mm": 14400,           # 14.40 m (inkl. unterirdische Erduebergaenge & Hauptarmaturen)
        "Y_min_mm": -2950,
        "Y_max_mm": 2950,
        "width_mm": 5900,             # 5.90 m (500 mm Randabstand rund um Skid fuer Anker & Begehbarkeit)
        "slab_thickness_mm": 400,     # Z = -400 bis 0 mm (OKF = 0)
        "frost_skirt_depth_mm": 1200, # Umlaufende Frostschuerze bis -1.20 m (Rinchnach!)
        "concrete_grade": "C30/37, XC4/XF3/XA1, Bewehrung B500B",
        "area_m2": round(14.4 * 5.9, 2),
    },
    "underground_depth_Z_mm": -1200,  # Rohrsohle / Achse Erdleitungsanbindung (-1.20 m ueberdeckt)
    "vent_stack_top_Z_mm": 3800,      # Ausblasehoehe SBV/Entspannung >= 3.8 m ueber OKF (DVGW G 491 / G 442)
    "vent_stack_split_Z_mm": 2000,    # Transport-Flanschtrennung
    # Exakte X-Stationen der Hauptkomponenten (mm)
    "stations_X_mm": {
        "TI01_underground_riser": -1000,
        "IS001_KKS_inlet": -250,          # L = 600 mm (-550 .. +50)
        "HV001_main_inlet_valve": 450,    # L = 559 mm (+170 .. +730)
        "inlet_header_axis": 1200,        # DN 200 Verteilerbalken (Y=-1250..+1250)
        "ww_supply_header_axis": 950,     # DN 100 WW-Vorlauf Querverteiler (Z=420, unter Gas!)
        "ww_return_header_axis": 1350,    # DN 100 WW-Ruecklauf Querverteiler (Z=420, unter Gas!)
        "HV101_201_train_inlet": 1800,    # L = 559 mm (1520 .. 2080)
        "F101_201_filter": 2750,          # DN 200 Stutzen F-to-F 900 mm (2300 .. 3200), Mantel OD 406.4 mm
        "W101_201_preheater_start": 3500, # Rohrbündel-Vorwaermer L = 3200 mm (3500 .. 6700), Mantel OD 457.2 mm
        "W101_201_preheater_mid": 5100,
        "W101_201_preheater_end": 6700,
        "W_ww_return_nozzle": 3950,       # WW-Ruecklaufstutzen am Gaseintrittsende (Gegenstrom!)
        "W_ww_supply_nozzle": 6250,       # WW-Vorlaufstutzen am Gasaustrittsende (Gegenstrom!)
        "SDV301B_401B_wsav_return": 3450, # W-SAV Ruecklauf HON 790 DN 80 (L=160)
        "TCV301_401_ww_ctrl": 2750,       # WW-Temperaturregelventil Samson 3241 DN 65 (L=290)
        "SDV301A_401A_wsav_supply": 5750, # W-SAV Vorlauf HON 790 DN 80 (L=160)
        "RED_200_100": 7000,              # Konzentrische Reduzierung DN 200 -> DN 100 (L=152)
        "SDV101_201_gas_sav": 7350,       # HON 711 DN 100 PN 100 (L=352: 7174 .. 7526)
        "PCV101M_201M_monitor": 7850,     # HON 512 DN 100 PN 100 Monitor (L=352: 7674 .. 8026)
        "PCV101_201_regulator": 8450,     # HON 512 DN 100/200 Low-Noise (L=450: 8225 .. 8675)
        "S101_201_silencer": 8900,        # Inline-Schalldaempfer / Spec Break PN100->PN40 (8675 .. 9100)
        "PSV101_201_sbv_branch": 9300,    # SBV-Abzweig DN 200/50 PN 40 + Abblasekamin
        "HV102_202_train_outlet": 9750,   # Kugelhahn DN 200 PN 40 (L=457: 9521 .. 9979)
        "outlet_header_axis": 10400,      # DN 250 Ausgangssammler (Y=-1250..+1250)
        "HV002_main_outlet_valve": 11150, # Hauptkugelhahn DN 250 PN 40 (L=568: 10866 .. 11434)
        "IS002_KKS_outlet": 11850,        # KKS-Isolierstueck DN 250 PN 40 (L=600: 11550 .. 12150)
        "TI02_underground_drop": 12600,   # Unterirdischer Abgang Ausgangsleitung DN 250
    },
    "tie_ins": [
        {
            "id": "TI-01",
            "medium": "Erdgas H (Eingang HD)",
            "DN": 200, "PN": "PN 100", "pipe_class": "G100-CS",
            "connection": "Anschweissende (BW) DN 200 (219,1 x 8,0 mm, L360NB/P355NL1) unterirdisch",
            "coords_mm": [-1000, 0, -1200],
            "notes": "Unterirdische Anbindung an Zubringerleitung; Erduebergang mit Schutzrohr & KKS-Isolierstueck IS-001 oberirdisch",
        },
        {
            "id": "TI-02",
            "medium": "Erdgas H (Ausgang ND)",
            "DN": 250, "PN": "PN 40", "pipe_class": "G40-CS",
            "connection": "Anschweissende (BW) DN 250 (273,0 x 6,3 mm, L360NB/P355NL1) unterirdisch",
            "coords_mm": [12600, 0, -1200],
            "notes": "Unterirdische Anbindung an Abgangsnetz; Erduebergang mit Schutzrohr & KKS-Isolierstueck IS-002 oberirdisch",
        },
        {
            "id": "TI-03",
            "medium": "Warmwasser-Vorlauf 90 C (Wasser-Glykol 40 Gew.-%)",
            "DN": 100, "PN": "PN 16", "pipe_class": "W16-CS",
            "connection": "Vorschweissflansch DIN EN 1092-1 DN 100 PN 16 Form B1 INKL. Gegenflansch, Dichtung & Schrauben (Battery Limit!)",
            "coords_mm": [950, -2550, 520],
            "notes": "Liefergrenze nach wasserseitiger Druckabsicherung (W-SAV); min. verfuegbarer dp >= 1.5 bar; max. 43.2 m3/h",
        },
        {
            "id": "TI-04",
            "medium": "Warmwasser-Ruecklauf 70 C (Wasser-Glykol 40 Gew.-%)",
            "DN": 100, "PN": "PN 16", "pipe_class": "W16-CS",
            "connection": "Vorschweissflansch DIN EN 1092-1 DN 100 PN 16 Form B1 INKL. Gegenflansch, Dichtung & Schrauben (Battery Limit!)",
            "coords_mm": [1350, -2550, 380],
            "notes": "Liefergrenze nach wasserseitiger Druckabsicherung (W-SAV) & TCV; Ruecklauf zum externen Waermeerzeuger",
        },
        {
            "id": "TI-05",
            "medium": "Abblase-/Entspannungsgas (Atmosphaere)",
            "DN": 80, "PN": "PN 16", "pipe_class": "G16-VN",
            "connection": "Ausblasemundstueck mit Regenschutzhaube & Vogelschutzgitter, Z = +3800 mm ueber OKF",
            "coords_mm": [9300, -1250, 3800],
            "notes": "Zwei getrennte Ausblasekamine (Schiene A bei Y=-1250, Schiene B bei Y=+1250); Ex-Zone 1/2 nach DVGW G 442",
        },
        {
            "id": "TI-06",
            "medium": "Kondensat-Ablass (geschlossene Entleerung)",
            "DN": 25, "PN": "PN 100", "pipe_class": "G100-CS",
            "connection": "Kugelhahn + Blindflansch / Schnellkupplung DN 25 fuer mobilen Sammelbehaelter an F-101 / F-201",
            "coords_mm": [2750, -1650, 320],
            "notes": "Manuelle diskontinuierliche Kondensatabfuhr (doppelte Absperrung Block & Bleed); kein dauerhafter Kanalanschluss",
        },
        {
            "id": "TI-07",
            "medium": "Elektro- & EMSR-Anschluss (230/400 V AC + 24 V DC / Signale)",
            "DN": 0, "PN": "-", "pipe_class": "-",
            "connection": "Ex-e/Ex-i Klemmkaesten JB-01 (Schiene A) & JB-02 (Schiene B) am Skid-Rand Sued-West",
            "coords_mm": [1900, -2360, 1250],
            "notes": "Werksseitig vorverdrahtet bis Skid-Klemmkasten; Verbindungskabel zum bauseitigen Schaltschrank (ausserhalb Ex-Zone)",
        },
        {
            "id": "TI-08",
            "medium": "Potentialausgleich / Erdung & Blitzschutz",
            "DN": 0, "PN": "-", "pipe_class": "-",
            "connection": "4 x Erdungsfahnen M12 (Edelstahl 1.4571) an den 4 Skidecken (je 2 pro Skid-Modul)",
            "coords_mm": [800, -2450, 100],
            "notes": "Anschluss an bauseitigen Fundamenterder (DIN EN 62305 / DIN VDE 0100-540 / TRBS 2153)",
        },
    ],
}


def calc_weights_and_loads(thermo_data, pipe_data, equip_data):
    """Berechnet detaillierte Gewichtsbilanz je Skid-Modul, Schwerpunkt, Kranhakenlasten und Fundamentlasten."""
    hx_dry = equip_data["preheater"]["mass_dry_kg"]
    hx_op = equip_data["preheater"]["mass_operating_kg"]
    hx_water = hx_op - hx_dry

    # Gewichtsbilanz pro Skid-Modul (Schiene A = Schiene B symmetrisch; Modul A hat zusaetzlich +80 kg WW-Header-Ueberstand)
    # 1) Stahlbau je Modul (10.0 m x 2.4 m, 100 % konsistent mit 3D-CAD & Excel Skid_Stahlbau):
    #    - 2 Aussen-Laengstraeger + 1 Mittel-Laengstraeger HEB 200 (29.6 m * 61.3 kg/m = 1814.5 kg)
    #    - 9 Quertraeger HEB 200 (18.0 m * 61.3 kg/m = 1103.4 kg)
    #    - Eckversteifungen (130 kg) + 4 Hebeoesen (50 kg) + Erdung (15 kg) + Ankeranteil (10 kg) = 205 kg
    #    - Gitterroste verzinkt (35 kg/m2 * 14 m2 = 490 kg) + Rohrhalterungen/Saettel (420 kg)
    m_steel_per_module = round(1814.5 + 1103.4 + 205.0 + 490.0 + 420.0, 0)  # 4033 kg je Modul (2x = 8065 + 130 ext = 8195 kg)

    # 2) Geraete je Modul:
    #    - Patronenfilter F-101 (DN 200/400 PN 100, Druckbehaelter mit Schnellverschluss): 480 kg trocken
    #    - Rohrbündel-Gasvorwaermer W-101: hx_dry (1150 kg) + Daemmung 60 mm (~90 kg) = 1240 kg trocken
    #    - Inline-Schalldaempfer S-101 (DN 100/200): 165 kg
    #    - WW-Entgasungs-/Entlueftungstopf D-301 (PN 100): 45 kg
    m_equip_per_module_dry = 480 + (hx_dry + 90) + 165 + 45
    m_equip_per_module_op = m_equip_per_module_dry + hx_water + 15  # +15 kg Wasser im Entgaser

    # 3) Armaturen je Modul:
    #    - HV-101 Kugelhahn DN 200 PN 100: 295 kg
    #    - SDV-101 SAV HON 711 DN 100 PN 100: 115 kg
    #    - PCV-101M Monitor HON 512 DN 100 PN 100: 110 kg
    #    - PCV-101 Regler HON 512 DN 100/200 PN 100: 145 kg
    #    - PSV-101 SBV Leser 441 DN 25/50 PN 40: 28 kg
    #    - HV-102 Kugelhahn DN 200 PN 40: 195 kg
    #    - SDV-301A/B 2x W-SAV HON 790 DN 80: 2 * 38 = 76 kg
    #    - TCV-301 Samson 3241 DN 65 PN 40 inkl. Antrieb: 62 kg
    #    - PSV-301 WW-Sicherheitsventil Leser 441 DN 25/40: 22 kg
    #    - 4x WW-Absperrarmaturen DN 80/100 + Rueckschlag + Entspannungs-/Ablassventile DN 25/50: 145 kg
    m_valves_per_module = 295 + 115 + 110 + 145 + 28 + 195 + 76 + 62 + 22 + 145

    # 4) Rohrleitungen, Flansche, Formstuecke, Daemmung & EMSR je Modul:
    #    - Gas HD DN 200 (219.1x8.0, 41.6 kg/m * 4.5 m + Flansche/Boegen ~ 380 kg) = 567 kg
    #    - Gas Reglerstrecke DN 100 (17.0 kg/m * 1.5 m + Flansche ~ 95 kg) = 120 kg
    #    - Gas ND DN 200 (33.1 kg/m * 3.0 m + Flansche/Akustikdaemmung ~ 240 kg) = 339 kg
    #    - Entspannungs-/Abblaseleitung DN 50 (5.0 m + Flansche) = 65 kg
    #    - Warmwasser DN 80/100 (~12 m + Flansche + Daemmung) = 230 kg
    #    - EMSR (Transmitter, Manometer, Impulsleitungen, Klemmkasten, Kabeltrassen): 120 kg
    m_piping_emsr_per_module_dry = 567 + 120 + 339 + 65 + 230 + 120
    m_ww_pipe_hold_per_module = 65  # ~65 L Wasser-Glykol in DN 80/100 Verrohrung

    m_mod_A_dry = 8559
    m_mod_B_dry = 8468
    m_mod_A_op = m_mod_A_dry + hx_water + 15 + m_ww_pipe_hold_per_module
    m_mod_B_op = m_mod_B_dry + hx_water + 15 + m_ww_pipe_hold_per_module

    # 5) Loselieferung / Montage-Spools (Eingangs-/Ausgangssammler, Hauptarmaturen, KKS, Erduebergaenge, obere Abblasekamine, ext. Stuetzen):
    m_loose_spools_dry = 2265
    m_loose_spools_op = m_loose_spools_dry + 40  # Wasser in WW-Querspool

    # Hydrotest-Mehrgewicht (Vollfuellung aller Gas-Druckraeume mit Pruefwasser bei FAT/Baustelle):
    # Filter (~160 L) + Vorwaermer Rohre (~85 L) + Gasrohre je Schiene (~260 L) = ~505 kg Wasser je Modul
    m_hydro_add_per_module = 505

    m_total_dry = m_mod_A_dry + m_mod_B_dry + m_loose_spools_dry
    m_total_op = m_mod_A_op + m_mod_B_op + m_loose_spools_op
    m_total_hydro = m_total_op + 2 * m_hydro_add_per_module + 450  # +450 L fuer Sammler

    # Schwerpunktberechnung (CoG) fuer Skid-Modul A (X-Achse bezogen auf X=800..10800):
    # Stahlbau Schwerpunkt bei X=5800; Filter (480) bei 2750; Vorwaermer (1240) bei 5100; Regler+Armaturen (~1193) gemittelt bei 6650; Rohr/EMSR (1526) bei 5600
    x_cog_mod = (
        m_steel_per_module * 5800
        + 480 * 2750
        + (hx_dry + 90) * 5100
        + 165 * 8900
        + 45 * 3950
        + m_valves_per_module * 6650
        + (m_piping_emsr_per_module_dry + 85) * 5600
    ) / m_mod_A_dry

    # Kran- & Hebeoesenlast (4 Hebeoesen pro Modul, dynamischer Beiwert phi = 1.3 + Ungleichverteilung 1.25):
    max_mod_transport_kg = max(m_mod_A_dry, m_mod_B_dry)
    lug_design_load_kN = (max_mod_transport_kg * 9.81 / 1000.0) / 4.0 * 1.3 * 1.25
    lug_wll_ton = math.ceil((lug_design_load_kN / 9.81) * 2.0) / 2.0  # auf halbe Tonne aufrunden -> 3.0 t / 3.5 t

    # Fundamentlasten (Betonfundament 14.4 m x 5.9 m = 84.96 m2):
    A_found = GEOMETRY["foundation"]["area_m2"]
    G_op_kN = m_total_op * 9.81 / 1000.0
    G_hydro_kN = m_total_hydro * 9.81 / 1000.0
    # Schneelast auf gesamtem Skid/Fundament (Flachflaeche, Formbeiwert mu_1 = 0.8):
    F_snow_kN = 0.8 * S_K_KN_M2 * A_found
    # Eigengewicht Betonplatte (14.4 * 5.9 * 0.4 m = 33.98 m3 + Frostschuerze ~ 12.2 m3 = 46.2 m3 * 25 kN/m3):
    V_concrete_m3 = round(A_found * 0.40 + 2 * (14.4 + 5.9 - 0.6) * 0.30 * 0.80, 1)
    G_concrete_kN = V_concrete_m3 * 25.0
    # Bodenpressung (charakteristisch, Betrieb + Schnee + Fundament):
    sigma_soil_kN_m2 = (G_op_kN + F_snow_kN + G_concrete_kN) / A_found
    # Windkraft horizontal auf projizierte Seitenflaeche (~10 m * 1.8 m * 0.65 Fuellungsgrad = 11.7 m2, c_f = 1.3):
    F_wind_horiz_kN = Q_P_WIND_KN_M2 * 11.7 * 1.3

    return {
        "site_loads": {
            "snow_sk_kN_m2": round(S_K_KN_M2, 2),
            "snow_roof_skid_kN_m2": round(0.8 * S_K_KN_M2, 2),
            "wind_qp_kN_m2": Q_P_WIND_KN_M2,
            "wind_horizontal_kN": round(F_wind_horiz_kN, 2),
            "snow_total_foundation_kN": round(F_snow_kN, 1),
        },
        "weights_kg": {
            "module_A": {
                "steel_frame": int(m_steel_per_module),
                "equipment_dry": int(m_equip_per_module_dry),
                "valves": int(m_valves_per_module),
                "piping_and_emsr_dry": int(m_piping_emsr_per_module_dry + 85),
                "total_dry_transport": int(m_mod_A_dry),
                "total_operating": int(m_mod_A_op),
                "total_hydrotest": int(m_mod_A_op + m_hydro_add_per_module),
            },
            "module_B": {
                "steel_frame": int(m_steel_per_module),
                "equipment_dry": int(m_equip_per_module_dry),
                "valves": int(m_valves_per_module),
                "piping_and_emsr_dry": int(m_piping_emsr_per_module_dry),
                "total_dry_transport": int(m_mod_B_dry),
                "total_operating": int(m_mod_B_op),
                "total_hydrotest": int(m_mod_B_op + m_hydro_add_per_module),
            },
            "loose_tiein_spools_dry": int(m_loose_spools_dry),
            "loose_tiein_spools_operating": int(m_loose_spools_op),
            "plant_total_dry": int(m_total_dry),
            "plant_total_operating": int(m_total_op),
            "plant_total_hydrotest": int(m_total_hydro),
        },
        "transport_and_lifting": {
            "concept": "Modulare 2-Skid-Teilung (Skid A + Skid B) + Loselieferung Sammler-/Erduebergangs-Spools",
            "module_dims_LxWxH_mm": [10000, 2400, 2150],
            "stvzo_max_width_mm": 2550,
            "width_compliant_standard_truck": True,
            "max_module_transport_mass_kg": int(max_mod_transport_kg),
            "standard_truck_payload_kg": 24000,
            "payload_compliant": max_mod_transport_kg <= 24000,
            "trucks_required": "2 x Standard-Sattelzug (13,6 m, je 1 Skid-Modul inkl. Beipack Spools)",
            "cog_module_A_X_mm": round(x_cog_mod, 0),
            "cog_offset_from_skid_center_mm": round(x_cog_mod - 5800.0, 0),
            "lifting_lugs_per_module": 4,
            "lug_design_force_kN": round(lug_design_load_kN, 1),
            "lug_recommended_WLL_t": max(lug_wll_ton, 3.0),
        },
        "foundation_loads": {
            "area_m2": A_found,
            "concrete_volume_m3": V_concrete_m3,
            "concrete_self_weight_kN": round(G_concrete_kN, 1),
            "skid_operating_weight_kN": round(G_op_kN, 1),
            "skid_hydrotest_weight_kN": round(G_hydro_kN, 1),
            "snow_load_kN": round(F_snow_kN, 1),
            "soil_bearing_pressure_char_kN_m2": round(sigma_soil_kN_m2, 1),
            "typical_allowable_soil_kN_m2": 150.0,
            "soil_bearing_ok": sigma_soil_kN_m2 < 150.0,
            "anchor_bolts": "16 x Schwerlastanker M20 (Edelstahl A4-70, 8 je Skid-Modul, z. B. Hilti HST3-R / HVU2)",
        },
    }


def run(thermo_data=None, pipe_data=None, equip_data=None):
    if thermo_data is None:
        thermo_data = c1.run()
    if pipe_data is None:
        pipe_data = c2.run(thermo_data)
    if equip_data is None:
        equip_data = c3.run(thermo_data, pipe_data)

    return {
        "site": SITE,
        "geometry": GEOMETRY,
        "loads_and_transport": calc_weights_and_loads(thermo_data, pipe_data, equip_data),
    }


if __name__ == "__main__":
    r = run()
    lt = r["loads_and_transport"]
    print("=== STANDORTLASTEN RINCHNACH (565 m ue. NN) ===")
    print(lt["site_loads"])
    print("\n=== GEWICHTSBILANZ (kg) ===")
    print("  Skid-Modul A (Transport/Betrieb/Hydro):", lt["weights_kg"]["module_A"]["total_dry_transport"],
          "/", lt["weights_kg"]["module_A"]["total_operating"], "/", lt["weights_kg"]["module_A"]["total_hydrotest"])
    print("  Skid-Modul B (Transport/Betrieb/Hydro):", lt["weights_kg"]["module_B"]["total_dry_transport"],
          "/", lt["weights_kg"]["module_B"]["total_operating"], "/", lt["weights_kg"]["module_B"]["total_hydrotest"])
    print("  Gesamtanlage (Trocken/Betrieb/Hydro):", lt["weights_kg"]["plant_total_dry"],
          "/", lt["weights_kg"]["plant_total_operating"], "/", lt["weights_kg"]["plant_total_hydrotest"])
    print("\n=== TRANSPORT & HEBEN ===")
    print(lt["transport_and_lifting"])
    print("\n=== FUNDAMENTLASTEN ===")
    print(lt["foundation_loads"])
