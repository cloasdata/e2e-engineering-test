#!/usr/bin/env python3
"""
GDRA Rinchnach - Basic Engineering
Modul 02: Druckstaffelung (DIN EN 12186 / DVGW G 491), Rohrleitungsdimensionierung,
Wanddickenberechnung nach DIN EN 13480-3, Flansch-p/T-Nachweis (DIN EN 1092-1)
und Druckverlustberechnung (Darcy-Weisbach via `fluids`).
"""

import math
from fluids.friction import friction_factor
from fluids.fittings import bend_rounded, entrance_sharp, exit_normal, contraction_conical, diffuser_conical
import calc_01_thermodynamik as c1

# =============================================================================
# 1. DRUCKSTAFFELUNG & AUSLEGUNGSDRUECKE (DIN EN 12186:2026-02 / DVGW G 491:2022-07)
# =============================================================================
PRESSURE_STAGING = {
    "upstream": {
        "MOP_u_barg": 60.0,
        "DP_u_barg": 63.0,          # Auslegungsdruck / PS fuer Hochdruckteil (Filter, Vorwaermer, HD-Rohrleitung)
        "PN_class": "PN 100",       # PN 63 unzulaessig bei TS=100 C (EN 1092-1 3E0 -> 58.5 bar < 60 bar!)
        "ASME_equiv": "Class 600",
        "TS_min_C": -20.0,          # Standort Rinchnach Aussenaufstellung
        "TS_max_C": 100.0,          # Durch 90 C Warmwasser-Vorlauf bei Gasstillstand (No-Flow)
        "STP_u_barg": 90.0,         # Festigkeitspruefung 1.43 * DP_u (= 90.1 bar) bzw. 1.5 * MOP_u (= 90 bar)
        "p_flange_P250GH_100C_PN63_bar": 58.5,
        "p_flange_P250GH_100C_PN100_bar": 92.8,
        "p_flange_P355QH1_100C_PN100_bar": 100.0,
    },
    "downstream": {
        "p_d_nom_barg": 30.0,       # Konstanter geregelter Ausgangsdruck (Schiene A - Betrieb)
        "p_d_standby_barg": 29.2,   # Sollwert Reserveschiene B (automatische Hot-Standby-Uebernahme)
        "p_monitor_barg": 31.5,     # 1. unabhaengige Sicherheitseinrichtung: Monitor-Regler (AC 2.5 / SG 5 -> max 33.1 bar)
        "p_sbv_set_barg": 32.5,     # Sicherheitsabblaseventil (SBV, Schleichgas-/Waermeausdehnungsabblasung vor SAV)
        "p_sav_opso_barg": 34.0,    # 2. unabhaengige Sicherheitseinrichtung: SAV OPSO (AG 2.5 -> max 34.85 bar)
        "p_sav_opso_max_barg": 34.85,
        "MOP_d_min_barg": 32.0,     # Minimale Anforderung an nachgeschaltetes Netz (MIP_d = 1.10 * 32 = 35.2 > 34.85 bar)
        "MOP_d_design_barg": 36.0,  # Auslegungs-MOPd fuer PN 40 Ausgangsteil (MIP_d = 1.10 * 36 = 39.6 <= 40 bar)
        "MIP_d_at_MOP32_barg": 35.2,
        "MIP_d_at_MOP36_barg": 39.6,
        "DP_d_barg": 40.0,          # Auslegungsdruck / PS fuer Ausgangsteil
        "PN_class": "PN 40",
        "ASME_equiv": "Class 300",
        "TS_min_C": -20.0,
        "TS_max_C": 80.0,           # Ausgangsseite nach Regler (normal 5-15 C, Stoerfall ohne Drosselung max 80 C)
        "STP_d_barg": 57.2,         # 1.43 * 40 bar = 57.2 bar (Hydrotest) bzw. 1.5 * 36 = 54 bar
        "p_flange_P250GH_80C_PN40_bar": 38.0,
    },
    "warm_water": {
        "p_op_barg": 3.5,           # Normaler Heizwasser-Betriebsdruck
        "p_wsav_set_barg": 6.0,     # Ansprechdruck W-SAV (HON 790, Feder F3: 3.5 - 16 bar)
        "p_ww_psv_set_barg": 8.0,   # Sicherheitsventil wasserseitig im HD-Abschnitt vor W-SAV (Entlastung in Entgaser/Fackel/Abblasung)
        "DP_ww_hp_barg": 63.0,      # Vorwaermer-Mantelseite & Rohrleitung bis W-SAV voll gasdruckfest (PN 100)!
        "PN_ww_hp": "PN 100",
        "DP_ww_lp_barg": 16.0,      # Nach W-SAV bis Liefergrenze Gegenflansch (abgesichert durch W-SAV bei 6 bar)
        "PN_ww_lp": "PN 16",
        "TS_min_C": -20.0,
        "TS_max_C": 110.0,          # Heizwasser Vorlauf 90 C + Sicherheit
    },
}

# =============================================================================
# 2. ROHRLEITUNGSKATALOG (EN 10220 / EN 10216-3 / EN 10208-2) & WANDDICKEN EN 13480-3
# =============================================================================
# Werkstoff Gasleitungen (HD & ND): L360NB (1.0582, EN 10208-2) bzw. P355NL1 (1.0566, EN 10216-3)
# -> Kerbschlagarbeit >= 27 J bei -20 C (Standort Rinchnach!) garantiert!
# Zulaessige Berechnungsspannung f nach DIN EN 13480-3 Abs. 5.2.1 fuer ferritische Staehle:
#   f = min( R_p0.2,t / 1.5 , R_m,20 / 2.4 )
# Fuer P355NL1 (t <= 16 mm, EN 10216-3):
#   R_eH(20 C) = 355 MPa, R_p0.2(100 C) = 304 MPa, R_m(20 C) = 490 MPa
#   f(100 C) = min(304 / 1.5, 490 / 2.4) = min(202.67, 204.17) = 202.67 MPa
# Fuer P235GH / P265GH (Warmwasser ND PN 16):
#   P265GH: R_p0.2(110 C) ~ 222 MPa, R_m(20 C) = 410 MPa -> f = min(148.0, 170.8) = 148.0 MPa
# Nahtfaktor z = 1.0 (nahtlose Rohre nach EN 10216-3 bzw. 100 % ZfP bei laengsnahtgeschweissten)
# Zuschlaege:
#   c0 (Korrosionszuschlag): 1.0 mm (trockenes Erdgas nach G 260 bzw. inhibiertes Wasser-Glykol; konservativ 1.0 mm)
#   c1 (Minustoleranz Wanddicke nahtlos EN 10216-3): 12.5 % von e_n (Faktor 1 / 0.875)
#   c2 (Biege-/Bearbeitungszuschlag): 0.0 mm fuer gerade Rohre (fuer Boegen separat mit Faktor)

MATERIALS = {
    "P355NL1": {
        "norm": "DIN EN 10216-3 (nahtlos) / alt. L360NB DIN EN 10208-2",
        "wnr": "1.0566",
        "Rm_20_MPa": 490.0,
        "Rp02_100C_MPa": 304.0,
        "Rp02_80C_MPa": 318.0,
        "f_100C_MPa": round(min(304.0 / 1.5, 490.0 / 2.4), 2),
        "f_80C_MPa": round(min(318.0 / 1.5, 490.0 / 2.4), 2),
        "impact_test": "27 J bei -40 C (sicher <= -20 C Rinchnach)",
        "rho_steel_kg_m3": 7850.0,
    },
    "P265GH": {
        "norm": "DIN EN 10216-2 (nahtlos) / P235GH",
        "wnr": "1.0425",
        "Rm_20_MPa": 410.0,
        "Rp02_110C_MPa": 222.0,
        "f_110C_MPa": round(min(222.0 / 1.5, 410.0 / 2.4), 2),
        "impact_test": "27 J bei -20 C (Sonderanforderung / alt. P355NL1)",
        "rho_steel_kg_m3": 7850.0,
    },
}

# Definierte Leitungsabschnitte der GDRA Rinchnach
PIPE_SECTIONS = [
    {
        "id": "GAS_IN_HDR",
        "label": "Gas-Eingangssammler & Erduebergang (HD)",
        "pipe_class": "G100-CS",
        "DN": 200,
        "OD_mm": 219.1,
        "t_nom_mm": 8.0,     # EN 10220 Normwanddicke (8.0 mm fuer DN 200 PN 100!)
        "PN": "PN 100",
        "p_design_bar": 63.0,
        "T_design_C": 100.0,
        "material": "P355NL1",
        "c0_mm": 1.0,
        "c1_pct": 12.5,
        "z": 1.0,
        "roughness_mm": 0.045,
        "stream": "gas_in",
        "v_limit_m_s": 20.0,
    },
    {
        "id": "GAS_TRAIN_HP",
        "label": "Gas-Schiene HD (Filter -> Vorwaermer -> Reduzierung vor SAV)",
        "pipe_class": "G100-CS",
        "DN": 200,
        "OD_mm": 219.1,
        "t_nom_mm": 8.0,
        "PN": "PN 100",
        "p_design_bar": 63.0,
        "T_design_C": 100.0,
        "material": "P355NL1",
        "c0_mm": 1.0,
        "c1_pct": 12.5,
        "z": 1.0,
        "roughness_mm": 0.045,
        "stream": "gas_pre",
        "v_limit_m_s": 20.0,
    },
    {
        "id": "GAS_REG_SPOOL",
        "label": "Gas-Reglerstrecke (SAV -> Monitor -> Arbeitsregler, reduziert)",
        "pipe_class": "G100-CS",
        "DN": 100,
        "OD_mm": 114.3,
        "t_nom_mm": 6.3,     # Kraeftige Wandung fuer geringe Schallabstrahlung & hohe Sicherheit
        "PN": "PN 100",
        "p_design_bar": 63.0,
        "T_design_C": 100.0,
        "material": "P355NL1",
        "c0_mm": 1.0,
        "c1_pct": 12.5,
        "z": 1.0,
        "roughness_mm": 0.045,
        "stream": "gas_reg_in",
        "v_limit_m_s": 70.0,  # Kurzstrecke in Armaturenengstelle (Reglereintritt/SAV-Koerper, zulaessig bis ~70 m/s)
    },
    {
        "id": "GAS_TRAIN_LP",
        "label": "Gas-Schiene ND (Reglerausgang erweitert -> Ausgangsschieber)",
        "pipe_class": "G40-CS",
        "DN": 200,
        "OD_mm": 219.1,
        "t_nom_mm": 6.3,     # EN 10220 Normwanddicke (auch akustisch vorteilhaft!)
        "PN": "PN 40",
        "p_design_bar": 40.0,
        "T_design_C": 80.0,
        "material": "P355NL1",
        "c0_mm": 1.0,
        "c1_pct": 12.5,
        "z": 1.0,
        "roughness_mm": 0.045,
        "stream": "gas_out",
        "v_limit_m_s": 20.0,
    },
    {
        "id": "GAS_OUT_HDR",
        "label": "Gas-Ausgangssammler & Erduebergang (ND)",
        "pipe_class": "G40-CS",
        "DN": 250,
        "OD_mm": 273.0,
        "t_nom_mm": 6.3,
        "PN": "PN 40",
        "p_design_bar": 40.0,
        "T_design_C": 80.0,
        "material": "P355NL1",
        "c0_mm": 1.0,
        "c1_pct": 12.5,
        "z": 1.0,
        "roughness_mm": 0.045,
        "stream": "gas_out",
        "v_limit_m_s": 20.0,
    },
    {
        "id": "GAS_VENT",
        "label": "Entspannungs-, Abblase- & SBV-Leitung",
        "pipe_class": "G16-VN",
        "DN": 50,
        "OD_mm": 60.3,
        "t_nom_mm": 3.6,
        "PN": "PN 40",       # Aus Sicherheitsgruenden PN 40 bis Endarmatur
        "p_design_bar": 40.0,
        "T_design_C": 60.0,
        "material": "P355NL1",
        "c0_mm": 1.0,
        "c1_pct": 12.5,
        "z": 1.0,
        "roughness_mm": 0.045,
        "stream": "vent",
        "v_limit_m_s": 100.0,
    },
    {
        "id": "WW_TRAIN_HP",
        "label": "Warmwasser Schiene HD (Vorwaermer <-> W-SAV, voll gasdruckfest)",
        "pipe_class": "W100-CS",
        "DN": 80,
        "OD_mm": 88.9,
        "t_nom_mm": 5.0,
        "PN": "PN 100",
        "p_design_bar": 63.0,
        "T_design_C": 110.0,
        "material": "P355NL1",
        "c0_mm": 1.0,
        "c1_pct": 12.5,
        "z": 1.0,
        "roughness_mm": 0.045,
        "stream": "ww_train",
        "v_limit_m_s": 2.5,
    },
    {
        "id": "WW_TRAIN_LP",
        "label": "Warmwasser Schiene ND (W-SAV -> TCV -> Sammler)",
        "pipe_class": "W16-CS",
        "DN": 80,
        "OD_mm": 88.9,
        "t_nom_mm": 3.6,
        "PN": "PN 16",
        "p_design_bar": 16.0,
        "T_design_C": 110.0,
        "material": "P265GH",
        "c0_mm": 1.0,
        "c1_pct": 12.5,
        "z": 1.0,
        "roughness_mm": 0.045,
        "stream": "ww_train",
        "v_limit_m_s": 2.5,
    },
    {
        "id": "WW_HDR_LP",
        "label": "Warmwasser Hauptsammler Vor-/Ruecklauf bis Liefergrenze Gegenflansch",
        "pipe_class": "W16-CS",
        "DN": 100,
        "OD_mm": 114.3,
        "t_nom_mm": 3.6,
        "PN": "PN 16",
        "p_design_bar": 16.0,
        "T_design_C": 110.0,
        "material": "P265GH",
        "c0_mm": 1.0,
        "c1_pct": 12.5,
        "z": 1.0,
        "roughness_mm": 0.045,
        "stream": "ww_hdr",
        "v_limit_m_s": 2.0,
    },
]


def calc_wall_thickness_en13480(sec):
    """
    Berechnung der Mindestwanddicke nach DIN EN 13480-3, Gleichung (6.1-1):
        e = (p_c * D_o) / (2 * f * z + p_c)
        e_min = e + c0
        e_ord = e_min / (1 - c1/100)
    Zusaetzlich Pruefung der max. zulaessigen Betriebs-/Berechnungsdrucks mit gewaehlter Wanddicke.
    """
    mat = MATERIALS[sec["material"]]
    if sec["material"] == "P355NL1":
        f = mat["f_100C_MPa"] if sec["T_design_C"] >= 100.0 else mat["f_80C_MPa"]
    else:
        f = mat["f_110C_MPa"]

    p_c_MPa = sec["p_design_bar"] * 0.1
    Do = sec["OD_mm"]
    z = sec["z"]
    c0 = sec["c0_mm"]
    c1_frac = sec["c1_pct"] / 100.0

    # Berechnungs-Wanddicke e (Gl. 6.1-1)
    e_calc = (p_c_MPa * Do) / (2.0 * f * z + p_c_MPa)
    e_min = e_calc + c0
    e_ord = e_min / (1.0 - c1_frac)

    t_nom = sec["t_nom_mm"]
    t_eff = t_nom * (1.0 - c1_frac) - c0  # verfuegbare tragende Wanddicke nach Korrosion & Toleranz
    p_allow_MPa = (2.0 * f * z * t_eff) / (Do - t_eff)
    utilization_pct = (p_c_MPa / p_allow_MPa) * 100.0

    ID_mm = Do - 2.0 * t_nom
    area_m2 = math.pi * (ID_mm / 1000.0) ** 2 / 4.0
    # Metergewicht Stahlrohr (kg/m)
    m_kg_m = math.pi * (Do - t_nom) * t_nom * 1e-6 * mat["rho_steel_kg_m3"]

    return {
        "f_allow_MPa": f,
        "e_calc_mm": round(e_calc, 3),
        "e_min_mm": round(e_min, 3),
        "e_ord_mm": round(e_ord, 3),
        "t_nom_mm": t_nom,
        "t_eff_mm": round(t_eff, 3),
        "ID_mm": round(ID_mm, 1),
        "area_m2": round(area_m2, 6),
        "p_allow_bar": round(p_allow_MPa * 10.0, 1),
        "stress_utilization_pct": round(utilization_pct, 1),
        "compliant": t_nom >= e_ord,
        "mass_kg_m": round(m_kg_m, 2),
    }


def calc_velocities_and_pressure_drops(thermo_data, pipe_results):
    """Berechnet Stroemungsgeschwindigkeiten fuer alle Betriebsfaelle und Druckverluste je Gas- & WW-Schiene."""
    by_id = {p["id"]: p for p in pipe_results}
    cases = thermo_data["operating_cases"]
    ww_rho = thermo_data["warm_water"]["states"]["AVG_80C"]["rho_kg_m3"]
    ww_mu = thermo_data["warm_water"]["states"]["AVG_80C"]["mu_mPas"] * 1e-3
    V_ww_des_m3_s = thermo_data["heater_design_summary"]["V_ww_nominal_m3_h"] / 3600.0

    vel_table = []
    for p in pipe_results:
        stream = p["stream"]
        A = p["area_m2"]
        row = {"id": p["id"], "DN": p["DN"], "ID_mm": p["ID_mm"], "v_limit_m_s": p["v_limit_m_s"], "cases": {}}
        if stream in ("gas_in", "gas_pre", "gas_reg_in", "gas_out"):
            for c in cases:
                if stream == "gas_in":
                    V_m3_s = c["V_act1_m3_h"] / 3600.0
                    a_sound = c["a1_m_s"]
                elif stream in ("gas_pre", "gas_reg_in"):
                    V_m3_s = c["V_act_pre_m3_h"] / 3600.0
                    a_sound = c["a_pre_m_s"]
                else:
                    V_m3_s = c["V_act2_m3_h"] / 3600.0
                    a_sound = c["a2_m_s"]
                v = V_m3_s / A
                row["cases"][c["id"]] = {
                    "v_m_s": round(v, 2),
                    "mach": round(v / a_sound, 4),
                    "ok": v <= p["v_limit_m_s"],
                }
            row["v_max_m_s"] = max(v["v_m_s"] for v in row["cases"].values())
            row["all_ok"] = all(v["ok"] for v in row["cases"].values())
        elif stream in ("ww_train", "ww_hdr"):
            v_des = V_ww_des_m3_s / A
            v_nom = (cases[3]["V_ww_net_m3_h"] / 3600.0) / A
            row["cases"]["A_design"] = {"v_m_s": round(v_des, 2), "ok": v_des <= p["v_limit_m_s"]}
            row["cases"]["N_nominal"] = {"v_m_s": round(v_nom, 2), "ok": v_nom <= p["v_limit_m_s"]}
            row["v_max_m_s"] = round(v_des, 2)
            row["all_ok"] = v_des <= p["v_limit_m_s"]
        else:
            row["cases"]["blowdown_check"] = {"v_m_s": 0.0, "ok": True}
            row["v_max_m_s"] = 0.0
            row["all_ok"] = True
        vel_table.append(row)

    # Detaillierte Druckverlustberechnung Gas-Schiene fuer Fall B (massgebend: kleinstes verfuegbares dp = 10 bar, hoechster Volumenstrom!)
    # sowie Fall A und Fall N
    dp_gas_cases = {}
    for c in cases:
        # 1) HD-Rohrleitung (DN 200, L ~ 10.5 m: Erduebergang + Eingangssammler + Schiene bis Regler)
        sec_hp = by_id["GAS_TRAIN_HP"]
        D_hp = sec_hp["ID_mm"] / 1000.0
        v_hp = (c["V_act_pre_m3_h"] / 3600.0) / sec_hp["area_m2"]
        rho_hp = c["rho_pre_kg_m3"]
        mu_hp = c["mu_pre_uPas"] * 1e-6
        Re_hp = rho_hp * v_hp * D_hp / mu_hp
        f_hp = friction_factor(Re=Re_hp, eD=sec_hp["roughness_mm"] / sec_hp["ID_mm"])
        # Formstuecke HD: 2 Kugelhahne voll (zeta=0.10), 4 Boegen 90 deg R=1.5D (4*0.20), 1 T-Stueck Abzweig (0.90), 1 Reduzierung 200->100 (0.35)
        K_hp = 2 * 0.10 + 4 * 0.20 + 0.90 + 0.35
        L_hp = 11.0
        dp_pipe_hp_bar = (f_hp * (L_hp / D_hp) + K_hp) * 0.5 * rho_hp * v_hp ** 2 / 1e5

        # 2) Patronenfilter (sauber / verschmutzt Auslegungsgrenze):
        # Typischer HD-Patronenfilter DN 200: dp_clean ~ 0.08 bar bei Fall B (skaliert quadratisch mit rho*v^2), Alarm 0.5 bar, Wechsel 0.8 bar
        dp_filter_clean_bar = 0.08 * (rho_hp * v_hp ** 2) / (32.4 * 14.5 ** 2)
        dp_filter_dirty_bar = 0.50  # Auslegungsgrenze vor Filterwechsel (PDT-Alarm)

        # 3) Rohrbündel-Gasvorwaermer gasseitig (DN 200 Stutzen, Rohrbündel):
        # Auslegung: dp_hx_gas ~ 0.25 bar bei max. Volumenstrom Fall B (skaliert mit rho*v^2)
        dp_hx_gas_bar = 0.25 * (rho_hp * v_hp ** 2) / (32.4 * 14.5 ** 2)

        # 4) SAV DN 100 (HON 711 axial, sehr geringer Druckverlust zeta ~ 0.55)
        sec_reg = by_id["GAS_REG_SPOOL"]
        v_reg = (c["V_act_pre_m3_h"] / 3600.0) / sec_reg["area_m2"]
        dp_sav_bar = 0.55 * 0.5 * rho_hp * v_reg ** 2 / 1e5

        # 5) ND-Rohrleitung (DN 200 Schiene L=4.5 m + DN 250 Ausgangssammler & Erduebergang L=7.5 m)
        sec_lp = by_id["GAS_TRAIN_LP"]
        D_lp = sec_lp["ID_mm"] / 1000.0
        v_lp = (c["V_act2_m3_h"] / 3600.0) / sec_lp["area_m2"]
        rho_lp = c["rho2_kg_m3"]
        mu_lp = c["mu2_uPas"] * 1e-6
        Re_lp = rho_lp * v_lp * D_lp / mu_lp
        f_lp = friction_factor(Re=Re_lp, eD=sec_lp["roughness_mm"] / sec_lp["ID_mm"])
        # Erweiterung 100->200 (0.45), 2 Boegen (0.40), 1 Kugelhahn (0.10), 1 T-Stueck Zusammenfuehrung (0.60)
        K_lp = 0.45 + 0.40 + 0.10 + 0.60
        dp_pipe_lp_bar = (f_lp * (5.0 / D_lp) + K_lp) * 0.5 * rho_lp * v_lp ** 2 / 1e5

        sec_hdr = by_id["GAS_OUT_HDR"]
        D_hdr = sec_hdr["ID_mm"] / 1000.0
        v_hdr = (c["V_act2_m3_h"] / 3600.0) / sec_hdr["area_m2"]
        Re_hdr = rho_lp * v_hdr * D_hdr / mu_lp
        f_hdr = friction_factor(Re=Re_hdr, eD=sec_hdr["roughness_mm"] / sec_hdr["ID_mm"])
        K_hdr = 0.10 + 2 * 0.20  # Hauptkugelhahn + 2 Boegen Erduebergang
        dp_hdr_lp_bar = (f_hdr * (7.5 / D_hdr) + K_hdr) * 0.5 * rho_lp * v_hdr ** 2 / 1e5

        dp_total_clean = dp_pipe_hp_bar + dp_filter_clean_bar + dp_hx_gas_bar + dp_sav_bar + dp_pipe_lp_bar + dp_hdr_lp_bar
        dp_total_dirty = dp_pipe_hp_bar + dp_filter_dirty_bar + dp_hx_gas_bar + dp_sav_bar + dp_pipe_lp_bar + dp_hdr_lp_bar
        dp_avail = c["p1_barg"] - c["p2_barg"]
        dp_for_reg_dirty = dp_avail - dp_total_dirty

        dp_gas_cases[c["id"]] = {
            "dp_pipe_hp_bar": round(dp_pipe_hp_bar, 3),
            "dp_filter_clean_bar": round(dp_filter_clean_bar, 3),
            "dp_filter_dirty_bar": round(dp_filter_dirty_bar, 3),
            "dp_hx_gas_bar": round(dp_hx_gas_bar, 3),
            "dp_sav_bar": round(dp_sav_bar, 3),
            "dp_pipe_lp_bar": round(dp_pipe_lp_bar + dp_hdr_lp_bar, 3),
            "dp_total_clean_bar": round(dp_total_clean, 3),
            "dp_total_dirty_bar": round(dp_total_dirty, 3),
            "dp_available_bar": round(dp_avail, 2),
            "dp_net_for_regulators_dirty_bar": round(dp_for_reg_dirty, 3),
            "p1_at_reg_inlet_dirty_barg": round(c["p1_barg"] - (dp_pipe_hp_bar + dp_filter_dirty_bar + dp_hx_gas_bar + dp_sav_bar), 3),
            "p2_at_reg_outlet_barg": round(c["p2_barg"] + dp_pipe_lp_bar + dp_hdr_lp_bar, 3),
        }

    # Druckverlust Warmwasserseite innerhalb Liefergrenze (bei Auslegungsvolumenstrom V_ww_nominal)
    # 1) DN 100 Sammler (Vor- + Ruecklauf gesamt ~ 9 m)
    sec_ww_hdr = by_id["WW_HDR_LP"]
    D_wh = sec_ww_hdr["ID_mm"] / 1000.0
    v_wh = V_ww_des_m3_s / sec_ww_hdr["area_m2"]
    Re_wh = ww_rho * v_wh * D_wh / ww_mu
    f_wh = friction_factor(Re=Re_wh, eD=sec_ww_hdr["roughness_mm"] / sec_ww_hdr["ID_mm"])
    K_wh = 2 * 0.15 + 4 * 0.25 + 2 * 0.90  # 2 Absperrarmaturen + 4 Boegen + 2 T-Stuecke
    dp_ww_hdr_bar = (f_wh * (9.0 / D_wh) + K_wh) * 0.5 * ww_rho * v_wh ** 2 / 1e5

    # 2) DN 80 Schiene (Vor- + Ruecklauf gesamt ~ 10 m, inkl. 2 Absperrklappen/Kugelhahne + 6 Boegen)
    sec_ww_tr = by_id["WW_TRAIN_LP"]
    D_wt = sec_ww_tr["ID_mm"] / 1000.0
    v_wt = V_ww_des_m3_s / sec_ww_tr["area_m2"]
    Re_wt = ww_rho * v_wt * D_wt / ww_mu
    f_wt = friction_factor(Re=Re_wt, eD=sec_ww_tr["roughness_mm"] / sec_ww_tr["ID_mm"])
    K_wt = 2 * 0.20 + 6 * 0.25 + 1.0  # Armaturen + Boegen + Rueckschlag/Uebergaenge
    dp_ww_tr_bar = (f_wt * (10.0 / D_wt) + K_wt) * 0.5 * ww_rho * v_wt ** 2 / 1e5

    # 3) 2 x W-SAV HON 790 DN 80 (Kv Vorlauf = 99 m3/h, Kv Ruecklauf = 114 m3/h)
    V_ww_h = thermo_data["heater_design_summary"]["V_ww_nominal_m3_h"]
    sg_ww = ww_rho / 1000.0
    dp_wsav_vl_bar = sg_ww * (V_ww_h / 99.0) ** 2
    dp_wsav_rl_bar = sg_ww * (V_ww_h / 114.0) ** 2

    # 4) Vorwaermer Mantelseite (Wasser-Glykol): Auslegung <= 0.35 bar
    dp_hx_ww_bar = 0.30

    # 5) WW-Temperaturregelventil TCV (Samson 3241 DN 65, Kvs = 63 m3/h -> bei Vollast 42.9 m3/h: dp = (42.9/63)^2 * 1.015 = 0.47 bar -> sehr gute Ventilautoritaet!)
    Kvs_tcv = 63.0
    dp_tcv_bar = sg_ww * (V_ww_h / Kvs_tcv) ** 2

    dp_ww_total_bar = dp_ww_hdr_bar + dp_ww_tr_bar + dp_wsav_vl_bar + dp_wsav_rl_bar + dp_hx_ww_bar + dp_tcv_bar
    tcv_authority = dp_tcv_bar / dp_ww_total_bar

    dp_ww = {
        "V_ww_design_m3_h": round(V_ww_h, 2),
        "dp_header_DN100_bar": round(dp_ww_hdr_bar, 3),
        "dp_train_DN80_bar": round(dp_ww_tr_bar, 3),
        "dp_wsav_vl_DN80_bar": round(dp_wsav_vl_bar, 3),
        "dp_wsav_rl_DN80_bar": round(dp_wsav_rl_bar, 3),
        "dp_hx_shell_bar": round(dp_hx_ww_bar, 3),
        "dp_tcv_DN65_Kvs63_bar": round(dp_tcv_bar, 3),
        "dp_total_skid_bar": round(dp_ww_total_bar, 3),
        "tcv_authority": round(tcv_authority, 2),
        "min_supply_dp_required_bar": round(math.ceil(dp_ww_total_bar * 10.0) / 10.0 + 0.2, 1),
    }

    return vel_table, dp_gas_cases, dp_ww


def run(thermo_data=None):
    if thermo_data is None:
        thermo_data = c1.run()

    pipe_results = []
    for sec in PIPE_SECTIONS:
        wt = calc_wall_thickness_en13480(sec)
        merged = dict(sec)
        merged.update(wt)
        pipe_results.append(merged)

    vel_table, dp_gas, dp_ww = calc_velocities_and_pressure_drops(thermo_data, pipe_results)

    return {
        "pressure_staging": PRESSURE_STAGING,
        "materials": MATERIALS,
        "pipe_sections": pipe_results,
        "velocities": vel_table,
        "pressure_drops_gas": dp_gas,
        "pressure_drops_ww": dp_ww,
    }


if __name__ == "__main__":
    r = run()
    print("=== WANDDICKEN NACH DIN EN 13480-3 ===")
    print(f"{'ID':<15} {'DN':>4} {'OD x t':>11} {'PN':>7} {'e_calc':>7} {'e_ord':>7} {'p_zul':>7} {'Ausl%':>6} {'OK':>4}")
    for p in r["pipe_sections"]:
        print(f"{p['id']:<15} {p['DN']:>4} {p['OD_mm']:>5.1f}x{p['t_nom_mm']:<4.1f} {p['PN']:>7} "
              f"{p['e_calc_mm']:>7.2f} {p['e_ord_mm']:>7.2f} {p['p_allow_bar']:>7.1f} {p['stress_utilization_pct']:>6.1f} {str(p['compliant']):>4}")
    print("\n=== STROEMUNGSGESCHWINDIGKEITEN ===")
    for v in r["velocities"]:
        c_str = " | ".join(f"{k}:{val['v_m_s']:.2f}m/s" for k, val in v["cases"].items())
        print(f"{v['id']:<15} DN{v['DN']:<3} (Lim {v['v_limit_m_s']:>4.1f}): {c_str}  [OK={v['all_ok']}]")
    print("\n=== DRUCKVERLUSTE GAS (Fall B massgebend) ===")
    print(r["pressure_drops_gas"]["B"])
    print("\n=== DRUCKVERLUSTE WARMWASSER (Auslegung 910 kW) ===")
    print(r["pressure_drops_ww"])
