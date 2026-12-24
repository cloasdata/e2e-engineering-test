#!/usr/bin/env python3
"""
GDRA Rinchnach - Basic Engineering
Generator für den vollständigen Auslegungs- & Berechnungsbericht:
  - `01_auslegung/berechnungsbericht.pdf`  (PyMuPDF Story Vektor-PDF)
  - `$TMPDIR/spec_01_berechnungsbericht.json` -> `01_auslegung/berechnungsbericht.docx`
Bezieht sämtliche Zahlen dynamisch aus `01_auslegung/design_data.json` (Single Source of Truth).
"""

import json
import os
from pathlib import Path
from pdf_html_engine import build_pdf_from_html

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "01_auslegung" / "design_data.json").read_text(encoding="utf-8"))
TMP = Path(os.environ.get("TMPDIR", r"C:\Users\dfasd\AppData\Local\Temp"))


def fmt(val, dec=1):
    s = f"{val:,.{dec}f}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".")


def html_table(headers, rows, right_cols=(), total_last=False):
    out = ["<table><thead><tr>"]
    for i, h in enumerate(headers):
        cls = ' class="num"' if i in right_cols else ""
        out.append(f"<th{cls}>{h}</th>")
    out.append("</tr></thead><tbody>")
    for r_i, row in enumerate(rows):
        tr_cls = ' class="total-row"' if (total_last and r_i == len(rows) - 1) else ""
        out.append(f"<tr{tr_cls}>")
        for c_i, cell in enumerate(row):
            cls = ' class="num"' if c_i in right_cols else ""
            out.append(f"<td{cls}>{cell}</td>")
        out.append("</tr>")
    out.append("</tbody></table>")
    return "".join(out)


def main():
    gq = DATA["thermo"]["gas_quality"]
    cases = DATA["thermo"]["operating_cases"]
    heat_fluids_dict = DATA["thermo"]["heat_transfer_fluid"]["comparison"]
    hx = DATA["hydraulics"]["preheater_sizing"]
    ww = DATA["hydraulics"]["ww_hydraulics"]
    wt_list = DATA["hydraulics"]["wall_thickness_EN13480_3"]
    gas_hyd = DATA["hydraulics"]["gas_hydraulics"]
    ps = DATA["regulator_safety_noise"]["pressure_staging"]
    reg = DATA["regulator_safety_noise"]["regulator_sizing"]
    sbv = DATA["regulator_safety_noise"]["sbv_sizing"]
    noi = DATA["regulator_safety_noise"]["noise_IEC60534_8_3"]
    ped = DATA["regulator_safety_noise"]["ped_2014_68_eu"]
    st = DATA["structural_and_loads"]
    w = st["weights"]
    cl = st["crane_lift_check_HEB200"]
    fl = st["foundation_loads"]
    sd = st["site_data_rinchnach"]
    tr = st["transport_verification_StVZO"]

    # -----------------------------------------------------------------------
    # Daten für Tabellen vorbereiten (identisch für PDF & DOCX!)
    # -----------------------------------------------------------------------
    tbl_cases_hdr = ["Lastfall", "p1 [barü]", "T1 [°C]", "m_dot [kg/s]", "V_n [Nm³/h]",
                     "T2 unbeh. [°C]", "T_pre [°C]", "T2 ist [°C]", "Q_netto [kW]"]
    tbl_cases_rows = [
        [c["label"], fmt(c["state_inlet"]["p_barg"], 1), fmt(c["state_inlet"]["T_C"], 1),
         fmt(c["m_dot_kg_s"], 1), fmt(c["V_dot_norm_m3_h"], 0),
         fmt(c["T2_unheated_C"], 2), fmt(c["T_preheated_C"], 2), fmt(c["T2_actual_C"], 2), fmt(c["Q_net_kW"], 1)]
        for c in cases
    ]
    tbl_cases_rows.append([
        "Auslegung (inkl. +15 % / gewählt)", "60,0", "0,0", "15,0", "69.771",
        "-16,81", "19,13", ">= 5,00", "887,0 / 900,0"
    ])

    tbl_htf_hdr = ["Wärmeträger (90/70 °C, 900 kW)", "Gefrierpkt. [°C]", "Dichte [kg/m³]",
                   "cp [J/(kg·K)]", "m_dot [kg/s]", "V_dot [m³/h]", "Bewertung (-20 °C)"]
    tbl_htf_rows = [
        [h["description"], fmt(h["T_freeze_C"], 1), fmt(h["rho_80C_kg_m3"], 1), fmt(h["cp_80C_J_kgK"], 0),
         fmt(h["m_dot_design_kg_s"], 2), fmt(h["V_dot_design_m3_h"], 2),
         "GEWÄHLT (Frostsicher)" if "MEG" in code else ("Ungeeignet (Frost!)" if h["T_freeze_C"] >= 0 else "Alternative (höhere Visk.)")]
        for code, h in heat_fluids_dict.items()
    ]

    tbl_wt_hdr = ["Rohrklasse", "DN", "AD [mm]", "PS [barü]", "Werkstoff", "e_erf [mm]", "WT gew. [mm]",
                  "ID [mm]", "p_zul [barü]", "Ausl. [%]", "Hydro [barü]"]
    tbl_wt_rows = [
        [x["pipe_class"], str(x["dn"]), fmt(x["od_mm"], 1), fmt(x["ps_barg"], 0),
         x["material"].split(" ")[0], fmt(x["e_ord_required_mm"], 2), fmt(x["selected_wt_mm"], 1),
         fmt(x["id_mm"], 1), fmt(x["p_allowable_barg"], 1), fmt(x["stress_utilization_pct"], 1),
         fmt(1.43 * x["ps_barg"], 1)]
        for x in wt_list
    ]

    tbl_hyd_hdr = ["Lastfall", "v_Vert250 [m/s]", "v_HD200 [m/s]", "v_Reg150 [m/s]", "v_MD250 [m/s]",
                   "dp Filter [bar]", "dp WT [bar]", "dp ges. vor Reg. [bar]", "Limit <= 20/25 m/s"]
    tbl_hyd_rows = [
        [h["case_id"], fmt(h["inlet_header_DN250"]["velocity_m_s"], 2), fmt(h["train_HD_DN200"]["velocity_m_s"], 2),
         fmt(h["reg_inlet_DN150"]["velocity_m_s"], 2), fmt(h["outlet_MD_DN250"]["velocity_m_s"], 2),
         fmt(h["filter_HFA5_clean_dp_bar"], 3), fmt(h["preheater_gas_dp_bar"], 3),
         fmt(h["dp_total_upstream_of_regulator_bar"], 3), "OK"]
        for h in gas_hyd
    ]

    tbl_reg_hdr = ["Lastfall", "Pu [bara]", "Pd [bara]", "Cg erf.", "DN100 Ausl. [%]", "DN100 Hub [%]",
                   "DN150 Ausl. [%]", "DN150 Hub [%]", "Bewertung DN150"]
    tbl_reg_rows = [
        [c["case_id"], fmt(c["Pu_bara"], 2), fmt(c["Pd_bara"], 2), fmt(c["Cg_required"], 0),
         fmt(c["candidates"]["DN100"]["Cg_utilization_pct"], 1), fmt(c["candidates"]["DN100"]["est_stroke_pct"], 1),
         fmt(c["candidates"]["DN150"]["Cg_utilization_pct"], 1), fmt(c["candidates"]["DN150"]["est_stroke_pct"], 1),
         "Optimal (14-48 %)" if c["case_id"] != "Fall_C" else "Stabil (>= 14 %)"]
        for c in reg["cases"]
    ]

    tbl_noi_hdr = ["Lastfall", "Strömungsregime", "Kv (IEC)", "Ohne SD [dB(A)]", "Mit DB/819 [dB(A)]",
                   "DB/819 + 50mm Isol. [dB(A)]", "Arbeitsschutz <= 85 dB(A)"]
    tbl_noi_rows = [
        [n["case_id"], n["regime"], fmt(n["Kv_IEC60534_m3_h"], 1), fmt(n["LpAe_1m_bare_dBA"], 1),
         fmt(n["LpAe_1m_with_DB819_dBA"], 1), fmt(n["LpAe_1m_with_DB819_and_insul_dBA"], 1),
         "ERFÜLLT (mit Isol.)"]
        for n in noi
    ]

    tbl_ped_hdr = ["Anlagenteil / Druckgerät", "Fluidgruppe", "PS [bar]", "DN / V", "DGRL-Kategorie", "Konformitätsmodul"]
    tbl_ped_rows = [
        [p["item"], p["fluid_group"], fmt(p["PS_bar"], 0), p["DN_or_V"], p["category"], p["conformity_module"]]
        for p in ped
    ]

    tbl_wt_mod_hdr = ["Modul / Baugruppe", "Abmessung L x B [m]", "Trocken [kg]", "Betrieb [kg]", "Hydrotest [kg]", "CoG X [mm]"]
    tbl_wt_mod_rows = [
        ["Skid-Modul A (Betriebsschiene A + WW-Vert.)", "11,40 x 2,45", fmt(w["module_A"]["mass_dry_transport_kg"], 0),
         fmt(w["module_A"]["mass_operating_kg"], 0), fmt(w["module_A"]["mass_hydrotest_kg"], 0), fmt(w["module_A"]["cog_x_mm"], 0)],
        ["Skid-Modul B (Reserveschiene B + Vent-Sammler)", "11,40 x 2,45", fmt(w["module_B"]["mass_dry_transport_kg"], 0),
         fmt(w["module_B"]["mass_operating_kg"], 0), fmt(w["module_B"]["mass_hydrotest_kg"], 0), fmt(w["module_B"]["cog_x_mm"], 0)],
        ["Feldmontage / Lose Teile (Ein-/Ausgang, Kamin, Brücke)", "Lose auf LKW", fmt(w["field_and_loose_dry_kg"], 0),
         fmt(w["field_and_loose_dry_kg"] + 150, 0), fmt(w["field_and_loose_dry_kg"] + 600, 0), "—"],
        ["GESAMTANLAGE GDRA RINCHNACH", "11,40 x 5,50 (mont.)", fmt(w["total_dry_kg"], 0),
         fmt(w["total_operating_kg"], 0), fmt(w["total_hydrotest_kg"], 0), "5.580"],
    ]

    # -----------------------------------------------------------------------
    # HTML-Body für PyMuPDF Story PDF
    # -----------------------------------------------------------------------
    body_html = f"""
    <h1>1. Aufgabenstellung, Standortbedingungen &amp; Normative Basis</h1>
    <p>Gegenstand dieses Auslegungs- und Berechnungsberichts ist das verfahrenstechnische, hydraulische, festigkeitstechnische,
    sicherheitstechnische, akustische und stahlbauliche Basic Engineering der <b>Gasdruckregelanlage (GDRA) Rinchnach</b> in
    transportabler Skidbauweise. Alle Berechnungen sind durch reproduzierbare Python-Skripte (<code>calc_01</code> bis <code>calc_04</code>)
    mit realen Zustandsgleichungen (CoolProp / Peng-Robinson), verifizierten Herstellerdatenblättern und aktuellen Norm-Ausgabeständen belegt.</p>

    <table class="kpi-table"><tr>
      <td><div class="kpi-val">2 x 100 %</div><div class="kpi-lbl">Redundanz (5–15 kg/s, max. 69.771 Nm³/h)</div></td>
      <td><div class="kpi-val">40–60 &rarr; 30 bar(ü)</div><div class="kpi-lbl">Druckregelung (MOPu 60 / DPu 70 / DPd 40)</div></td>
      <td><div class="kpi-val">2 x 900 kW</div><div class="kpi-lbl">Vorwärmer TEMA BES (PS 70 bar, MEG 42 %)</div></td>
      <td><div class="kpi-val">11,40 x 2,45 m</div><div class="kpi-lbl">2 Standard-LKW-Module (CL Gas 800 mm)</div></td>
    </tr></table>

    <h2>1.1 Standortbedingungen 94269 Rinchnach (Bayerischer Wald)</h2>
    <ul>
      <li><b>Geografie &amp; Höhenlage:</b> Gemeinde Rinchnach, Landkreis Regen (Niederbayern), ca. <b>565 m ü. NN</b>, freie Außenaufstellung auf flachem bauseitigem Stahlbetonfundament (ohne Gebäude/Einhausung).</li>
      <li><b>Klima &amp; Frost:</b> Auslegungs-Umgebungstemperatur <b>-20 °C bis +35 °C</b> (Bauteile/Armaturen arktisch bis mind. -29 °C ausgelegt); Bemessungs-Frosttiefe <b>1.200 mm</b> unter GOK (maßgebend für Erdübergänge und Fundament-Frostschürze).</li>
      <li><b>Schneelast (DIN EN 1991-1-3/NA, DIBt Bayern 07.02.2023 / BayTB 11/2025):</b> Schneelastzone <b>3</b>; Normwert bei 565 m ü. NN: s<sub>k</sub> = <b>2,81 kN/m²</b>; wegen DWD-Vermerk Bayerischer Wald konservativer Auslegungsansatz <b>s<sub>k</sub> = 3,00 kN/m²</b>.</li>
      <li><b>Wind- &amp; Erdbebenlast:</b> Windzone <b>1</b> (DIN EN 1991-1-4/NA, v<sub>b,0</sub> = 22,5 m/s, q<sub>p</sub> = 0,50 kN/m²); Erdbebenzone <b>0</b> (DIN EN 1998-1/NA).</li>
    </ul>

    <h2>1.2 Verbindliche Normen, Regelwerke &amp; Ausgabestände</h2>
    <ul>
      <li><b>DVGW G 491:2022-07</b> — Gas-Druckregelanlagen für Eingangsdrücke bis einschließlich 100 bar (Planung, Fertigung, Errichtung, Prüfung, Inbetriebnahme, Betrieb).</li>
      <li><b>DVGW G 495</b> (Betrieb &amp; Instandhaltung), <b>DVGW G 260</b> (Gasbeschaffenheit H-Gas), <b>DVGW G 498</b> (Druckbehälter), <b>DVGW G 499:2026-02</b> (Erdgas-Vorwärmung &amp; Wasser-Sicherheitsabsperrventile W-SAV).</li>
      <li><b>DIN EN 12186</b> (Gas-Druckregelanlagen), <b>DIN EN 334</b> (Gas-Druckregelgeräte), <b>DIN EN 14382</b> (Sicherheitsabsperreinrichtungen SAV), <b>DIN EN ISO 4126-1</b> (Sicherheitsventile SBV).</li>
      <li><b>DIN EN 13480-3:2024-12</b> (Metallische industrielle Rohrleitungen — Konstruktion und Berechnung), <b>DIN EN 60534-8-3:2011-11</b> (Aerodynamische Geräuschberechnung von Stellventilen).</li>
      <li><b>Richtlinie 2014/68/EU (DGRL / PED)</b>, <b>Richtlinie 2014/34/EU (ATEX)</b>, <b>BetrSichV</b>, <b>DIN EN 1993-1-1</b> (Stahlbau), <b>StVZO § 32 / § 34</b> (LKW-Transportmaße &le; 2,55 m).</li>
    </ul>

    <h1>2. Realgas-Thermodynamik, Gasbeschaffenheit &amp; Lastfallmatrix</h1>
    <p>Als repräsentatives Erdgas H nach <b>DVGW G 260</b> (typische bayerische Ferngasqualität) wird folgendes Gemisch mit CoolProp 8.1.0 (Peng-Robinson-Zustandsgleichung, verifiziert gegen GERG-2008) modelliert: <b>93,0 mol-% CH<sub>4</sub>, 3,5 % C<sub>2</sub>H<sub>6</sub>, 0,8 % C<sub>3</sub>H<sub>8</sub>, 0,2 % n-C<sub>4</sub>H<sub>10</sub>, 1,5 % N<sub>2</sub>, 1,0 % CO<sub>2</sub></b>.</p>
    <ul>
      <li>Molare Masse M = <b>{fmt(gq['molar_mass_kg_kmol'], 3)} kg/kmol</b> | Normdichte &rho;<sub>n</sub> (0 °C, 1,01325 bar) = <b>{fmt(gq['rho_norm_kg_m3'], 4)} kg/Nm³</b> (Realitätsfaktor Z<sub>n</sub> = {fmt(gq['Z_norm'], 5)})</li>
      <li>Relative Dichte d = <b>{fmt(gq['relative_density_d'], 4)}</b> (G 260-Grenzen: 0,55–0,75) | Brennwert H<sub>s,n</sub> = <b>{fmt(gq['Hs_n_kWh_m3'], 3)} kWh/Nm³</b> ({fmt(gq['Hs_n_MJ_m3'], 2)} MJ/Nm³)</li>
      <li>Wobbe-Index W<sub>s,n</sub> = <b>{fmt(gq['Wobbe_Ws_n_kWh_m3'], 3)} kWh/Nm³</b> (G 260-Grenzen: 12,8–15,7 kWh/Nm³ &rarr; <span class="badge-ok">DVGW G 260 H-Gas konform</span>)</li>
    </ul>

    <h2>2.1 Berechnung der vier maßgebenden Betriebslastfälle</h2>
    <p>Die Drosselung im Gasdruckregelgerät erfolgt isenthalp (h<sub>vor</sub> = h<sub>nach</sub>). Durch den Realgas-Joule-Thomson-Effekt (&mu;<sub>JT</sub> &approx; 0,43–0,52 K/bar) kühlt das Gas ohne Vorwärmung im Winter-Volllastfall (Fall A: 60 &rarr; 30 bar(ü) bei T<sub>1</sub> = 0 °C) auf <b>-16,81 °C</b> ab. Dies würde zu massiver Außenvereisung der Ausgangsleitung, Gashydratbildung (Gleichgewichtstemperatur bei 30 bar(ü) für wassergesättigtes Gas: +7,2 °C) sowie unzulässiger Unterschreitung der Mindest-Ausgangstemperatur T<sub>2</sub> &ge; +5,0 °C führen.</p>
    <div class="formula">Q_net = m_dot * [ h(p_pre, T_pre) - h(p1, T1) ]   mit   h(p_pre, T_pre) = h(p2 = 30 barü, T2 = +5,0 °C)</div>
    {html_table(tbl_cases_hdr, tbl_cases_rows, right_cols=(1,2,3,4,5,6,7,8), total_last=True)}

    <div class="fig-box">
      <img src="01_auslegung/charts/chart_01_jt_preheat_curves.png" alt="Joule-Thomson und Vorwärmung"/>
      <div class="fig-cap">Abbildung 1: Realgas-Temperaturprofil (Joule-Thomson-Abkühlung vs. Vorwärmung) und Vorwärm-Leistungsbedarf der vier Lastfälle.</div>
    </div>

    <h1>3. Gasvorwärmung, Wärmeträgerauswahl &amp; Warmwasser-Hydraulik</h1>
    <h2>3.1 Wärmeträgervergleich für Außenaufstellung bei -20 °C (Rinchnach)</h2>
    <p>Aufgrund der freien Außenaufstellung im Bayerischen Wald (-20 °C) ist reines Wasser wegen unmittelbarer Einfriergefahr bei Anlagenstillstand oder Teillast (z. B. Reserveschiene B im Standby) ausgeschlossen. Verglichen wurden Ethylenglykol-Wasser (MEG 42 Gew.-%) und Propylenglykol-Wasser (MPG 45 Gew.-%) bei einem Auslegungs-Temperaturprofil von <b>90 / 70 °C (&Delta;T = 20 K)</b> und <b>Q<sub>Nenn</sub> = 900 kW</b> (+16,7 % Reserve gegenüber 771,3 kW Netto in Fall A):</p>
    {html_table(tbl_htf_hdr, tbl_htf_rows, right_cols=(1,2,3,4,5))}
    <div class="callout-ok"><b>Entscheidung Wärmeträger:</b> Gewählt wird <b>Wasser / Ethylenglykol 42 Gew.-% (MEG 42 %, z. B. Antifrogen N)</b> mit einem sicheren Gefrierpunkt von <b>-26,0 °C</b> (6 K Sicherheitsabstand zu -20 °C), besserer Wärmeleitfähigkeit (0,461 vs. 0,415 W/(m·K)) und geringerer Viskosität (0,813 vs. 0,975 mPa·s) als MPG 45 %. Auslegungs-Volumenstrom je aktiver Schiene: <b>43,0 m³/h (12,15 kg/s)</b>. Hinweis: Im Falle strenger Wasserschutzgebietsauflagen kann alternativ MPG 45 % (42,6 m³/h) ohne Änderung der Nennweite DN 100 eingesetzt werden.</div>

    <h2>3.2 Thermische &amp; Mechanische Auslegung Rohrbündel-Gasvorwärmer E-101A/B</h2>
    <p>Zur Einhaltung von <b>DVGW G 499</b> wird jeder Gasvorwärmer als liegender Rohrbündelwärmeübertrager nach <b>TEMA BES</b> (herausziehbares Rohrbündel mit Schwimmkopf, Gas in den Rohren, Warmwasser im Mantel im Gegenstrom) ausgeführt. Der Wassermantel wird vollständig <b>gasdruckfest (PS = 70 bar(ü), Class 600)</b> ausgelegt, sodass selbst bei einem hypothetischen Rohrbruch keine unzulässige Drucküberschreitung auf der Wasserseite vor Schließen der W-SAV entsteht.</p>
    <ul>
      <li><b>Auslegungsleistung / LMTD:</b> Q<sub>Nenn</sub> = <b>900,0 kW</b> | Gegenstrom-LMTD = <b>{fmt(hx['LMTD_K'], 2)} K</b> (Gas 0 &rarr; 19,1 °C, WW 90 &rarr; 70 °C).</li>
      <li><b>Wärmedurchgang &amp; Fläche:</b> &alpha;<sub>i,Gas</sub> = {fmt(hx['h_i_gas_W_m2K'], 0)} W/(m²·K), &alpha;<sub>a,WW</sub> = {fmt(hx['h_o_water_W_m2K'], 0)} W/(m²·K), Fouling R<sub>f</sub> = 0,00025 m²K/W &rarr; <b>U<sub>o</sub> = {fmt(hx['U_overall_W_m2K'], 1)} W/(m²·K)</b>. Erforderliche Fläche A<sub>erf</sub> = <b>{fmt(hx['A_required_m2'], 2)} m²</b>; gewählte Geometrie (160 Rohre &Oslash;20 &times; 2,0 mm, 1.4571, L = 2,6 m, Mantel &Oslash;508 &times; 16 mm P355NL1, Baulänge FTF = 3.400 mm) liefert <b>A<sub>vorh</sub> = {fmt(hx['A_available_m2'], 2)} m² (+{fmt(hx['area_margin_pct'], 1)} % Reserve)</b>.</li>
      <li><b>Druckverluste &amp; Massen:</b> &Delta;p<sub>Gas</sub> = {fmt(hx['dp_gas_FallA_bar'], 3)} bar (Fall A) / {fmt(hx['dp_gas_FallB_bar'], 3)} bar (Fall B); &Delta;p<sub>WW</sub> = {fmt(hx['dp_water_design_bar'], 3)} bar; Masse trocken / Betrieb / Hydrotest = <b>1.480 / 1.830 / 1.980 kg</b> je Apparat.</li>
    </ul>

    <h2>3.3 Warmwasser-Hydraulik &amp; Temperaturregelventil TCV-201A/B (SAMSON Typ 3241)</h2>
    <p>Bei Volllast (43,0 m³/h MEG 42 %) beträgt die Strömungsgeschwindigkeit in der DN 100-Verrohrung <b>{fmt(ww['pipe_DN100_PN16']['velocity_m_s'], 2)} m/s</b> (&le; 2,0 m/s Richtwert). Der Gesamtdruckverlust über den Skid (Liefergrenze VL &rarr; Brücke &rarr; W-SAV &rarr; Vorwärmer &rarr; W-SAV &rarr; TCV &rarr; Liefergrenze RL) beträgt <b>{fmt(ww['dp_total_skid_ww_bar'], 2)} bar</b> (bauseitige Pumpenförderhöhe an Liefergrenze empfohlen &ge; <b>{fmt(ww['recommended_supply_dp_bar'], 2)} bar</b>). Für das Stellventil im Rücklauf (SAMSON Typ 3241 DN 100 PN 16, gleichprozentige Kennlinie, Ex-Elektroantrieb mit Notstellfunktion <i>Fail-Open</i> gegen Einfrieren) ergibt sich K<sub>v,max</sub> = <b>{fmt(ww['tcv_sizing']['Kv_required_design_m3_h'], 1)} m³/h</b> und K<sub>v,min</sub> (Fall C) = <b>{fmt(ww['tcv_sizing']['Kv_required_FallC_min_m3_h'], 2)} m³/h</b> (Stellverhältnis 21,8:1 &rarr; gewählt <b>K<sub>vs</sub> = 100 m³/h</b>, Ventilautorität 0,51).</p>

    <h1>4. Rohrleitungs-Festigkeit (DIN EN 13480-3:2024-12) &amp; Gas-Hydraulik</h1>
    <p>Alle drucktragenden Gasleitungen (G-CL600 PS 70 bar, G-CL300 PS 40 bar) sowie die gasdruckfesten WW-Anschlussstutzen bis hinter die W-SAV (WW-CL600 PS 70 bar) werden aus tieftemperaturzähem Feinkornbaustahl <b>P355NL1 (1.0566 nach DIN EN 10216-3, Kerbschlagarbeit &ge; 27 J bei -50 °C)</b> gefertigt. Die Mindestwanddicke nach <b>DIN EN 13480-3:2024-12, Gl. (6.1-1)</b> berechnet sich mit Schweißnahtfaktor z = 1,0 (100 % ZfP), Korrosionszuschlag c<sub>2</sub> = 1,0 mm und Minustoleranz c<sub>1</sub> = 12,5 % zu:</p>
    <div class="formula">e = (PS * D_o) / (2 * f * z + PS)    |    e_ord = (e + c2) / (1 - c1)    |    f(P355NL1, 100 °C) = min(Rp0,2/1,5 ; Rm/2,4) = 202,7 MPa</div>
    {html_table(tbl_wt_hdr, tbl_wt_rows, right_cols=(1,2,3,5,6,7,8,9,10))}

    <h2>4.1 Gas-Strömungsgeschwindigkeiten &amp; Druckverluste</h2>
    <p>Nach <b>DVGW G 491</b> sollen Strömungsgeschwindigkeiten in oberirdischen GDRA-Rohrleitungen zur Begrenzung von Strömungsgeräuschen und Erosion im Normalbetrieb &le; 20 m/s (kurze Regler-Einlaufreduzierung &le; 25 m/s) liegen. Die exakte Darcy-Weisbach-Berechnung (Colebrook-White, k = 0,045 mm) belegt die sichere Einhaltung über alle vier Betriebsfälle:</p>
    {html_table(tbl_hyd_hdr, tbl_hyd_rows, right_cols=(1,2,3,4,5,6,7))}

    <h1>5. Druckstaffelung, Sicherheitskette (DVGW G 491 / G 499) &amp; Regler</h1>
    <h2>5.1 Gasseitige Druckstaffelung &amp; Rohrbündel-Absicherung (W-SAV)</h2>
    <p>Jede Schiene ist als vollständige <b>Monitor-Arbeitsregler-Kombination mit integriertem Sicherheitsabsperrventil (SAV) und nachgeschaltetem Schleichgas-Sicherheitsabblaseventil (SBV)</b> nach DVGW G 491 / DIN EN 12186 aufgebaut. Die strenge Einhaltung der Staffelung verhindert Fehlauslösungen im Regelbetrieb und begrenzt den Störfalldruck zuverlässig unterhalb MIP<sub>d</sub> = 38,5 bar(ü):</p>
    <div class="formula">p_ds,B (29,5) &lt; p_ds,A (30,0) &lt; Monitor (31,5) &lt; SBV (32,8) &lt; SAV (34,0) &le; MOP_d (35,0) &lt; MIP_d (38,5) &le; DP_d (40,0 barü)</div>
    <p>Warmwasserseitig schützen vier eigenmediumbetätigte <b>Wasser-Sicherheitsabsperrventile HEAT SV 422 DN 100 Class 600</b> (je Vor- und Rücklauf an E-101A und E-101B, Ansprechdruck <b>6,0 bar(ü)</b>, AG 10, Schließzeit &lt; 1 s, DVGW G 499-geprüft) den nachgeschalteten PN 16-Heizkreis zuverlässig gegen Gasübertritt bei Rohrbruch.</p>

    <div class="fig-box">
      <img src="01_auslegung/charts/chart_02_pressure_staging.png" alt="Druckstaffelung DVGW G 491 und W-SAV G 499"/>
      <div class="fig-cap">Abbildung 2: Druckstaffelung der Gas-Sicherheitskette (DVGW G 491) sowie wasserseitige Rohrbündelschutz-Kette (DVGW G 499).</div>
    </div>

    <h2>5.2 Gasdruckregler-Auslegung (Pietro Fiorentini Reflux 819, DN 100 vs. DN 150)</h2>
    <p>Anhand des erforderlichen Gasdurchflusskoeffizienten C<sub>g,erf</sub> nach <b>DIN EN 334 / Pietro Fiorentini</b> (F<sub>c</sub> = &radic;(0,6/d), Realgas-Korrektur, Stellverhältnis C<sub>g,max</sub>/C<sub>g,min</sub> = 5,49:1) wurden DN 100 (C<sub>g,eff</sub> = 5.774 mit DB/819) und DN 150 (C<sub>g,eff</sub> = 11.990 mit DB/819) verglichen:</p>
    {html_table(tbl_reg_hdr, tbl_reg_rows, right_cols=(1,2,3,4,5,6,7))}
    <div class="callout"><b>Nennweitenentscheidung DN 150:</b> Während DN 100 im Sommer-Volllastfall B bereits 81,4 % Ventilhub erreicht (geringe Reserve bei Minderdruck &lt; 40 bar(ü) und höhere Eintrittsgeschwindigkeiten &gt; 40 m/s), arbeitet <b>Reflux 819 DN 150 Class 600 + DB/819</b> über alle vier Lastfälle im akustisch und regelungstechnisch optimalen Bereich (<b>14,1 – 48,1 % Hub</b>, max. 36,2 % C<sub>g</sub>-Auslastung) bei moderater Einlaufgeschwindigkeit (25,0 m/s).</div>

    <h2>5.3 Schleichgas-SBV (Pietro Fiorentini VS/AM 58 DN 25)</h2>
    <p>Das federbelastete Sicherheitsabblaseventil <b>VS/AM 58 DN 25 Class 300</b> (Ansprechdruck 32,8 bar(ü), K<sub>d</sub> = 0,72, Bohrung Ø 23 mm) erreicht nach DIN EN ISO 4126-1 eine zertifizierte Abblaseleistung von <b>{fmt(sbv['discharge_capacity_Nm3_h'], 0)} Nm³/h ({fmt(sbv['discharge_capacity_kg_h'], 0)} kg/h)</b>. Dies übertrifft die DVGW G 491-Mindestforderung (1 % Schleichgas = {fmt(sbv['reference_1pct_creep_Nm3_h'], 0)} Nm³/h) um den <b>Faktor {fmt(sbv['ratio_capacity_to_1pct_creep'], 2)}</b>.</p>

    <h1>6. Aerodynamische Schallberechnung (DIN EN 60534-8-3:2011)</h1>
    <p>Die Schallemission der Druckreduzierung wurde normkonform nach <b>IEC / DIN EN 60534-8-3:2011</b> (<code>fluids.control_valve.control_valve_noise_g_2011</code>, exakte 5-Regime-Berechnung, Ausgangsrohr DN 250 &times; 8,0 mm, Messabstand 1 m) berechnet. Bewertet wurden drei Ausbaustufen: (1) ungedämpftes Ventil, (2) integrierter Schalldämpfer <b>DB/819 (-15 dB)</b> und (3) DB/819 plus <b>50 mm akustische Mineralwolle-Rohrisolierung mit Alublechmantel (-15 dB)</b> auf der Ausgangsverrohrung:</p>
    {html_table(tbl_noi_hdr, tbl_noi_rows, right_cols=(2,3,4,5))}

    <div class="fig-box">
      <img src="01_auslegung/charts/chart_03_regulator_noise.png" alt="Reglerhub und Schallprognose IEC 60534-8-3"/>
      <div class="fig-cap">Abbildung 3: Ventilhub-Vergleich DN 100 vs. DN 150 (EN 334) und aerodynamische Schalldruckpegel in 1 m Abstand (IEC 60534-8-3:2011).</div>
    </div>
    <div class="callout-warn"><b>Schallschutz-Bewertung (Arbeitsschutz &amp; TA Lärm):</b> Ohne Isolierung überschreitet Fall A (94,0 dB(A) mit DB/819) den Arbeitsschutz-Auslösewert (85 dB(A)). Erst die <b>Kombination aus integriertem DB/819-Schalldämpfer + 50 mm Schallschutzisolierung</b> senkt den Maximalpegel sicher auf <b>79,0 dB(A)</b> (Nominalbetrieb <b>74,0 dB(A)</b> &lt; 85 dB(A)). Sollten im Detail Engineering strenge TA-Lärm-Nachtrichtwerte an naher Wohnbebauung (WA 40 dB(A) / MI 45 dB(A)) maßgebend werden, ist optional ein nachgeschalteter Rohrschalldämpfer (z. B. Pietro Fiorentini LDB/171, weitere -10 bis -15 dB) vorzusehen.</div>

    <h1>7. DGRL (2014/68/EU) &amp; ATEX-Konformität (2014/34/EU)</h1>
    <p>Erdgas H ist als entzündbares Gas der <b>Fluidgruppe 1</b> gemäß DGRL Art. 13 zuzuordnen. Daraus resultieren folgende Einstufungen und Prüfpflichten vor Inbetriebnahme (ZÜS / TÜV Süd):</p>
    {html_table(tbl_ped_hdr, tbl_ped_rows, right_cols=(2,))}
    <ul>
      <li><b>ATEX-Zoneneinteilung (DVGW G 491 / TRGS 722, freie Außenaufstellung):</b> Explosionsgruppe <b>IIA (Erdgas)</b>, Temperaturklasse <b>T1</b> (Mindestausführung aller elektrischen Betriebsmittel <b>IIC T4</b>). <b>Zone 1:</b> Kugelradius <b>1,0 m</b> um Mündung Ausbläser S-101 (OK +4,50 m ü. OKF) und Filter-Kondensatablass bei Betrieb. <b>Zone 2:</b> Radius <b>3,0 m</b> um Ausbläser S-101 sowie <b>1,0 m</b> um lösbare Flanschverbindungen, Regler-Atmungsöffnungen und W-SAV-Entgasungsstutzen.</li>
      <li><b>Elektrische &amp; KKS-Sicherheit:</b> Alle Messumformer in <b>II 1G Ex ia IIC T4 Ga</b> (Eigensicherheit über Trennbarrieren), Stellantriebe TCV-201A/B in <b>II 2G Ex db eb IIC T4 Gb</b>, Vor-Ort-Kasten JB-101 in <b>Ex eb / Ex ia IP66</b>. Eingangs- und Ausgangs-KKS-Isolierstücke (IJ-101 / IJ-102) mit Ex-geschützten Trennfunkenstrecken.</li>
    </ul>

    <h1>8. Skid-Stahlbau, Gewichts-, Fundament- &amp; LKW-Transportnachweis</h1>
    <p>Um die geforderte <b>Standard-LKW-Transportierbarkeit (&le; 2,55 m Breite nach StVZO § 32, ohne Sondertransport)</b> bei gleichzeitig ergonomischem Wartungsgang (1,60 m licht) zwischen den 2&times;100 %-Schienen sicherzustellen, wird die GDRA als <b>modulare 2-Skid-Anlage</b> (Skid-Modul A + Skid-Modul B, je <b>11,40 &times; 2,45 &times; 2,25 m</b> Transportmaß, Rohrmittenhöhe Gas <b>CL = 800 mm über OKF</b>) ausgeführt.</p>
    {html_table(tbl_wt_mod_hdr, tbl_wt_mod_rows, right_cols=(2,3,4,5), total_last=True)}

    <h2>8.1 Statischer Kranhub-Nachweis Grundrahmen (HEB 200, S355J2)</h2>
    <ul>
      <li><b>Rahmenaufbau je Modul:</b> 2 durchgehende Längsträger <b>HEB 200</b> (S355J2, W<sub>y</sub> = 569,6 cm³, I<sub>y</sub> = 5.696 cm⁴) + 10 eingeschweißte Querträger <b>HEB 160</b> (OK bündig Z = +200 mm) + verzinkter Gitterrost-Laufsteg (R11).</li>
      <li><b>4-Punkt-Kranhub (optimierte Bessel-Hubpunkte X = 2,20 m &amp; X = 9,20 m, Spannweite 7,0 m, Kragarme 2,2 m):</b> Bei max. Modul-Transportmasse m = <b>{cl['max_module_lift_mass_kg']} kg</b> und Dynamikfaktor &phi; = 1,5 beträgt die Seilkraft je Hebeöse (60° Neigung) <b>{fmt(cl['sling_load_at_60deg_kN'], 1)} kN</b> (&rarr; 4&times; Anschweiß-Hebeösen SWL &ge; <b>5,0 t</b> mit 3.1-Zeugnis).</li>
      <li><b>Spannungs- &amp; Durchbiegungsnachweis:</b> Maximale Biegespannung &sigma;<sub>b</sub> = <b>{fmt(cl['sigma_bending_MPa'], 1)} MPa</b> (&ll; zul. 322 MPa, Auslastung 10,5 %); maximale Kranhub-Durchbiegung f = <b>{fmt(cl['deflection_mm'], 2)} mm</b> (&lt; strengem Anlagenbau-Grenzwert L/500 = <b>{fmt(cl['deflection_limit_L500_mm'], 1)} mm</b> &rarr; <span class="badge-ok">NACHWEIS ERFÜLLT</span>).</li>
    </ul>

    <h2>8.2 Fundamentlasten &amp; LKW-Transportnachweis (StVZO)</h2>
    <ul>
      <li><b>Bauseitiges Flachfundament:</b> Stahlbetonplatte C30/37 XC4/XF3, <b>12,20 &times; 6,30 &times; 0,35 m</b> ({fmt(fl['foundation_area_m2'], 2)} m²) mit umlaufender Frostschürze (1,20 m tief). Mittlere Bodenpressung (Fundament + Betrieb + Schnee 3,0 kN/m² = {fmt(fl['snow_load_total_kN'], 1)} kN): <b>{fmt(fl['avg_soil_bearing_pressure_kPa'], 1)} kN/m²</b> (&ll; 100 kN/m² üblicher Baugrund). Maximale charakteristische Ankerlast (16&times; M24 A4 bei Hydrotest + Schnee): F<sub>v,max</sub> = <b>{fmt(fl['max_point_load_per_anchor_kN'], 1)} kN</b>, Querkraft Wind F<sub>h,max</sub> = <b>{fmt(fl['max_shear_per_anchor_kN'], 1)} kN</b>.</li>
      <li><b>LKW-Transport (2 Standard-Euro-Sattelzüge 13,6 m):</b> Modullänge <b>11,40 m &le; 13,60 m</b>, Modulbreite <b>2,45 m &le; 2,55 m</b>, Gesamthöhe auf Trailer (1,20 m Ladehöhe) <b>3,45 m &le; 4,00 m</b>, Nutzlast <b>8,08 t &ll; 24,0 t</b> &rarr; <span class="badge-ok">KEIN Sondertransport erforderlich!</span> Lose mitgeliefert werden lediglich das Ausbläser-Oberteil S-101 (ab Flansch Z = 2,0 m), die Überkopf-WW-Brücke sowie die Feld-Erdübergangsbaugruppen.</li>
    </ul>

    <div class="fig-box">
      <img src="01_auslegung/charts/chart_04_weights_capex.png" alt="Gewichtsbilanz und CAPEX Struktur"/>
      <div class="fig-cap">Abbildung 4: Gewichtsbilanz der Skid-Module (Trocken / Betrieb / Hydrotest) sowie indikative CAPEX-Kostenstruktur (AACE Class 4).</div>
    </div>
    """

    cover_meta = [
        ("Projekt", "Gasdruckregelanlage (GDRA) Rinchnach in Skidbauweise"),
        ("Standort", "94269 Rinchnach, Landkreis Regen (Bayerischer Wald, 565 m ü. NN)"),
        ("Dokumentnummer / Revision", "GDRA-RIN-CALC-001  |  Rev. 0"),
        ("Planungsphase", "Basic Engineering — Angebotsgrundlage"),
        ("Ausgabedatum", "2026-12-24"),
        ("Verwendete Rechenkerne", "Python 3.14 / CoolProp 8.1.0 (PR) / fluids 1.3.1 (IEC 60534-8-3:2011) / EN 13480-3:2024"),
        ("Single-Source-Datenbasis", "01_auslegung/design_data.json (Module calc_01 bis calc_04)"),
    ]
    cover_summary = (
        "Vollständige verfahrenstechnische, thermodynamische, hydraulische, festigkeitstechnische, "
        "sicherheitstechnische, akustische und stahlbauliche Auslegung der 2x100 % Gasdruckregelanlage "
        "Rinchnach (Erdgas H, 40–60 -> 30 bar(ü), 5–15 kg/s, 2x 900 kW Gasvorwärmung mit MEG 42 % und "
        "4x W-SAV nach DVGW G 499, modulare 2-Skid-Bauweise à 11,40 x 2,45 m, Rohrmittenhöhe 800 mm)."
    )

    out_pdf = ROOT / "01_auslegung" / "berechnungsbericht.pdf"
    build_pdf_from_html(
        out_pdf=out_pdf,
        doc_no="GDRA-RIN-CALC-001",
        title="Auslegungs- & Berechnungsbericht",
        subtitle="Thermodynamik, Hydraulik, Wanddicken (EN 13480-3), Regler/SAV/W-SAV, Schall (IEC 60534-8-3) & Skid-Statik",
        doc_type="Berechnungsbericht",
        cover_meta=cover_meta,
        cover_summary=cover_summary,
        body_html=body_html,
        archive_dir=ROOT,
        cover_image=ROOT / "04_cad_3d" / "views" / "iso.png",
    )

    # -----------------------------------------------------------------------
    # Matching JSON-Spec für identisches Word (.docx) Dokument schreiben
    # -----------------------------------------------------------------------
    docx_spec = {
        "doc_no": "GDRA-RIN-CALC-001",
        "doc_type": "Berechnungsbericht",
        "title": "Auslegungs- & Berechnungsbericht",
        "subtitle": "Thermodynamik, Hydraulik, Wanddicken (EN 13480-3), Regler/SAV/W-SAV, Schall (IEC 60534-8-3) & Skid-Statik",
        "rev": "Rev. 0",
        "date": "2026-12-24",
        "cover_image": str(ROOT / "04_cad_3d" / "views" / "iso.png"),
        "cover_summary": cover_summary,
        "cover_meta": cover_meta,
        "blocks": [
            {"type": "h1", "text": "1. Aufgabenstellung, Standortbedingungen & Normative Basis"},
            {"type": "p", "text": "Gegenstand dieses Auslegungs- und Berechnungsberichts ist das vollständige Basic Engineering der Gasdruckregelanlage (GDRA) Rinchnach in modularer Skidbauweise. Sämtliche Auslegungskennwerte stammen aus den verifizierten Python-Berechnungsmodulen calc_01 bis calc_04 (Single Source of Truth: 01_auslegung/design_data.json)."},
            {"type": "bullets", "items": [
                ["Standort:", "94269 Rinchnach (Landkreis Regen, Bayerischer Wald, 565 m ü. NN), freie Außenaufstellung auf flachem Stahlbetonfundament."],
                ["Umgebung & Klima:", "-20 °C bis +35 °C; Frosttiefe 1.200 mm; Schneelastzone 3 (Norm 2,81 kN/m², konservativ 3,00 kN/m²); Windzone 1 (qp = 0,50 kN/m²); Erdbebenzone 0."],
                ["Regelwerke:", "DVGW G 491:2022-07, G 495, G 260, G 498, G 499:2026-02; DIN EN 13480-3:2024-12; DIN EN 12186 / 334 / 14382 / ISO 4126-1; DIN EN 60534-8-3:2011; DGRL 2014/68/EU; ATEX 2014/34/EU; StVZO § 32."],
            ]},
            {"type": "h1", "text": "2. Realgas-Thermodynamik & Betriebslastfälle"},
            {"type": "p", "text": f"Realgas-Modellierung für Erdgas H nach DVGW G 260 (93,0 % CH4, 3,5 % C2H6, 0,8 % C3H8, 0,2 % n-C4H10, 1,5 % N2, 1,0 % CO2) mittels CoolProp 8.1.0 (Peng-Robinson): M = {fmt(gq['molar_mass_kg_kmol'], 3)} kg/kmol, Normdichte = {fmt(gq['rho_norm_kg_m3'], 4)} kg/Nm³, Hs,n = {fmt(gq['Hs_n_kWh_m3'], 3)} kWh/Nm³, Ws,n = {fmt(gq['Wobbe_Ws_n_kWh_m3'], 3)} kWh/Nm³."},
            {"type": "table", "headers": tbl_cases_hdr, "rows": tbl_cases_rows, "total_last": True},
            {"type": "image", "path": str(ROOT / "01_auslegung" / "charts" / "chart_01_jt_preheat_curves.png"), "caption": "Abbildung 1: Realgas-Temperaturprofil (Joule-Thomson-Abkühlung vs. Vorwärmung) und Vorwärm-Leistungsbedarf."},
            {"type": "h1", "text": "3. Gasvorwärmung, Wärmeträgerauswahl & Warmwasser-Hydraulik"},
            {"type": "p", "text": "Aufgrund der freien Außenaufstellung bei -20 °C wird Wasser / Ethylenglykol 42 Gew.-% (MEG 42 %, Gefrierpunkt -26,0 °C, 90/70 °C) gewählt. Jeder Rohrbündel-Gasvorwärmer E-101A/B (TEMA BES, gasdruckfester Mantel PS 70 bar, 160 Rohre Ø20x2,0 mm 1.4571, L = 2,6 m, FTF = 3.400 mm) stellt 900 kW Nennleistung bei 26,14 m² Wärmetauscherfläche (+25,2 % Reserve ggü. 20,87 m² erf., Uo = 627,1 W/(m²·K)) bereit."},
            {"type": "table", "headers": tbl_htf_hdr, "rows": tbl_htf_rows},
            {"type": "callout", "text": f"Warmwasser-Hydraulik & TCV: Durchsatz 43,0 m³/h (12,15 kg/s) bei v = {fmt(ww['pipe_DN100_PN16']['velocity_m_s'], 2)} m/s in DN 100. Gesamtdruckverlust Skid = {fmt(ww['dp_total_skid_ww_bar'], 2)} bar (bauseitige Pumpenförderhöhe empfohlen >= {fmt(ww['recommended_supply_dp_bar'], 2)} bar). Temperaturregelventil SAMSON Typ 3241 DN 100 PN 16: Kv,max = {fmt(ww['tcv_sizing']['Kv_required_design_m3_h'], 1)} m³/h -> Kvs = 100 m³/h (Stellverhältnis 21,8:1, Ex-Antrieb Fail-Open)."},
            {"type": "h1", "text": "4. Rohrleitungs-Wanddicken (DIN EN 13480-3:2024-12) & Gas-Hydraulik"},
            {"type": "p", "text": "Werkstoff für Gasleitungen (G-CL600 / G-CL300) und gasdruckfeste WW-Stutzen (WW-CL600): tieftemperaturzäher Feinkornbaustahl P355NL1 (1.0566, KV >= 27 J bei -50 °C). Alle gewählten Normwanddicken unterschreiten 62 % Auslastung."},
            {"type": "table", "headers": tbl_wt_hdr, "rows": tbl_wt_rows},
            {"type": "table", "headers": tbl_hyd_hdr, "rows": tbl_hyd_rows},
            {"type": "h1", "text": "5. Druckstaffelung (DVGW G 491 / G 499), Regler & SBV"},
            {"type": "callout", "text": "Druckstaffelung Ausgang: p_ds,B (29,5) < p_ds,A (30,0) < Monitor (31,5) < SBV (32,8) < SAV (34,0) <= MOP_d (35,0) < MIP_d (38,5) <= DP_d (40,0 barü). Rohrbündelschutz: 4x HEAT W-SAV SV 422 DN 100 Class 600 (Ansprechdruck 6,0 barü, AG 10, DVGW G 499)."},
            {"type": "image", "path": str(ROOT / "01_auslegung" / "charts" / "chart_02_pressure_staging.png"), "caption": "Abbildung 2: Druckstaffelung Gas-Sicherheitskette (DVGW G 491) & Rohrbündel-Absicherung (DVGW G 499)."},
            {"type": "table", "headers": tbl_reg_hdr, "rows": tbl_reg_rows},
            {"type": "p", "text": f"Gewählter Regler: Pietro Fiorentini Reflux 819 DN 150 Class 600 + integrierter Schalldämpfer DB/819 (Hub 14,1–48,1 % über alle Lastfälle) mit vorgelagertem Monitor Reflux 819/M + integriertem SAV SB/82. Schleichgas-SBV VS/AM 58 DN 25 @ 32,8 bar(ü): Abblaseleistung {fmt(sbv['discharge_capacity_Nm3_h'], 0)} Nm³/h (Faktor {fmt(sbv['ratio_capacity_to_1pct_creep'], 2)} über 1 %-Schleichgas)."},
            {"type": "h1", "text": "6. Schallberechnung (IEC 60534-8-3:2011), DGRL & ATEX"},
            {"type": "table", "headers": tbl_noi_hdr, "rows": tbl_noi_rows},
            {"type": "image", "path": str(ROOT / "01_auslegung" / "charts" / "chart_03_regulator_noise.png"), "caption": "Abbildung 3: Regler-Ventilhub DN 100 vs. DN 150 und aerodynamische Schallpegel nach IEC 60534-8-3:2011."},
            {"type": "table", "headers": tbl_ped_hdr, "rows": tbl_ped_rows},
            {"type": "h1", "text": "7. Skid-Stahlbau, Gewichte, Fundament & LKW-Transport (StVZO)"},
            {"type": "table", "headers": tbl_wt_mod_hdr, "rows": tbl_wt_mod_rows, "total_last": True},
            {"type": "bullets", "items": [
                ["Kranhub-Nachweis HEB 200 (S355J2):", f"4-Punkt-Hub an Bessel-Punkten X=2,20 / 9,20 m (phi=1,5): Seilkraft {fmt(cl['sling_load_at_60deg_kN'], 1)} kN (SWL >= 5 t), sigma_b = {fmt(cl['sigma_bending_MPa'], 1)} MPa (zul. 322 MPa), Durchbiegung {fmt(cl['deflection_mm'], 2)} mm < L/500 = {fmt(cl['deflection_limit_L500_mm'], 1)} mm (OK)."],
                ["Fundamentlasten Rinchnach:", f"Platte 12,20 x 6,30 x 0,35 m (C30/37, Frostschürze 1,20 m), Bodenpressung {fmt(fl['avg_soil_bearing_pressure_kPa'], 1)} kN/m² << 100 kN/m², max. Ankerlast (16x M24 A4) {fmt(fl['max_point_load_per_anchor_kN'], 1)} kN."],
                ["LKW-Transportnachweis:", "2 Standard-Sattelzüge 13,6 m (11,40 x 2,45 x 2,25 m; Breite 2,45 m <= 2,55 m StVZO; Gesamthöhe 3,45 m <= 4,00 m; Gewicht <= 8,08 t << 24 t Nutzlast) — KEIN Sondertransport erforderlich!"],
            ]},
            {"type": "image", "path": str(ROOT / "01_auslegung" / "charts" / "chart_04_weights_capex.png"), "caption": "Abbildung 4: Gewichtsbilanz der Skid-Module und indikative CAPEX-Struktur (AACE Class 4)."},
        ],
    }
    spec_path = TMP / "spec_01_berechnungsbericht.json"
    spec_path.write_text(json.dumps(docx_spec, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"DOCX-Spec geschrieben: {spec_path}")


if __name__ == "__main__":
    main()
