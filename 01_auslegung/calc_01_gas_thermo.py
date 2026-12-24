#!/usr/bin/env python3
"""
GDRA Rinchnach - Basic Engineering
Berechnungsmodul 01: Realgas-Thermodynamik, Joule-Thomson-Effekt,
Hydratbildung, Vorwärmleistung & Wärmeträger-Auslegung (Frostschutz -20 °C).

Reproduzierbare Stoffdatenberechnung mittels CoolProp (HEOS / GERG-2008-Basis
für Erdgas-H-Gemisch nach DVGW G 260:2021-09 sowie INCOMP-Modelle für
Wasser-Glykol-Gemische).
"""

import json
import math
from pathlib import Path
from CoolProp.CoolProp import PropsSI
from scipy.optimize import brentq

# ---------------------------------------------------------------------------
# 1. Referenzzusammensetzung Erdgas H nach DVGW G 260:2021-09 (2. Gasfamilie)
# ---------------------------------------------------------------------------
GAS_COMP_MOL = {
    "Methane": 0.9300,
    "Ethane": 0.0350,
    "Propane": 0.0080,
    "n-Butane": 0.0020,
    "Nitrogen": 0.0150,
    "CarbonDioxide": 0.0100,
}
assert abs(sum(GAS_COMP_MOL.values()) - 1.0) < 1e-9, "Molanteile müssen 1,0 ergeben"

GAS_FLUID = "HEOS::" + "&".join(f"{k}[{v}]" for k, v in GAS_COMP_MOL.items())

# ISO 6976:2016 Referenzwerte für Brennwert Hs (25 °C Verbrennung / 0 °C Volumen, ideal) [MJ/kmol]
# und Molmassen [kg/kmol]
MOLAR_MASS_KMOL = {
    "Methane": 16.0425,
    "Ethane": 30.0690,
    "Propane": 44.0956,
    "n-Butane": 58.1222,
    "Nitrogen": 28.0134,
    "CarbonDioxide": 44.0095,
}
# Molare Brennwerte Hs [kJ/mol] und Heizwerte Hi [kJ/mol] bei 25 °C (ISO 6976:2016)
HS_MOL_KJ = {
    "Methane": 890.63,
    "Ethane": 1560.69,
    "Propane": 2219.17,
    "n-Butane": 2877.40,
    "Nitrogen": 0.0,
    "CarbonDioxide": 0.0,
}
HI_MOL_KJ = {
    "Methane": 802.60,
    "Ethane": 1428.64,
    "Propane": 2043.11,
    "n-Butane": 2657.32,
    "Nitrogen": 0.0,
    "CarbonDioxide": 0.0,
}

P_ATM_BAR = 1.01325
T_NORM_K = 273.15          # Normzustand DIN 1343 (0 °C, 1,01325 bar abs)
T_STD_K = 288.15           # Standardzustand ISO 13443 / EN 334 (15 °C, 1,01325 bar abs)
P_NORM_PA = 101325.0
R_UNIV = 8.314462618       # J/(mol*K)
AIR_MOLAR_MASS = 28.96546  # kg/kmol (trockene Luft)

# ---------------------------------------------------------------------------
# 2. Betriebsfälle gemäß Spezifikation (spec.md Abschnitt 1.1)
# ---------------------------------------------------------------------------
OPERATING_CASES = [
    {
        "id": "Fall_A",
        "label": "Fall A (Max. Heizleistung)",
        "p1_barg": 60.0,
        "T1_C": 0.0,
        "m_dot_kg_s": 15.0,
        "p2_barg": 30.0,
        "T2_target_C": 5.0,
    },
    {
        "id": "Fall_B",
        "label": "Fall B (Max. Volumenstrom / Geschwindigkeit)",
        "p1_barg": 40.0,
        "T1_C": 15.0,
        "m_dot_kg_s": 15.0,
        "p2_barg": 30.0,
        "T2_target_C": 5.0,  # Mindest-Austrittstemperatur >= 5 °C
    },
    {
        "id": "Fall_C",
        "label": "Fall C (Teillast / Regler-Stellverhältnis)",
        "p1_barg": 60.0,
        "T1_C": 15.0,
        "m_dot_kg_s": 5.0,
        "p2_barg": 30.0,
        "T2_target_C": 5.0,
    },
    {
        "id": "Fall_N",
        "label": "Fall N (Nominalbetrieb)",
        "p1_barg": 50.0,
        "T1_C": 8.0,
        "m_dot_kg_s": 10.0,
        "p2_barg": 30.0,
        "T2_target_C": 5.0,
    },
]


def gas_state(p_barg: float, T_C: float) -> dict:
    p_pa = (p_barg + P_ATM_BAR) * 1e5
    T_k = T_C + 273.15
    rho = PropsSI("D", "P", p_pa, "T", T_k, GAS_FLUID)
    cp = PropsSI("Cpmass", "P", p_pa, "T", T_k, GAS_FLUID)
    cv = PropsSI("Cvmass", "P", p_pa, "T", T_k, GAS_FLUID)
    h = PropsSI("Hmass", "P", p_pa, "T", T_k, GAS_FLUID)
    z = PropsSI("Z", "P", p_pa, "T", T_k, GAS_FLUID)
    mu = PropsSI("V", "P", p_pa, "T", T_k, GAS_FLUID)
    k_th = PropsSI("L", "P", p_pa, "T", T_k, GAS_FLUID)
    a_snd = PropsSI("A", "P", p_pa, "T", T_k, GAS_FLUID)
    # Isentropenexponent kappa_eff = (rho / p) * a^2
    kappa = rho * (a_snd ** 2) / p_pa
    # Numerischer Joule-Thomson-Koeffizient mu_JT = (dT/dp)_h [K/bar]
    dp = 5e4  # 0.5 bar
    T_plus = PropsSI("T", "P", p_pa + dp, "Hmass", h, GAS_FLUID)
    T_minus = PropsSI("T", "P", p_pa - dp, "Hmass", h, GAS_FLUID)
    mu_jt_k_bar = (T_plus - T_minus) / (2.0 * dp / 1e5)
    return {
        "p_barg": round(p_barg, 3),
        "p_bara": round(p_barg + P_ATM_BAR, 3),
        "T_C": round(T_C, 3),
        "rho_kg_m3": round(rho, 4),
        "cp_J_kgK": round(cp, 2),
        "cv_J_kgK": round(cv, 2),
        "kappa": round(kappa, 4),
        "h_J_kg": round(h, 2),
        "Z": round(z, 5),
        "mu_Pa_s": mu,
        "k_W_mK": round(k_th, 5),
        "a_m_s": round(a_snd, 2),
        "mu_JT_K_bar": round(mu_jt_k_bar, 4),
    }


def hydrate_temp_motiee_C(p_bara: float, gamma_g: float) -> float:
    """
    Abschätzung der Erdgashydrat-Bildungstemperatur nach Motiee (1991)
    für gesättigtes Erdgas (konservative Obergrenze für Vereisungs-/Hydratschutz).
    p in psia, gamma_g = relative Gasdichte, Rückgabe in °C.
    """
    p_psia = p_bara * 14.5037738
    lp = math.log10(p_psia)
    # Motiee (1991) Korrelation in °F:
    T_F = (
        -238.24469
        + 78.99667 * lp
        - 5.352544 * (lp ** 2)
        + 349.473877 * gamma_g
        - 150.854675 * (gamma_g ** 2)
        - 27.604065 * gamma_g * lp
    )
    return (T_F - 32.0) * 5.0 / 9.0


def main():
    # -----------------------------------------------------------------------
    # A. Gasbeschaffenheit nach DVGW G 260:2021-09 & ISO 6976:2016
    # -----------------------------------------------------------------------
    M_mix = sum(x * MOLAR_MASS_KMOL[c] for c, x in GAS_COMP_MOL.items())
    rho_n = PropsSI("D", "P", P_NORM_PA, "T", T_NORM_K, GAS_FLUID)
    Z_n = PropsSI("Z", "P", P_NORM_PA, "T", T_NORM_K, GAS_FLUID)
    rho_std = PropsSI("D", "P", P_NORM_PA, "T", T_STD_K, GAS_FLUID)
    Z_std = PropsSI("Z", "P", P_NORM_PA, "T", T_STD_K, GAS_FLUID)

    rho_air_n = PropsSI("D", "P", P_NORM_PA, "T", T_NORM_K, "Air")
    d_rel_n = rho_n / rho_air_n  # Realgas-Dichteverhältnis nach G 260

    # Molares Normvolumen real: Vm,n = Z_n * R * T_n / p_n [m3/kmol]
    Vm_n = Z_n * R_UNIV * T_NORM_K / P_NORM_PA * 1000.0  # m³/kmol
    Hs_mol = sum(x * HS_MOL_KJ[c] for c, x in GAS_COMP_MOL.items())  # kJ/mol = MJ/kmol
    Hi_mol = sum(x * HI_MOL_KJ[c] for c, x in GAS_COMP_MOL.items())
    Hs_n_MJ_m3 = Hs_mol / Vm_n
    Hi_n_MJ_m3 = Hi_mol / Vm_n
    Hs_n_kWh_m3 = Hs_n_MJ_m3 / 3.6
    Hi_n_kWh_m3 = Hi_n_MJ_m3 / 3.6
    Ws_n_kWh_m3 = Hs_n_kWh_m3 / math.sqrt(d_rel_n)
    Wi_n_kWh_m3 = Hi_n_kWh_m3 / math.sqrt(d_rel_n)

    gas_quality = {
        "composition_mol": GAS_COMP_MOL,
        "molar_mass_kg_kmol": round(M_mix, 4),
        "rho_norm_kg_m3": round(rho_n, 5),
        "Z_norm": round(Z_n, 5),
        "rho_std_15C_kg_m3": round(rho_std, 5),
        "Z_std_15C": round(Z_std, 5),
        "relative_density_d": round(d_rel_n, 4),
        "Hs_n_MJ_m3": round(Hs_n_MJ_m3, 3),
        "Hs_n_kWh_m3": round(Hs_n_kWh_m3, 3),
        "Hi_n_MJ_m3": round(Hi_n_MJ_m3, 3),
        "Hi_n_kWh_m3": round(Hi_n_kWh_m3, 3),
        "Wobbe_Ws_n_kWh_m3": round(Ws_n_kWh_m3, 3),
        "Wobbe_Wi_n_kWh_m3": round(Wi_n_kWh_m3, 3),
        "DVGW_G260_H_check": {
            "Hs_range_kWh_m3": [8.4, 13.1],
            "Ws_range_kWh_m3": [12.8, 15.7],
            "d_range": [0.55, 0.75],
            "compliant": (
                8.4 <= Hs_n_kWh_m3 <= 13.1
                and 12.8 <= Ws_n_kWh_m3 <= 15.7
                and 0.55 <= d_rel_n <= 0.75
            ),
        },
    }

    # -----------------------------------------------------------------------
    # B. Betriebsfall-Thermodynamik & Joule-Thomson-Kompensation
    # -----------------------------------------------------------------------
    # Annahme: Druckverlust Vorwärmer + Filter + Rohrleitung vor Regler ~ 0.5 bar
    # für die thermische Enthalpiebilanz wird p1_pre ≈ p1 - 0.4 bar berücksichtigt
    DP_UPSTREAM_BAR = 0.4

    case_results = []
    for c in OPERATING_CASES:
        p1_g = c["p1_barg"]
        p2_g = c["p2_barg"]
        T1_C = c["T1_C"]
        m_dot = c["m_dot_kg_s"]
        T2_min_C = c["T2_target_C"]

        st1 = gas_state(p1_g, T1_C)
        p1_pa = (p1_g + P_ATM_BAR) * 1e5
        p1_pre_g = p1_g - DP_UPSTREAM_BAR
        p1_pre_pa = (p1_pre_g + P_ATM_BAR) * 1e5
        p2_pa = (p2_g + P_ATM_BAR) * 1e5

        # 1) Unbeheizte isenthalpe Drosselung (Nachweis der Vereisungs-/Hydratgefahr)
        T2_unheated_K = PropsSI("T", "P", p2_pa, "Hmass", st1["h_J_kg"], GAS_FLUID)
        T2_unheated_C = T2_unheated_K - 273.15
        dT_JT_unheated = T1_C - T2_unheated_C

        # 2) Beheizter Betrieb: Prüfen, ob Vorwärmung erforderlich ist (T2_unheated < T2_min_C)
        if T2_unheated_C < T2_min_C:
            T2_actual_C = T2_min_C
            st2 = gas_state(p2_g, T2_actual_C)
            # Isenthalpe Rückrechnung vor dem Regler (bei p1_pre_pa): h(p1_pre, T_pre) = h2(p2, T2)
            T_pre_K = PropsSI("T", "P", p1_pre_pa, "Hmass", st2["h_J_kg"], GAS_FLUID)
            T_pre_C = T_pre_K - 273.15
            # Wärmeleistung Q_dot = m_dot * (h(p1_pre, T_pre) - h(p1, T1)) = m_dot * (h2 - h1)
            # (exakte Energiebilanz über das Gesamtsystem Filter+Vorwärmer+Regler!)
            Q_net_W = m_dot * (st2["h_J_kg"] - st1["h_J_kg"])
        else:
            # Keine Vorwärmung erforderlich (z. B. Fall B bei T1=15 °C und dp=10 bar -> T2 > 5 °C)
            T_pre_C = T1_C
            T2_actual_C = T2_unheated_C
            st2 = gas_state(p2_g, T2_actual_C)
            Q_net_W = 0.0

        st_pre = gas_state(p1_pre_g, T_pre_C)
        dT_JT_heated = T_pre_C - T2_actual_C

        # Volumenströme
        V_dot_n_m3_h = m_dot * 3600.0 / rho_n
        V_dot_std_m3_h = m_dot * 3600.0 / rho_std
        V_dot_b1_m3_h = m_dot * 3600.0 / st1["rho_kg_m3"]
        V_dot_b_pre_m3_h = m_dot * 3600.0 / st_pre["rho_kg_m3"]
        V_dot_b2_m3_h = m_dot * 3600.0 / st2["rho_kg_m3"]

        # Hydratbildungstemperaturen (Motiee) bei p1 und p2 (für wasserdampfgesättigtes Gas als Grenzbetrachtung)
        T_hyd_p1_C = hydrate_temp_motiee_C(p1_g + P_ATM_BAR, d_rel_n)
        T_hyd_p2_C = hydrate_temp_motiee_C(p2_g + P_ATM_BAR, d_rel_n)

        case_results.append({
            "id": c["id"],
            "label": c["label"],
            "m_dot_kg_s": m_dot,
            "V_dot_norm_m3_h": round(V_dot_n_m3_h, 1),
            "V_dot_std_m3_h": round(V_dot_std_m3_h, 1),
            "V_dot_b1_m3_h": round(V_dot_b1_m3_h, 2),
            "V_dot_b_pre_m3_h": round(V_dot_b_pre_m3_h, 2),
            "V_dot_b2_m3_h": round(V_dot_b2_m3_h, 2),
            "state_inlet": st1,
            "state_preheated": st_pre,
            "state_outlet": st2,
            "T2_unheated_C": round(T2_unheated_C, 2),
            "dT_JT_unheated_K": round(dT_JT_unheated, 2),
            "T_preheated_C": round(T_pre_C, 2),
            "T2_actual_C": round(T2_actual_C, 2),
            "dT_JT_heated_K": round(dT_JT_heated, 2),
            "Q_net_kW": round(Q_net_W / 1000.0, 2),
            "T_hydrate_sat_p1_C": round(T_hyd_p1_C, 2),
            "T_hydrate_sat_p2_C": round(T_hyd_p2_C, 2),
            "preheating_required": Q_net_W > 0.0,
        })

    # Maßgebender Heizfall (Fall A) + Auslegungszuschlag (15 % für Verschmutzung, Wärmeverlust & Reserve)
    fall_a = next(x for x in case_results if x["id"] == "Fall_A")
    Q_net_max_kW = fall_a["Q_net_kW"]
    DESIGN_MARGIN = 1.15
    Q_design_kW = round(Q_net_max_kW * DESIGN_MARGIN, 1)
    # Aufgerundete Nenn-Auslegungsleistung für Wärmetauscher-Anfrage (glatte 50-kW-Stufung):
    Q_nominal_kW = math.ceil(Q_design_kW / 50.0) * 50.0  # 900 kW (+16,7 % Reserve über Fall A Netto)

    # -----------------------------------------------------------------------
    # C. Wärmeträgervergleich & Frostschutzkonzept (Rinchnach -20 °C)
    # -----------------------------------------------------------------------
    # Vorgabe: 90 °C Vorlauf / 70 °C Rücklauf (dT = 20 K), mittlere Temp = 80 °C, Systemdruck ~ 3 bar(ü)
    T_ww_vl_C = 90.0
    T_ww_rl_C = 70.0
    T_ww_avg_K = 273.15 + 80.0
    p_ww_pa = (3.0 + P_ATM_BAR) * 1e5
    dT_ww = T_ww_vl_C - T_ww_rl_C

    ww_candidates = [
        ("Water", "Reines Heizwasser (nur Referenz, KEIN Frostschutz)", 0.0),
        ("INCOMP::MEG[0.42]", "Wasser / Monoethylenglykol 42 Gew.-% (~40 Vol.-%, Antifrogen N)", None),
        ("INCOMP::MPG[0.45]", "Wasser / Monopropylenglykol 45 Gew.-% (~44 Vol.-%, Antifrogen L)", None),
    ]
    ww_comparison = {}
    for code, desc, t_freeze_override in ww_candidates:
        rho_w = PropsSI("D", "P", p_ww_pa, "T", T_ww_avg_K, code)
        cp_w = PropsSI("Cpmass", "P", p_ww_pa, "T", T_ww_avg_K, code)
        mu_w = PropsSI("V", "P", p_ww_pa, "T", T_ww_avg_K, code)
        k_w = PropsSI("L", "P", p_ww_pa, "T", T_ww_avg_K, code)
        if t_freeze_override is not None:
            T_freeze_C = t_freeze_override
        else:
            T_freeze_C = PropsSI("T_freeze", "P", p_ww_pa, "T", T_ww_avg_K, code) - 273.15
        # Massen- und Volumenstrom für Q_net_max und Q_nominal
        m_net = (Q_net_max_kW * 1000.0) / (cp_w * dT_ww)
        m_des = (Q_nominal_kW * 1000.0) / (cp_w * dT_ww)
        V_net_m3_h = m_net * 3600.0 / rho_w
        V_des_m3_h = m_des * 3600.0 / rho_w
        ww_comparison[code] = {
            "description": desc,
            "T_vl_C": T_ww_vl_C,
            "T_rl_C": T_ww_rl_C,
            "dT_K": dT_ww,
            "T_freeze_C": round(T_freeze_C, 1),
            "rho_80C_kg_m3": round(rho_w, 2),
            "cp_80C_J_kgK": round(cp_w, 1),
            "mu_80C_mPa_s": round(mu_w * 1e3, 3),
            "k_80C_W_mK": round(k_w, 4),
            "Pr_80C": round(cp_w * mu_w / k_w, 2),
            "m_dot_net_kg_s": round(m_net, 3),
            "V_dot_net_m3_h": round(V_net_m3_h, 2),
            "m_dot_design_kg_s": round(m_des, 3),
            "V_dot_design_m3_h": round(V_des_m3_h, 2),
        }

    # Gewählter Wärmeträger: MEG 42 Gew.-% (~40 Vol.-%, Gefrierpunkt ~ -25,5 °C < -20 °C Rinchnach!)
    selected_ww_code = "INCOMP::MEG[0.42]"

    output = {
        "gas_quality": gas_quality,
        "operating_cases": case_results,
        "preheater_duty": {
            "Q_net_max_kW": Q_net_max_kW,
            "design_margin_factor": DESIGN_MARGIN,
            "Q_design_calc_kW": Q_design_kW,
            "Q_nominal_kW": Q_nominal_kW,
            "dp_upstream_assumed_bar": DP_UPSTREAM_BAR,
        },
        "heat_transfer_fluid": {
            "selected_code": selected_ww_code,
            "selected": ww_comparison[selected_ww_code],
            "comparison": ww_comparison,
        },
    }

    out_path = Path(__file__).parent / "out_01_gas_thermo.json"
    out_path.write_text(json.dumps(output, indent=2, ensure_ascii=False), encoding="utf-8")

    # Konsolenausgabe
    print("=" * 78)
    print("MODUL 01: REALGAS-THERMODYNAMIK & VORWÄRMAUSLEGUNG (GDRA RINCHNACH)")
    print("=" * 78)
    print(f"Gasbeschaffenheit (DVGW G 260 H-Gas): M = {M_mix:.3f} kg/kmol, "
          f"rho_n = {rho_n:.4f} kg/Nm³, d = {d_rel_n:.4f}")
    print(f"  Hs,n = {Hs_n_kWh_m3:.3f} kWh/Nm³ ({Hs_n_MJ_m3:.2f} MJ/Nm³), "
          f"Ws,n = {Ws_n_kWh_m3:.3f} kWh/Nm³ -> G260-konform: {gas_quality['DVGW_G260_H_check']['compliant']}")
    print("-" * 78)
    print(f"{'Fall':<8} {'p1':>5} {'T1':>5} {'m_dot':>6} {'Vn':>9} {'T2_unb':>8} {'T_pre':>7} {'T2_ist':>7} {'Q_net':>8}")
    print(f"{'':<8} {'barü':>5} {'°C':>5} {'kg/s':>6} {'Nm³/h':>9} {'°C':>8} {'°C':>7} {'°C':>7} {'kW':>8}")
    for r in case_results:
        print(f"{r['id']:<8} {r['state_inlet']['p_barg']:>5.1f} {r['state_inlet']['T_C']:>5.1f} "
              f"{r['m_dot_kg_s']:>6.1f} {r['V_dot_norm_m3_h']:>9.0f} {r['T2_unheated_C']:>8.2f} "
              f"{r['T_preheated_C']:>7.2f} {r['T2_actual_C']:>7.2f} {r['Q_net_kW']:>8.1f}")
    print("-" * 78)
    print(f"Max. Netto-Heizleistung (Fall A): {Q_net_max_kW:.2f} kW")
    print(f"Auslegungsleistung (+15 % Reserve): {Q_design_kW:.1f} kW -> Nenn-Auslegung: {Q_nominal_kW:.0f} kW")
    print("-" * 78)
    print("Wärmeträger-Vergleich (90 / 70 °C, dT = 20 K, Q_nenn = "
          f"{Q_nominal_kW:.0f} kW):")
    for k, v in ww_comparison.items():
        mark = " [GEWÄHLT]" if k == selected_ww_code else ""
        print(f"  {k:<18} T_gefrier={v['T_freeze_C']:>6.1f} °C | rho={v['rho_80C_kg_m3']:>7.1f} | "
              f"cp={v['cp_80C_J_kgK']:>6.1f} | m_des={v['m_dot_design_kg_s']:>5.2f} kg/s "
              f"({v['V_dot_design_m3_h']:>5.1f} m³/h){mark}")
    print(f"\nErgebnisse gespeichert: {out_path}")


if __name__ == "__main__":
    main()
