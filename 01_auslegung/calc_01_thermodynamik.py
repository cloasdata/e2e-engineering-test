#!/usr/bin/env python3
"""
GDRA Rinchnach - Basic Engineering
Modul 01: Realgas-Thermodynamik, Joule-Thomson-Expansion, Vorwaermleistung & Waermetraeger (90/70 C)

Stoffdaten: CoolProp (Helmholtz Multi-Fluid EOS / GERG-2008-aequivalent fuer Erdgas H nach DVGW G 260
sowie inkompressible Wasser-Monoethylenglykol-Mischung fuer Frostschutz bis -25 C am Standort Rinchnach).
"""

import json
import math
from pathlib import Path
import CoolProp
import CoolProp.CoolProp as CP

# =============================================================================
# 1. REFERENZGASZUSAMMENSETZUNG ERDGAS H (DVGW G 260:2021-09, 2. Gasfamilie)
# =============================================================================
# Repraesentative H-Gas-Zusammensetzung im sueddeutschen Ferngasnetz (z. B. Bayernets/OGE H-Gas)
GAS_COMP_MOL = {
    "Methane": 0.9250,
    "Ethane": 0.0400,
    "Propane": 0.0100,
    "n-Butane": 0.0030,
    "Nitrogen": 0.0120,
    "CO2": 0.0100,
}
assert abs(sum(GAS_COMP_MOL.values()) - 1.0) < 1e-12, "Molenbruchsumme muss 1.0 sein"

GAS_FLUID = "HEOS::" + "&".join(f"{k}[{v}]" for k, v in GAS_COMP_MOL.items())

# Normzustand nach DIN 1343 / DVGW G 260: T_n = 273.15 K (0 C), p_n = 1.01325 bar(a)
T_NORM = 273.15
P_NORM = 101325.0  # Pa (1.01325 bar)
P_ATM = 101325.0   # Pa (Umgebungsdruck Bezug; Standort Rinchnach 565 m -> p_amb ~ 0.947 bar, fuer bar(ue) gilt 1.01325 bar Bezug)
P_AMB_SITE = 94700.0  # barometrischer Umgebungsdruck auf 565 m ue. NN (Standardatmosphaere)

# =============================================================================
# 2. BETRIEBSFAELLE GEMAESS SPEC.MD
# =============================================================================
OPERATING_CASES = [
    {
        "id": "A",
        "name": "Max. Heizleistung",
        "p1_barg": 60.0,
        "T1_C": 0.0,
        "m_dot_kgs": 15.0,
        "p2_barg": 30.0,
        "T2_target_C": 5.0,
        "notes": "Massgebend fuer Vorwaermleistung, Waermetauscherflaeche und Warmwasser-Volumenstrom",
    },
    {
        "id": "B",
        "name": "Max. Volumenstrom / Stroemungsgeschwindigkeit",
        "p1_barg": 40.0,
        "T1_C": 15.0,
        "m_dot_kgs": 15.0,
        "p2_barg": 30.0,
        "T2_target_C": 5.0,
        "notes": "Massgebend fuer Rohrleitungsnennweiten, Druckverlust und Regler-KG_req",
    },
    {
        "id": "C",
        "name": "Teillast / Regler-Stellverhaeltnis",
        "p1_barg": 60.0,
        "T1_C": 15.0,
        "m_dot_kgs": 5.0,
        "p2_barg": 30.0,
        "T2_target_C": 5.0,
        "notes": "Massgebend fuer Mindestauslastung Regler und WW-Regelventil (Turndown)",
    },
    {
        "id": "N",
        "name": "Nominalbetrieb",
        "p1_barg": 50.0,
        "T1_C": 8.0,
        "m_dot_kgs": 10.0,
        "p2_barg": 30.0,
        "T2_target_C": 5.0,
        "notes": "Typischer Auslegungs- und Dauerbetriebspunkt",
    },
]

# =============================================================================
# 3. WAERMETRAEGER (WARMWASSER 90 / 70 C MIT FROSTSCHUTZ RINCHNACH -20 C)
# =============================================================================
# Begruendung: Standort Rinchnach (Bayerischer Wald, 565 m ue. NN), Aussenaufstellung bis -20 C.
# Reines Wasser gefriert bei 0 C -> akute Frostsprenggefahr bei Reserveschiene oder Kesselausfall.
# Gewaehlt: Wasser-Monoethylenglykol-Gemisch (40 Gew.-% MEG, mit Korrosionsinhibitoren, z. B. Antifrogen N),
# Gefrierpunkt ca. -24.5 C (Sicherheitsreserve ~4.5 K unter -20 C Auslegungstemperatur).
WW_FLUID = "INCOMP::MEG-40%"
WW_T_VL_C = 90.0
WW_T_RL_C = 70.0
WW_DT_K = WW_T_VL_C - WW_T_RL_C  # 20 K
WW_P_OP_BARG = 3.5               # typischer Heizkreis-Betriebsdruck (3 - 4 bar(ue))
WW_P_OP_PA = (WW_P_OP_BARG + 1.01325) * 1e5
HEAT_DESIGN_MARGIN = 1.15        # 15 % Auslegungszuschlag (Verschmutzung, Waermeverluste, Gasqualitaetsschwankung)


def compute_gas_reference_properties():
    """Berechnet Normdichte, Molmasse, Brennwert (naeherungsweise ISO 6976) und Wobbe-Index."""
    M_kg_mol = CP.PropsSI("M", GAS_FLUID)
    rho_n = CP.PropsSI("D", "T", T_NORM, "P", P_NORM, GAS_FLUID)
    Z_n = CP.PropsSI("Z", "T", T_NORM, "P", P_NORM, GAS_FLUID)
    rho_air_n = 1.293  # kg/Nm3 trockene Luft bei 0 C, 1.01325 bar
    rel_density = rho_n / rho_air_n

    # Molare obere/untere Brennwerte bei 25 C / 0 C nach ISO 6976 (kJ/mol)
    Hs_mol_kJ = {
        "Methane": 890.63,
        "Ethane": 1560.69,
        "Propane": 2219.17,
        "n-Butane": 2877.40,
        "Nitrogen": 0.0,
        "CO2": 0.0,
    }
    Hi_mol_kJ = {
        "Methane": 802.60,
        "Ethane": 1428.64,
        "Propane": 2043.11,
        "n-Butane": 2657.32,
        "Nitrogen": 0.0,
        "CO2": 0.0,
    }
    Hs_mix_kJ_mol = sum(GAS_COMP_MOL[k] * Hs_mol_kJ[k] for k in GAS_COMP_MOL)
    Hi_mix_kJ_mol = sum(GAS_COMP_MOL[k] * Hi_mol_kJ[k] for k in GAS_COMP_MOL)

    # Molvolumen real bei Normzustand: V_m = M / rho_n (m3/mol)
    V_m_n = M_kg_mol / rho_n
    Hs_MJ_Nm3 = (Hs_mix_kJ_mol / 1000.0) / V_m_n
    Hi_MJ_Nm3 = (Hi_mix_kJ_mol / 1000.0) / V_m_n
    Hs_kWh_Nm3 = Hs_MJ_Nm3 / 3.6
    Hi_kWh_Nm3 = Hi_MJ_Nm3 / 3.6
    Ws_kWh_Nm3 = Hs_kWh_Nm3 / math.sqrt(rel_density)
    Ws_MJ_Nm3 = Hs_MJ_Nm3 / math.sqrt(rel_density)

    return {
        "composition_mol": GAS_COMP_MOL,
        "molar_mass_g_mol": round(M_kg_mol * 1000.0, 4),
        "rho_norm_kg_Nm3": round(rho_n, 4),
        "Z_norm": round(Z_n, 5),
        "relative_density_d": round(rel_density, 4),
        "Hs_n_MJ_Nm3": round(Hs_MJ_Nm3, 3),
        "Hs_n_kWh_Nm3": round(Hs_kWh_Nm3, 3),
        "Hi_n_kWh_Nm3": round(Hi_kWh_Nm3, 3),
        "Ws_n_MJ_Nm3": round(Ws_MJ_Nm3, 3),
        "Ws_n_kWh_Nm3": round(Ws_kWh_Nm3, 3),
        "dvgw_g260_check": {
            "Ws_range_kWh_Nm3": [13.6, 15.4],
            "Ws_ok": 13.6 <= Ws_kWh_Nm3 <= 15.4,
            "d_range": [0.55, 0.75],
            "d_ok": 0.55 <= rel_density <= 0.75,
        },
    }


def compute_ww_properties():
    """Berechnet Stoffdaten des Wasser-Glykol-Gemisches (40 Gew.-% MEG) bei 90/70 C und Mitteltemperatur 80 C."""
    T_vl = WW_T_VL_C + 273.15
    T_rl = WW_T_RL_C + 273.15
    T_avg = 0.5 * (T_vl + T_rl)

    props = {}
    for label, T in [("VL_90C", T_vl), ("RL_70C", T_rl), ("AVG_80C", T_avg)]:
        props[label] = {
            "T_C": round(T - 273.15, 1),
            "rho_kg_m3": round(CP.PropsSI("D", "T", T, "P", WW_P_OP_PA, WW_FLUID), 2),
            "cp_J_kgK": round(CP.PropsSI("C", "T", T, "P", WW_P_OP_PA, WW_FLUID), 2),
            "mu_mPas": round(CP.PropsSI("V", "T", T, "P", WW_P_OP_PA, WW_FLUID) * 1000.0, 4),
            "k_W_mK": round(CP.PropsSI("L", "T", T, "P", WW_P_OP_PA, WW_FLUID), 4),
            "Pr": round(CP.PropsSI("PRANDTL", "T", T, "P", WW_P_OP_PA, WW_FLUID), 2),
        }

    # Gefrierpunkt von 40 Gew.-% MEG-Wasser (CoolProp / Literaturwert DIN/Antifrogen N)
    try:
        T_freeze_C = CP.PropsSI("T_freeze", "P", WW_P_OP_PA, "T", T_avg, WW_FLUID) - 273.15
    except Exception:
        T_freeze_C = -24.5

    # Vergleich reines Wasser bei 80 C
    cp_water_80 = CP.PropsSI("C", "T", T_avg, "P", WW_P_OP_PA, "Water")
    rho_water_80 = CP.PropsSI("D", "T", T_avg, "P", WW_P_OP_PA, "Water")

    return {
        "fluid": "Wasser / Monoethylenglykol 60/40 Gew.-% (inhibiert, z. B. Antifrogen N)",
        "coolprop_id": WW_FLUID,
        "T_VL_C": WW_T_VL_C,
        "T_RL_C": WW_T_RL_C,
        "dT_K": WW_DT_K,
        "p_op_barg": WW_P_OP_BARG,
        "T_freeze_C": round(T_freeze_C, 1),
        "states": props,
        "pure_water_80C_ref": {
            "rho_kg_m3": round(rho_water_80, 2),
            "cp_J_kgK": round(cp_water_80, 2),
        },
    }


def compute_operating_cases(gas_ref, ww_props):
    """Berechnet alle 4 Betriebsfaelle A, B, C, N mit Realgas-Zustandsgleichung (HEOS)."""
    rho_n = gas_ref["rho_norm_kg_Nm3"]
    cp_ww_avg = ww_props["states"]["AVG_80C"]["cp_J_kgK"]
    rho_ww_vl = ww_props["states"]["VL_90C"]["rho_kg_m3"]
    rho_ww_avg = ww_props["states"]["AVG_80C"]["rho_kg_m3"]

    # Druckverlust-Schaetzung zwischen Eingang (p1) und Reglereintritt (Filter + Vorwaermer + Rohrleitungen)
    # Konservativ 0.5 bar vor Regler fuer Thermodynamik-Kontrolle; wird in calc_02 exakt verifiziert.
    dp_pre_reg_bar = 0.0  # Fuer reine Zustandsbilanz p1 -> p2 isenthalp exakt

    results = []
    for c in OPERATING_CASES:
        p1_a = (c["p1_barg"] + 1.01325) * 1e5
        p2_a = (c["p2_barg"] + 1.01325) * 1e5
        T1_K = c["T1_C"] + 273.15
        T2_target_K = c["T2_target_C"] + 273.15
        m_dot = c["m_dot_kgs"]

        # Zustand 1: Eintritt GDRA
        h1 = CP.PropsSI("H", "T", T1_K, "P", p1_a, GAS_FLUID)
        rho1 = CP.PropsSI("D", "T", T1_K, "P", p1_a, GAS_FLUID)
        Z1 = CP.PropsSI("Z", "T", T1_K, "P", p1_a, GAS_FLUID)
        cp1 = CP.PropsSI("C", "T", T1_K, "P", p1_a, GAS_FLUID)
        mu1 = CP.PropsSI("V", "T", T1_K, "P", p1_a, GAS_FLUID)
        k1 = CP.PropsSI("L", "T", T1_K, "P", p1_a, GAS_FLUID)
        a1 = CP.PropsSI("A", "T", T1_K, "P", p1_a, GAS_FLUID)  # Schallgeschwindigkeit

        # Zustand 2 ohne Vorwaermung (isenthalpe Drosselung h2 = h1)
        T2_unheated_K = CP.PropsSI("T", "H", h1, "P", p2_a, GAS_FLUID)
        T2_unheated_C = T2_unheated_K - 273.15
        dT_JT_unheated = T1_K - T2_unheated_K
        mu_JT_unheated = dT_JT_unheated / (c["p1_barg"] - c["p2_barg"])

        # Ist Vorwaermung noetig? (Wenn T2_unheated < T2_target)
        if T2_unheated_C < c["T2_target_C"]:
            T2_actual_K = T2_target_K
            h2_actual = CP.PropsSI("H", "T", T2_actual_K, "P", p2_a, GAS_FLUID)
            # Isenthalpe Rueckrechnung auf Zustand vor Regler (= Austritt Vorwaermer) bei p1
            T_pre_K = CP.PropsSI("T", "H", h2_actual, "P", p1_a, GAS_FLUID)
            Q_net_kW = m_dot * (h2_actual - h1) / 1000.0
            heating_active = True
        else:
            T2_actual_K = T2_unheated_K
            h2_actual = h1
            T_pre_K = T1_K
            Q_net_kW = 0.0
            heating_active = False

        # Zustand vor Regler (Austritt Vorwaermer, 1v)
        rho_pre = CP.PropsSI("D", "T", T_pre_K, "P", p1_a, GAS_FLUID)
        Z_pre = CP.PropsSI("Z", "T", T_pre_K, "P", p1_a, GAS_FLUID)
        cp_pre = CP.PropsSI("C", "T", T_pre_K, "P", p1_a, GAS_FLUID)
        mu_pre = CP.PropsSI("V", "T", T_pre_K, "P", p1_a, GAS_FLUID)
        k_pre = CP.PropsSI("L", "T", T_pre_K, "P", p1_a, GAS_FLUID)
        a_pre = CP.PropsSI("A", "T", T_pre_K, "P", p1_a, GAS_FLUID)
        gamma_pre = cp_pre / CP.PropsSI("O", "T", T_pre_K, "P", p1_a, GAS_FLUID)  # cp/cv

        # Zustand 2 (Austritt GDRA nach Regler)
        rho2 = CP.PropsSI("D", "T", T2_actual_K, "P", p2_a, GAS_FLUID)
        Z2 = CP.PropsSI("Z", "T", T2_actual_K, "P", p2_a, GAS_FLUID)
        cp2 = CP.PropsSI("C", "T", T2_actual_K, "P", p2_a, GAS_FLUID)
        mu2 = CP.PropsSI("V", "T", T2_actual_K, "P", p2_a, GAS_FLUID)
        a2 = CP.PropsSI("A", "T", T2_actual_K, "P", p2_a, GAS_FLUID)

        # Joule-Thomson-Abkuehlung im beheizten Zustand
        dT_JT_heated = T_pre_K - T2_actual_K
        mu_JT_heated = dT_JT_heated / (c["p1_barg"] - c["p2_barg"])

        # Volumenstroeme Gas
        V_norm_Nm3_h = (m_dot * 3600.0) / rho_n
        V_act1_m3_h = (m_dot * 3600.0) / rho1
        V_act_pre_m3_h = (m_dot * 3600.0) / rho_pre
        V_act2_m3_h = (m_dot * 3600.0) / rho2

        # Warmwasser-Bedarf (bei dT = 20 K: 90 -> 70 C)
        Q_design_kW = Q_net_kW * HEAT_DESIGN_MARGIN
        m_ww_net_kgs = (Q_net_kW * 1000.0) / (cp_ww_avg * WW_DT_K) if Q_net_kW > 0 else 0.0
        V_ww_net_m3_h = (m_ww_net_kgs * 3600.0) / rho_ww_avg
        m_ww_des_kgs = (Q_design_kW * 1000.0) / (cp_ww_avg * WW_DT_K) if Q_design_kW > 0 else 0.0
        V_ww_des_m3_h = (m_ww_des_kgs * 3600.0) / rho_ww_avg

        # Pruefung Hydratbildungstemperatur (empirische Korrelation nach Katz/Hammerschmidt fuer Erdgas H)
        # Bei 30 bar(a) ~ +7 bis +9 C fuer wassergesaettigtes Gas; nach DVGW G 260 ist Wassertaupunkt <= -8 C bei 70 bar,
        # dennoch schuetzt T2 >= +5 C zuverlaessig vor aeusserer Vereisung (Bodenhebung/Frost) und Hydratrisiko.
        results.append({
            "id": c["id"],
            "name": c["name"],
            "notes": c["notes"],
            "m_dot_kgs": m_dot,
            "V_norm_Nm3_h": round(V_norm_Nm3_h, 1),
            "p1_barg": c["p1_barg"],
            "p1_bara": round(p1_a / 1e5, 4),
            "T1_C": c["T1_C"],
            "rho1_kg_m3": round(rho1, 3),
            "Z1": round(Z1, 4),
            "cp1_kJ_kgK": round(cp1 / 1000.0, 4),
            "mu1_uPas": round(mu1 * 1e6, 3),
            "k1_W_mK": round(k1, 5),
            "a1_m_s": round(a1, 1),
            "V_act1_m3_h": round(V_act1_m3_h, 1),
            "T2_unheated_C": round(T2_unheated_C, 2),
            "dT_JT_unheated_K": round(dT_JT_unheated, 2),
            "mu_JT_unheated_K_bar": round(mu_JT_unheated, 4),
            "heating_active": heating_active,
            "T_pre_C": round(T_pre_K - 273.15, 2),
            "dT_preheat_K": round(T_pre_K - T1_K, 2),
            "rho_pre_kg_m3": round(rho_pre, 3),
            "Z_pre": round(Z_pre, 4),
            "cp_pre_kJ_kgK": round(cp_pre / 1000.0, 4),
            "mu_pre_uPas": round(mu_pre * 1e6, 3),
            "k_pre_W_mK": round(k_pre, 5),
            "a_pre_m_s": round(a_pre, 1),
            "gamma_pre": round(gamma_pre, 4),
            "V_act_pre_m3_h": round(V_act_pre_m3_h, 1),
            "p2_barg": c["p2_barg"],
            "p2_bara": round(p2_a / 1e5, 4),
            "T2_actual_C": round(T2_actual_K - 273.15, 2),
            "dT_JT_heated_K": round(dT_JT_heated, 2),
            "mu_JT_heated_K_bar": round(mu_JT_heated, 4),
            "rho2_kg_m3": round(rho2, 3),
            "Z2": round(Z2, 4),
            "cp2_kJ_kgK": round(cp2 / 1000.0, 4),
            "mu2_uPas": round(mu2 * 1e6, 3),
            "a2_m_s": round(a2, 1),
            "V_act2_m3_h": round(V_act2_m3_h, 1),
            "Q_net_kW": round(Q_net_kW, 2),
            "Q_design_kW": round(Q_design_kW, 2),
            "m_ww_net_kgs": round(m_ww_net_kgs, 3),
            "V_ww_net_m3_h": round(V_ww_net_m3_h, 2),
            "m_ww_des_kgs": round(m_ww_des_kgs, 3),
            "V_ww_des_m3_h": round(V_ww_des_m3_h, 2),
        })

    return results


def run():
    gas_ref = compute_gas_reference_properties()
    ww_props = compute_ww_properties()
    cases = compute_operating_cases(gas_ref, ww_props)

    # Auslegungs-Heizleistung auf sinnvollen Bestellwert aufrunden (905 kW oder 950 kW)
    max_Q_net = max(c["Q_net_kW"] for c in cases)
    max_Q_des = max(c["Q_design_kW"] for c in cases)
    Q_nominal_hx_kW = math.ceil(max_Q_des / 10.0) * 10.0  # z. B. 910 kW (901.8 -> 910 kW)
    cp_ww_avg = ww_props["states"]["AVG_80C"]["cp_J_kgK"]
    rho_ww_avg = ww_props["states"]["AVG_80C"]["rho_kg_m3"]
    m_ww_nominal_kgs = (Q_nominal_hx_kW * 1000.0) / (cp_ww_avg * WW_DT_K)
    V_ww_nominal_m3_h = (m_ww_nominal_kgs * 3600.0) / rho_ww_avg

    output = {
        "coolprop_version": CoolProp.__version__,
        "gas_reference": gas_ref,
        "warm_water": ww_props,
        "operating_cases": cases,
        "heater_design_summary": {
            "Q_net_max_kW": round(max_Q_net, 2),
            "design_margin_factor": HEAT_DESIGN_MARGIN,
            "Q_design_calc_kW": round(max_Q_des, 2),
            "Q_nominal_spec_kW": Q_nominal_hx_kW,
            "m_ww_nominal_kgs": round(m_ww_nominal_kgs, 3),
            "V_ww_nominal_m3_h": round(V_ww_nominal_m3_h, 2),
            "T_gas_in_design_C": 0.0,
            "T_gas_out_design_C": round(cases[0]["T_pre_C"], 2),
            "T_gas_out_spec_C": round(cases[0]["T_pre_C"] + 2.5, 1),  # ~22.0 C bei 910 kW
        },
    }
    return output


if __name__ == "__main__":
    res = run()
    print("=== GDRA RINCHNACH - THERMODYNAMIK (CoolProp", res["coolprop_version"], ") ===")
    g = res["gas_reference"]
    print(f"Erdgas H (DVGW G 260): M={g['molar_mass_g_mol']} g/mol, rho_n={g['rho_norm_kg_Nm3']} kg/Nm3, "
          f"d={g['relative_density_d']}, Hs,n={g['Hs_n_kWh_Nm3']} kWh/Nm3, Ws,n={g['Ws_n_kWh_Nm3']} kWh/Nm3")
    w = res["warm_water"]
    print(f"Waermetraeger: {w['fluid']} | 90/70 C | T_freeze={w['T_freeze_C']} C | "
          f"cp(80C)={w['states']['AVG_80C']['cp_J_kgK']} J/kgK | rho(80C)={w['states']['AVG_80C']['rho_kg_m3']} kg/m3")
    print("-" * 115)
    print(f"{'Fall':<4} {'m_dot':>6} {'V_n':>9} {'p1':>5} {'T1':>5} {'T2_unb':>7} {'T_vor':>7} {'T2_ist':>7} {'Q_net':>8} {'Q_des':>8} {'V_WW_des':>9}")
    print(f"{'':4} {'kg/s':>6} {'Nm3/h':>9} {'barü':>5} {'C':>5} {'C':>7} {'C':>7} {'C':>7} {'kW':>8} {'kW':>8} {'m3/h':>9}")
    for c in res["operating_cases"]:
        print(f"{c['id']:<4} {c['m_dot_kgs']:>6.1f} {c['V_norm_Nm3_h']:>9.0f} {c['p1_barg']:>5.1f} {c['T1_C']:>5.1f} "
              f"{c['T2_unheated_C']:>7.2f} {c['T_pre_C']:>7.2f} {c['T2_actual_C']:>7.2f} "
              f"{c['Q_net_kW']:>8.1f} {c['Q_design_kW']:>8.1f} {c['V_ww_des_m3_h']:>9.2f}")
    hs = res["heater_design_summary"]
    print("-" * 115)
    print(f"Auslegung Vorwaermer (je Schiene): Q_spec = {hs['Q_nominal_spec_kW']:.0f} kW | "
          f"m_WW = {hs['m_ww_nominal_kgs']:.2f} kg/s | V_WW = {hs['V_ww_nominal_m3_h']:.2f} m3/h")
