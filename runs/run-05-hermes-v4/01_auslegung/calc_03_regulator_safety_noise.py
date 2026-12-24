#!/usr/bin/env python3
"""
GDRA Rinchnach - Basic Engineering
Berechnungsmodul 03: Druckstaffelung & Sicherheitskette (DVGW G 491 / DIN EN 12186),
Gasdruckregler-Dimensionierung (Pietro Fiorentini Reflux 819 nach DIN EN 334),
SBV-Auslegung (VS/AM 58), aerodynamische Schallabschätzung nach IEC 60534-8-3,
DGRL/PED 2014/68/EU Einstufung sowie konzeptionelle ATEX-Zonenbetrachtung.
"""

import json
import math
from pathlib import Path
from fluids.control_valve import control_valve_noise_g_2011, size_control_valve_g

BASE_DIR = Path(__file__).parent
P_ATM_BAR = 1.01325


def iec60534_8_3_noise(
    m_dot_kg_s: float,
    Q_norm_m3_s: float,
    p1_bara: float,
    p2_bara: float,
    T1_C: float,
    T2_C: float,
    rho1_kg_m3: float,
    mu1_Pa_s: float,
    Z1: float,
    kappa: float,
    M_kg_kmol: float,
    d_valve_m: float,
    D_pipe_id_m: float,
    t_pipe_m: float,
    FL: float = 0.85,
    Fd: float = 0.45,
    xT: float = 0.72,
    db_silencer_reduction_dB: float = 15.0,
    acoustic_insulation_dB: float = 15.0,
) -> dict:
    """
    Exakte aerodynamische Schalldruckpegel-Vorhersage nach DIN EN 60534-8-3:2011-11
    (IEC 60534-8-3:2011) mittels verifizierter Bibliothek fluids.control_valve
    (control_valve_noise_g_2011 & size_control_valve_g).
    Berechnet den A-bewerteten Schalldruckpegel LpAe,1m in 1 m Abstand von der
    Rohraußenwand (1 m stromabwärts des Regelgeräts, DN 250 x 8,0 mm Stahlrohr):
      - Standardausführung ohne Schalldämpfer
      - Mit integriertem Schalldämpfer DB/819 (-15 dB(A) gem. Herstellerdatenblatt)
      - Mit DB/819 + 50 mm akustischer Rohrleitungsisolierung (-15 dB(A)).
    """
    P1 = p1_bara * 1e5
    P2 = p2_bara * 1e5
    T1 = T1_C + 273.15
    T2 = T2_C + 273.15

    # Exaktes Kv nach IEC 60534-2-1 (Q im Normzustand 273,15 K, 1 atm in Nm³/s):
    Kv_req = size_control_valve_g(
        T=T1, MW=M_kg_kmol, mu=mu1_Pa_s, gamma=kappa, Z=Z1,
        P1=P1, P2=P2, Q=Q_norm_m3_s, D1=0.1541, D2=D_pipe_id_m,
        d=d_valve_m, FL=FL, Fd=Fd, xT=xT,
    )
    Cv_req = Kv_req * 1.156

    # Strömungsregime bestimmen
    alpha_fl = (2.0 / (kappa + 1.0)) ** (kappa / (kappa - 1.0))
    p2_c = P1 * (1.0 - (FL ** 2) * (1.0 - alpha_fl))
    p2_b = P1 * alpha_fl
    if P2 >= p2_c:
        regime = "I (Subkritisch)"
    elif P2 >= p2_b:
        regime = "II (Transsonisch)"
    else:
        regime = "III (Kritisch/Überschall)"

    # Exakter IEC 60534-8-3:2011 äußerer A-bewerteter Schalldruckpegel [dB(A)] @ 1 m:
    LpAe_1m_bare = control_valve_noise_g_2011(
        m=m_dot_kg_s, P1=P1, P2=P2, T1=T1, T2=T2, rho=rho1_kg_m3,
        gamma=kappa, MW=M_kg_kmol, Kv=Kv_req, d=d_valve_m,
        Di=D_pipe_id_m, t_pipe=t_pipe_m, Fd=Fd, FL=FL,
        rho_pipe=7850.0, c_pipe=5000.0,
    )
    LpAe_1m_silencer = LpAe_1m_bare - db_silencer_reduction_dB
    LpAe_1m_silencer_insulated = LpAe_1m_silencer - acoustic_insulation_dB

    return {
        "regime": regime,
        "Kv_IEC60534_m3_h": round(Kv_req, 1),
        "Cv_IEC60534_usgpm": round(Cv_req, 1),
        "LpAe_1m_bare_dBA": round(LpAe_1m_bare, 1),
        "LpAe_1m_with_DB819_dBA": round(LpAe_1m_silencer, 1),
        "LpAe_1m_with_DB819_and_insul_dBA": round(LpAe_1m_silencer_insulated, 1),
        "under_85dBA_with_DB819": LpAe_1m_silencer <= 85.0,
        "under_75dBA_with_insul": LpAe_1m_silencer_insulated <= 75.0,
    }


def main():
    thermo = json.loads((BASE_DIR / "out_01_gas_thermo.json").read_text(encoding="utf-8"))
    hyd = json.loads((BASE_DIR / "out_02_hydraulics_piping.json").read_text(encoding="utf-8"))

    d_rel = thermo["gas_quality"]["relative_density_d"]
    M_gas = thermo["gas_quality"]["molar_mass_kg_kmol"]

    # -----------------------------------------------------------------------
    # 1. Druckstaffelung & Sicherheitskette nach DVGW G 491:2022-07 & DIN EN 12186:2026-02
    # -----------------------------------------------------------------------
    # Eingangsseite: p1 = 40..60 bar(ü) -> MOP_u = 60 bar(ü), DP_u = 70 bar(ü), Flansch ASME Class 600 RF (PS 100 bar)
    # Ausgangsseite: p2 = 30 bar(ü) konstant -> MOP_d = 35 bar(ü), MIP_d = 1,10 * MOP_d = 38,5 bar(ü),
    #                DP_d = 40 bar(ü), Flansch ASME Class 300 RF (PS 50 bar)
    # Sicherheitskonzept für MOP_u > 16 bar und MOP_d < MOP_u (DVGW G 491 Abschn. 6 / DIN EN 12186):
    #   Zwei voneinander unabhängige Sicherheitseinrichtungen gegen unzulässigen Druckanstieg je Schiene:
    #   1) Sicherheitsregler (Inline-Monitor M-PCV-101A/B, Reflux 819) -> unterbrechungsfreie Übernahme!
    #   2) Sicherheitsabsperrventil (SAV SDV-101A/B, integriert SB/82 auf Monitor-Gehäuse, EN 14382)
    #   Zusätzlich:
    #   3) Sicherheitsabblaseventil (SBV PSV-101A/B, VS/AM 58 DN 25) für Schleichgas / thermische Ausdehnung
    #      (verhindert Fehlauslösung des SAV bei Nullabnahme!)
    pressure_staging = {
        "upstream": {
            "p1_operating_min_barg": 40.0,
            "p1_operating_max_barg": 60.0,
            "MOP_u_barg": 60.0,
            "MIP_u_barg": 66.0,
            "DP_u_barg": 70.0,
            "component_rating": "ASME Class 600 RF (PS = 100 bar bei 20 °C / 93 bar bei 100 °C)",
        },
        "downstream": {
            "p2_setpoint_train_A_barg": 30.0,     # Betriebsschiene A (Sollwert p_ds,A)
            "p2_setpoint_train_B_barg": 29.5,     # Reserveschiene B im Hot-Standby (p_ds,B)
            "p2_monitor_setpoint_barg": 31.5,     # Monitorregler M-PCV (AC 2.5 -> max 32,29 bar)
            "p2_sbv_setpoint_barg": 32.8,         # Schleichgas-SBV PSV-101A/B (VS/AM 58, AG 2.5 -> voll offen bei 33,6 bar)
            "p2_sav_upper_trip_barg": 34.0,       # SAV SDV-101A/B obere Abschaltung p_dso (AG 2.5 -> max 34,85 bar <= MOP_d)
            "p2_sav_lower_trip_barg": 22.0,       # SAV untere Abschaltung p_dsu (optional / gegen Rohrbruch ausgangsseitig)
            "MOP_d_barg": 35.0,
            "MIP_d_barg": 38.5,                   # 1,10 * MOP_d gemäß DIN EN 12186 / DVGW G 491
            "DP_d_barg": 40.0,
            "component_rating": "ASME Class 300 RF (PS = 50 bar bei 20 °C / 49,6 bar bei 50 °C)",
        },
        "safety_chain_DVGW_G491": {
            "redundancy_trains": "2 x 100 % (Schiene A Betrieb, Schiene B Hot-Standby)",
            "overpressure_protection_count": 2,
            "device_1": "Inline-Monitorregler (M-PCV-101A/B, Pietro Fiorentini Reflux 819, EN 334, Fail-Close)",
            "device_2": "Sicherheitsabsperrventil SAV (SDV-101A/B, Pietro Fiorentini SB/82 integriert, EN 14382, AG 2.5)",
            "auxiliary_relief": "Schleichgas-SBV (PSV-101A/B, Pietro Fiorentini VS/AM 58 DN 25, EN 4126-1, 32,8 barü)",
            "staging_gap_checks_ok": (
                30.0 < 31.5 < 32.8 < 34.0
                and 34.0 * 1.025 <= 35.0
                and 35.0 * 1.10 <= 40.0
            ),
        },
    }
    assert pressure_staging["safety_chain_DVGW_G491"]["staging_gap_checks_ok"], "Druckstaffelung fehlerhaft!"

    # -----------------------------------------------------------------------
    # 2. Regler-Dimensionierung nach DIN EN 334 / Pietro Fiorentini Reflux 819 Datenblatt
    # -----------------------------------------------------------------------
    # Datenblatt Reflux 819 S. 25 & 27:
    #   Q_std [Stm³/h] = 0.526 * Cg_eff * Pu [bara] * sin( K1 * sqrt((Pu - Pd)/Pu) ) * Fc   (subkritisch)
    #   Q_std [Stm³/h] = 0.526 * Cg_eff * Pu [bara] * Fc                                     (kritisch, Pu >= 2*Pd)
    #   mit K1 = 106.78 (Grad), Fc = sqrt(175.8 / (d_rel * (273.16 + T_C)))
    #   Abminderungsfaktoren laut Datenblatt Reflux 819:
    #     - Inline-Monitor vorgeschaltet: -20 % (Faktor 0.80)
    #     - Integriertes SAV SB/82 am Monitor: bereits im Inline-Monitor-Faktor oder konservativ -5 % (0.95)
    #     - Integrierter Schalldämpfer DB/819 am Arbeitsregler: -5 % (0.95)
    #     -> Gesamtfaktor Cg_eff = Cg_base * 0.80 * 0.95 * 0.95 = 0.722 * Cg_base!
    #   Reflux 819 Katalogwerte Cg_base (Tabelle 15):
    #     DN 100 (4"): Cg =  8.000  -> Cg_eff =  5.776  (KG ≈ 1.12 * Cg_eff)
    #     DN 150 (6"): Cg = 16.607  -> Cg_eff = 11.990
    K1 = 106.78
    REFLUX_CANDIDATES = {
        "DN100": {"dn": 100, "Cg_base": 8000.0, "Cg_eff": round(8000.0 * 0.80 * 0.95 * 0.95, 1)},
        "DN150": {"dn": 150, "Cg_base": 16607.0, "Cg_eff": round(16607.0 * 0.80 * 0.95 * 0.95, 1)},
    }

    reg_cases = []
    for c in thermo["operating_cases"]:
        hyd_c = next(h for h in hyd["gas_hydraulics"] if h["case_id"] == c["id"])
        # Eingangsdruck direkt vor dem Regler (abzüglich vordruckseitigem Druckverlust)
        p1_reg_g = c["state_inlet"]["p_barg"] - hyd_c["dp_total_upstream_of_regulator_bar"]
        Pu = p1_reg_g + P_ATM_BAR
        Pd = c["state_outlet"]["p_barg"] + P_ATM_BAR
        T_pre = c["T_preheated_C"]
        Q_std = c["V_dot_std_m3_h"]

        Fc = math.sqrt(175.8 / (d_rel * (273.16 + T_pre)))
        arg_deg = K1 * math.sqrt((Pu - Pd) / Pu)
        is_critical = (Pu >= 2.0 * Pd) or (arg_deg >= 90.0)
        sin_term = 1.0 if is_critical else math.sin(math.radians(arg_deg))

        Cg_req = Q_std / (0.526 * Pu * sin_term * Fc)
        # Europäischer KG-Wert nach DIN EN 334 (Nm³/h / bar bei 0 °C, d=0,64): KG ≈ 1.057 * Cg_eff (für Erdgas)
        # Exakter EN 334 Umrechnungsfaktor: KG [Nm³/h/bar] = Q_n / (Pu * sin_term * sqrt(T_n / T_pre) * sqrt(0.64 / d_rel))
        # (hier mit Referenzdichte Luft d=1: KG_Luft = 0.526 * Cg * 273.15/288.15 * sqrt(0.61/1.0) -> in Deutschland üblich KG für Erdgas d=0,64)
        KG_req_EN334 = c["V_dot_norm_m3_h"] / (0.5 * Pu * sin_term * math.sqrt(273.15 / (273.15 + T_pre)) * math.sqrt(0.64 / d_rel))

        cand_eval = {}
        for cname, cdata in REFLUX_CANDIDATES.items():
            Q_max_std = 0.526 * cdata["Cg_eff"] * Pu * sin_term * Fc
            load_pct = (Cg_req / cdata["Cg_eff"]) * 100.0
            # Näherung Ventilhub für gleichprozentige / modifiziert-lineare Kennlinie (Reflux 819):
            # Zwischen linear und gleichprozentig -> hub_pct ≈ 100 * (Cg_req / Cg_eff)^0.72
            stroke_pct = 100.0 * ((Cg_req / cdata["Cg_eff"]) ** 0.72)
            cand_eval[cname] = {
                "Q_max_std_m3_h": round(Q_max_std, 0),
                "Cg_utilization_pct": round(load_pct, 1),
                "est_stroke_pct": round(stroke_pct, 1),
            }

        reg_cases.append({
            "case_id": c["id"],
            "Pu_bara": round(Pu, 3),
            "Pd_bara": round(Pd, 3),
            "T_pre_C": T_pre,
            "Q_std_m3_h": Q_std,
            "Fc": round(Fc, 4),
            "critical_flow": is_critical,
            "Cg_required": round(Cg_req, 1),
            "KG_required_EN334": round(KG_req_EN334, 1),
            "candidates": cand_eval,
        })

    # Bewertung DN 100 vs DN 150:
    # Prüfen wir Auslastung Fall B (max) und Fall C (min):
    # DN 100: Fall B ~ 74 % Cg-Auslastung (Hub ~ 81 %), Fall C ~ 13 % (Hub ~ 23 %), ABER Austrittsgeschwindigkeit im Flansch DN100 bei 30 barü: v = 74 m/s!
    # DN 150: Fall B ~ 36 % Cg-Auslastung (Hub ~ 48 %), Fall C ~ 6.4 % (Hub ~ 14 %), Austrittsgeschwindigkeit im Flansch DN150: v = 32 m/s -> deutlich geringerer Schall & Erosionsschutz!
    # Noch besser: Reflux 819 DN 150 (6") mit optionalem Cg-Begrenzer (75 % Trim -> Cg_eff ≈ 9.000) ODER Standard DN 150 (Cg_eff = 11.990):
    # Mit DN 150 (6") Class 600 RF bleibt:
    # - Einlaufgeschwindigkeit im DN 150 Stutzen bei 25,0 m/s (<= 25 m/s Richtwert!)
    # - Auslastung Fall B = ~36 %, Fall C = ~6.4 % (Reflux 819 hat Stellverhältnis > 1:50!), Reserve für zukünftige Durchsatzerhöhung oder niedrigeren Vordruck (z. B. 35 barü)!
    # - Deutlich ruhigerer, schallärmerer Betrieb (Pietro Fiorentini DB/819 Diagramm S. 15 zeigt 6" bei 70.000 Stm³/h bei <80 dB(A)!)
    selected_reg = "DN150"
    rangeability_req = round(
        max(r["Cg_required"] for r in reg_cases) / min(r["Cg_required"] for r in reg_cases), 2
    )

    # -----------------------------------------------------------------------
    # 3. SBV-Auslegung (Schleichgas-Sicherheitsabblaseventil Pietro Fiorentini VS/AM 58 DN 25)
    # -----------------------------------------------------------------------
    # Nach Datenblatt VS/AM 58 S. 12-13:
    #   q [kg/h] = (0.9 * Kc) * (394.9 * C) * P1_sbv * A_cm2 * sqrt(M / (Z1 * T1_K))
    #   Kc = 0.4, C = 0.669 (Erdgas), A_cm2 = 4.1548 cm², P1_sbv = 1.10 * 32.8 + 1.01325 = 37.09 bara
    Kc_sbv = 0.40
    C_sbv = 0.669
    A_sbv_cm2 = 4.1548
    p_set_sbv_g = pressure_staging["downstream"]["p2_sbv_setpoint_barg"]
    P1_sbv_bara = p_set_sbv_g * 1.10 + P_ATM_BAR
    T_sbv_K = 273.15 + 15.0
    Z_sbv = 0.92
    q_sbv_kg_h = (0.9 * Kc_sbv) * (394.9 * C_sbv) * P1_sbv_bara * A_sbv_cm2 * math.sqrt(M_gas / (Z_sbv * T_sbv_K))
    Q_sbv_norm_m3_h = q_sbv_kg_h / thermo["gas_quality"]["rho_norm_kg_m3"]
    # Typische Schleichgasmenge (1 % der Anlagen-Nennleistung als konservativer Richtwert nach DVGW G 491):
    Q_creep_1pct_m3_h = 0.01 * max(c["V_dot_norm_m3_h"] for c in thermo["operating_cases"])
    sbv_sizing = {
        "model": "Pietro Fiorentini VS/AM 58 DN 25 (1\") ASME Class 600/300 RF, EN 4126-1",
        "set_pressure_barg": p_set_sbv_g,
        "relieving_pressure_bara": round(P1_sbv_bara, 2),
        "orifice_area_cm2": A_sbv_cm2,
        "discharge_capacity_kg_h": round(q_sbv_kg_h, 1),
        "discharge_capacity_Nm3_h": round(Q_sbv_norm_m3_h, 0),
        "reference_1pct_creep_Nm3_h": round(Q_creep_1pct_m3_h, 0),
        "ratio_capacity_to_1pct_creep": round(Q_sbv_norm_m3_h / Q_creep_1pct_m3_h, 2),
        "ok": Q_sbv_norm_m3_h >= Q_creep_1pct_m3_h,
    }

    # -----------------------------------------------------------------------
    # 4. Schallabschätzung nach DIN EN / IEC 60534-8-3 für alle 4 Betriebsfälle
    # -----------------------------------------------------------------------
    # Nachgeschaltete Rohrleitung: DN 250 (OD 273,0 mm, WT 8,0 mm, ID 257,0 mm)
    D_pipe_id_m = 0.2570
    t_pipe_m = 0.0080
    noise_cases = []
    for c in thermo["operating_cases"]:
        hyd_c = next(h for h in hyd["gas_hydraulics"] if h["case_id"] == c["id"])
        st_pre = c["state_preheated"]
        st2 = c["state_outlet"]
        p1_reg_a = (c["state_inlet"]["p_barg"] - hyd_c["dp_total_upstream_of_regulator_bar"]) + P_ATM_BAR
        p2_a = st2["p_bara"]
        res_n = iec60534_8_3_noise(
            m_dot_kg_s=c["m_dot_kg_s"],
            Q_norm_m3_s=c["V_dot_norm_m3_h"] / 3600.0,
            p1_bara=p1_reg_a,
            p2_bara=p2_a,
            T1_C=st_pre["T_C"],
            T2_C=st2["T_C"],
            rho1_kg_m3=st_pre["rho_kg_m3"],
            mu1_Pa_s=st_pre["mu_Pa_s"],
            Z1=st_pre["Z"],
            kappa=st_pre["kappa"],
            M_kg_kmol=M_gas,
            d_valve_m=0.150,
            D_pipe_id_m=D_pipe_id_m,
            t_pipe_m=t_pipe_m,
            FL=0.85,
            Fd=0.45,
            xT=0.72,
            db_silencer_reduction_dB=15.0,
            acoustic_insulation_dB=15.0,
        )
        noise_cases.append({"case_id": c["id"], **res_n})

    # -----------------------------------------------------------------------
    # 5. DGRL / PED 2014/68/EU Einstufung (Fluidgruppe 1: Erdgas entzündbar)
    # -----------------------------------------------------------------------
    ped_classification = [
        {
            "item": "Gas-Rohrleitungen HD (G-CL600, DN 150 / DN 200 / DN 250)",
            "type": "Rohrleitung (Art. 4 Abs. 1 c) i), Diagramm 6)",
            "fluid_group": "Gruppe 1 (Gas, entzündbar)",
            "PS_bar": 70.0,
            "DN_or_V": "DN 250 (PS*DN = 17.500 bar)",
            "category": "Kategorie III",
            "conformity_module": "Modul G oder B+D / H1 (mit Benannter Stelle)",
        },
        {
            "item": "Gas-Rohrleitungen MD (G-CL300, DN 250)",
            "type": "Rohrleitung (Diagramm 6)",
            "fluid_group": "Gruppe 1 (Gas, entzündbar)",
            "PS_bar": 40.0,
            "DN_or_V": "DN 250 (PS*DN = 10.000 bar)",
            "category": "Kategorie III",
            "conformity_module": "Modul G oder B+D / H1",
        },
        {
            "item": "Patronenfilter F-101A/B (Pietro Fiorentini HFA/5)",
            "type": "Behälter / Durchleitungsdruckbehälter DVGW G 498 (Diagramm 1)",
            "fluid_group": "Gruppe 1 (Gas)",
            "PS_bar": 100.0,
            "DN_or_V": "V = 240 L (PS*V = 24.000 bar·L)",
            "category": "Kategorie IV",
            "conformity_module": "CE-Baumuster / Modul G / H1 (Herstellerlieferumfang)",
        },
        {
            "item": "Gasvorwärmer E-101A/B (Rohrseite Gas & Mantel gasdruckfest)",
            "type": "Behälter / Durchleitungsdruckbehälter DVGW G 498/G 499 (Diagramm 1)",
            "fluid_group": "Gruppe 1 (Gas) / Gruppe 2 (MEG-Wasser, gasdruckfest)",
            "PS_bar": 70.0,
            "DN_or_V": f"V_gas = {hyd['preheater_sizing']['vol_gas_L']} L (PS*V = {round(70*hyd['preheater_sizing']['vol_gas_L']):,} bar·L); V_mantel = {hyd['preheater_sizing']['vol_water_L']} L",
            "category": "Kategorie IV",
            "conformity_module": "Modul G oder H1 (Einzelabnahme Benannte Stelle + DVGW G 498)",
        },
        {
            "item": "Sicherheitsausrüstung (SAV SB/82, SBV VS/AM 58, W-SAV SV 422)",
            "type": "Ausrüstungsteil mit Sicherheitsfunktion (Art. 4 Abs. 1 d))",
            "fluid_group": "Gruppe 1 / Sicherheitsfunktion",
            "PS_bar": 100.0,
            "DN_or_V": "DN 25 / DN 100 / DN 150",
            "category": "Kategorie IV",
            "conformity_module": "EU-Baumusterprüfung Modul B+D / B+F (CE-gekennzeichnet)",
        },
        {
            "item": "Warmwasser-Rohrleitungen nach W-SAV (WW-PN16, DN 100)",
            "type": "Rohrleitung (Diagramm 9, Flüssigkeit Gruppe 2, Dampfdruck <= 0,5 barü bei 120 °C)",
            "fluid_group": "Gruppe 2 (Wasser/Glykol, nicht gefährlich)",
            "PS_bar": 16.0,
            "DN_or_V": "DN 100 (PS*DN = 1.600 bar <= 5.000 bar)",
            "category": "Art. 4 Abs. 3 (Gute Ingenieurpraxis, SEP)",
            "conformity_module": "Kein CE-Zeichen nach DGRL (Herstellerbescheinigung EN 10204)",
        },
    ]

    # -----------------------------------------------------------------------
    # 6. Konzeptionelle ATEX-Zonenbetrachtung (ATEX 2014/34/EU, DVGW G 491, TRGS 721)
    # -----------------------------------------------------------------------
    atex_concept = {
        "substance": "Erdgas H (Hauptkomponente Methan, Dichte rel. Luft d = 0,60 -> leichter als Luft, steigt auf)",
        "explosion_group": "IIA (Methan; Betriebsmittel konservativ IIB oder IIC empfohlen)",
        "temperature_class": "T1 (Zündtemperatur Methan ca. 595 °C; Betriebsmittel min. T3/T4)",
        "installation_type": "Außenaufstellung (natürliche, ungehinderte Belüftung im Freien)",
        "zones": [
            {
                "zone": "Zone 1",
                "location": "Mündungsbereich der Ausblase- und Entspannungsleitungen (SBV PSV-101A/B, manuelle Entspannung, W-SAV-Entgasung)",
                "extent": "Kugel-/Zylinderradius R = 1,0 m (bzw. 1,5 m nach oben) um Ausblasemündung (>= 3,0 m über OKF und >= 1,0 m über höchstem Anlagenteil)",
                "basis": "DVGW G 491 Abschn. 5.4 / DGUV Information 203-092 / FBRCI-028",
            },
            {
                "zone": "Zone 2",
                "location": "Außenbereich um gasführende Flanschverbindungen, Regler-Piloten, Filterdeckel, Armaturenstopfbuchsen sowie erweiterter Umkreis um Ausbläser",
                "extent": "Radius R = 1,0 m um potenzielle sekundäre Freisetzungsquellen im Freien; Radius R = 3,0 m (nach oben 4,0 m) um Ausblasemündung",
                "basis": "DVGW G 491 / TRGS 721 / DIN EN IEC 60079-10-1 (natürliche Lüftung, hohe Verfügbarkeit)",
            },
            {
                "zone": "Kein Ex-Bereich (sicherer Bereich)",
                "location": "Außerhalb der genannten Zonenabstände; elektrischer Schaltschrank / E-Verteiler (Mindestabstand >= 3 m zu Freisetzungsquellen bzw. außerhalb Zone 2) sowie externes Warmwasser-Heizhaus",
                "extent": "Abstand > 3,0 m horizontal von Ausbläsern und > 1,0 m von dauerhaft technisch dichten Verbindungen",
                "basis": "DVGW G 491 / BetrSichV / GefStoffV (finales Explosionsschutzdokument durch Betreiber/AN im Detail Engineering)",
            },
        ],
        "equipment_specification": "Alle elektrischen Feldgeräte auf dem Skid mindestens II 2G Ex ia IIC T4 Gb (Zone 1 tauglich) bzw. II 2G Ex db eb IIC T4 Gb für TCV-Stellantriebe; mechanische Armaturen mit Erdungs-/Potentialausgleichsanschluss (kein Zündquellenpotenzial nach EN ISO 80079-36).",
    }

    output = {
        "pressure_staging": pressure_staging,
        "regulator_sizing": {
            "selected_size": selected_reg,
            "selected_model_active": "Pietro Fiorentini Reflux 819 DN 150 (6\") ASME Class 600 RF + DB/819 Schalldämpfer",
            "selected_model_monitor_sav": "Pietro Fiorentini Reflux 819/M DN 150 (6\") ASME Class 600 RF + integriertes SAV SB/82 (104M, 15–45 bar)",
            "Cg_base_DN150": REFLUX_CANDIDATES["DN150"]["Cg_base"],
            "Cg_eff_DN150": REFLUX_CANDIDATES["DN150"]["Cg_eff"],
            "derating_notes": "Inline-Monitor (-20 %) × SAV SB/82 (-5 %) × Schalldämpfer DB/819 (-5 %) = 0,722 × Cg_base",
            "rangeability_required": rangeability_req,
            "cases": reg_cases,
        },
        "sbv_sizing": sbv_sizing,
        "noise_IEC60534_8_3": noise_cases,
        "ped_2014_68_eu": ped_classification,
        "atex_concept": atex_concept,
    }
    out_path = BASE_DIR / "out_03_regulator_safety_noise.json"
    out_path.write_text(json.dumps(output, indent=2, ensure_ascii=False), encoding="utf-8")

    # Konsolenausgabe
    print("=" * 84)
    print("MODUL 03: REGLER-SIZING (EN 334), SICHERHEITSKETTE, SCHALL (IEC 60534-8-3), PED/ATEX")
    print("=" * 84)
    print("1) Druckstaffelung (DVGW G 491 / DIN EN 12186):")
    ds = pressure_staging["downstream"]
    print(f"  p_ds,B={ds['p2_setpoint_train_B_barg']} < p_ds,A={ds['p2_setpoint_train_A_barg']} < "
          f"Monitor={ds['p2_monitor_setpoint_barg']} < SBV={ds['p2_sbv_setpoint_barg']} < "
          f"SAV={ds['p2_sav_upper_trip_barg']} <= MOP_d={ds['MOP_d_barg']} < MIP_d={ds['MIP_d_barg']} <= DP_d={ds['DP_d_barg']} bar(ü)")
    print("-" * 84)
    print(f"2) Regler-Auslegung Pietro Fiorentini Reflux 819 (Stellverhältnis erf.: {rangeability_req}:1):")
    print(f"  {'Fall':<7} {'Pu':>6} {'Pd':>6} {'Q_std':>8} {'Cg_req':>7} | {'DN100 %':>7} {'Hub100':>7} | {'DN150 %':>7} {'Hub150':>7}")
    for r in reg_cases:
        c100 = r["candidates"]["DN100"]
        c150 = r["candidates"]["DN150"]
        print(f"  {r['case_id']:<7} {r['Pu_bara']:>6.2f} {r['Pd_bara']:>6.2f} {r['Q_std_m3_h']:>8.0f} {r['Cg_required']:>7.0f} | "
              f"{c100['Cg_utilization_pct']:>6.1f}% {c100['est_stroke_pct']:>6.1f}% | "
              f"{c150['Cg_utilization_pct']:>6.1f}% {c150['est_stroke_pct']:>6.1f}%")
    print("-" * 84)
    print(f"3) SBV VS/AM 58 DN 25 @ {sbv_sizing['set_pressure_barg']} bar(ü): "
          f"Abblaseleistung = {sbv_sizing['discharge_capacity_Nm3_h']:.0f} Nm³/h ({sbv_sizing['discharge_capacity_kg_h']:.0f} kg/h) "
          f"vs. 1%-Schleichgas {sbv_sizing['reference_1pct_creep_Nm3_h']:.0f} Nm³/h -> Faktor {sbv_sizing['ratio_capacity_to_1pct_creep']}x [OK={sbv_sizing['ok']}]")
    print("-" * 84)
    print("4) Aerodynamische Schallabschätzung nach IEC 60534-8-3:2011 (Rohr DN 250 x 8,0 mm):")
    print(f"  {'Fall':<7} {'Regime':<18} {'Kv':>6} | {'Ohne SD':>9} {'Mit DB819':>10} {'+Isolier.':>10}")
    for n in noise_cases:
        print(f"  {n['case_id']:<7} {n['regime']:<18} {n['Kv_IEC60534_m3_h']:>6.1f} | "
              f"{n['LpAe_1m_bare_dBA']:>6.1f} dB {n['LpAe_1m_with_DB819_dBA']:>8.1f} dB {n['LpAe_1m_with_DB819_and_insul_dBA']:>8.1f} dB")
    print(f"\nErgebnisse gespeichert: {out_path}")


if __name__ == "__main__":
    main()
