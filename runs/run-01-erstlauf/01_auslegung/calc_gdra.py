"""
Verfahrenstechnische & rohrleitungstechnische Auslegung
Gasdruckregelanlage (GDRA) Rinchnach - 2 x 100 %
Normen: DVGW G 491, DVGW G 260, DIN EN 12186, DIN EN 13480-3

Berechnung mit realem Gasmodell (Peng-Robinson EOS via `thermo`)
sowie Stroemungsmechanik / Druckverlusten via `fluids`.
"""

import json
import math
import os
from dataclasses import dataclass, asdict

import numpy as np
from scipy.optimize import brentq
from thermo import ChemicalConstantsPackage, CEOSGas, PRMIX, FlashPureVLS
from thermo.eos_mix import PRMIX as PRMIX_EOS
from fluids.friction import friction_factor
from fluids.core import Reynolds
from fluids.fittings import bend_rounded, entrance_sharp, exit_normal, contraction_conical, diffuser_conical

# ---------------------------------------------------------------------------
# 1. Gaszusammensetzung Erdgas H nach DVGW G 260 (Molanteile)
# ---------------------------------------------------------------------------
COMP_NAMES = ["methane", "ethane", "propane", "n-butane", "nitrogen", "carbon dioxide"]
ZS = [0.920, 0.045, 0.010, 0.003, 0.012, 0.010]  # Summe = 1.000

constants, properties = ChemicalConstantsPackage.from_IDs(COMP_NAMES)

# Konstanten
P_ATM = 101325.0       # Pa (Standard-Bezugsdruck fuer bar(ue) -> bar(a))
P_RINCHNACH = 94800.0  # Pa (mittlerer Luftdruck Rinchnach ca. 565 m ue. NN, zur Info)
T_NORM = 273.15        # K (0 degC, DIN 1343 Normzustand)
P_NORM = 101325.0      # Pa


def gas_state(T_K: float, P_Pa: float):
    """Berechnet Realgaszustand mittels Peng-Robinson-Zustandsgleichung (thermo)."""
    eos = PRMIX(
        T=T_K, P=P_Pa, zs=ZS,
        Tcs=constants.Tcs, Pcs=constants.Pcs, omegas=constants.omegas
    )
    gas = CEOSGas(
        PRMIX,
        eos_kwargs={"Tcs": constants.Tcs, "Pcs": constants.Pcs, "omegas": constants.omegas},
        HeatCapacityGases=properties.HeatCapacityGases,
        T=T_K, P=P_Pa, zs=ZS
    )
    MW = sum(z * mw for z, mw in zip(ZS, constants.MWs))  # g/mol = kg/kmol
    rho_molar = 1.0 / eos.V_g   # mol/m3
    rho = rho_molar * (MW / 1000.0)  # kg/m3
    H_mass = gas.H() / (MW / 1000.0)  # J/kg
    Cp_mass = gas.Cp() / (MW / 1000.0)  # J/(kg*K)
    Cv_mass = gas.Cv() / (MW / 1000.0)  # J/(kg*K)
    kappa = Cp_mass / Cv_mass
    Z = eos.Z_g
    # Viskositaet via Herning-Zipperer Mischungsregel + Lucas/pure gas viscosity bei T, P
    mus = []
    for i in range(len(COMP_NAMES)):
        mu_i = properties.ViscosityGases[i](T_K, P_Pa)
        if mu_i is None:
            mu_i = 1.1e-5
        mus.append(mu_i)
    num = sum(ZS[i] * mus[i] * math.sqrt(constants.MWs[i]) for i in range(len(ZS)))
    den = sum(ZS[i] * math.sqrt(constants.MWs[i]) for i in range(len(ZS)))
    mu = num / den  # Pa*s
    # Joule-Thomson-Koeffizient (numerisch dT/dP bei konstantem H)
    dP = 1000.0  # Pa
    # H(T, P) = const => (dT/dP)_H = -(dH/dP)_T / Cp
    gas_p = CEOSGas(
        PRMIX,
        eos_kwargs={"Tcs": constants.Tcs, "Pcs": constants.Pcs, "omegas": constants.omegas},
        HeatCapacityGases=properties.HeatCapacityGases,
        T=T_K, P=P_Pa + dP, zs=ZS
    )
    dH_dP_T = (gas_p.H() - gas.H()) / dP  # J/(mol*Pa)
    mu_JT = -(dH_dP_T / gas.Cp()) * 1e5   # K/bar
    # Schallgeschwindigkeit a = sqrt(kappa * Z * R_s * T)
    R_s = 8314.462618 / MW  # J/(kg*K)
    c_sound = math.sqrt(kappa * Z * R_s * T_K)
    return {
        "T_C": T_K - 273.15,
        "P_barg": (P_Pa - P_ATM) / 1e5,
        "P_bara": P_Pa / 1e5,
        "MW_g_mol": MW,
        "Z": Z,
        "rho_kg_m3": rho,
        "H_kJ_kg": H_mass / 1000.0,
        "Cp_kJ_kgK": Cp_mass / 1000.0,
        "kappa": kappa,
        "mu_Pa_s": mu,
        "mu_JT_K_bar": mu_JT,
        "c_sound_m_s": c_sound,
    }


def isenthalpic_outlet_T(H_target_kJ_kg: float, P2_Pa: float) -> float:
    """Bestimmt Austrittstemperatur T2 [K] bei isenthalper Drosselung auf P2."""
    def residual(T_K):
        return gas_state(T_K, P2_Pa)["H_kJ_kg"] - H_target_kJ_kg
    return brentq(residual, 200.0, 420.0, xtol=1e-4)


def required_preheat_T(T2_target_K: float, P1_after_preheat_Pa: float, P2_Pa: float) -> float:
    """Bestimmt erforderliche Temperatur nach Vorwaermer T1_pre [K] fuer Ziel-T2 nach Drosselung."""
    H_target = gas_state(T2_target_K, P2_Pa)["H_kJ_kg"]
    def residual(T_pre_K):
        return gas_state(T_pre_K, P1_after_preheat_Pa)["H_kJ_kg"] - H_target
    return brentq(residual, 250.0, 420.0, xtol=1e-4)


# ---------------------------------------------------------------------------
# 2. Normzustand & Brennwert (DVGW G 260 Kontrolle)
# ---------------------------------------------------------------------------
norm_state = gas_state(T_NORM, P_NORM)
# Molare Brennwerte (25 degC / 0 degC DIN EN ISO 6976 naeherungsweise Standardwerte MJ/Nm3)
Hs_comp_MJ_Nm3 = [39.82, 70.29, 101.21, 133.78, 0.0, 0.0]
Hi_comp_MJ_Nm3 = [35.88, 64.36, 93.22, 123.55, 0.0, 0.0]
Hs_MJ_Nm3 = sum(z * h for z, h in zip(ZS, Hs_comp_MJ_Nm3)) / norm_state["Z"]
Hi_MJ_Nm3 = sum(z * h for z, h in zip(ZS, Hi_comp_MJ_Nm3)) / norm_state["Z"]
rho_air_n = 1.2929  # kg/Nm3
d_rel = norm_state["rho_kg_m3"] / rho_air_n
Wobbe_s_MJ_Nm3 = Hs_MJ_Nm3 / math.sqrt(d_rel)

# ---------------------------------------------------------------------------
# 3. Betriebsfaelle berechnen
# ---------------------------------------------------------------------------
DP_UPSTREAM_EST = 0.8e5  # Pa (ca. 0.8 bar Druckverlust Filter + Vorwaermer + Rohr/Armaturen vor Regler)

CASES = [
    {"id": "Fall_A", "name": "Max. Heizleistung (Winter / Max. Last)", "p1_barg": 60.0, "T1_C": 0.0, "m_dot": 15.0, "p2_barg": 30.0, "T2_target_C": 5.0},
    {"id": "Fall_B", "name": "Max. Volumenstrom (Sommer / Min. p1)", "p1_barg": 40.0, "T1_C": 15.0, "m_dot": 15.0, "p2_barg": 30.0, "T2_target_C": 5.0},
    {"id": "Fall_C", "name": "Teillast (Stellverhaeltnis Regler)", "p1_barg": 60.0, "T1_C": 15.0, "m_dot": 5.0, "p2_barg": 30.0, "T2_target_C": 5.0},
    {"id": "Fall_N", "name": "Nominalbetrieb", "p1_barg": 50.0, "T1_C": 8.0, "m_dot": 10.0, "p2_barg": 30.0, "T2_target_C": 5.0},
]

case_results = []
for c in CASES:
    P1_Pa = c["p1_barg"] * 1e5 + P_ATM
    P1_reg_Pa = P1_Pa - DP_UPSTREAM_EST
    P2_Pa = c["p2_barg"] * 1e5 + P_ATM
    T1_K = c["T1_C"] + 273.15
    T2_target_K = c["T2_target_C"] + 273.15

    st1 = gas_state(T1_K, P1_Pa)
    # Ungeregelte/unvorgewaermte Drosselung ab P1 -> P2
    T2_unheated_K = isenthalpic_outlet_T(st1["H_kJ_kg"], P2_Pa)
    T2_unheated_C = T2_unheated_K - 273.15

    # Vorwaermung erforderlich?
    if T2_unheated_C < c["T2_target_C"]:
        T_pre_K = required_preheat_T(T2_target_K, P1_reg_Pa, P2_Pa)
        st_pre = gas_state(T_pre_K, P1_reg_Pa)
        st2 = gas_state(T2_target_K, P2_Pa)
        Q_net_kW = c["m_dot"] * (st_pre["H_kJ_kg"] - st1["H_kJ_kg"])
    else:
        T_pre_K = T1_K
        st_pre = gas_state(T1_K, P1_reg_Pa)
        st2 = gas_state(T2_unheated_K, P2_Pa)
        Q_net_kW = 0.0

    V_norm_m3_h = (c["m_dot"] * 3600.0) / norm_state["rho_kg_m3"]
    V_op1_m3_h = (c["m_dot"] * 3600.0) / st1["rho_kg_m3"]
    V_op2_m3_h = (c["m_dot"] * 3600.0) / st2["rho_kg_m3"]

    # Erforderlicher KG-Wert nach DIN EN 334 / DVGW G 491 (unterkritische Stroemung da p2 > 0.5*p1)
    # Q_n = K_G * sqrt(p2_abs * (p1_abs - p2_abs)) * sqrt(273.15 / T_pre_K) * sqrt(0.83 / rho_n)
    p1_reg_bara = P1_reg_Pa / 1e5
    p2_bara = P2_Pa / 1e5
    if p2_bara > 0.5 * p1_reg_bara:
        flow_regime = "unterkritisch"
        factor_p = math.sqrt(p2_bara * (p1_reg_bara - p2_bara))
    else:
        flow_regime = "kritisch"
        factor_p = 0.5 * p1_reg_bara
    KG_req = V_norm_m3_h / (factor_p * math.sqrt(273.15 / T_pre_K) * math.sqrt(0.83 / norm_state["rho_kg_m3"]))

    case_results.append({
        "id": c["id"],
        "name": c["name"],
        "p1_barg": c["p1_barg"],
        "T1_C": c["T1_C"],
        "m_dot_kg_s": c["m_dot"],
        "p2_barg": c["p2_barg"],
        "V_norm_Nm3_h": round(V_norm_m3_h, 1),
        "V_op1_m3_h": round(V_op1_m3_h, 1),
        "V_op2_m3_h": round(V_op2_m3_h, 1),
        "rho1_kg_m3": round(st1["rho_kg_m3"], 2),
        "rho_pre_kg_m3": round(st_pre["rho_kg_m3"], 2),
        "rho2_kg_m3": round(st2["rho_kg_m3"], 2),
        "Z1": round(st1["Z"], 4),
        "Z2": round(st2["Z"], 4),
        "mu_JT_in_K_bar": round(st1["mu_JT_K_bar"], 3),
        "T2_unheated_C": round(T2_unheated_C, 2),
        "T_pre_C": round(T_pre_K - 273.15, 2),
        "T2_actual_C": round(st2["T_C"], 2),
        "Q_net_kW": round(Q_net_kW, 1),
        "Cp1_kJ_kgK": round(st1["Cp_kJ_kgK"], 3),
        "mu1_Pa_s": st1["mu_Pa_s"],
        "mu2_Pa_s": st2["mu_Pa_s"],
        "flow_regime": flow_regime,
        "KG_req_Nm3_h_bar": round(KG_req, 1),
    })

# ---------------------------------------------------------------------------
# 4. Rohrleitungsauslegung nach DIN EN 13480-3 & Stroemungsgeschwindigkeiten
# ---------------------------------------------------------------------------
# Werkstoff: P355NL1 (EN 10216-3), kaltzaeh bis -40 degC (geeignet fuer Rinchnach & JT-Abkuehlung)
# Rp0.2(20..50 degC) = 355 MPa, Rm(20 degC) = 490 MPa
# Zulaessige Berechnungsspannung nach DIN EN 13480-3 Abschn. 5.2:
# f = min(Rp0.2 / 1.5, Rm / 2.4) = min(236.67, 204.17) = 204.17 MPa
RP02 = 355.0  # MPa
RM = 490.0    # MPa
F_ALLOW = min(RP02 / 1.5, RM / 2.4)  # 204.17 MPa
Z_WELD = 1.0  # 100 % ZfP nahtlos / Schweisnahtfaktor 1.0 (EN 13480-3)
C0_CORR = 1.0 # mm Korrosionszuschlag (trockenes Erdgas H)
C1_TOL = 0.125 # 12.5 % Minustoleranz nahtloses Rohr EN 10216-3

PIPES = [
    {"section": "HD-Eingang & Regelschienen vor Regler", "DN": 200, "Do_mm": 219.1, "PS_barg": 70.0, "PN_Class": "PN 100 / Class 600", "t_std_mm": 8.0},
    {"section": "MD-Regelschienen nach Regler & Ausgangssammler", "DN": 250, "Do_mm": 273.0, "PS_barg": 40.0, "PN_Class": "PN 40 / Class 300", "t_std_mm": 6.3},
    {"section": "Entspannungs-/Ausblaseleitung (Vent)", "DN": 50, "Do_mm": 60.3, "PS_barg": 70.0, "PN_Class": "PN 100 / Class 600", "t_std_mm": 3.6},
    {"section": "SBV-Abblaseleitung", "DN": 80, "Do_mm": 88.9, "PS_barg": 40.0, "PN_Class": "PN 40 / Class 300", "t_std_mm": 4.0},
]

pipe_results = []
for p in PIPES:
    pc_MPa = p["PS_barg"] * 0.1  # MPa
    # EN 13480-3 Gleichung (6.1-1)
    e_calc = (pc_MPa * p["Do_mm"]) / (2.0 * F_ALLOW * Z_WELD + pc_MPa)
    e_min_with_corr = (e_calc + C0_CORR) / (1.0 - C1_TOL)
    Di_mm = p["Do_mm"] - 2.0 * p["t_std_mm"]
    A_m2 = math.pi * (Di_mm / 1000.0) ** 2 / 4.0

    # Maximalgeschwindigkeit ueber alle Betriebsfaelle berechnen
    v_cases = {}
    for cr in case_results:
        if "HD" in p["section"]:
            Q_m3_s = cr["V_op1_m3_h"] / 3600.0
            v = Q_m3_s / A_m2
            v_cases[cr["id"]] = round(v, 2)
        elif "MD" in p["section"]:
            Q_m3_s = cr["V_op2_m3_h"] / 3600.0
            v = Q_m3_s / A_m2
            v_cases[cr["id"]] = round(v, 2)

    pipe_results.append({
        **p,
        "f_allow_MPa": round(F_ALLOW, 2),
        "e_calc_mm": round(e_calc, 2),
        "e_req_incl_c0_c1_mm": round(e_min_with_corr, 2),
        "Di_mm": round(Di_mm, 1),
        "A_cm2": round(A_m2 * 1e4, 1),
        "velocities_m_s": v_cases,
        "v_max_m_s": max(v_cases.values()) if v_cases else None,
        "en13480_ok": p["t_std_mm"] >= e_min_with_corr,
    })

# ---------------------------------------------------------------------------
# 5. Druckverlustberechnung (Darcy-Weisbach via `fluids`) fuer Fall B (max. v)
# ---------------------------------------------------------------------------
# Betrachtung einer aktiven Schiene (100 % Last, Fall B):
# HD-Teil DN 200 (L = 18 m, 4x 90-deg Boegen R=1.5D, 2x T-Stueck, 2x Kugelhahn voll offen)
# + Patronenfilter (dp_clean = 0.05 bar, dp_dirty = 0.50 bar)
# + Gasvorwaermer Rohrbuendel (dp_design = 0.35 bar)
# + SAV RMG 711 (dp = 0.08 bar)
# MD-Teil DN 250 (L = 14 m, 4x 90-deg Boegen R=1.5D, 2x T-Stueck, 2x Kugelhahn)
EPS_STEEL = 0.045e-3  # m (handelsuebliches nahtloses Stahlrohr)

case_B = [c for c in case_results if c["id"] == "Fall_B"][0]
hd_pipe = pipe_results[0]
md_pipe = pipe_results[1]

def calc_pipe_dp(L_m, Di_mm, rho, mu, v, n_bends=4, n_tees=2, n_valves=2):
    D = Di_mm / 1000.0
    Re = Reynolds(V=v, D=D, rho=rho, mu=mu)
    fd = friction_factor(Re=Re, eD=EPS_STEEL / D)
    K_pipe = fd * (L_m / D)
    K_bend = bend_rounded(Di=D, angle=90, fd=fd, rc=1.5 * D) * n_bends
    K_tee = 0.6 * n_tees       # T-Stueck Abzweig/Durchgang konservativ
    K_valve = 0.05 * n_valves  # Vollbohrungs-Kugelhahn
    K_tot = K_pipe + K_bend + K_tee + K_valve
    dp_Pa = K_tot * 0.5 * rho * v ** 2
    return {
        "Re": round(Re, 0),
        "fd": round(fd, 5),
        "K_pipe": round(K_pipe, 3),
        "K_fittings": round(K_bend + K_tee + K_valve, 3),
        "K_tot": round(K_tot, 3),
        "dp_mbar": round(dp_Pa / 100.0, 1),
        "dp_bar": round(dp_Pa / 1e5, 4),
    }

dp_hd_pipe = calc_pipe_dp(18.0, hd_pipe["Di_mm"], case_B["rho1_kg_m3"], case_B["mu1_Pa_s"], hd_pipe["velocities_m_s"]["Fall_B"])
dp_md_pipe = calc_pipe_dp(14.0, md_pipe["Di_mm"], case_B["rho2_kg_m3"], case_B["mu2_Pa_s"], md_pipe["velocities_m_s"]["Fall_B"])

dp_summary_bar = {
    "HD_Rohrleitung_und_Armaturen": dp_hd_pipe["dp_bar"],
    "Patronenfilter_sauber": 0.05,
    "Patronenfilter_verschmutzt_Alarm": 0.50,
    "Gasvorwaermer_Gasseite": 0.35,
    "SAV_RMG_711_axial": 0.08,
    "Summe_vor_Regler_sauber": round(dp_hd_pipe["dp_bar"] + 0.05 + 0.35 + 0.08, 3),
    "Summe_vor_Regler_verschmutzt": round(dp_hd_pipe["dp_bar"] + 0.50 + 0.35 + 0.08, 3),
    "MD_Rohrleitung_und_Armaturen": dp_md_pipe["dp_bar"],
}

# ---------------------------------------------------------------------------
# 6. Geraete-Auslegungsdaten zusammenfassen
# ---------------------------------------------------------------------------
Q_max_net_kW = max(c["Q_net_kW"] for c in case_results)
Q_design_kW = math.ceil((Q_max_net_kW * 1.15) / 50.0) * 50.0  # +15 % Auslegungszuschlag, auf 50 kW gerundet
# Waermeuebertragerflaeche Abschaetzung (Wasser-Glykol 80/60 degC -> Gas 0..22 degC, U ~ 350 W/(m2*K))
dT1 = 80.0 - 22.0
dT2 = 60.0 - 0.0
LMTD = (dT1 - dT2) / math.log(dT1 / dT2) if abs(dT1 - dT2) > 1e-6 else dT1
A_hx_m2 = (Q_design_kW * 1000.0) / (350.0 * LMTD)

# Druckregler HON 512 Auswahl:
# HON 512 DN 150/300 hat KG = 19800 Nm3/(h*bar); DN 150/250 ca. 18500; DN 200/400 hat 37400
# Pruefe Auslastung fuer HON 512 DN 150 (reduziert/standard)
KG_max_req = max(c["KG_req_Nm3_h_bar"] for c in case_results)
KG_min_req = min(c["KG_req_Nm3_h_bar"] for c in case_results)
# Bei KG_max ~ 4100 Nm3/(h*bar) ist DN 100 (KG ~ 8500) oder DN 150 mit reduziertem Sitz (KG = 8000-10000) optimal!
# Auslastung 45-55 % bei Max-Last, ~8-10 % bei Teillast -> hervorragende Regelguete!
KG_selected = 10000.0  # HON 512 DN 150 (Class 600) mit reduzierter Ventilgarnitur (KG = 10.000 Nm3/(h*bar))
reg_load_max_pct = round(100.0 * KG_max_req / KG_selected, 1)
reg_load_min_pct = round(100.0 * KG_min_req / KG_selected, 1)

# Sicherheitsarmaturen nach DVGW G 491 (Druckstaffelung Ausgang p2 = 30 bar(ue), MIP = 40 bar(ue)):
safety_settings = {
    "p2_soll_barg": 30.0,
    "p_monitor_barg": 31.5,     # Monitorregler (falls 2-stufig / Monitor-Aktiv) oder Regler-Reserve
    "p_SBV_set_barg": 33.0,     # Sicherheitsabblaseventil (Leckgas-SBV, 10 % ueber p2)
    "p_SAV_dso_barg": 35.0,     # Sicherheitsabsperrventil oberer Ansprechdruck (< 0.9 * PS2 = 36 bar)
    "p_SAV_dsu_barg": 22.0,     # Sicherheitsabsperrventil unterer Ansprechdruck (Leitungsbruchschutz)
    "PS_MD_barg": 40.0,         # Zulaessiger Betriebsueberdruck Ausgangsseite (PN 40 / Class 300)
    "PS_HD_barg": 70.0,         # Zulaessiger Betriebsueberdruck Eingangsseite (PN 100 / Class 600)
}

# SBV Abblasemenge (Leckgas-SBV: ca. 1-2 % von Qmax = ~1.400 Nm3/h; DN 50/80 LESER 441 / RMG 835)
V_sbv_Nm3_h = round(0.02 * max(c["V_norm_Nm3_h"] for c in case_results), 0)

output = {
    "gas_composition_mol": dict(zip(COMP_NAMES, ZS)),
    "norm_properties": {
        "T_norm_C": 0.0,
        "P_norm_bara": 1.01325,
        "MW_g_mol": round(norm_state["MW_g_m3"] if "MW_g_m3" in norm_state else norm_state["MW_g_mol"], 3),
        "Z_norm": round(norm_state["Z"], 5),
        "rho_norm_kg_Nm3": round(norm_state["rho_kg_m3"], 4),
        "d_rel_air": round(d_rel, 4),
        "Hs_MJ_Nm3": round(Hs_MJ_Nm3, 2),
        "Hi_MJ_Nm3": round(Hi_MJ_Nm3, 2),
        "Wobbe_s_MJ_Nm3": round(Wobbe_s_MJ_Nm3, 2),
        "Wobbe_s_kWh_Nm3": round(Wobbe_s_MJ_Nm3 / 3.6, 2),
    },
    "operating_cases": case_results,
    "piping_en13480": pipe_results,
    "pressure_drop_fall_B": {
        "hd_pipe_details": dp_hd_pipe,
        "md_pipe_details": dp_md_pipe,
        "summary_bar": dp_summary_bar,
    },
    "equipment_sizing": {
        "preheater": {
            "Q_max_net_kW": round(Q_max_net_kW, 1),
            "design_margin_pct": 15.0,
            "Q_design_kW": Q_design_kW,
            "T_gas_in_min_C": 0.0,
            "T_gas_out_max_C": max(c["T_pre_C"] for c in case_results),
            "water_glycol_supply_return_C": "80 / 60",
            "LMTD_K": round(LMTD, 1),
            "est_heat_transfer_area_m2": round(A_hx_m2, 1),
        },
        "regulator": {
            "KG_max_req": round(KG_max_req, 1),
            "KG_min_req": round(KG_min_req, 1),
            "selected_model": "Honeywell RMG HON 512 DN 150 (Class 600, reduzierter Sitz)",
            "KG_selected": KG_selected,
            "load_max_pct": reg_load_max_pct,
            "load_min_pct": reg_load_min_pct,
            "turndown_ratio": round(KG_max_req / KG_min_req, 2),
        },
        "safety_settings": safety_settings,
        "sbv_relief_Nm3_h": V_sbv_Nm3_h,
    },
}

os.makedirs("01_auslegung", exist_ok=True)
with open("01_auslegung/calc_results.json", "w", encoding="utf-8") as f:
    json.dump(output, f, indent=2, ensure_ascii=False)

print("=== NORMZUSTAND ERDGAS H ===")
print(json.dumps(output["norm_properties"], indent=2))
print("\n=== BETRIEBSFAELLE ===")
for c in case_results:
    print(f"{c['id']}: Vn={c['V_norm_Nm3_h']} Nm3/h | rho1={c['rho1_kg_m3']} rho2={c['rho2_kg_m3']} kg/m3 | "
          f"mu_JT={c['mu_JT_in_K_bar']} K/bar | T2_unheated={c['T2_unheated_C']} C -> T_pre={c['T_pre_C']} C | "
          f"Q_net={c['Q_net_kW']} kW | KG_req={c['KG_req_Nm3_h_bar']}")
print("\n=== ROHRLEITUNGEN EN 13480-3 ===")
for p in pipe_results:
    print(f"DN {p['DN']} ({p['Do_mm']}x{p['t_std_mm']} mm, {p['PN_Class']}): e_calc={p['e_calc_mm']} mm, "
          f"e_req={p['e_req_incl_c0_c1_mm']} mm, OK={p['en13480_ok']} | v_max={p['v_max_m_s']} m/s {p['velocities_m_s']}")
print("\n=== DRUCKVERLUSTE FALL B ===")
print(json.dumps(dp_summary_bar, indent=2))
print("\n=== GERAETEAUSLEGUNG ===")
print(json.dumps(output["equipment_sizing"], indent=2))
