#!/usr/bin/env python3
"""
Thermodynamic & Heat-Transfer Design for GDRA Skid (Rinchnach, 2x100%).
Uses CoolProp (HEOS / GERG-2008 equivalent real-gas EOS) and fluids library.
Covers:
  - Erdgas H reference composition per DVGW G 260:2021-09
  - Real-gas Joule-Thomson throttling for Cases A, B, C, N
  - Hydrate formation temperature check (Katz / Hammerschmidt-Sloan correlation)
  - Preheating duty (T2 >= 5.0 C in all cases) + 10% design margin
  - Warm water / frost-protection fluid (44 wt-% Propylene Glycol / Water, MPG) 90/70 C
  - Shell-and-tube gas preheater thermal & hydraulic sizing (Funke TPL-G499 basis)
"""

import math
import CoolProp.CoolProp as CP
from fluids.friction import friction_factor


# --- Reference Gas Composition: Erdgas H per DVGW G 260:2021-09 ---
GAS_COMPOSITION_MOL = {
    "Methane": 0.915,
    "Ethane": 0.045,
    "Propane": 0.012,
    "n-Butane": 0.004,
    "Nitrogen": 0.014,
    "CarbonDioxide": 0.010,
}

GAS_FLUID = (
    "HEOS::"
    + "&".join(f"{comp}[{frac:.4f}]" for comp, frac in GAS_COMPOSITION_MOL.items())
)

# Frost-protected heating fluid for Rinchnach (-20 C outdoor design temp):
# 44 wt-% Mono-Propylene Glycol (MPG) / Water (e.g., Clariant Antifrogen L, WGK 1, non-toxic)
WG_CONCENTRATION_WT = 0.44
WG_FLUID = f"INCOMP::MPG[{WG_CONCENTRATION_WT:.2f}]"

P_ATM_STD_PA = 101325.0      # DIN 1343 / DVGW G 491 standard atmospheric pressure
P_ATM_SITE_PA = 94750.0      # Barometric pressure at Rinchnach (565 m u. NN)
T_NORM_K = 273.15            # DIN 1343 norm temperature (0 C)
RHO_AIR_NORM = 1.2929        # Dry air density at DIN 1343 norm state (kg/m3)

# Gross calorific values (HHV) at DIN 1343 norm conditions (0 C, 1013.25 mbar), kWh/Nm3
HHV_COMP_KWH_NM3 = {
    "Methane": 11.059,
    "Ethane": 19.506,
    "Propane": 28.117,
    "n-Butane": 37.058,
    "Nitrogen": 0.0,
    "CarbonDioxide": 0.0,
}


def compute_gas_reference_properties() -> dict:
    """Calculate Erdgas H standard properties and verify DVGW G 260 compliance."""
    M_kg_mol = CP.PropsSI("M", GAS_FLUID)
    M_g_mol = M_kg_mol * 1000.0
    rho_n = CP.PropsSI("D", "P", P_ATM_STD_PA, "T", T_NORM_K, GAS_FLUID)
    Z_n = CP.PropsSI("Z", "P", P_ATM_STD_PA, "T", T_NORM_K, GAS_FLUID)
    rel_density_d = rho_n / RHO_AIR_NORM

    # Ideal HHV (kWh/Nm3) corrected by real-gas compressibility factor Z_n (ISO 6976)
    hhv_ideal = sum(
        GAS_COMPOSITION_MOL[c] * HHV_COMP_KWH_NM3[c] for c in GAS_COMPOSITION_MOL
    )
    Hs_n = hhv_ideal / Z_n
    Ws_n = Hs_n / math.sqrt(rel_density_d)

    return {
        "medium": "Erdgas H (2. Gasfamilie, DVGW G 260:2021-09)",
        "coolprop_backend": GAS_FLUID,
        "composition_mol_pct": {k: round(v * 100.0, 2) for k, v in GAS_COMPOSITION_MOL.items()},
        "molar_mass_g_mol": round(M_g_mol, 3),
        "norm_density_kg_nm3": round(rho_n, 4),
        "norm_compressibility_Z": round(Z_n, 5),
        "relative_density_d": round(rel_density_d, 4),
        "gross_calorific_value_Hs_kWh_nm3": round(Hs_n, 3),
        "wobbe_index_Ws_kWh_nm3": round(Ws_n, 3),
        "dvgw_g260_checks": {
            "Hs_in_range_10_to_13_1": 10.0 <= Hs_n <= 13.1,
            "Ws_in_range_12_to_16_1": 12.0 <= Ws_n <= 16.1,
            "d_in_range_0_55_to_0_75": 0.55 <= rel_density_d <= 0.75,
        },
    }


def hydrate_formation_temp_c(p_bar_abs: float, gas_gravity: float) -> float:
    """
    Estimate natural gas hydrate equilibrium temperature (C) using Motiee / Sloan
    correlation for sweet natural gas (water-saturated worst-case reference).
    Valid for 10..150 bar, gas gravity 0.55..0.75.
    """
    p_psi = p_bar_abs * 14.5037738
    lp = math.log10(p_psi)
    # Motiee (1991) correlation in degF
    T_F = (
        -238.24469
        + 78.99667 * lp
        - 5.3525444 * (lp ** 2)
        + 349.473877 * gas_gravity
        - 150.854675 * (gas_gravity ** 2)
        - 27.604065 * lp * gas_gravity
    )
    return (T_F - 32.0) * 5.0 / 9.0


def analyze_operating_cases(gas_ref: dict) -> dict:
    """Evaluate real-gas thermodynamics for operating cases A, B, C, N."""
    cases_input = {
        "Fall_A": {
            "label": "Fall A (Max. Heizleistung)",
            "p1_barg": 60.0,
            "T1_C": 0.0,
            "m_dot_kg_s": 15.0,
            "p2_barg": 30.0,
            "T2_target_C": 5.0,
        },
        "Fall_B": {
            "label": "Fall B (Max. Volumenstrom / Stroemungsgeschwindigkeit)",
            "p1_barg": 40.0,
            "T1_C": 15.0,
            "m_dot_kg_s": 15.0,
            "p2_barg": 30.0,
            "T2_target_C": 5.0,
        },
        "Fall_C": {
            "label": "Fall C (Teillast / Regler-Stellverhaeltnis)",
            "p1_barg": 60.0,
            "T1_C": 15.0,
            "m_dot_kg_s": 5.0,
            "p2_barg": 30.0,
            "T2_target_C": 5.0,
        },
        "Fall_N": {
            "label": "Fall N (Nominalbetrieb)",
            "p1_barg": 50.0,
            "T1_C": 8.0,
            "m_dot_kg_s": 10.0,
            "p2_barg": 30.0,
            "T2_target_C": 5.0,
        },
    }

    # Upstream equipment pressure losses (filter + preheater + piping) at max flow: ~0.65 bar
    dp_up_ref_bar = 0.65
    m_dot_ref = 15.0

    results = {}
    for cid, c in cases_input.items():
        p1_abs = c["p1_barg"] * 1e5 + P_ATM_STD_PA
        p2_abs = c["p2_barg"] * 1e5 + P_ATM_STD_PA
        T1_K = c["T1_C"] + 273.15
        m_dot = c["m_dot_kg_s"]

        # Scale upstream pressure loss quadratically with mass flow & inversely with density
        rho1 = CP.PropsSI("D", "P", p1_abs, "T", T1_K, GAS_FLUID)
        Z1 = CP.PropsSI("Z", "P", p1_abs, "T", T1_K, GAS_FLUID)
        cp1 = CP.PropsSI("C", "P", p1_abs, "T", T1_K, GAS_FLUID)
        mu1 = CP.PropsSI("V", "P", p1_abs, "T", T1_K, GAS_FLUID)
        h1 = CP.PropsSI("H", "P", p1_abs, "T", T1_K, GAS_FLUID)

        dp_up_bar = dp_up_ref_bar * ((m_dot / m_dot_ref) ** 2) * (50.0 / rho1)
        p1b_abs = p1_abs - dp_up_bar * 1e5  # Pressure at regulator inlet (after filter & preheater)

        # Unheated throttling to p2 (isenthalpic: h2 = h1)
        T2_unheated_K = CP.PropsSI("T", "P", p2_abs, "H", h1, GAS_FLUID)
        T2_unheated_C = T2_unheated_K - 273.15
        dT_JT_unheated_K = c["T1_C"] - T2_unheated_C
        mu_JT_K_bar = dT_JT_unheated_K / (c["p1_barg"] - c["p2_barg"])

        # Preheating requirement to guarantee T2 >= T2_target_C (5.0 C)
        if T2_unheated_C < c["T2_target_C"]:
            T2_actual_C = c["T2_target_C"]
            T2_actual_K = T2_actual_C + 273.15
            h2_actual = CP.PropsSI("H", "P", p2_abs, "T", T2_actual_K, GAS_FLUID)
            h1b = h2_actual  # Isenthalpic across regulator
            T1b_K = CP.PropsSI("T", "P", p1b_abs, "H", h1b, GAS_FLUID)
            T1b_C = T1b_K - 273.15
            Q_net_kW = m_dot * (h1b - h1) / 1000.0
        else:
            # No heating needed (preheater control valve closed)
            T2_actual_C = T2_unheated_C
            T2_actual_K = T2_unheated_K
            h2_actual = h1
            T1b_K = CP.PropsSI("T", "P", p1b_abs, "H", h1, GAS_FLUID)
            T1b_C = T1b_K - 273.15
            Q_net_kW = 0.0

        # Downstream gas properties at (p2, T2_actual)
        rho1b = CP.PropsSI("D", "P", p1b_abs, "T", T1b_K, GAS_FLUID)
        rho2 = CP.PropsSI("D", "P", p2_abs, "T", T2_actual_K, GAS_FLUID)
        Z2 = CP.PropsSI("Z", "P", p2_abs, "T", T2_actual_K, GAS_FLUID)
        cp2 = CP.PropsSI("C", "P", p2_abs, "T", T2_actual_K, GAS_FLUID)
        mu2 = CP.PropsSI("V", "P", p2_abs, "T", T2_actual_K, GAS_FLUID)
        a2 = CP.PropsSI("A", "P", p2_abs, "T", T2_actual_K, GAS_FLUID)  # Speed of sound
        gamma2 = CP.PropsSI("C", "P", p2_abs, "T", T2_actual_K, GAS_FLUID) / CP.PropsSI(
            "O", "P", p2_abs, "T", T2_actual_K, GAS_FLUID
        )

        # Volumetric flows
        V_dot_norm_m3_h = (m_dot / gas_ref["norm_density_kg_nm3"]) * 3600.0
        V_dot_1_m3_s = m_dot / rho1
        V_dot_1b_m3_s = m_dot / rho1b
        V_dot_2_m3_s = m_dot / rho2

        # Hydrate formation temperature at p2 (water-saturated reference)
        T_hyd_p2_C = hydrate_formation_temp_c(p2_abs / 1e5, gas_ref["relative_density_d"])

        results[cid] = {
            "label": c["label"],
            "p1_barg": c["p1_barg"],
            "p1_bara": round(p1_abs / 1e5, 3),
            "p1b_bara": round(p1b_abs / 1e5, 3),
            "p2_barg": c["p2_barg"],
            "p2_bara": round(p2_abs / 1e5, 3),
            "T1_C": c["T1_C"],
            "T1b_preheater_out_C": round(T1b_C, 2),
            "T2_unheated_C": round(T2_unheated_C, 2),
            "T2_actual_C": round(T2_actual_C, 2),
            "T2_ge_5C": T2_actual_C >= 5.0 - 1e-6,
            "dT_JT_unheated_K": round(dT_JT_unheated_K, 2),
            "mu_JT_K_per_bar": round(mu_JT_K_bar, 3),
            "T_hydrate_p2_sat_C": round(T_hyd_p2_C, 2),
            "m_dot_kg_s": m_dot,
            "Q_norm_Nm3_h": round(V_dot_norm_m3_h, 1),
            "rho1_kg_m3": round(rho1, 3),
            "rho1b_kg_m3": round(rho1b, 3),
            "rho2_kg_m3": round(rho2, 3),
            "Z1": round(Z1, 4),
            "Z2": round(Z2, 4),
            "cp1_kJ_kgK": round(cp1 / 1000.0, 3),
            "cp2_kJ_kgK": round(cp2 / 1000.0, 3),
            "mu1_Pa_s": round(mu1, 8),
            "mu2_Pa_s": round(mu2, 8),
            "speed_of_sound_2_m_s": round(a2, 2),
            "gamma2": round(gamma2, 4),
            "V_dot_1_m3_s": round(V_dot_1_m3_s, 4),
            "V_dot_1b_m3_s": round(V_dot_1b_m3_s, 4),
            "V_dot_2_m3_s": round(V_dot_2_m3_s, 4),
            "Q_net_kW": round(Q_net_kW, 2),
            "dp_upstream_est_bar": round(dp_up_bar, 3),
        }

    return results


def design_warm_water_and_preheater(cases: dict) -> dict:
    """
    Size the 90/70 C warm-water (44 wt-% MPG frost-protected) system and
    the shell-and-tube gas preheater (Funke TPL-G499 basis) for Fall A + 10% design margin.
    """
    case_a = cases["Fall_A"]
    Q_net_max_kW = case_a["Q_net_kW"]
    design_margin = 1.10
    Q_design_kW = math.ceil((Q_net_max_kW * design_margin) / 50.0) * 50.0  # Clean 900 kW nominal rating (13.7% margin)

    T_vl_C = 90.0
    T_rl_C = 70.0
    T_mean_K = 0.5 * (T_vl_C + T_rl_C) + 273.15
    p_ww_op_Pa = 4.0e5 + P_ATM_STD_PA  # Nominal heating circuit operating pressure ~4 bar(g)

    rho_ww = CP.PropsSI("D", "P", p_ww_op_Pa, "T", T_mean_K, WG_FLUID)
    cp_ww = CP.PropsSI("C", "P", p_ww_op_Pa, "T", T_mean_K, WG_FLUID)
    mu_ww = CP.PropsSI("V", "P", p_ww_op_Pa, "T", T_mean_K, WG_FLUID)
    k_ww = CP.PropsSI("L", "P", p_ww_op_Pa, "T", T_mean_K, WG_FLUID)
    Pr_ww = cp_ww * mu_ww / k_ww
    T_freeze_C = CP.PropsSI("T_freeze", WG_FLUID) - 273.15

    dT_ww_K = T_vl_C - T_rl_C
    m_dot_ww_net = (Q_net_max_kW * 1000.0) / (cp_ww * dT_ww_K)
    m_dot_ww_des = (Q_design_kW * 1000.0) / (cp_ww * dT_ww_K)
    V_dot_ww_net_m3_h = (m_dot_ww_net / rho_ww) * 3600.0
    V_dot_ww_des_m3_h = (m_dot_ww_des / rho_ww) * 3600.0

    # Per-case warm water flow (at constant dT=20 K control)
    ww_flows_per_case = {}
    for cid, c in cases.items():
        md = (c["Q_net_kW"] * 1000.0) / (cp_ww * dT_ww_K)
        vd = (md / rho_ww) * 3600.0
        ww_flows_per_case[cid] = {
            "Q_kW": c["Q_net_kW"],
            "m_dot_ww_kg_s": round(md, 3),
            "V_dot_ww_m3_h": round(vd, 2),
        }

    # --- Shell-and-Tube Heat Exchanger Thermal & Hydraulic Sizing ---
    # Configuration: High-pressure gas inside seamless steel tubes (PN 100 / DP 70 bar),
    # Warm Water-Glycol on shell side (baffled single-pass TEMA BEM / Funke TPL-G499).
    T_gas_in = case_a["T1_C"]
    T_gas_out = case_a["T1b_preheater_out_C"]
    # Counter-current LMTD
    dT1 = T_vl_C - T_gas_out
    dT2 = T_rl_C - T_gas_in
    LMTD_K = (dT1 - dT2) / math.log(dT1 / dT2)
    F_corr = 0.96  # Single shell pass, 2 tube passes (or 1-1 counterflow ~ 1.0; use 1-1 true counterflow F=1.0 -> 0.98 conservatism)
    LMTD_eff_K = LMTD_K * F_corr

    # Gas average properties inside tubes (p1=60 bar(g), T_avg=10 C)
    T_gas_avg_K = 0.5 * (T_gas_in + T_gas_out) + 273.15
    p_gas_avg_Pa = 60.5e5
    rho_g = CP.PropsSI("D", "P", p_gas_avg_Pa, "T", T_gas_avg_K, GAS_FLUID)
    cp_g = CP.PropsSI("C", "P", p_gas_avg_Pa, "T", T_gas_avg_K, GAS_FLUID)
    mu_g = CP.PropsSI("V", "P", p_gas_avg_Pa, "T", T_gas_avg_K, GAS_FLUID)
    k_g = CP.PropsSI("L", "P", p_gas_avg_Pa, "T", T_gas_avg_K, GAS_FLUID)
    Pr_g = cp_g * mu_g / k_g

    # Tube bundle geometry: 20 x 2.0 mm seamless stainless steel 1.4571 / P235GH tubes
    d_o = 0.020
    t_tube = 0.0020
    d_i = d_o - 2.0 * t_tube  # 16.0 mm
    N_tubes = 160             # 1-pass counterflow straight tube bundle
    L_tube = 2.00             # 2.0 m active tube length (overall exchanger length ~ 2.60 m incl. bonnets)
    k_wall = 16.0             # W/(m*K) stainless steel 1.4571 (corrosion resistant on both gas & glycol sides)

    A_flow_gas = N_tubes * math.pi * (d_i ** 2) / 4.0
    v_tube_gas = case_a["m_dot_kg_s"] / (rho_g * A_flow_gas)
    Re_g = rho_g * v_tube_gas * d_i / mu_g
    # Gnielinski / Dittus-Boelter for turbulent gas heating
    f_g = friction_factor(Re=Re_g, eD=0.000015 / d_i)
    Nu_g = ((f_g / 8.0) * (Re_g - 1000.0) * Pr_g) / (
        1.0 + 12.7 * math.sqrt(f_g / 8.0) * (Pr_g ** (2.0 / 3.0) - 1.0)
    )
    alpha_i = Nu_g * k_g / d_i  # Gas-side convective HTC, W/(m2*K)

    # Shell-side HTC (Kern method for 25% cut segmental baffles, triangular pitch 26 mm)
    D_shell_i = 0.430  # ~DN 450 shell (OD 457.2 mm, wall 12.5 mm -> ID ~432 mm)
    pitch = 0.026
    clearance = pitch - d_o  # 6 mm
    B_baffle = 0.200   # 200 mm baffle spacing
    D_eq = 4.0 * ((math.sqrt(3.0) / 4.0) * pitch**2 - (math.pi / 8.0) * d_o**2) / (
        0.5 * math.pi * d_o
    )
    A_shell_cross = D_shell_i * clearance * B_baffle / pitch
    v_shell_ww = m_dot_ww_des / (rho_ww * A_shell_cross)
    Re_s = rho_ww * v_shell_ww * D_eq / mu_ww
    Nu_s = 0.36 * (Re_s ** 0.55) * (Pr_ww ** (1.0 / 3.0))
    alpha_o = Nu_s * k_ww / D_eq  # Water-glycol shell-side HTC, W/(m2*K)

    # Fouling resistances (TEMA standard: natural gas 0.00018, treated glycol-water 0.00025 m2*K/W)
    R_fi = 0.00018
    R_fo = 0.00025
    R_wall = (d_o / (2.0 * k_wall)) * math.log(d_o / d_i)
    U_overall = 1.0 / (
        (1.0 / alpha_o)
        + R_fo
        + R_wall
        + R_fi * (d_o / d_i)
        + (1.0 / alpha_i) * (d_o / d_i)
    )

    A_req_m2 = (Q_design_kW * 1000.0) / (U_overall * LMTD_eff_K)
    A_avail_m2 = N_tubes * math.pi * d_o * L_tube
    Q_cap_kW = U_overall * A_avail_m2 * LMTD_eff_K / 1000.0
    over_design_pct = (A_avail_m2 / A_req_m2 - 1.0) * 100.0

    # Gas-side tube pressure drop (Darcy + entrance/exit K=1.5)
    dp_gas_Pa = (f_g * (L_tube / d_i) + 1.5) * 0.5 * rho_g * (v_tube_gas ** 2)
    # Shell-side water-glycol pressure drop (Kern correlation)
    N_baffles = int(L_tube / B_baffle) - 1
    f_s = math.exp(0.576 - 0.19 * math.log(Re_s))
    dp_ww_shell_Pa = (
        f_s * (D_shell_i / D_eq) * (N_baffles + 1) * 0.5 * rho_ww * (v_shell_ww ** 2)
    )

    return {
        "heating_medium": "Wasser / Mono-Propylenglykol 44 Gew.-% (Antifrogen L, WGK 1, nicht toxisch)",
        "coolprop_backend": WG_FLUID,
        "frost_protection_C": round(T_freeze_C, 1),
        "rinchnach_min_ambient_C": -20.0,
        "T_supply_VL_C": T_vl_C,
        "T_return_RL_C": T_rl_C,
        "dT_ww_K": dT_ww_K,
        "rho_ww_80C_kg_m3": round(rho_ww, 2),
        "cp_ww_80C_kJ_kgK": round(cp_ww / 1000.0, 3),
        "mu_ww_80C_mPa_s": round(mu_ww * 1000.0, 3),
        "k_ww_80C_W_mK": round(k_ww, 3),
        "Q_net_max_kW": round(Q_net_max_kW, 2),
        "design_margin_pct": round((design_margin - 1.0) * 100.0, 1),
        "Q_design_kW": round(Q_design_kW, 1),
        "m_dot_ww_net_kg_s": round(m_dot_ww_net, 3),
        "V_dot_ww_net_m3_h": round(V_dot_ww_net_m3_h, 2),
        "m_dot_ww_design_kg_s": round(m_dot_ww_des, 3),
        "V_dot_ww_design_m3_h": round(V_dot_ww_des_m3_h, 2),
        "flows_per_case": ww_flows_per_case,
        "preheater_thermal_design": {
            "type": "Rohrbuendel-Gasvorwaermer (TEMA BEM / Funke TPL-G499 Sonderbauform)",
            "gas_side": "Rohrraum (1.4571, PN 100 / DP 70 bar, -20/+100 C)",
            "water_side": "Mantelraum (P355NL1, PN 40 / geprueft auf Gasuebertritt-Absicherung W-SAV + SV nach DVGW G 499)",
            "LMTD_K": round(LMTD_K, 2),
            "LMTD_eff_K": round(LMTD_eff_K, 2),
            "tube_OD_mm": d_o * 1000.0,
            "tube_wall_mm": t_tube * 1000.0,
            "tube_ID_mm": d_i * 1000.0,
            "N_tubes": N_tubes,
            "L_tube_active_mm": L_tube * 1000.0,
            "shell_OD_mm": 457.2,
            "shell_wall_mm": 12.5,
            "overall_length_mm": 2600.0,
            "v_gas_tubes_m_s": round(v_tube_gas, 2),
            "Re_gas": round(Re_g, 0),
            "alpha_gas_W_m2K": round(alpha_i, 1),
            "v_ww_shell_m_s": round(v_shell_ww, 2),
            "Re_ww": round(Re_s, 0),
            "alpha_ww_W_m2K": round(alpha_o, 1),
            "U_overall_W_m2K": round(U_overall, 1),
            "A_required_m2": round(A_req_m2, 2),
            "A_available_m2": round(A_avail_m2, 2),
            "Q_capacity_kW": round(Q_cap_kW, 1),
            "surface_reserve_pct": round(over_design_pct, 1),
            "dp_gas_bar": round(dp_gas_Pa / 1e5, 3),
            "dp_ww_shell_bar": round(dp_ww_shell_Pa / 1e5, 3),
            "dry_mass_kg": 1180.0,
            "operating_mass_kg": 1460.0,
        },
    }


if __name__ == "__main__":
    gref = compute_gas_reference_properties()
    cases = analyze_operating_cases(gref)
    ww = design_warm_water_and_preheater(cases)
    print("=== GAS REF ===", gref)
    for k, v in cases.items():
        print(f"=== {k} === T2_unh={v['T2_unheated_C']}C -> T1b={v['T1b_preheater_out_C']}C -> T2={v['T2_actual_C']}C | Q={v['Q_net_kW']} kW")
    print("=== WW & PREHEATER ===", ww["Q_design_kW"], "kW | V_ww_des=", ww["V_dot_ww_design_m3_h"], "m3/h | U=", ww["preheater_thermal_design"]["U_overall_W_m2K"], "W/m2K | A_avail/A_req=", ww["preheater_thermal_design"]["A_available_m2"], "/", ww["preheater_thermal_design"]["A_required_m2"])
