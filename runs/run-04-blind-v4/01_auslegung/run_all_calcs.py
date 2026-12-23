#!/usr/bin/env python3
"""
GDRA Rinchnach - Basic Engineering
Master-Auslegungsskript: Fuehrt alle 4 Berechnungsmodule reproduzierbar aus,
prueft saemtliche Auslegungskriterien (Assertions) und erzeugt die konsistente
Single-Source-of-Truth-Datei `01_auslegung/design_data.json`.
"""

import json
from pathlib import Path
import calc_01_thermodynamik as c1
import calc_02_verrohrung_festigkeit as c2
import calc_03_regler_waermetauscher_schall as c3
import calc_04_skid_lasten_transport as c4


def main():
    thermo = c1.run()
    piping = c2.run(thermo)
    equip = c3.run(thermo, piping)
    skid = c4.run(thermo, piping, equip)

    # Konsistenz- & Plausibilitaetspruefungen (Automated Engineering Gate!)
    assert thermo["gas_reference"]["dvgw_g260_check"]["Ws_ok"], "Wobbeindex ausserhalb DVGW G 260!"
    assert thermo["gas_reference"]["dvgw_g260_check"]["d_ok"], "Relative Dichte ausserhalb DVGW G 260!"
    assert thermo["warm_water"]["T_freeze_C"] <= -22.0, "Frostschutz unzureichend fuer -20 C Rinchnach!"
    assert all(p["compliant"] for p in piping["pipe_sections"]), "Wanddicke DIN EN 13480-3 nicht eingehalten!"
    assert all(v["all_ok"] for v in piping["velocities"]), "Stroemungsgeschwindigkeit ueberschritten!"
    assert equip["gas_regulator"]["all_cases_in_optimal_range"], "Gasregler ausserhalb Optimalbereich!"
    assert equip["preheater"]["surface_margin_pct"] >= 15.0, "Vorwaermer-Heizflaechenreserve < 15%!"
    assert equip["acoustics"]["summary"]["workplace_limit_80dBA_ok"], "Laermpegel 1m > 80 dB(A)!"
    assert skid["loads_and_transport"]["transport_and_lifting"]["width_compliant_standard_truck"], "Skidbreite > 2.55 m!"
    assert skid["loads_and_transport"]["foundation_loads"]["soil_bearing_ok"], "Bodenpressung ueberschritten!"
    assert skid["geometry"]["gas_centerline_Z_mm"] == 800, "Rohrmittenhoehe muss 800 mm sein!"

    master = {
        "project": {
            "name": "Gasdruckregelanlage (GDRA) Rinchnach in Skidbauweise",
            "phase": "Basic Engineering (Anfrage- und Angebotsgrundlage)",
            "location": skid["site"]["location"],
            "redundancy": "2 x 100 % (Betriebs- und Reserveschiene voll redundant)",
            "revision": "Rev. 0",
            "date": "2026-12-23",
        },
        "thermodynamics": thermo,
        "piping_and_pressure": piping,
        "equipment_and_acoustics": equip,
        "skid_and_loads": skid,
    }

    out_path = Path(__file__).parent / "design_data.json"
    out_path.write_text(json.dumps(master, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[OK] Alle 11 Engineering-Gate-Pruefungen bestanden!")
    print(f"[OK] Master-Daten gespeichert: {out_path}")

    # Kompakte Ausgabe aller Schluesselwerte
    print(f"  Gas Fall A: Q_net = {thermo['operating_cases'][0]['Q_net_kW']} kW | Q_spec = {thermo['heater_design_summary']['Q_nominal_spec_kW']} kW | V_WW = {thermo['heater_design_summary']['V_ww_nominal_m3_h']} m3/h")
    print(f"  Regler HON 512 DN 100/200: Auslastung Fall B = {equip['gas_regulator']['cases'][1]['util_eff_pct']}% | Fall C = {equip['gas_regulator']['cases'][2]['util_eff_pct']}%")
    print(f"  Schall Fall A: unged. {equip['acoustics']['cases'][0]['L_pA_1m_unmitigated_dBA']} dB(A) -> gedaempft {equip['acoustics']['cases'][0]['L_pA_1m_mitigated_dBA']} dB(A) @1m | {equip['acoustics']['cases'][0]['L_pA_50m_dBA']} dB(A) @50m")
    print(f"  Skid-Module: 2 x (10.0 x 2.40 x 2.15 m) | Max Transportmasse Modul A = {skid['loads_and_transport']['weights_kg']['module_A']['total_dry_transport']} kg | Gesamt Betrieb = {skid['loads_and_transport']['weights_kg']['plant_total_operating']} kg")
    print(f"  Fundament: 14.4 x 5.9 m | Schneelast s_k = {skid['loads_and_transport']['site_loads']['snow_sk_kN_m2']} kN/m2 | Bodenpressung = {skid['loads_and_transport']['foundation_loads']['soil_bearing_pressure_char_kN_m2']} kN/m2")


if __name__ == "__main__":
    main()
