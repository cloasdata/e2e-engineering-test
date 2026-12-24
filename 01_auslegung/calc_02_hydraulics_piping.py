#!/usr/bin/env python3
"""
GDRA Rinchnach - Basic Engineering
Berechnungsmodul 02: Rohrleitungsdimensionierung (Gas & Warmwasser),
Wanddickenberechnung nach DIN EN 13480-3:2024-12, Druckverlustberechnung,
Vorwärmer-Rohrbündel-Auslegung (TEMA BES/BEU, gasdruckfester Mantel)
und W-SAV-Absicherungsnachweis (DVGW G 499:2026-02).
"""

import json
import math
from pathlib import Path
from fluids.friction import friction_factor

BASE_DIR = Path(__file__).parent

# ---------------------------------------------------------------------------
# 1. Auslegungsdrücke, Temperaturen & Werkstoffkennwerte (EN 10216-2 / EN 13480-2)
# ---------------------------------------------------------------------------
# Werkstoff Gas- & WW-Druckleitungen: P265GH (1.0425) / L360NB (1.0582) / P355NL1 (1.0566)
# Aufgrund Außenaufstellung Rinchnach (-20 °C) wird für gasführende Druckleitungen
# Feinkornbaustahl P355NL1 (1.0566, tieftemperaturzäh bis -50 °C, KV >= 27 J bei -50 °C)
# bzw. L360NB / ASTM A333 Gr. 6 gewählt!
# Werkstoffkennwerte P355NL1 (EN 10216-3, Wanddicke <= 16 mm):
#   Rm(20 °C) = 490 MPa, Rp0.2(20 °C) = 355 MPa, Rp0.2(100 °C) = 304 MPa, Rp0.2(120 °C) = 294 MPa
# Zulässige Berechnungsspannung f nach DIN EN 13480-3 Abschnitt 6.1 (ferritische Stähle):
#   f = min(Rp0.2/t / 1.5, Rm/20 / 2.4)
#   Bei 100 °C: min(304 / 1.5 = 202.7, 490 / 2.4 = 204.2) = 202.7 MPa
#   Bei 120 °C: min(294 / 1.5 = 196.0, 490 / 2.4 = 204.2) = 196.0 MPa
# Für nahtlose Rohre: Schweißnahtfaktor z = 1.0 (bei geschweißten Rohren mit 100 % ZfP ebenfalls z = 1.0)
# Für konservative Planung und PN 16 Heizkreis (P235GH, 1.0345, Rp0.2(120°C)=195 MPa, Rm=360 MPa):
#   f_P235GH(120 °C) = min(195/1.5 = 130.0, 360/2.4 = 150.0) = 130.0 MPa

PIPE_SPECS = [
    {
        "pipe_class": "G-CL600",
        "section": "Gas HD Eingang / Verteiler / Schiene vor Regler",
        "dn": 200,
        "od_mm": 219.1,
        "ps_barg": 70.0,       # DP_u = 70 bar(ü) (MOP_u = 60 bar(ü), MIP_u = 66 bar(ü)); Flansch ASME Class 600 RF (PS 100 bar)
        "ts_max_C": 100.0,     # Berücksichtigung Stillstandsaufheizung im Vorwärmerbereich (WW 90 °C)
        "ts_min_C": -29.0,     # Rinchnach -20 °C + Entspannungssicherheit
        "material": "P355NL1 (1.0566) nach EN 10216-3 (nahtlos)",
        "f_MPa": 202.7,
        "z_joint": 1.0,
        "c1_pct": 12.5,        # Negative Walztoleranz EN 10216-3 (+/- 12,5 %)
        "c2_mm": 1.0,          # Korrosionszuschlag Erdgas trocken nach DVGW G 260
        "selected_wt_mm": 8.0, # Standard EN 10220 / EN 10216-3 (auch ASME Sch 40 = 8.18 mm)
        "flange_rating": "ASME B16.5 Class 600 RF (PN 100)",
    },
    {
        "pipe_class": "G-CL600",
        "section": "Gas HD Eingangs-Hauptleitung / Erdübergang / Verteiler",
        "dn": 250,
        "od_mm": 273.0,
        "ps_barg": 70.0,
        "ts_max_C": 100.0,
        "ts_min_C": -29.0,
        "material": "P355NL1 (1.0566) nach EN 10216-3 (nahtlos)",
        "f_MPa": 202.7,
        "z_joint": 1.0,
        "c1_pct": 12.5,
        "c2_mm": 1.0,
        "selected_wt_mm": 10.0, # Standard EN 10220 (ASME Sch 40 = 9.27 mm -> 10.0 mm konservativ)
        "flange_rating": "ASME B16.5 Class 600 RF (PN 100)",
    },
    {
        "pipe_class": "G-CL600",
        "section": "Gas HD Reglerstrecke (Reduzierung auf Regler-Nennweite)",
        "dn": 150,
        "od_mm": 168.3,
        "ps_barg": 70.0,
        "ts_max_C": 100.0,
        "ts_min_C": -29.0,
        "material": "P355NL1 (1.0566) nach EN 10216-3 (nahtlos)",
        "f_MPa": 202.7,
        "z_joint": 1.0,
        "c1_pct": 12.5,
        "c2_mm": 1.0,
        "selected_wt_mm": 7.1, # Standard EN 10220 (ASME Sch 40 = 7.11 mm)
        "flange_rating": "ASME B16.5 Class 600 RF (PN 100)",
    },
    {
        "pipe_class": "G-CL300",
        "section": "Gas MD Ausgang Schiene (nach Regler) & Sammler / Ausgangs-Erdübergang",
        "dn": 250,
        "od_mm": 273.0,
        "ps_barg": 40.0,       # DP_d = 40 bar(ü) (MOP_d = 35 bar(ü), MIP_d = 38.5 bar(ü)); Flansch ASME Class 300 RF (50 bar)
        "ts_max_C": 60.0,
        "ts_min_C": -29.0,
        "material": "P355NL1 (1.0566) nach EN 10216-3 (nahtlos)",
        "f_MPa": 204.2,
        "z_joint": 1.0,
        "c1_pct": 12.5,
        "c2_mm": 1.0,
        "selected_wt_mm": 8.0, # Standard EN 10220 (Schallschutz + mechanische Reserve, e_ord ~ 4.3 mm)
        "flange_rating": "ASME B16.5 Class 300 RF (PN 50)",
    },
    {
        "pipe_class": "G-CL600",
        "section": "Gas Entspannung / Ausbläser-Sammler",
        "dn": 80,
        "od_mm": 88.9,
        "ps_barg": 70.0,       # Konservativ gegen vollen HD-Rückstau bis Entspannungsdrossel ausgelegt
        "ts_max_C": 60.0,
        "ts_min_C": -40.0,     # Tiefe Entspannungstemperatur bei Blowdown
        "material": "P355NL1 (1.0566) nach EN 10216-3 (nahtlos)",
        "f_MPa": 204.2,
        "z_joint": 1.0,
        "c1_pct": 12.5,
        "c2_mm": 1.0,
        "selected_wt_mm": 5.6, # Standard EN 10220 (ASME Sch 40 = 5.49 mm)
        "flange_rating": "ASME B16.5 Class 600 RF / Class 300 RF (Ausbläser)",
    },
    {
        "pipe_class": "WW-CL600",
        "section": "Warmwasser gasdruckfest (WT-Stutzen bis Gegenflansch W-SAV)",
        "dn": 100,
        "od_mm": 114.3,
        "ps_barg": 70.0,       # Gasdruckfest gemäß DVGW G 499 bei Rohrbündelschaden
        "ts_max_C": 120.0,
        "ts_min_C": -20.0,
        "material": "P355NL1 (1.0566) nach EN 10216-3 (nahtlos)",
        "f_MPa": 196.0,
        "z_joint": 1.0,
        "c1_pct": 12.5,
        "c2_mm": 1.0,
        "selected_wt_mm": 6.3, # Standard EN 10220 (ASME Sch 40 = 6.02 mm)
        "flange_rating": "ASME B16.5 Class 600 RF (passend HEAT SV 422 DN 100)",
    },
    {
        "pipe_class": "WW-PN16",
        "section": "Warmwasser Heizkreis nach W-SAV bis Liefergrenze Gegenflansch",
        "dn": 100,
        "od_mm": 114.3,
        "ps_barg": 16.0,       # Geschützt durch W-SAV (Ansprechdruck 6,0 bar(ü))
        "ts_max_C": 120.0,
        "ts_min_C": -20.0,
        "material": "P235GH (1.0345) / P265GH nach EN 10216-2 (nahtlos)",
        "f_MPa": 130.0,
        "z_joint": 1.0,
        "c1_pct": 12.5,
        "c2_mm": 1.0,
        "selected_wt_mm": 4.0, # Standard EN 10220 (3.6 / 4.0 mm)
        "flange_rating": "DIN EN 1092-1 PN 16 Form B1",
    },
]


def calc_en13480_wall_thickness(spec: dict) -> dict:
    """
    Wanddickenberechnung für gerades Rohr unter Innendruck nach DIN EN 13480-3:2024-12 Gl. (6.1-1):
      e = (pc * Do) / (2 * f * z + pc)
      e_min = e + c0 (Korrosionszuschlag c2)
      e_ord = e_min / (1 - c1/100)
    """
    pc_MPa = spec["ps_barg"] * 0.1  # 1 bar = 0.1 MPa
    Do = spec["od_mm"]
    f = spec["f_MPa"]
    z = spec["z_joint"]
    e_calc = (pc_MPa * Do) / (2.0 * f * z + pc_MPa)
    e_min_corr = e_calc + spec["c2_mm"]
    e_ord = e_min_corr / (1.0 - spec["c1_pct"] / 100.0)
    wt_sel = spec["selected_wt_mm"]
    di_mm = Do - 2.0 * wt_sel
    # Prüfen mit nutzbarer Wanddicke nach Toleranz & Korrosion:
    e_eff = wt_sel * (1.0 - spec["c1_pct"] / 100.0) - spec["c2_mm"]
    p_max_MPa = (2.0 * f * z * e_eff) / (Do - e_eff)
    utilization_pct = (pc_MPa / p_max_MPa) * 100.0
    return {
        **spec,
        "e_calc_mm": round(e_calc, 2),
        "e_min_with_corr_mm": round(e_min_corr, 2),
        "e_ord_required_mm": round(e_ord, 2),
        "id_mm": round(di_mm, 2),
        "p_allowable_barg": round(p_max_MPa * 10.0, 1),
        "stress_utilization_pct": round(utilization_pct, 1),
        "ok": wt_sel >= e_ord,
    }


def darcy_dp_bar(m_dot: float, rho: float, mu: float, di_m: float, length_m: float,
                 sum_zeta: float, eps_m: float = 4.5e-5) -> dict:
    area = math.pi * (di_m ** 2) / 4.0
    v = m_dot / (rho * area)
    Re = rho * v * di_m / mu
    f_d = friction_factor(Re=Re, eD=eps_m / di_m)
    dp_pa = (f_d * (length_m / di_m) + sum_zeta) * 0.5 * rho * (v ** 2)
    return {
        "velocity_m_s": round(v, 2),
        "Re": int(round(Re)),
        "f_darcy": round(f_d, 5),
        "dp_bar": round(dp_pa / 1e5, 4),
        "dp_mbar": round(dp_pa / 100.0, 1),
    }


def size_shell_and_tube_preheater(thermo: dict) -> dict:
    """
    Vordimensionierung Rohrbündel-Gasvorwärmer (TEMA BEU/BES, 1-gängig Gas in Rohren
    mit Schwimmkopf oder 2-gängig U-Rohr; hier: 2-gängiges U-Rohrbündel TEMA BEU mit
    gasdruckfestem Mantel PS = 70 bar / Class 600 für W-SAV nach DVGW G 499).
    Auslegungsfall: Q_nominal = 900 kW (inkl. +16,7 % Reserve über Fall A Netto 771,3 kW),
    Gas: 0,0 -> 19,13 °C bei 60 bar(ü) (für 900 kW entspricht das T_gas_aus = 22,2 °C bei 15 kg/s),
    Warmwasser (MEG 42 Gew.-%): 90,0 -> 70,0 °C.
    """
    fall_a = next(c for c in thermo["operating_cases"] if c["id"] == "Fall_A")
    Q_des_W = thermo["preheater_duty"]["Q_nominal_kW"] * 1000.0
    Q_net_W = fall_a["Q_net_kW"] * 1000.0
    m_gas = fall_a["m_dot_kg_s"]

    # Mittlere Gasstoffwerte im Vorwärmer (Mittelwert aus Eintritt 0 °C und Austritt ~20 °C bei 60 barü)
    st_in = fall_a["state_inlet"]
    st_out = fall_a["state_preheated"]
    rho_g = 0.5 * (st_in["rho_kg_m3"] + st_out["rho_kg_m3"])
    cp_g = 0.5 * (st_in["cp_J_kgK"] + st_out["cp_J_kgK"])
    mu_g = 0.5 * (st_in["mu_Pa_s"] + st_out["mu_Pa_s"])
    k_g = 0.5 * (st_in["k_W_mK"] + st_out["k_W_mK"])
    Pr_g = cp_g * mu_g / k_g

    # Gastemperaturen im Auslegungsfall (Q_des = 900 kW bei 15 kg/s -> T_out_des ≈ 0 + 900e3/(15*cp_g))
    T_g_in = 0.0
    T_g_out_net = st_out["T_C"]              # 19.13 °C (Fall A Netto)
    T_g_out_des = T_g_in + Q_des_W / (m_gas * cp_g)

    # Wärmeträger MEG 42 Gew.-% (90 -> 70 °C)
    ww = thermo["heat_transfer_fluid"]["selected"]
    T_w_in = ww["T_vl_C"]
    T_w_out = ww["T_rl_C"]
    rho_w = ww["rho_80C_kg_m3"]
    cp_w = ww["cp_80C_J_kgK"]
    mu_w = ww["mu_80C_mPa_s"] * 1e-3
    k_w = ww["k_80C_W_mK"]
    Pr_w = ww["Pr_80C"]
    m_w_des = ww["m_dot_design_kg_s"]

    # Logarithmische Temperaturdifferenz LMTD (Gegenstrom)
    dT1 = T_w_in - T_g_out_des   # heißes Ende: 90 - 22.7 = 67.3 K
    dT2 = T_w_out - T_g_in       # kaltes Ende: 70 - 0.0 = 70.0 K
    if abs(dT1 - dT2) < 1e-6:
        lmtd = dT1
    else:
        lmtd = (dT1 - dT2) / math.log(dT1 / dT2)

    # 1-gängige gerade Schwimmkopf-Konstruktion (TEMA BES / AES) -> reiner Gegenstrom F_T = 1.00!
    # Vorteil gegenüber 2-gängigem U-Rohr:
    # - Gerader Durchgang (Gaseintritt West / Gasaustritt Ost auf CL 800 mm), extrem niedriger Gas-dp
    # - Reiner Gegenstrom (F_T = 1,00), freie Wärmeausdehnung über Schwimmkopf, zerlegbares Bündel
    # Hinweis: Alternativ 2-gängiges Haarnadel-/U-Rohrbündel (TEMA BEU) mit F_T = 0,985 nahezu identisch.
    # Wir legen ein 1-gängiges Rohrbündel (TEMA BES, ziehbar) aus:
    # Rohre: 20 x 2,0 mm (Edelstahl 1.4541 / 1.4404 oder P235GH/P355NL1; hier 1.4571, k_wall = 15 W/(m*K))
    # -> Wanddicke 2,0 mm für do = 20 mm bei PS = 70 bar: e_calc = 7*20/(2*180+7) = 0,38 mm << 2,0 mm!
    do_t = 0.020      # 20 mm Außen-Ø
    wt_t = 0.0020     # 2,0 mm Wanddicke
    di_t = do_t - 2 * wt_t  # 16 mm Innen-Ø
    k_wall = 15.0     # W/(m·K) Edelstahl 1.4571 (korrosionsbeständig ggü. Glykol-Wasser & Gaskondensat)

    # Rohrzahl & Länge iterativ / konstruktiv festgelegt:
    # N_tubes = 160 Rohre in 1 Durchgang, Teilung pt = 26 mm (Dreiecksteilung 30°), L_eff = 2,60 m
    N_tubes = 160
    L_tube = 2.60     # m effektive Rohrlänge (kompakt für Skid!)
    pt = 0.026        # m Rohrteilung (1,3 * do)
    # Bündeldurchmesser (Dreiecksteilung): Db ≈ do * (N / 0.319)^(1/2.142) (Sinnott/Towler)
    D_bundle = do_t * ((N_tubes / 0.319) ** (1.0 / 2.142))
    # Mantel-Innendurchmesser mit Schwimmkopf-Spiel (~60 mm) -> Standardrohr DN 450 (OD 457,2 mm) oder DN 500 (OD 508 mm)
    # Prüfen: D_bundle ~ 0.365 m -> DN 450 (OD 457,2, WT 16 mm -> ID 425 mm) oder DN 500 (OD 508, WT 18 mm -> ID 472 mm)
    # Wählen DN 500 (OD 508 mm, WT 18 mm bei PS 70 bar P355NL1 -> e_calc = 7*508/(2*196+7)=8.9 mm -> 16/18 mm reichlich!)
    D_shell_od = 0.508
    t_shell = 0.016   # 16 mm Wanddicke Mantel (e_ord = (8.9 + 1.0)/0.875 = 11.3 mm -> 16 mm sehr robust)
    D_shell_id = D_shell_od - 2 * t_shell  # 0.476 m

    # Rohrseite (Erdgas, 1-gängig):
    A_flow_gas = N_tubes * math.pi * (di_t ** 2) / 4.0
    v_gas = m_gas / (rho_g * A_flow_gas)
    Re_g = rho_g * v_gas * di_t / mu_g
    # Gnielinski-Korrelation für turbulente Rohrströmung:
    f_g = (1.82 * math.log10(Re_g) - 1.64) ** (-2)
    Nu_g = ((f_g / 8.0) * (Re_g - 1000.0) * Pr_g) / (
        1.0 + 12.7 * math.sqrt(f_g / 8.0) * (Pr_g ** (2.0 / 3.0) - 1.0)
    )
    h_i = Nu_g * k_g / di_t

    # Mantelseite (MEG 42 %, Segment-Umlenkbleche 25 % Cut, Abstand B = 0.25 m):
    B_baffle = 0.25   # m Umlenkblechabstand
    clearance = pt - do_t
    A_s = D_shell_id * (clearance / pt) * B_baffle  # Kern-Strömungsquerschnitt
    v_w = m_w_des / (rho_w * A_s)
    # Hydraulischer Durchmesser Dreiecksteilung (Kern):
    de_s = 4.0 * (0.5 * pt * 0.866 * pt - 0.5 * math.pi * (do_t ** 2) / 4.0) / (0.5 * math.pi * do_t)
    Re_s = rho_w * v_w * de_s / mu_w
    # Kern-Korrelation: Nu_s = 0.36 * Re_s^0.55 * Pr^(1/3)
    Nu_s = 0.36 * (Re_s ** 0.55) * (Pr_w ** (1.0 / 3.0))
    h_o = Nu_s * k_w / de_s

    # Verschmutzungswiderstände nach TEMA (Erdgas gefiltert + Glykol-Heizwasser):
    R_fi = 0.00018    # m²K/W (Erdgas)
    R_fo = 0.00025    # m²K/W (Wasser-Glykol)
    R_wall = (do_t / (2.0 * k_wall)) * math.log(do_t / di_t)

    # Gesamtwärmedurchgangskoeffizient U_o (bezogen auf Rohraußenfläche):
    inv_Uo = (1.0 / h_o) + R_fo + R_wall + (R_fi + 1.0 / h_i) * (do_t / di_t)
    U_o = 1.0 / inv_Uo

    A_req = Q_des_W / (U_o * lmtd)
    A_avail = N_tubes * math.pi * do_t * L_tube
    area_margin_pct = (A_avail / A_req - 1.0) * 100.0

    # Druckverluste im Wärmetauscher (Fall A bzw. Auslegung):
    # Gasseite (1-gängig + Eintritts-/Austrittshaube zeta = 2.0):
    dp_gas_pa = (f_g * (L_tube / di_t) + 2.5) * 0.5 * rho_g * (v_gas ** 2)
    # Fall B (max Volumenstrom bei 40 barü, 15 °C -> höhere Geschwindigkeit!):
    fall_b = next(c for c in thermo["operating_cases"] if c["id"] == "Fall_B")
    rho_g_b = fall_b["state_inlet"]["rho_kg_m3"]
    v_gas_b = fall_b["m_dot_kg_s"] / (rho_g_b * A_flow_gas)
    dp_gas_fall_b_pa = (f_g * (L_tube / di_t) + 2.5) * 0.5 * rho_g_b * (v_gas_b ** 2)

    # Mantelseite (Kern-Methode): N_baffles + 1 Querströmungen
    N_baffles = int(L_tube / B_baffle) - 1
    f_s = math.exp(0.576 - 0.19 * math.log(Re_s))
    dp_water_pa = f_s * (D_shell_id / de_s) * (N_baffles + 1) * 0.5 * rho_w * (v_w ** 2) + 1.5 * 0.5 * rho_w * (v_w ** 2)

    # Massenabschätzung Vorwärmer (trocken / gefüllt):
    # Mantel + Rohrböden + Hauben + Rohrbündel + Flansche Cl.600 + Sattelfüße
    L_overall_mm = 3400  # 2600 mm Bündel + 2 x 400 mm Hauben/Flansche (Flansch-zu-Flansch Gas)
    vol_shell_steel = math.pi * (D_shell_od - t_shell) * t_shell * (L_tube + 0.6)
    mass_shell = vol_shell_steel * 7850.0
    vol_tubes_steel = N_tubes * math.pi * (do_t - wt_t) * wt_t * L_tube
    mass_tubes = vol_tubes_steel * 7950.0
    mass_bonnets_flanges_baffles = 480.0  # 2x Hauben + 2x DN200 Cl.600 + 2x DN100 Cl.600 + Rohrböden + Sättel
    mass_dry_kg = round(mass_shell + mass_tubes + mass_bonnets_flanges_baffles, -1)

    vol_water_shell_m3 = (math.pi * (D_shell_id ** 2) / 4.0 - N_tubes * math.pi * (do_t ** 2) / 4.0) * L_tube
    vol_gas_tubes_m3 = N_tubes * math.pi * (di_t ** 2) / 4.0 * L_tube + 0.08  # inkl. Hauben
    mass_water_fill_kg = round(vol_water_shell_m3 * rho_w, 1)
    mass_operating_kg = round(mass_dry_kg + mass_water_fill_kg + vol_gas_tubes_m3 * rho_g, -1)
    mass_hydrotest_kg = round(mass_dry_kg + (vol_water_shell_m3 + vol_gas_tubes_m3) * 1000.0, -1)

    return {
        "tema_type": "BES (1-gängig, ziehbares Schwimmkopfbündel, gasdruckfester Mantel)",
        "Q_net_FallA_kW": round(Q_net_W / 1000.0, 2),
        "Q_design_kW": round(Q_des_W / 1000.0, 1),
        "T_gas_in_C": T_g_in,
        "T_gas_out_FallA_C": round(T_g_out_net, 2),
        "T_gas_out_design_C": round(T_g_out_des, 2),
        "T_ww_in_C": T_w_in,
        "T_ww_out_C": T_w_out,
        "LMTD_K": round(lmtd, 2),
        "F_T": 1.0,
        "shell_od_mm": int(D_shell_od * 1000),
        "shell_wt_mm": int(t_shell * 1000),
        "shell_id_mm": int(D_shell_id * 1000),
        "shell_design_pressure_barg": 70.0,
        "tube_design_pressure_barg": 70.0,
        "design_temp_max_C": 120.0,
        "design_temp_min_C": -29.0,
        "gas_nozzle": "DN 200 ASME Class 600 RF",
        "water_nozzle": "DN 100 ASME Class 600 RF (direkter Anbau W-SAV SV 422)",
        "length_ftf_mm": L_overall_mm,
        "tube_length_m": L_tube,
        "tube_count": N_tubes,
        "tube_od_mm": int(do_t * 1000),
        "tube_wt_mm": wt_t * 1000,
        "tube_pitch_mm": int(pt * 1000),
        "tube_material": "1.4571 (X6CrNiMoTi17-12-2)",
        "shell_material": "P355NL1 (1.0566)",
        "v_gas_tubes_FallA_m_s": round(v_gas, 2),
        "v_gas_tubes_FallB_m_s": round(v_gas_b, 2),
        "v_water_shell_m_s": round(v_w, 2),
        "h_i_gas_W_m2K": round(h_i, 1),
        "h_o_water_W_m2K": round(h_o, 1),
        "U_overall_W_m2K": round(U_o, 1),
        "A_required_m2": round(A_req, 2),
        "A_available_m2": round(A_avail, 2),
        "area_margin_pct": round(area_margin_pct, 1),
        "dp_gas_FallA_bar": round(dp_gas_pa / 1e5, 3),
        "dp_gas_FallB_bar": round(dp_gas_fall_b_pa / 1e5, 3),
        "dp_water_design_bar": round(dp_water_pa / 1e5, 3),
        "vol_water_L": round(vol_water_shell_m3 * 1000.0, 1),
        "vol_gas_L": round(vol_gas_tubes_m3 * 1000.0, 1),
        "mass_dry_kg": int(mass_dry_kg),
        "mass_operating_kg": int(mass_operating_kg),
        "mass_hydrotest_kg": int(mass_hydrotest_kg),
    }


def main():
    thermo = json.loads((BASE_DIR / "out_01_gas_thermo.json").read_text(encoding="utf-8"))

    # 1. Wanddickenberechnung nach DIN EN 13480-3:2024-12
    wall_results = [calc_en13480_wall_thickness(s) for s in PIPE_SPECS]
    assert all(w["ok"] for w in wall_results), "Mindestens eine Wanddicke unterschreitet EN 13480-3!"

    # Mapping Innendurchmesser [m]
    di_map = {
        ("G-CL600", 250): next(w["id_mm"] for w in wall_results if w["pipe_class"] == "G-CL600" and w["dn"] == 250) / 1000.0,
        ("G-CL600", 200): next(w["id_mm"] for w in wall_results if w["pipe_class"] == "G-CL600" and w["dn"] == 200) / 1000.0,
        ("G-CL600", 150): next(w["id_mm"] for w in wall_results if w["pipe_class"] == "G-CL600" and w["dn"] == 150) / 1000.0,
        ("G-CL300", 250): next(w["id_mm"] for w in wall_results if w["pipe_class"] == "G-CL300" and w["dn"] == 250) / 1000.0,
        ("WW-CL600", 100): next(w["id_mm"] for w in wall_results if w["pipe_class"] == "WW-CL600" and w["dn"] == 100) / 1000.0,
        ("WW-PN16", 100): next(w["id_mm"] for w in wall_results if w["pipe_class"] == "WW-PN16" and w["dn"] == 100) / 1000.0,
    }

    # 2. Wärmetauscher-Vordimensionierung
    hx = size_shell_and_tube_preheater(thermo)

    # 3. Gas-Hydraulik & Geschwindigkeiten für alle 4 Betriebsfälle
    # DVGW G 491 Richtwerte für Strömungsgeschwindigkeiten in Anlagenrohrleitungen:
    #   Normalbetrieb / Auslegung: <= 20 m/s (in kurzen Einbauten / vor Regler <= 25 m/s)
    gas_hydraulics = []
    for c in thermo["operating_cases"]:
        m = c["m_dot_kg_s"]
        st1 = c["state_inlet"]
        st_pre = c["state_preheated"]
        st2 = c["state_outlet"]

        # Abschnitt 1: Eingang Erdübergang & Verteiler DN 250 (L=6 m, zeta=2.5)
        s_in_hdr = darcy_dp_bar(m, st1["rho_kg_m3"], st1["mu_Pa_s"], di_map[("G-CL600", 250)], 6.0, 2.5)
        # Abschnitt 2: Schiene HD vor Vorwärmer DN 200 (L=4 m, zeta=2.0)
        s_hd_200 = darcy_dp_bar(m, st1["rho_kg_m3"], st1["mu_Pa_s"], di_map[("G-CL600", 200)], 4.0, 2.0)
        # Filter HFA/5 (sauber ~0.04 bar, verschmutzt max 0.50 bar; skaliert quadratisch mit rho*v^2)
        dp_filter_clean = round(0.05 * (m / 15.0) ** 2 * (34.1 / st1["rho_kg_m3"]), 3)
        # Vorwärmer Gasseite
        dp_hx_g = round(hx["dp_gas_FallB_bar"] * (m / 15.0) ** 2 * (34.1 / st_pre["rho_kg_m3"]), 3)
        # Abschnitt 3: Einlauf Reglerstrecke DN 150 (L=1.5 m, zeta=0.8) - kurze Reduzierung auf Reflux 819 DN 150!
        s_reg_150 = darcy_dp_bar(m, st_pre["rho_kg_m3"], st_pre["mu_Pa_s"], di_map[("G-CL600", 150)], 1.5, 0.8)
        # Abschnitt 4: Ausgang Schiene & Sammler DN 250 (L=8 m, zeta=3.5)
        s_md_250 = darcy_dp_bar(m, st2["rho_kg_m3"], st2["mu_Pa_s"], di_map[("G-CL300", 250)], 8.0, 3.5)

        dp_upstream_total = round(s_in_hdr["dp_bar"] + s_hd_200["dp_bar"] + dp_filter_clean + dp_hx_g + s_reg_150["dp_bar"], 3)
        mach_in_200 = round(s_hd_200["velocity_m_s"] / st1["a_m_s"], 4)
        mach_reg_150 = round(s_reg_150["velocity_m_s"] / st_pre["a_m_s"], 4)
        mach_out_250 = round(s_md_250["velocity_m_s"] / st2["a_m_s"], 4)

        gas_hydraulics.append({
            "case_id": c["id"],
            "m_dot_kg_s": m,
            "inlet_header_DN250": {**s_in_hdr, "limit_ok": s_in_hdr["velocity_m_s"] <= 20.0},
            "train_HD_DN200": {**s_hd_200, "mach": mach_in_200, "limit_ok": s_hd_200["velocity_m_s"] <= 20.0},
            "filter_HFA5_clean_dp_bar": dp_filter_clean,
            "preheater_gas_dp_bar": dp_hx_g,
            "reg_inlet_DN150": {**s_reg_150, "mach": mach_reg_150, "note": "Kurze Einlaufreduzierung auf Regler DN 150"},
            "outlet_MD_DN250": {**s_md_250, "mach": mach_out_250, "limit_ok": s_md_250["velocity_m_s"] <= 20.0},
            "dp_total_upstream_of_regulator_bar": dp_upstream_total,
            "dp_downstream_piping_bar": s_md_250["dp_bar"],
        })

    # 4. Warmwasser-Hydraulik (MEG 42 Gew.-%, 90/70 °C) & TCV-Auslegung (SAMSON Typ 3241)
    ww = thermo["heat_transfer_fluid"]["selected"]
    rho_w = ww["rho_80C_kg_m3"]
    mu_w = ww["mu_80C_mPa_s"] * 1e-3
    m_w_des = ww["m_dot_design_kg_s"]
    V_w_des = ww["V_dot_design_m3_h"]
    m_w_net = ww["m_dot_net_kg_s"]
    V_w_net = ww["V_dot_net_m3_h"]
    # Fall C (Teillast 56.3 kW)
    fall_c = next(c for c in thermo["operating_cases"] if c["id"] == "Fall_C")
    m_w_min = (fall_c["Q_net_kW"] * 1000.0) / (ww["cp_80C_J_kgK"] * 20.0)
    V_w_min = m_w_min * 3600.0 / rho_w

    # Rohrleitung WW DN 100 PN 16 (Hin- und Rücklauf auf Skid gesamt ~ 12 m, zeta = 8.0)
    ww_pipe = darcy_dp_bar(m_w_des, rho_w, mu_w, di_map[("WW-PN16", 100)], 12.0, 8.0)
    # 2x W-SAV HEAT SV 422 DN 100 (Vorlauf + Rücklauf, je ca. 0.08 bar bei 43 m³/h -> gesamt ~0.16 bar)
    dp_wsav_pair_bar = 0.16
    # Vorwärmer Mantelseite
    dp_hx_w_bar = hx["dp_water_design_bar"]
    # Regelventil TCV-201A/B (SAMSON Typ 3241 DN 100 PN 16):
    # Gewünschte Ventilautorität >= 0.4 -> dp_TCV_des ~ 0.35 bar
    dp_tcv_target_bar = 0.35
    # Kv = V [m³/h] * sqrt( (rho / 1000) / dp [bar] )
    Kv_design = V_w_des * math.sqrt((rho_w / 1000.0) / dp_tcv_target_bar)
    Kv_fallA_net = V_w_net * math.sqrt((rho_w / 1000.0) / dp_tcv_target_bar)
    Kv_fallC_min = V_w_min * math.sqrt((rho_w / 1000.0) / (dp_tcv_target_bar + 0.30))
    # SAMSON Typ 3241 DN 100 Kvs-Stufen (T 8015 EN): 63, 100, 160 -> Kvs = 100 m³/h (Sitz Ø 80 mm, Hub 30 mm)!
    Kvs_selected = 100.0
    dp_tcv_actual_des = (rho_w / 1000.0) * (V_w_des / Kvs_selected) ** 2
    dp_skid_ww_total_bar = round(ww_pipe["dp_bar"] + dp_wsav_pair_bar + dp_hx_w_bar + dp_tcv_target_bar, 2)

    ww_hydraulics = {
        "fluid": ww["description"],
        "dn": 100,
        "id_mm_pn16": round(di_map[("WW-PN16", 100)] * 1000.0, 1),
        "id_mm_cl600": round(di_map[("WW-CL600", 100)] * 1000.0, 1),
        "V_dot_design_m3_h": V_w_des,
        "V_dot_FallA_net_m3_h": V_w_net,
        "V_dot_FallC_min_m3_h": round(V_w_min, 2),
        "pipe_DN100_PN16": ww_pipe,
        "dp_wsav_2x_bar": dp_wsav_pair_bar,
        "dp_preheater_shell_bar": dp_hx_w_bar,
        "tcv_sizing": {
            "model": "SAMSON Typ 3241 DN 100 PN 16 (gleichprozentig, 1.0619, Ex-Stellantrieb)",
            "dp_target_bar": dp_tcv_target_bar,
            "Kv_required_design_m3_h": round(Kv_design, 1),
            "Kv_required_FallA_m3_h": round(Kv_fallA_net, 1),
            "Kv_required_FallC_min_m3_h": round(Kv_fallC_min, 2),
            "Kvs_selected_m3_h": Kvs_selected,
            "ratio_Kv_des_to_Kvs_pct": round(Kv_design / Kvs_selected * 100.0, 1),
            "ratio_Kv_min_to_Kvs_pct": round(Kv_fallC_min / Kvs_selected * 100.0, 1),
            "rangeability_required": round(Kv_design / Kv_fallC_min, 1),
            "rangeability_valve": 30.0,
            "dp_fully_open_design_bar": round(dp_tcv_actual_des, 3),
        },
        "dp_total_skid_ww_bar": dp_skid_ww_total_bar,
        "recommended_supply_dp_bar": round(dp_skid_ww_total_bar + 0.25, 2),
    }

    # 5. W-SAV Auslegungs- & Störfallnachweis (DVGW G 499:2026-02 / HEAT SV 422)
    wsav_verification = {
        "concept": "Absicherung durch Absperren nach DVGW G 499 Abschn. 4.3.2.3",
        "model": "HEAT SV 422 DN 100 (4\") ASME Class 600 RF Zwischenflansch",
        "quantity_per_train": 2,  # 1x Vorlauf + 1x Rücklauf direkt an den gasdruckfesten WT-Stutzen
        "quantity_total": 4,
        "ps_valve_barg": 100.0,
        "ts_max_valve_C": 120.0,
        "system_operating_pressure_ww_barg": 3.0,
        "system_design_pressure_ww_barg": 16.0,   # PN 16 Heizkreis nach W-SAV
        "wsav_trip_pressure_barg": 6.0,           # Kontrollgerät CV34.652 V15 Variante 04 (5,0–11,9 bar, AG 10)
        "wsav_trip_tolerance_max_barg": 6.6,      # 6.0 + 10 % AG 10 << PN 16 (und < typ. Kessel-SV 6–10 bar)
        "shell_design_pressure_barg": 70.0,       # Gasdruckfester Mantel >= DP_u = 70 bar(ü) > MOP_u = 60 bar(ü)
        "tube_rupture_scenario": {
            "assumed_event": "Rohrbündelleckage / Vollbruch 1 Wärmetauscherrohr (di = 16 mm) bei p1 = 60 bar(ü)",
            "max_gas_pressure_in_shell_barg": 60.0,
            "shell_test_pressure_barg": 105.0,    # 1,5 * DP_u nach EN 13445 / PED
            "vent_degas_line": "DN 25 gasdruckfest (Entlüftung/Entgasung ins Freie > 3 m über Gelände, mit Wasserabscheider/Syphon)",
            "status_monitoring": "Induktive Endlagenschalter Ex ia (ZS-201A/B, ZS-202A/B) + Drucküberwachung PT-201A/B (Alarm + Abschaltung)",
            "compliant_DVGW_G499": True,
        },
    }

    output = {
        "wall_thickness_EN13480_3": wall_results,
        "preheater_sizing": hx,
        "gas_hydraulics": gas_hydraulics,
        "ww_hydraulics": ww_hydraulics,
        "wsav_verification": wsav_verification,
    }
    out_path = BASE_DIR / "out_02_hydraulics_piping.json"
    out_path.write_text(json.dumps(output, indent=2, ensure_ascii=False), encoding="utf-8")

    # Konsolenausgabe
    print("=" * 82)
    print("MODUL 02: ROHRLEITUNGEN (EN 13480-3), HYDRAULIK, VORWÄRMER & W-SAV")
    print("=" * 82)
    print("1) Wanddicken nach DIN EN 13480-3:2024-12:")
    print(f"  {'Klasse':<9} {'DN':>4} {'OD':>6} {'PS':>4} {'e_calc':>6} {'e_ord':>6} {'WT_gew':>6} {'ID':>6} {'p_zul':>6} {'Ausl%':>6}")
    for w in wall_results:
        print(f"  {w['pipe_class']:<9} {w['dn']:>4} {w['od_mm']:>6.1f} {w['ps_barg']:>4.0f} "
              f"{w['e_calc_mm']:>6.2f} {w['e_ord_required_mm']:>6.2f} {w['selected_wt_mm']:>6.1f} "
              f"{w['id_mm']:>6.1f} {w['p_allowable_barg']:>6.1f} {w['stress_utilization_pct']:>5.1f}%")
    print("-" * 82)
    print("2) Gas-Strömungsgeschwindigkeiten & Druckverluste:")
    for g in gas_hydraulics:
        print(f"  {g['case_id']:<7}: v_Hdr250={g['inlet_header_DN250']['velocity_m_s']:>5.2f} m/s | "
              f"v_HD200={g['train_HD_DN200']['velocity_m_s']:>5.2f} m/s | "
              f"v_Reg150={g['reg_inlet_DN150']['velocity_m_s']:>5.2f} m/s | "
              f"v_MD250={g['outlet_MD_DN250']['velocity_m_s']:>5.2f} m/s | "
              f"dp_vorReg={g['dp_total_upstream_of_regulator_bar']:.3f} bar")
    print("-" * 82)
    print("3) Rohrbündel-Gasvorwärmer E-101A/B (TEMA BES, gasdruckfester Mantel PS 70 bar):")
    print(f"  Q_nenn = {hx['Q_design_kW']} kW | LMTD = {hx['LMTD_K']} K | U_o = {hx['U_overall_W_m2K']} W/(m²K)")
    print(f"  A_erf = {hx['A_required_m2']} m² | A_vorh = {hx['A_available_m2']} m² (+{hx['area_margin_pct']} % Reserve)")
    print(f"  Mantel OD {hx['shell_od_mm']}x{hx['shell_wt_mm']} mm | {hx['tube_count']} Rohre Ø{hx['tube_od_mm']}x{hx['tube_wt_mm']} mm, L={hx['tube_length_m']} m (FTF {hx['length_ftf_mm']} mm)")
    print(f"  dp_Gas (Fall A / B) = {hx['dp_gas_FallA_bar']} / {hx['dp_gas_FallB_bar']} bar | dp_WW = {hx['dp_water_design_bar']} bar")
    print(f"  Masse trocken / Betrieb / Hydrotest = {hx['mass_dry_kg']} / {hx['mass_operating_kg']} / {hx['mass_hydrotest_kg']} kg")
    print("-" * 82)
    print("4) Warmwasser-Hydraulik (MEG 42 %, 90/70 °C, DN 100) & TCV (SAMSON 3241):")
    print(f"  V_des = {V_w_des:.2f} m³/h -> v_DN100 = {ww_pipe['velocity_m_s']} m/s | dp_Skid_ges = {dp_skid_ww_total_bar} bar")
    print(f"  TCV Kv_des = {ww_hydraulics['tcv_sizing']['Kv_required_design_m3_h']} m³/h, "
          f"Kv_min = {ww_hydraulics['tcv_sizing']['Kv_required_FallC_min_m3_h']} m³/h "
          f"(Stellverh. {ww_hydraulics['tcv_sizing']['rangeability_required']}:1) -> Kvs = {Kvs_selected} m³/h")
    print(f"\nErgebnisse gespeichert: {out_path}")


if __name__ == "__main__":
    main()
