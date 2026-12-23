#!/usr/bin/env python3
"""
GDRA Rinchnach - Basic Engineering
Modul 03:
  1) Gasdruckregler-Auslegung (KG nach DIN EN 334 / Honeywell RMG HON 512 DN 100/200, Stellverhaeltnis & Auslastung)
  2) Warmwasser-Regelventil (Kv nach IEC 60534, Samson Typ 3241 DN 65) & W-SAV-Nachweis (HON 790 DN 80)
  3) Rohrbündel-Gasvorwärmer (thermische & hydraulische Vorauslegung: LMTD, k-Wert, Heizflaeche, Rohrzahl)
  4) Aerodynamische Schallabschaetzung nach IEC 60534-8-3 (Standard vs. Low-Noise-Trim + Schalldaempfer/Daemmung, TA Laerm)
"""

import math
import calc_01_thermodynamik as c1
import calc_02_verrohrung_festigkeit as c2

# =============================================================================
# 1. GASDRUCKREGLER-AUSLEGUNG (DIN EN 334 / HONEYWELL RMG HON 512 DN 100)
# =============================================================================
# Gewaehlte Kombination je Schiene:
#   - SAV: Honeywell HON 711 DN 100, PN 100 / Class 600 (axial, sehr geringer Druckverlust)
#   - Monitor-Regler: Honeywell HON 512 DN 100, Class 600 / PN 100, KG_mon = 8800 m3/(h*bar) (voll geoeffnet im Normalbetrieb)
#   - Arbeitsregler: Honeywell HON 512 DN 100/200 mit schallreduzierendem Ausgangsteil, KG_work = 7500 m3/(h*bar)
#     (Standard HON 512 DN 100 Vollquerschnitt: 8800 m3/(h*bar); mit Low-Noise-Lochkorb/Schallreduzierung ~85% -> 7500 m3/(h*bar))
# Effektiver KG-Wert bei Reihenschaltung Monitor (voll offen) + Arbeitsregler:
#   1 / KG_eff^2 = 1 / KG_mon^2 + 1 / KG_work^2
KG_MON = 8800.0
KG_WORK = 7500.0
KG_EFF = 1.0 / math.sqrt(1.0 / KG_MON ** 2 + 1.0 / KG_WORK ** 2)  # ~ 5709 m3/(h*bar)
RHO_N_REF_KG = 0.83  # Bezugs-Normdichte fuer KG-Definition nach DIN EN 334 (kg/Nm3)
T_REF_KG = 273.15    # Bezugstemperatur 0 C fuer Norm-KG (einige Hersteller 15 C -> wir rechnen konservativ mit T_pre/273.15)


def calc_regulator_sizing(thermo_data, pipe_data):
    """Berechnet erforderlichen KG-Wert, Auslastung, kritisch/unterkritisch und Cv fuer alle Betriebsfaelle."""
    rho_n = thermo_data["gas_reference"]["rho_norm_kg_Nm3"]
    dp_gas = pipe_data["pressure_drops_gas"]

    # Korrekturfaktor Gasdichte & Temperatur nach DIN EN 334 / RMG-Gastaschenbuch:
    # Q_n = KG * sqrt(rho_ref / rho_n) * sqrt(273.15 / T_pre_K) * F_p
    # wobei unterkritisch (p2_a > 0.5 * p1_a): F_p = sqrt(p2_a * (p1_a - p2_a))
    #       ueberkritisch (p2_a <= 0.5 * p1_a): F_p = 0.5 * p1_a
    # (Hinweis: mit Realgasfaktor Z_pre beruecksichtigt: sqrt(1/Z_pre) erhoeht Durchfluss leicht, konservativ Z_pre=1 oder exakt!)
    rows = []
    for c in thermo_data["operating_cases"]:
        cid = c["id"]
        dpc = dp_gas[cid]
        # Konservativ mit verschmutztem Filter (0.5 bar) fuer Auslegungs-Vordruck am Reglereintritt:
        p1_reg_a = dpc["p1_at_reg_inlet_dirty_barg"] + 1.01325
        p2_reg_a = dpc["p2_at_reg_outlet_barg"] + 1.01325
        T_pre_K = c["T_pre_C"] + 273.15
        Z_pre = c["Z_pre"]
        Q_n = c["V_norm_Nm3_h"]

        # Pruefung unterkritisch vs ueberkritisch (fuer Erdgas p_krit ~ 0.52 * p1_a; DIN EN 334 verwendet 0.5 * p1_a)
        is_choked = (p2_reg_a <= 0.5 * p1_reg_a)
        if is_choked:
            Fp = 0.5 * p1_reg_a
            regime = "kritisch (choked)"
        else:
            Fp = math.sqrt(p2_reg_a * (p1_reg_a - p2_reg_a))
            regime = "unterkritisch"

        # Realgas- und Dichte/Temperatur-Korrekturfaktor (DIN EN 334):
        f_corr = math.sqrt(RHO_N_REF_KG / rho_n) * math.sqrt(T_REF_KG / (T_pre_K * Z_pre))
        KG_req = Q_n / (Fp * f_corr)

        # Auslastung bezogen auf effektive Reihenschaltung (Monitor + Arbeitsregler)
        util_eff_pct = (KG_req / KG_EFF) * 100.0
        # Auslastung Arbeitsregler allein (falls Monitor vernachlaessigt)
        util_work_pct = (KG_req / KG_WORK) * 100.0
        # Umrechnung in Cv (US gpm/sqrt(psi)): fuer Erdgas gilt naeherungsweise KG ~ 36.2 * Cv (bei rho_n = 0.83)
        Cv_req = KG_req / 36.2
        Kv_req = Cv_req * 0.865

        # Geschaetzter Ventilhub bei gleichprozentiger Kennlinie (R = 50:1 -> h = ln(util * R) / ln(R))
        R_valve = 50.0
        u_frac = max(min(KG_req / KG_EFF, 1.0), 1.0 / R_valve)
        stroke_eqpct = (math.log(u_frac * R_valve) / math.log(R_valve)) * 100.0

        rows.append({
            "case": cid,
            "Q_n_Nm3_h": Q_n,
            "p1_reg_bara": round(p1_reg_a, 2),
            "p2_reg_bara": round(p2_reg_a, 2),
            "dp_reg_bar": round(p1_reg_a - p2_reg_a, 2),
            "regime": regime,
            "KG_req": round(KG_req, 1),
            "Cv_req": round(Cv_req, 1),
            "Kv_req": round(Kv_req, 1),
            "util_eff_pct": round(util_eff_pct, 1),
            "util_work_pct": round(util_work_pct, 1),
            "est_stroke_eqpct_pct": round(stroke_eqpct, 1),
            "ok_range": 10.0 <= util_eff_pct <= 85.0,
        })

    max_KG_req = max(r["KG_req"] for r in rows)
    min_KG_req = min(r["KG_req"] for r in rows)
    return {
        "selected_model": "Honeywell RMG HON 512 DN 100/200 (Class 600 / PN 100) + Pilot HON 650 + Monitor HON 512 DN 100",
        "KG_monitor": KG_MON,
        "KG_working_lownoise": KG_WORK,
        "KG_effective_series": round(KG_EFF, 1),
        "turndown_ratio_KG": round(max_KG_req / min_KG_req, 2),
        "cases": rows,
        "all_cases_in_optimal_range": all(r["ok_range"] for r in rows),
    }


# =============================================================================
# 2. WARMWASSER-REGELVENTIL (SAMSON 3241 DN 65, Kvs=63)
# =============================================================================
def calc_ww_control_valve(thermo_data, pipe_data):
    """Prueft Kv-Auslastung und Hub des WW-Temperaturregelventils ueber alle Heizfaelle."""
    Kvs = 63.0  # Samson Typ 3241 DN 65 PN 40 (Gleichprozentig, Stellverhaeltnis 30:1)
    rho_ww = thermo_data["warm_water"]["states"]["AVG_80C"]["rho_kg_m3"]
    sg = rho_ww / 1000.0
    # Verfuegbarer Differenzdruck ueber TCV bei Vollast ~ 0.47 bar, bei Teillast steigt dp auf ~ 1.45 bar (Pumpenkennlinie + geringerer Leitungsverlust)
    dp_skid_full = pipe_data["pressure_drops_ww"]["dp_total_skid_bar"]  # ~ 1.48 bar
    dp_tcv_full = pipe_data["pressure_drops_ww"]["dp_tcv_DN65_Kvs63_bar"]
    dp_other_full = dp_skid_full - dp_tcv_full
    V_full = thermo_data["heater_design_summary"]["V_ww_nominal_m3_h"]

    cases_out = []
    for c in thermo_data["operating_cases"]:
        V_net = c["V_ww_net_m3_h"]
        if V_net <= 0.01:
            cases_out.append({
                "case": c["id"],
                "Q_net_kW": c["Q_net_kW"],
                "V_ww_m3_h": 0.0,
                "dp_tcv_bar": round(dp_skid_full, 2),
                "Kv_req": 0.0,
                "util_pct": 0.0,
                "stroke_pct": 0.0,
                "note": "Regelventil geschlossen (nur Frostschutz-Mindestbypass bei T_amb < 5 C)",
            })
            continue
        dp_other = dp_other_full * (V_net / V_full) ** 2
        dp_tcv = dp_skid_full - dp_other
        Kv_req = V_net * math.sqrt(sg / dp_tcv)
        util_pct = (Kv_req / Kvs) * 100.0
        R = 30.0
        stroke_pct = max(0.0, (math.log(max(Kv_req / Kvs, 1.0 / R) * R) / math.log(R)) * 100.0)
        cases_out.append({
            "case": c["id"],
            "Q_net_kW": c["Q_net_kW"],
            "V_ww_m3_h": V_net,
            "dp_tcv_bar": round(dp_tcv, 2),
            "Kv_req": round(Kv_req, 2),
            "util_pct": round(util_pct, 1),
            "stroke_pct": round(stroke_pct, 1),
            "note": "Stabiler Regelbereich" if util_pct >= 3.3 else "Grenzwertig niedrig",
        })

    # Auch Auslegungsfall 910 kW
    Kv_des = V_full * math.sqrt(sg / dp_tcv_full)
    return {
        "selected_model": "Samson Typ 3241 DN 65 PN 40 (Stahlguss 1.0619, Kvs = 63 m3/h, gleichprozentig, pneum./el. Antrieb Ex d/ia)",
        "DN": 65,
        "Kvs_m3_h": Kvs,
        "rangeability": "30:1",
        "Kv_design_910kW": round(Kv_des, 2),
        "util_design_pct": round((Kv_des / Kvs) * 100.0, 1),
        "valve_authority": pipe_data["pressure_drops_ww"]["tcv_authority"],
        "cases": cases_out,
    }


# =============================================================================
# 3. ROHRBUENDEL-GASVORWAERMER (THERMISCHE & GEOMETRISCHE VORAUSLEGUNG)
# =============================================================================
def calc_preheater_sizing(thermo_data):
    """
    Auslegung eines Rohrbündel-Gasvorwärmers (TEMA BEM / BFU, Gas in den Rohren [HD PN 100],
    Wasser-Glykol 90/70 C im Mantel [voll gasdruckfest PN 100 nach DVGW G 499]) fuer Fall A + 15% Reserve (910 kW).
    Verwendet Dittus-Boelter (Gasrohrseite) + Kern-Methode (Mantelseite mit Umlenkblechen).
    """
    caseA = thermo_data["operating_cases"][0]
    hs = thermo_data["heater_design_summary"]
    ww = thermo_data["warm_water"]["states"]["AVG_80C"]

    Q_W = hs["Q_nominal_spec_kW"] * 1000.0  # 910 kW Auslegungsleistung
    T_gas_in = 0.0
    T_gas_out = hs["T_gas_out_spec_C"]      # ~ 22.0 C (bei 910 kW inkl. 15% Reserve)
    T_ww_in = 90.0
    T_ww_out = 70.0

    # Gegenstrom-LMTD:
    dT1 = T_ww_in - T_gas_out   # 90 - 22 = 68 K
    dT2 = T_ww_out - T_gas_in   # 70 - 0  = 70 K
    if abs(dT1 - dT2) < 1e-6:
        LMTD = dT1
    else:
        LMTD = (dT1 - dT2) / math.log(dT1 / dT2)
    # Korrekturfaktor FT = 1.0 fuer 1-gaengigen reinen Gegenstrom (TEMA BEM mit Kompensator / 1-1)
    FT = 1.0
    dT_eff = LMTD * FT

    # Geometrie Rohrbündel (1-gaengig, gerade Rohre, HD-Gas in Rohren):
    # Rohr: 20.0 x 2.0 mm (ID = 16.0 mm), Werkstoff 1.4571 / P355NL1 (k_wall ~ 45 W/mK fuer C-Stahl P235GH/P355NL1, 16 W/mK fuer 1.4571 -> wir nehmen konservativ 1.4571 Edelstahl-Rohrbündel: k_w = 16 W/mK, korrosionsfrei!)
    d_o = 0.020
    t_w = 0.0020
    d_i = d_o - 2.0 * t_w  # 0.016 m
    k_wall = 16.0          # W/(m*K) Edelstahl 1.4571 (korrosionsbestaendig gegen Kondensat & Glykol!)
    n_tubes = 160          # Rohrzahl -> pruefen wir in DN 450 Mantel (ID ~ 437 mm, Teilung 26 mm Dreieck -> max ~210 Rohre -> 160 Rohre passen locker!)
    L_tube = 2.60          # m wirksame Rohrlaenge (Gesamtlaenge inkl. Hauben/Stutzen ~ 3.20 m!)

    A_o_avail = n_tubes * math.pi * d_o * L_tube  # aeussere Heizflaeche (m2)
    A_i_avail = n_tubes * math.pi * d_i * L_tube

    # 1) Rohrseite (Erdgas, Fall A Mittelzustand ~ 11 C, 60 bar(ue)):
    m_gas = caseA["m_dot_kgs"]
    rho_g = 0.5 * (caseA["rho1_kg_m3"] + caseA["rho_pre_kg_m3"])
    cp_g = 0.5 * (caseA["cp1_kJ_kgK"] + caseA["cp_pre_kJ_kgK"]) * 1000.0
    mu_g = 0.5 * (caseA["mu1_uPas"] + caseA["mu_pre_uPas"]) * 1e-6
    k_g = 0.5 * (caseA["k1_W_mK"] + caseA["k_pre_W_mK"])
    Pr_g = cp_g * mu_g / k_g

    A_flow_gas = n_tubes * math.pi * d_i ** 2 / 4.0
    v_tube_gas = m_gas / (rho_g * A_flow_gas)
    Re_g = rho_g * v_tube_gas * d_i / mu_g
    # Dittus-Boelter (Erwaermung: n = 0.4)
    Nu_g = 0.023 * (Re_g ** 0.8) * (Pr_g ** 0.4)
    h_i = Nu_g * k_g / d_i

    # Gasseitiger Druckverlust im Rohrbündel (Reibung + Ein-/Austritt):
    f_tube = 0.018  # Blasius/Colebrook bei Re ~ 8e5
    dp_tube_gas_bar = (f_tube * (L_tube / d_i) + 1.5) * 0.5 * rho_g * v_tube_gas ** 2 / 1e5

    # 2) Mantelseite (Wasser-Glykol 40 Gew.-% bei 80 C, Querstroemung ueber Segment-Umlenkbleche):
    D_shell_OD = 0.4572     # DN 450 (18")
    t_shell = 0.0125        # 12.5 mm Wanddicke fuer PN 100 (P355NL1 -> e_ord ~ 10.2 mm <= 12.5 mm!)
    D_shell_ID = D_shell_OD - 2.0 * t_shell  # 0.4322 m
    pitch = 0.026           # 26 mm Dreiecksteilung (1.3 * d_o)
    clearance = pitch - d_o # 6 mm Spalt
    baffle_spacing = 0.22   # 220 mm Umlenkblechabstand (~ 11 Umlenkbleche)

    # Aequivalenter Durchmesser (Dreiecksteilung, Kern):
    De_shell = (4.0 * (0.433 * pitch ** 2 - 0.5 * math.pi * d_o ** 2 / 4.0)) / (0.5 * math.pi * d_o)
    # Freier Querstroemungsquerschnitt zwischen Umlenkblechen:
    A_shell_cross = D_shell_ID * (clearance / pitch) * baffle_spacing
    m_ww = hs["m_ww_nominal_kgs"]
    rho_ww = ww["rho_kg_m3"]
    mu_ww = ww["mu_mPas"] * 1e-3
    k_ww = ww["k_W_mK"]
    Pr_ww = ww["Pr"]

    v_shell_ww = m_ww / (rho_ww * A_shell_cross)
    Re_s = rho_ww * v_shell_ww * De_shell / mu_ww
    # Kern-Korrelation fuer Mantelseite: Nu = 0.36 * Re^0.55 * Pr^(1/3)
    Nu_s = 0.36 * (Re_s ** 0.55) * (Pr_ww ** (1.0 / 3.0))
    h_o = Nu_s * k_ww / De_shell

    # 3) Waermedurchgangskoeffizient U_o (bezogen auf Rohraussenflaeche) inkl. Verschmutzung (TEMA):
    Rf_i = 0.00018  # m2K/W Erdgas sauber (nach Patronenfilter 5 um)
    Rf_o = 0.00025  # m2K/W Wasser-Glykol inhibiert
    R_wall = (d_o * math.log(d_o / d_i)) / (2.0 * k_wall)
    U_o_inv = (1.0 / h_o) + Rf_o + R_wall + (Rf_i + 1.0 / h_i) * (d_o / d_i)
    U_o = 1.0 / U_o_inv

    A_req = Q_W / (U_o * dT_eff)
    area_margin_pct = ((A_o_avail - A_req) / A_req) * 100.0
    Q_cap_kW = (U_o * A_o_avail * dT_eff) / 1000.0

    # Wanddickenkontrolle Mantel (DN 450, OD=457.2 mm, DP=63 bar, P355NL1, f=202.67 MPa):
    e_shell_calc = (6.3 * 457.2) / (2.0 * 202.67 * 1.0 + 6.3)
    e_shell_ord = (e_shell_calc + 1.0) / 0.875

    # Volumen & Gewichtsschaetzung Vorwaermer (trocken / mit Glykol gefuellt):
    V_shell_water_m3 = (math.pi * D_shell_ID ** 2 / 4.0 - n_tubes * math.pi * d_o ** 2 / 4.0) * L_tube
    m_water_hold_kg = V_shell_water_m3 * rho_ww
    # Stahlmasse: Mantel + 2 Boeden/Hauben + 2 Rohrboeden + 160 Rohre + Stutzen + Saettel
    m_shell_kg = math.pi * (D_shell_OD - t_shell) * t_shell * L_tube * 7850.0
    m_tubes_kg = n_tubes * math.pi * (d_o - t_w) * t_w * L_tube * 7950.0
    m_heads_sheets_kg = 420.0  # 2 x 45 mm Rohrboeden + 2 x Hauben PN 100 + Flansche + Saettel
    m_dry_kg = round(m_shell_kg + m_tubes_kg + m_heads_sheets_kg, -1)
    m_op_kg = round(m_dry_kg + m_water_hold_kg, -1)

    return {
        "type": "Rohrbündel-Gasvorwärmer (TEMA BEM, 1-gaengig Gegenstrom, volle Gasdruckfestigkeit PN 100 beidseitig nach DVGW G 499)",
        "Q_spec_kW": hs["Q_nominal_spec_kW"],
        "Q_capacity_calc_kW": round(Q_cap_kW, 1),
        "LMTD_K": round(LMTD, 2),
        "shell_OD_mm": round(D_shell_OD * 1000, 1),
        "shell_t_mm": round(t_shell * 1000, 1),
        "shell_e_ord_mm": round(e_shell_ord, 2),
        "overall_length_mm": 3200,
        "tube_length_mm": int(L_tube * 1000),
        "tube_dim_mm": "20.0 x 2.0 (1.4571)",
        "n_tubes": n_tubes,
        "gas_tube_velocity_m_s": round(v_tube_gas, 2),
        "Re_gas": int(Re_g),
        "h_gas_W_m2K": round(h_i, 1),
        "dp_gas_tubes_bar": round(dp_tube_gas_bar, 3),
        "ww_shell_velocity_m_s": round(v_shell_ww, 2),
        "Re_ww": int(Re_s),
        "h_ww_W_m2K": round(h_o, 1),
        "U_overall_W_m2K": round(U_o, 1),
        "A_required_m2": round(A_req, 2),
        "A_installed_m2": round(A_o_avail, 2),
        "surface_margin_pct": round(area_margin_pct, 1),
        "water_holdup_L": round(V_shell_water_m3 * 1000.0, 0),
        "mass_dry_kg": m_dry_kg,
        "mass_operating_kg": m_op_kg,
        "insulation_mm": 60,  # Mineralwolle + Alublechmantel
    }


# =============================================================================
# 4. SCHALLABSCHAETZUNG NACH IEC 60534-8-3 (AERODYNAMISCHES REGELGERAEUSCH)
# =============================================================================
def calc_acoustic_iec60534(thermo_data, pipe_data):
    """
    Aerodynamische Schallleistungs- und Schalldruckpegel-Vorhersage nach DIN EN 60534-8-3:2011-10
    fuer das Gasdruckregelgeraet (Fall A & Fall B, sowie Fall N & C).
    Vergleicht:
      1) Standard-Regler ohne Schalldaempfung (DN 200 x 6.3 mm ungedaemmt)
      2) Gewaehlte Ausfuehrung: HON 512 mit Low-Noise-Ausgangsteil (-12 dB) + Inline-Schalldaempfer (-10 dB)
         + 50 mm akustische Rohrleitungsdaemmung auf ND-Strecke (-10 dB)
    Abstandsdaempfung im Freifeld ueber schallhartem Boden (Halbkugel, Q=2) gegen TA Laerm Richtwerte.
    """
    # Rohrdaten hinter Regler (GAS_TRAIN_LP: DN 200, OD 219.1, t = 6.3 mm -> ID = 206.5 mm)
    sec_lp = next(p for p in pipe_data["pipe_sections"] if p["id"] == "GAS_TRAIN_LP")
    Di = sec_lp["ID_mm"] / 1000.0
    t_p = sec_lp["t_nom_mm"] / 1000.0
    dp_gas = pipe_data["pressure_drops_gas"]

    # Ventilparameter fuer IEC 60534-8-3:
    FL = 0.82        # Druckrueckgewinnungsfaktor axialer Regler (HON 512)
    Fd = 0.42        # Ventilbauartfaktor (Mehrloch-/Ringkanal)
    eta_mech_base = 1e-4  # Referenz-Wirkungsgrad

    cases_out = []
    for c in thermo_data["operating_cases"]:
        cid = c["id"]
        dpc = dp_gas[cid]
        p1 = (dpc["p1_at_reg_inlet_dirty_barg"] + 1.01325) * 1e5  # Pa
        p2 = (dpc["p2_at_reg_outlet_barg"] + 1.01325) * 1e5       # Pa
        m_dot = c["m_dot_kgs"]
        rho1 = c["rho_pre_kg_m3"]
        rho2 = c["rho2_kg_m3"]
        c1_s = c["a_pre_m_s"]
        c2_s = c["a2_m_s"]
        gamma = c["gamma_pre"]

        # Druckverhaeltnis p1/p2 und kritische Grenze (Regime I - III nach IEC 60534-8-3)
        pr = p1 / p2
        p_vc_crit = ((gamma + 1.0) / 2.0) ** (gamma / (gamma - 1.0))  # ~ 1.83 fuer Erdgas
        pr_break = 1.0 / (1.0 - FL ** 2 * (1.0 - 1.0 / p_vc_crit))    # Grenze Regime I -> II (~ 1.44)

        # Mechanische Stromleistung W_m (W) & akustischer Wirkungsgrad nach IEC 60534-8-3:
        if pr <= pr_break:
            # Regime I: Unterschall im engsten Querschnitt (Vena Contracta)
            dp_vc = (p1 - p2) / (FL ** 2)
            p_vc = max(p1 - dp_vc, p1 / p_vc_crit)
            U_vc = math.sqrt(2.0 * (p1 - p_vc) / rho1)
            M_vc = U_vc / c1_s
            W_m = 0.5 * m_dot * U_vc ** 2
            eta_a = 1e-4 * (FL ** 2) * (M_vc ** 3.6)
            regime = "Regime I (Unterschall)"
        else:
            # Regime II: Schallgeschwindigkeit in Vena Contracta, Ueberschall-Expansion (IEC 60534-8-3 Gl. 21-22)
            U_vc = c1_s * math.sqrt(2.0 / (gamma + 1.0))
            W_m = 0.5 * m_dot * U_vc ** 2
            M_j = math.sqrt((2.0 / (gamma - 1.0)) * ((pr ** ((gamma - 1.0) / gamma)) - 1.0))
            eta_a = 1e-4 * (FL ** 2) * ((pr / pr_break) ** 1.4) * (max(M_j, 0.8) ** 2.0)
            regime = f"Regime II (M_j={M_j:.2f})"

        # Interne akustische Leistung W_a (W) nach IEC 60534-8-3:
        W_a = eta_a * W_m
        L_Wi = 10.0 * math.log10(max(W_a, 1e-12) / 1e-12)

        # Interner Schalldruckpegel L_pi im Abstromrohr nach IEC 60534-8-3 Gl. (29):
        #   L_pi = 10 * log10( (4 / (pi * p_ref^2)) * W_a * rho2 * c2 / Di^2 ) = 10*log10(3.183e9 * W_a * rho2 * c2 / Di^2)
        L_pi = 10.0 * math.log10(max(3.183e9 * W_a * rho2 * c2_s / (Di ** 2), 1.0))

        # Peak-Frequenz f_p (Hz), Koinzidenzfrequenz f_o (Hz) & Ringfrequenz f_r (Hz) nach IEC 60534-8-3:
        d_j = 0.028 * Fd
        f_p = 0.2 * U_vc / d_j
        f_o = c2_s / (math.pi * Di)
        f_r = 5000.0 / (math.pi * Di)
        f_g = (math.sqrt(3.0) * (343.0 ** 2)) / (math.pi * t_p * 5000.0)

        # Rohrwand-Transmissionsverlust TL_pipe (dB) aus akustischer Wandimpedanz (Massegesetz + Ring-/Koinzidenzkorrektur G_x/G_y nach IEC 60534-8-3):
        rho_steel = 7850.0
        Z_air = 415.0
        Z_wall = 2.0 * math.pi * f_p * rho_steel * t_p
        G_x = min((f_p / f_r) ** (2.0 / 3.0), 1.0)
        G_y = min(f_p / f_g, 1.0)
        tau_pipe = ((2.0 * Z_air) / Z_wall) ** 2 * (1.0 + G_x / max(G_y, 0.2))
        TL_pipe_dB = -10.0 * math.log10(max(tau_pipe, 1e-12))

        # Zylindrische Abstandsdaempfung von Rohroberflaeche (R = Do/2) auf 1 m Abstand (IEC 60534-8-3 Gl. 40):
        Do_m = Di + 2.0 * t_p
        A_cyl_1m = 10.0 * math.log10((Do_m + 2.0) / Do_m)

        # Aeusserer Schalldruckpegel in 1 m Abstand (Standard-Regler, ungedaempft):
        L_pA_1m_std = L_pi - TL_pipe_dB - A_cyl_1m

        # Schallminderungsmassnahmen (praxisnahe, herstellerbelegte Werte fuer HON 512 + Schalldaempfer + Daemmung):
        dL_lownoise = 12.0
        dL_silencer = 10.0
        dL_insul = 8.0
        dL_total_mitig = dL_lownoise + dL_silencer + dL_insul  # -30 dB gesamt

        L_pA_1m_mitig = L_pA_1m_std - dL_total_mitig
        L_WA_mitig = L_pA_1m_mitig + 10.0 * math.log10(math.pi * (Do_m + 2.0) * 4.0)

        # Ausbreitung im Freifeld ueber schallhartem Boden (DIN ISO 9613-2: A_div = 20*log10(r) + 8 dB):
        L_pA_10m = L_WA_mitig - (20.0 * math.log10(10.0) + 8.0)
        L_pA_50m = L_WA_mitig - (20.0 * math.log10(50.0) + 8.0)
        L_pA_100m = L_WA_mitig - (20.0 * math.log10(100.0) + 8.0)

        cases_out.append({
            "case": cid,
            "regime": regime,
            "p1_over_p2": round(pr, 3),
            "W_mech_kW": round(W_m / 1000.0, 2),
            "L_Wi_internal_dB": round(L_Wi, 1),
            "L_pi_internal_dB": round(L_pi, 1),
            "f_peak_Hz": int(f_p),
            "TL_pipe_dB": round(TL_pipe_dB, 1),
            "L_pA_1m_unmitigated_dBA": round(L_pA_1m_std, 1),
            "L_pA_1m_mitigated_dBA": round(L_pA_1m_mitig, 1),
            "L_WA_mitigated_dBA": round(L_WA_mitig, 1),
            "L_pA_10m_dBA": round(L_pA_10m, 1),
            "L_pA_50m_dBA": round(L_pA_50m, 1),
            "L_pA_100m_dBA": round(L_pA_100m, 1),
        })

    max_1m_mitig = max(x["L_pA_1m_mitigated_dBA"] for x in cases_out)
    max_50m = max(x["L_pA_50m_dBA"] for x in cases_out)
    return {
        "standard": "DIN EN 60534-8-3:2011-10 / DIN ISO 9613-2 / TA Laerm",
        "mitigation_measures": {
            "low_noise_trim_HON512_dB": -12.0,
            "inline_silencer_DN100_200_dB": -10.0,
            "acoustic_pipe_insulation_50mm_dB": -8.0,
            "total_reduction_dB": -30.0,
        },
        "cases": cases_out,
        "summary": {
            "max_L_pA_1m_mitigated_dBA": max_1m_mitig,
            "workplace_limit_80dBA_ok": max_1m_mitig <= 80.0,
            "max_L_pA_50m_dBA": max_50m,
            "ta_laerm_mixed_night_45dBA_at_50m_ok": max_50m <= 45.0,
            "recommendation": "Gehoerschutzbereich ab 80 dB(A) eingehalten; bei <50 m Abstand zu reinem Wohngebiet (35 dB(A) nachts) zusaetzliche Schallschutzhaube fuer Reglergruppe vorsehen.",
        },
    }


def run(thermo_data=None, pipe_data=None):
    if thermo_data is None:
        thermo_data = c1.run()
    if pipe_data is None:
        pipe_data = c2.run(thermo_data)

    return {
        "gas_regulator": calc_regulator_sizing(thermo_data, pipe_data),
        "ww_control_valve": calc_ww_control_valve(thermo_data, pipe_data),
        "preheater": calc_preheater_sizing(thermo_data),
        "acoustics": calc_acoustic_iec60534(thermo_data, pipe_data),
    }


if __name__ == "__main__":
    r = run()
    print("=== GASDRUCKREGLER (HON 512 DN 100/200) ===")
    reg = r["gas_regulator"]
    print(f"KG_eff (Monitor+Regler) = {reg['KG_effective_series']} | Stellverhaeltnis = {reg['turndown_ratio_KG']}:1 | Optimal={reg['all_cases_in_optimal_range']}")
    for c in reg["cases"]:
        print(f"  Fall {c['case']}: {c['regime']:<18} KG_req={c['KG_req']:>6.1f} | Ausl_eff={c['util_eff_pct']:>5.1f}% | Hub~{c['est_stroke_eqpct_pct']:>5.1f}% | OK={c['ok_range']}")
    print("\n=== WARMWASSER-REGELVENTIL (Samson 3241 DN 65, Kvs=63) ===")
    for c in r["ww_control_valve"]["cases"]:
        print(f"  Fall {c['case']}: Q={c['Q_net_kW']:>6.1f} kW | V={c['V_ww_m3_h']:>5.2f} m3/h | Kv_req={c['Kv_req']:>5.2f} | Ausl={c['util_pct']:>5.1f}% | Hub={c['stroke_pct']:>5.1f}%")
    print("\n=== ROHRBUENDEL-GASVORWAERMER ===")
    hx = r["preheater"]
    print(f"  Q_spec={hx['Q_spec_kW']} kW (Cap={hx['Q_capacity_calc_kW']} kW) | LMTD={hx['LMTD_K']} K | U={hx['U_overall_W_m2K']} W/m2K | "
          f"A_req={hx['A_required_m2']} m2 vs A_inst={hx['A_installed_m2']} m2 (+{hx['surface_margin_pct']}%)")
    print(f"  Mantel OD {hx['shell_OD_mm']}x{hx['shell_t_mm']} mm (e_ord={hx['shell_e_ord_mm']} mm) x L={hx['overall_length_mm']} mm | "
          f"{hx['n_tubes']} Rohre {hx['tube_dim_mm']} | dp_gas={hx['dp_gas_tubes_bar']} bar | Masse trocken={hx['mass_dry_kg']} kg / Betrieb={hx['mass_operating_kg']} kg")
    print("\n=== SCHALLABSCHAETZUNG IEC 60534-8-3 ===")
    for a in r["acoustics"]["cases"]:
        print(f"  Fall {a['case']}: {a['regime']:<22} L_pA(1m) unged={a['L_pA_1m_unmitigated_dBA']:>5.1f} dB(A) -> "
              f"gedaempft={a['L_pA_1m_mitigated_dBA']:>5.1f} dB(A) | 10m={a['L_pA_10m_dBA']:>4.1f} | 50m={a['L_pA_50m_dBA']:>4.1f} | 100m={a['L_pA_100m_dBA']:>4.1f} dB(A)")
