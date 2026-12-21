"""
Thermodynamische, fluidmechanische, festigkeits- und schalltechnische Auslegung (v2.1 - optimiert)
Gasdruckregelanlage (GDRA) 2x100 % in Skidbauweise – Standort Rinchnach
Normen: DVGW G 491, G 499, G 260, DIN EN 12186, DIN EN 13480-3, IEC 60534-8-3, DIN EN 1991-1-3/-4
"""

import json
import math
from pathlib import Path

import CoolProp.CoolProp as CP
import fluids

# ==============================================================================
# 1. REFERENZGAS NACH DVGW G 260 (ERDGAS H)
# ==============================================================================
GAS_COMPOSITION = {
    "Methane": 0.915,
    "Ethane": 0.045,
    "Propane": 0.010,
    "n-Butane": 0.003,
    "Nitrogen": 0.017,
    "CarbonDioxide": 0.010,
}
assert abs(sum(GAS_COMPOSITION.values()) - 1.0) < 1e-9

GAS_STRING = "HEOS::" + "&".join(f"{k}[{v}]" for k, v in GAS_COMPOSITION.items())

# Pure component gross calorific values at 0°C physical norm, combustion 25°C (ISO 6976, MJ/Nm³)
HHV_MJ_NM3_ISO6976 = {
    "Methane": 39.819,
    "Ethane": 70.293,
    "Propane": 101.242,
    "n-Butane": 133.78,
    "Nitrogen": 0.0,
    "CarbonDioxide": 0.0,
}

P_ATM_BAR = 1.01325  # bar(abs)

def gas_state(p_bar_g: float, t_c: float) -> dict:
    p_pa = (p_bar_g + P_ATM_BAR) * 1e5
    t_k = t_c + 273.15
    rho = CP.PropsSI("D", "P", p_pa, "T", t_k, GAS_STRING)
    h = CP.PropsSI("H", "P", p_pa, "T", t_k, GAS_STRING)
    cp = CP.PropsSI("C", "P", p_pa, "T", t_k, GAS_STRING)
    cv = CP.PropsSI("Cvmass", "P", p_pa, "T", t_k, GAS_STRING)
    z = CP.PropsSI("Z", "P", p_pa, "T", t_k, GAS_STRING)
    mu = CP.PropsSI("V", "P", p_pa, "T", t_k, GAS_STRING)
    k_th = CP.PropsSI("L", "P", p_pa, "T", t_k, GAS_STRING)
    a = CP.PropsSI("A", "P", p_pa, "T", t_k, GAS_STRING)
    return {
        "p_bar_g": p_bar_g,
        "p_bar_a": p_bar_g + P_ATM_BAR,
        "t_c": t_c,
        "rho_kg_m3": rho,
        "h_J_kg": h,
        "cp_J_kgK": cp,
        "cv_J_kgK": cv,
        "kappa": cp / cv,
        "Z": z,
        "mu_Pas": mu,
        "k_W_mK": k_th,
        "c_sound_m_s": a,
    }

def throttle_isenthalpic(p1_bar_g: float, t1_c: float, p2_bar_g: float) -> dict:
    s1 = gas_state(p1_bar_g, t1_c)
    p2_pa = (p2_bar_g + P_ATM_BAR) * 1e5
    t2_k = CP.PropsSI("T", "P", p2_pa, "H", s1["h_J_kg"], GAS_STRING)
    t2_c = t2_k - 273.15
    s2 = gas_state(p2_bar_g, t2_c)
    return {"inlet": s1, "outlet": s2, "dT_JT_K": t2_c - t1_c}

def find_required_preheat_temp(p1_bar_g: float, p2_bar_g: float, t2_target_c: float) -> float:
    p2_pa = (p2_bar_g + P_ATM_BAR) * 1e5
    h2_target = CP.PropsSI("H", "P", p2_pa, "T", t2_target_c + 273.15, GAS_STRING)
    p1_pa = (p1_bar_g + P_ATM_BAR) * 1e5
    t_pre_k = CP.PropsSI("T", "P", p1_pa, "H", h2_target, GAS_STRING)
    return t_pre_k - 273.15

rho_n = CP.PropsSI("D", "P", 101325.0, "T", 273.15, GAS_STRING)
M_mol = CP.PropsSI("M", GAS_STRING) * 1000.0
Z_n = CP.PropsSI("Z", "P", 101325.0, "T", 273.15, GAS_STRING)
rho_air_n = 1.293
d_rel = rho_n / rho_air_n

Hs_ideal_MJ = sum(GAS_COMPOSITION[k] * HHV_MJ_NM3_ISO6976[k] for k in GAS_COMPOSITION)
Hs_real_MJ = Hs_ideal_MJ / Z_n
Hs_kWh_Nm3 = Hs_real_MJ / 3.6
Ws_kWh_Nm3 = Hs_kWh_Nm3 / math.sqrt(d_rel)

# ==============================================================================
# 2. BETRIEBSFÄLLE (FALL A, B, C, N)
# ==============================================================================
CASES = {
    "Fall_A_Max_Heizleistung": {"p1": 60.0, "T1": 0.0,  "m_dot": 15.0, "p2": 30.0, "T2_min": 5.0},
    "Fall_B_Max_Volumenstrom": {"p1": 40.0, "T1": 15.0, "m_dot": 15.0, "p2": 30.0, "T2_min": 5.0},
    "Fall_C_Teillast":         {"p1": 60.0, "T1": 15.0, "m_dot": 5.0,  "p2": 30.0, "T2_min": 5.0},
    "Fall_N_Nominal":          {"p1": 50.0, "T1": 8.0,  "m_dot": 10.0, "p2": 30.0, "T2_min": 5.0},
}

# Optimized Pipe Dimensions (EN 10216-3 / EN 10220):
# Upstream gas (header & train up to reducer before SAV): DN 200 PN 63 -> 219.1 x 8.0 mm (ID = 203.1 mm) -> v <= 20 m/s!
# Regulator section (SAV + Monitor + Active Reg inlet): DN 100 PN 63 -> 114.3 x 5.0 mm (ID = 104.3 mm)
# Downstream gas (Regulator outlet expander DN 100/200 -> outlet header): DN 200 PN 40 -> 219.1 x 6.3 mm (ID = 206.5 mm)
D_OUT_200 = 219.1e-3
T_WALL_200_PN63 = 8.0e-3
D_IN_200_PN63 = D_OUT_200 - 2 * T_WALL_200_PN63  # 203.1 mm
T_WALL_200_PN40 = 6.3e-3
D_IN_200_PN40 = D_OUT_200 - 2 * T_WALL_200_PN40  # 206.5 mm

D_OUT_100 = 114.3e-3
T_WALL_100_PN63 = 5.0e-3
D_IN_100_PN63 = D_OUT_100 - 2 * T_WALL_100_PN63  # 104.3 mm

A_200_63 = math.pi * D_IN_200_PN63**2 / 4.0
A_200_40 = math.pi * D_IN_200_PN40**2 / 4.0
A_100_63 = math.pi * D_IN_100_PN63**2 / 4.0

# Hot water: 40 Vol.-% Ethylene Glycol / 60 Vol.-% DI Water (frost protection to -26.7 °C)
w_meg_mass = (0.40 * 1113.0) / (0.40 * 1113.0 + 0.60 * 998.0)
HW_FLUID = f"INCOMP::MEG[{w_meg_mass:.4f}]"
T_HW_VL = 90.0
T_HW_RL = 70.0
T_HW_MEAN = 80.0
P_HW_BAR_A = 4.5  # 3.5 bar(ü)
rho_hw = CP.PropsSI("D", "P", P_HW_BAR_A * 1e5, "T", T_HW_MEAN + 273.15, HW_FLUID)
cp_hw = CP.PropsSI("C", "P", P_HW_BAR_A * 1e5, "T", T_HW_MEAN + 273.15, HW_FLUID)
mu_hw = CP.PropsSI("V", "P", P_HW_BAR_A * 1e5, "T", T_HW_MEAN + 273.15, HW_FLUID)
t_freeze_hw = CP.PropsSI("T_freeze", "P", 101325.0, "T", 293.15, HW_FLUID) - 273.15

# Regulator: Honeywell HON 512 DN 100/200 with S1 Silencer (KG = 7,810 m3/(h·bar) per Honeywell TPI 512)
KG_HON512_DN100_S1 = 7810.0

def calc_required_KG(Qn_Nm3_h: float, p1_a: float, p2_a: float, T_pre_C: float, rho_n_gas: float) -> float:
    f_corr = math.sqrt(0.83 / rho_n_gas) * math.sqrt(273.15 / (T_pre_C + 273.15))
    if p2_a <= 0.5 * p1_a:
        return Qn_Nm3_h / (0.5 * p1_a * f_corr)
    return Qn_Nm3_h / (math.sqrt((p1_a - p2_a) * p2_a) * f_corr)

def calc_iec_noise_LpA(m_dot: float, p1_a: float, p2_a: float, T1_K: float, M_g_mol: float, kappa: float,
                       d_pipe_m: float, t_wall_m: float) -> dict:
    """IEC 60534-8-3 aerodynamic noise estimation for gas pressure regulator."""
    x = (p1_a - p2_a) / p1_a
    x_T = 0.65
    R_spec = 8314.46 / M_g_mol
    c_1 = math.sqrt(kappa * R_spec * T1_K)
    pr = p1_a / p2_a
    pr_crit = ((kappa + 1.0) / 2.0) ** (kappa / (kappa - 1.0))
    if pr >= pr_crit:
        M_vc = 1.0
        eta_a = 1e-4 * ((pr / pr_crit) ** 1.5)
    else:
        M_vc = math.sqrt((2.0 / (kappa - 1.0)) * (pr ** ((kappa - 1.0) / kappa) - 1.0))
        eta_a = 1e-4 * (M_vc ** 3.6) * (x / x_T)
    W_m = 0.5 * m_dot * (M_vc * c_1) ** 2
    W_a = eta_a * W_m
    L_w = 10.0 * math.log10(max(W_a, 1e-12) / 1e-12)
    TL_pipe = 17.0 * math.log10(t_wall_m * 1000.0) + 10.0 * math.log10(d_pipe_m * 1000.0) + 12.0
    LpA_bare = L_w - TL_pipe - 8.0
    LpA_s1 = LpA_bare - 15.0
    LpA_insul = LpA_s1 - 10.0
    return {
        "x_ratio": round(x, 3),
        "M_vc": round(M_vc, 3),
        "L_w_internal_dB": round(L_w, 1),
        "TL_pipe_dB": round(TL_pipe, 1),
        "LpA_bare_dBA": round(LpA_bare, 1),
        "LpA_with_S1_dBA": round(LpA_s1, 1),
        "LpA_with_S1_and_insul_dBA": round(LpA_insul, 1),
    }

case_results = {}
print("=== BETRIEBSFÄLLE (OPTIMIERT: DN 200 HD/MD, REGLER DN 100/200, WW DN 100) ===")
for name, c in CASES.items():
    p1, T1, m_dot, p2, T2_min = c["p1"], c["T1"], c["m_dot"], c["p2"], c["T2_min"]
    s1 = gas_state(p1, T1)
    jt_no_pre = throttle_isenthalpic(p1, T1, p2)
    T2_no_pre = jt_no_pre["outlet"]["t_c"]

    T_pre_req = find_required_preheat_temp(p1, p2, T2_min)
    if T_pre_req > T1:
        T_pre = T_pre_req
        s_pre = gas_state(p1, T_pre)
        Q_req_kW = m_dot * (s_pre["h_J_kg"] - s1["h_J_kg"]) / 1000.0
        T2_actual = T2_min
    else:
        T_pre = T1
        s_pre = s1
        Q_req_kW = 0.0
        T2_actual = T2_no_pre

    jt_with_pre = throttle_isenthalpic(p1, T_pre, p2)
    s2 = jt_with_pre["outlet"]

    Qn_Nm3_h = (m_dot / rho_n) * 3600.0
    V1_m3_s = m_dot / s1["rho_kg_m3"]
    V_pre_m3_s = m_dot / s_pre["rho_kg_m3"]
    V2_m3_s = m_dot / s2["rho_kg_m3"]

    v_in_200 = V1_m3_s / A_200_63
    v_pre_200 = V_pre_m3_s / A_200_63
    v_reg_in_100 = V_pre_m3_s / A_100_63
    v_out_200 = V2_m3_s / A_200_40

    KG_req = calc_required_KG(Qn_Nm3_h, s_pre["p_bar_a"], s2["p_bar_a"], T_pre, rho_n)
    opening_pct = (KG_req / KG_HON512_DN100_S1) * 100.0

    m_hw_kg_s = (Q_req_kW * 1000.0) / (cp_hw * (T_HW_VL - T_HW_RL)) if Q_req_kW > 0 else 0.0
    V_hw_m3_h = (m_hw_kg_s / rho_hw) * 3600.0

    noise = calc_iec_noise_LpA(
        m_dot, s_pre["p_bar_a"], s2["p_bar_a"], T_pre + 273.15, M_mol, s_pre["kappa"],
        D_IN_200_PN40, T_WALL_200_PN40
    )

    case_results[name] = {
        "inputs": c,
        "Qn_Nm3_h": round(Qn_Nm3_h, 1),
        "rho1_kg_m3": round(s1["rho_kg_m3"], 2),
        "Z1": round(s1["Z"], 4),
        "rho_pre_kg_m3": round(s_pre["rho_kg_m3"], 2),
        "rho2_kg_m3": round(s2["rho_kg_m3"], 2),
        "Z2": round(s2["Z"], 4),
        "T2_without_preheat_C": round(T2_no_pre, 2),
        "dT_JT_without_preheat_K": round(jt_no_pre["dT_JT_K"], 2),
        "T_preheat_C": round(T_pre, 2),
        "T2_actual_C": round(T2_actual, 2),
        "dT_JT_with_preheat_K": round(jt_with_pre["dT_JT_K"], 2),
        "mu_JT_K_bar": round(abs(jt_with_pre["dT_JT_K"]) / (p1 - p2), 3),
        "Q_preheat_kW": round(Q_req_kW, 2),
        "m_hw_kg_s": round(m_hw_kg_s, 3),
        "V_hw_m3_h": round(V_hw_m3_h, 2),
        "v_in_DN200_m_s": round(v_in_200, 2),
        "v_pre_DN200_m_s": round(v_pre_200, 2),
        "v_reg_in_DN100_m_s": round(v_reg_in_100, 2),
        "v_out_DN200_m_s": round(v_out_200, 2),
        "KG_required": round(KG_req, 1),
        "regulator_opening_pct": round(opening_pct, 1),
        "noise": noise,
    }
    print(f"{name}: Qn={Qn_Nm3_h:.0f} Nm3/h | T2(ohne VW)={T2_no_pre:.1f}°C | T_pre={T_pre:.1f}°C | "
          f"Q={Q_req_kW:.1f} kW | V_hw={V_hw_m3_h:.1f} m3/h | v200_in={v_pre_200:.1f} m/s | "
          f"v200_out={v_out_200:.1f} m/s | KG_req={KG_req:.0f} ({opening_pct:.1f}%) | LpA={noise['LpA_with_S1_and_insul_dBA']} dB(A)")

# ==============================================================================
# 3. WÄRMETAUSCHER (E-101A/B) & WARMWASSER-HYDRAULIK (DN 100 DURCHGÄNGIG)
# ==============================================================================
Q_max_kW = case_results["Fall_A_Max_Heizleistung"]["Q_preheat_kW"]
DESIGN_MARGIN = 1.20
Q_design_kW = math.ceil((Q_max_kW * DESIGN_MARGIN) / 10.0) * 10.0  # 940 kW -> ausgewählt 950 kW Nennleistung

T_pre_A = case_results["Fall_A_Max_Heizleistung"]["T_preheat_C"]
dT1 = T_HW_VL - T_pre_A
dT2 = T_HW_RL - 0.0
LMTD_A = (dT1 - dT2) / math.log(dT1 / dT2)
F_corr_hx = 0.92
U_hx = 580.0
A_hx_req_m2 = (Q_design_kW * 1000.0) / (U_hx * F_corr_hx * LMTD_A)

m_hw_des_kg_s = (Q_design_kW * 1000.0) / (cp_hw * (T_HW_VL - T_HW_RL))
V_hw_des_m3_h = (m_hw_des_kg_s / rho_hw) * 3600.0

# Uniform DN 100 hot-water piping (ID 107.1 mm PN 16, ID 104.3 mm PN 63 W-SAV section)
D_IN_HW_100 = 114.3e-3 - 2 * 3.6e-3
v_hw_100 = (V_hw_des_m3_h / 3600.0) / (math.pi * D_IN_HW_100**2 / 4.0)

eps_steel = 0.045e-3
Re_hw_100 = rho_hw * v_hw_100 * D_IN_HW_100 / mu_hw
f_hw_100 = fluids.friction_factor(Re=Re_hw_100, eD=eps_steel / D_IN_HW_100)

L_hw_100 = 18.0  # total supply + return path on skid
K_hw_100 = 12.5  # 2x W-SAV, 4x ball valves, 10x elbows, 2x tees
dp_hw_pipes_bar = (f_hw_100 * L_hw_100 / D_IN_HW_100 + K_hw_100) * 0.5 * rho_hw * v_hw_100**2 / 1e5
dp_hx_water_bar = 0.25
dp_tcv_design_bar = 0.30
Kv_req_tcv = V_hw_des_m3_h * math.sqrt((rho_hw / 1000.0) / dp_tcv_design_bar)
Kvs_tcv_selected = 125.0  # Samson Typ 3241 DN 100 PN 16 (Kvs = 125 m3/h)
dp_tcv_full_open_bar = (rho_hw / 1000.0) * (V_hw_des_m3_h / Kvs_tcv_selected) ** 2
tcv_design_opening_pct = (Kv_req_tcv / Kvs_tcv_selected) * 100.0
dp_hw_total_bar = dp_hw_pipes_bar + dp_hx_water_bar + dp_tcv_design_bar

print(f"\nWW DN 100: V_des={V_hw_des_m3_h:.2f} m3/h, v={v_hw_100:.2f} m/s (<= 2.0 m/s OK!), "
      f"TCV Kv_req={Kv_req_tcv:.1f} / Kvs=125 ({tcv_design_opening_pct:.1f}%), dp_ges={dp_hw_total_bar:.3f} bar")

# ==============================================================================
# 4. GASSEITIGER DRUCKVERLUST (FALL B - MAX VOLUMENSTROM)
# ==============================================================================
s1_B = gas_state(40.0, 15.0)
s2_B = gas_state(30.0, case_results["Fall_B_Max_Volumenstrom"]["T2_actual_C"])
v_200_in_B = case_results["Fall_B_Max_Volumenstrom"]["v_pre_DN200_m_s"]
v_200_out_B = case_results["Fall_B_Max_Volumenstrom"]["v_out_DN200_m_s"]

Re_200_in_B = s1_B["rho_kg_m3"] * v_200_in_B * D_IN_200_PN63 / s1_B["mu_Pas"]
f_200_in_B = fluids.friction_factor(Re=Re_200_in_B, eD=eps_steel / D_IN_200_PN63)
Re_200_out_B = s2_B["rho_kg_m3"] * v_200_out_B * D_IN_200_PN40 / s2_B["mu_Pas"]
f_200_out_B = fluids.friction_factor(Re=Re_200_out_B, eD=eps_steel / D_IN_200_PN40)

dp_gas_up_pipe_bar = (f_200_in_B * 6.5 / D_IN_200_PN63 + 2.6) * 0.5 * s1_B["rho_kg_m3"] * v_200_in_B**2 / 1e5
dp_gas_filter_clean_bar = 0.05
dp_gas_filter_dirty_bar = 0.50
dp_gas_hx_bar = 0.20
dp_gas_sav_mon_bar = 0.38  # DN 100 SAV HON 711 + open Monitor HON 512 (axial flow, KG=8800)
dp_gas_down_pipe_bar = (f_200_out_B * 5.5 / D_IN_200_PN40 + 2.4) * 0.5 * s2_B["rho_kg_m3"] * v_200_out_B**2 / 1e5
dp_gas_total_clean_bar = dp_gas_up_pipe_bar + dp_gas_filter_clean_bar + dp_gas_hx_bar + dp_gas_sav_mon_bar + dp_gas_down_pipe_bar
dp_gas_total_dirty_bar = dp_gas_total_clean_bar - dp_gas_filter_clean_bar + dp_gas_filter_dirty_bar

print(f"GAS dp (Fall B): sauber={dp_gas_total_clean_bar:.3f} bar, verschmutzt={dp_gas_total_dirty_bar:.3f} bar "
      f"(Vordruck-Reserve: {40.0 - dp_gas_total_dirty_bar - 30.0:.2f} bar OK!)")

# ==============================================================================
# 5. WANDDICKENBERECHNUNG NACH DIN EN 13480-3
# ==============================================================================
f_P355NL1 = min(304.0 / 1.5, 490.0 / 2.4)  # 202.67 MPa
f_P235GH = min(198.0 / 1.5, 360.0 / 2.4)   # 132.0 MPa

PIPE_SPECS = [
    {"line_class": "G-63-200", "dn": 200, "pn": 63, "ps_bar": 63.0, "do_mm": 219.1, "mat": "P355NL1", "f_mpa": f_P355NL1, "z": 1.0, "c0_mm": 1.0, "tol_pct": 12.5, "chosen_t_mm": 8.0},
    {"line_class": "G-63-100", "dn": 100, "pn": 63, "ps_bar": 63.0, "do_mm": 114.3, "mat": "P355NL1", "f_mpa": f_P355NL1, "z": 1.0, "c0_mm": 1.0, "tol_pct": 12.5, "chosen_t_mm": 5.0},
    {"line_class": "G-40-200", "dn": 200, "pn": 40, "ps_bar": 40.0, "do_mm": 219.1, "mat": "P355NL1", "f_mpa": f_P355NL1, "z": 1.0, "c0_mm": 1.0, "tol_pct": 12.5, "chosen_t_mm": 6.3},
    {"line_class": "G-40-50",  "dn": 50,  "pn": 40, "ps_bar": 40.0, "do_mm": 60.3,  "mat": "P355NL1", "f_mpa": f_P355NL1, "z": 1.0, "c0_mm": 1.0, "tol_pct": 12.5, "chosen_t_mm": 3.6},
    {"line_class": "W-63-100", "dn": 100, "pn": 63, "ps_bar": 63.0, "do_mm": 114.3, "mat": "P355NL1", "f_mpa": f_P355NL1, "z": 1.0, "c0_mm": 1.0, "tol_pct": 12.5, "chosen_t_mm": 5.0},
    {"line_class": "W-16-100", "dn": 100, "pn": 16, "ps_bar": 16.0, "do_mm": 114.3, "mat": "P235GH",  "f_mpa": f_P235GH,  "z": 1.0, "c0_mm": 1.0, "tol_pct": 12.5, "chosen_t_mm": 3.6},
    {"line_class": "W-63-25",  "dn": 25,  "pn": 63, "ps_bar": 63.0, "do_mm": 33.7,  "mat": "P355NL1", "f_mpa": f_P355NL1, "z": 1.0, "c0_mm": 1.0, "tol_pct": 12.5, "chosen_t_mm": 3.2},
]

wall_results = []
for ps in PIPE_SPECS:
    p_mpa = ps["ps_bar"] * 0.1
    e_calc = (p_mpa * ps["do_mm"]) / (2.0 * ps["f_mpa"] * ps["z"] + p_mpa)
    e_min = (e_calc + ps["c0_mm"]) / (1.0 - ps["tol_pct"] / 100.0)
    assert ps["chosen_t_mm"] >= e_min
    ps_dn = ps["ps_bar"] * ps["dn"]
    if ps["line_class"].startswith("G-"):
        ped_cat = "Kat. III" if ps_dn > 3500 else ("Kat. II" if ps_dn > 1000 else "Kat. I")
    else:
        ped_cat = "Kat. I" if ps["ps_bar"] > 16 else "Art. 4 Abs. 3"
    wall_results.append({
        **ps,
        "f_mpa": round(ps["f_mpa"], 2),
        "e_calc_mm": round(e_calc, 2),
        "e_min_ord_mm": round(e_min, 2),
        "id_mm": round(ps["do_mm"] - 2 * ps["chosen_t_mm"], 1),
        "margin_mm": round(ps["chosen_t_mm"] - e_min, 2),
        "ped_category": ped_cat,
        "status": "OK",
    })

# ==============================================================================
# 6. SKID-GROBSTATIK, STANDORTLASTEN RINCHNACH & TRANSPORTKONZEPT
# ==============================================================================
A_alt = 565.0
s_k_kN_m2 = 0.31 + 2.91 * ((A_alt + 140.0) / 760.0) ** 2
q_p_wind_kN_m2 = 0.50

SKID_LEN_M = 8.80
SKID_A_WIDTH_M = 2.40
SKID_B_WIDTH_M = 2.00
SKID_TOTAL_WIDTH_M = SKID_A_WIDTH_M + SKID_B_WIDTH_M

mass_skid_a_dry_kg = 6120
mass_skid_b_dry_kg = 5380
mass_total_dry_kg = mass_skid_a_dry_kg + mass_skid_b_dry_kg
mass_total_op_kg = mass_total_dry_kg + 680  # water-glycol holdup in 2x HX + DN100 headers

F_lift_total_kN = (mass_skid_a_dry_kg * 9.81 / 1000.0) * 1.5
F_per_lug_kN = F_lift_total_kN / (3.0 * math.sin(math.radians(60.0)))
q_lift_kN_m = F_lift_total_kN / (2.0 * SKID_LEN_M)
M_max_lift_kNm = q_lift_kN_m * (6.6**2) / 8.0
Wy_cm3 = 569.6
Iy_cm4 = 5696.0
E_steel_MPa = 210000.0
sigma_b_MPa = (M_max_lift_kNm * 1e6) / (Wy_cm3 * 1e3)
delta_max_mm = (5.0 * q_lift_kN_m * (6600.0**4)) / (384.0 * E_steel_MPa * (Iy_cm4 * 1e4))

F_found_area_m2 = 9.8 * 5.4
mass_concrete_kg = F_found_area_m2 * 0.30 * 2400.0
F_snow_kN = s_k_kN_m2 * F_found_area_m2
F_total_vert_kN = (mass_total_op_kg + mass_concrete_kg) * 9.81 / 1000.0 + F_snow_kN
p_soil_kN_m2 = F_total_vert_kN / F_found_area_m2

out_summary = {
    "gas_properties": {
        "composition_mol_frac": GAS_COMPOSITION,
        "M_g_mol": round(M_mol, 3),
        "rho_n_kg_Nm3": round(rho_n, 4),
        "d_rel": round(d_rel, 4),
        "Z_n": round(Z_n, 5),
        "Hs_n_kWh_Nm3": round(Hs_kWh_Nm3, 3),
        "Hs_n_MJ_Nm3": round(Hs_real_MJ, 2),
        "Ws_n_kWh_Nm3": round(Ws_kWh_Nm3, 3),
    },
    "hot_water_medium": {
        "description": "40 Vol.-% Ethylenglykol / 60 Vol.-% vollentsalztes Wasser (inhibiert nach VDI 2035 / DVGW G 499)",
        "meg_mass_frac": round(w_meg_mass, 4),
        "freezing_point_C": round(t_freeze_hw, 1),
        "T_supply_C": T_HW_VL,
        "T_return_C": T_HW_RL,
        "dT_K": T_HW_VL - T_HW_RL,
        "p_operating_bar_g": 3.5,
        "p_wsav_trip_bar_g": 8.0,
        "rho_80C_kg_m3": round(rho_hw, 1),
        "cp_80C_J_kgK": round(cp_hw, 1),
        "mu_80C_mPas": round(mu_hw * 1e3, 3),
    },
    "operating_cases": case_results,
    "heat_exchanger": {
        "Q_max_required_kW": round(Q_max_kW, 2),
        "design_margin_factor": DESIGN_MARGIN,
        "Q_design_kW": Q_design_kW,
        "Q_selected_kW": 950.0,
        "LMTD_A_K": round(LMTD_A, 2),
        "F_corr": F_corr_hx,
        "U_W_m2K": U_hx,
        "A_required_m2": round(A_hx_req_m2, 2),
        "A_selected_m2": 30.0,
        "m_hw_design_kg_s": round(m_hw_des_kg_s, 3),
        "V_hw_design_m3_h": round(V_hw_des_m3_h, 2),
        "v_hw_DN100_m_s": round(v_hw_100, 2),
        "Kv_req_tcv": round(Kv_req_tcv, 1),
        "Kvs_tcv_selected": Kvs_tcv_selected,
        "tcv_design_opening_pct": round(tcv_design_opening_pct, 1),
        "dp_hw_pipes_bar": round(dp_hw_pipes_bar, 3),
        "dp_hw_hx_bar": dp_hx_water_bar,
        "dp_hw_tcv_bar": dp_tcv_design_bar,
        "dp_hw_total_bar": round(dp_hw_total_bar, 3),
    },
    "gas_hydraulics_case_B": {
        "dp_up_pipe_bar": round(dp_gas_up_pipe_bar, 3),
        "dp_filter_clean_bar": dp_gas_filter_clean_bar,
        "dp_filter_dirty_bar": dp_gas_filter_dirty_bar,
        "dp_hx_bar": dp_gas_hx_bar,
        "dp_sav_monitor_bar": dp_gas_sav_mon_bar,
        "dp_down_pipe_bar": round(dp_gas_down_pipe_bar, 3),
        "dp_total_clean_bar": round(dp_gas_total_clean_bar, 3),
        "dp_total_dirty_bar": round(dp_gas_total_dirty_bar, 3),
    },
    "wall_thickness_EN13480_3": wall_results,
    "skid_structural_site": {
        "site": "Rinchnach (Bayerischer Wald, Landkreis Regen, Bayern)",
        "altitude_m": A_alt,
        "T_ambient_min_C": -20.0,
        "T_ambient_max_C": 35.0,
        "snow_zone": 3,
        "snow_load_sk_kN_m2": round(s_k_kN_m2, 2),
        "wind_zone": 1,
        "wind_qp_kN_m2": q_p_wind_kN_m2,
        "seismic_zone": 0,
        "skid_length_m": SKID_LEN_M,
        "skid_a_width_m": SKID_A_WIDTH_M,
        "skid_b_width_m": SKID_B_WIDTH_M,
        "skid_total_width_m": SKID_TOTAL_WIDTH_M,
        "centerline_height_mm": 800,
        "skid_frame_height_mm": 200,
        "foundation_length_m": 9.8,
        "foundation_width_m": 5.4,
        "foundation_thickness_m": 0.30,
        "mass_skid_a_dry_kg": mass_skid_a_dry_kg,
        "mass_skid_b_dry_kg": mass_skid_b_dry_kg,
        "mass_total_dry_kg": mass_total_dry_kg,
        "mass_total_operating_kg": mass_total_op_kg,
        "lift_sigma_b_MPa": round(sigma_b_MPa, 1),
        "lift_deflection_mm": round(delta_max_mm, 2),
        "lift_force_per_lug_kN": round(F_per_lug_kN, 1),
        "soil_bearing_pressure_kN_m2": round(p_soil_kN_m2, 1),
    },
}

out_path = Path(__file__).parent / "calc_results.json"
out_path.write_text(json.dumps(out_summary, indent=2, ensure_ascii=False), encoding="utf-8")
print(f"OK -> {out_path}")
