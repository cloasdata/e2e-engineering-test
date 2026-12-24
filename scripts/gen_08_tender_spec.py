#!/usr/bin/env python3
"""
GDRA Rinchnach - Basic Engineering
Generator für die angebotsreife Technische Spezifikation & Angebotsgrundlage:
  - `08_angebotsgrundlage/technische_spezifikation.pdf`
  - `$TMPDIR/spec_08_technische_spezifikation.json` -> `08_angebotsgrundlage/technische_spezifikation.docx`
Beinhaltet: Executive Summary, 3D-CAD-Ansichten, Standort- & Prozessdaten, Liefer- & Leistungsgrenzenmatrix
(AN vs. AG), Schnittstellenliste (TI-01..TI-08), Technisches Leistungsverzeichnis (LV Pos. 1.0–10.0),
CAPEX-Richtpreisindikation (AACE Class 4), Werkstoff-/ZfP-/QS-/FAT-/ZÜS-/IBN-Anforderungen,
Offene-Punkte-Liste für Detail Engineering und vollständiges Anlagenverzeichnis.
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
    w = DATA["structural_and_loads"]["weights"]
    fl = DATA["structural_and_loads"]["foundation_loads"]
    sd = DATA["structural_and_loads"]["site_data_rinchnach"]

    # Liefer- & Leistungsgrenzen-Matrix (AN vs. AG) — absolut eindeutig für Angebotskalkulation!
    scope_hdr = ["Leistungs- / Gewerkeposition", "AN (Lieferant)", "AG (Bauherr)", "Schnittstellen- & Abgrenzungshinweis"]
    scope_rows = [
        ["Detail Engineering, Ausführungsstatik, R&I-Finalisierung & ZÜS-Einreichung", "X", "—", "Inkl. Schweißfolge-, Prüf-, Ex-Zonen- & Fundamentlastplan"],
        ["2x100 % Gas-Regel-/Vorwärm-Skids (Modul A & B, je 11,40 x 2,45 m)", "X", "—", "Werkstattgefertigt, verrohrt, verdrahtet, druckgeprüft (FAT)"],
        ["2x Patronenfilter F-101A/B + 2x Rohrbündel-Gasvorwärmer E-101A/B (900 kW)", "X", "—", "Gasdruckfester Mantel PS 70 bar (TEMA BES, PED Kat. IV)"],
        ["2x Monitor/SAV (Reflux 819M+SB82), 2x Arbeitsregler+DB/819, 2x SBV VS/AM 58", "X", "—", "DN 150 Cl.600 arktisch (-20 °C), vollst. Sicherheitskette G 491"],
        ["4x Wasser-Sicherheitsabsperrventile W-SAV (HEAT SV 422 DN100 Cl600)", "X", "—", "DVGW G 499, inkl. Prüfeinrichtung, Ex-i-Schalter & Entgasung"],
        ["2x WW-Temperaturregelventile TCV-201A/B (SAMSON 3241) + WW-Skid-Verrohrung", "X", "—", "Bis Gegenflansch BL-WW-VL/RL DN 100 PN 16 an Skid-Südkante"],
        ["Gegenflansche, Dichtungen & Schrauben an WW-Liefergrenze (VL & RL)", "X", "—", "Gegenflansch EN 1092-1 PN 16 lose beigestellt für AG-Anschluss"],
        ["Externe Wärmeerzeugung (Kessel/BHKW), Umwälzpumpen, MAG & WW-Zuleitung", "—", "X", "Bauseits AG; Medium MEG 42 Gew.-% (90/70 °C, dp >= 0,95 bar)"],
        ["Hauptabsperrarmaturen XV-100/103 & KKS-Isolierstücke IJ-101/102 inkl. Funkenstr.", "X", "—", "Lieferung & Montage bis Schweißnaht Erdübergang (EL -1,20 m)"],
        ["Tiefbau, Erdgräben, Rohrbindung an Ferngasleitung & KKS-Anbindung", "—", "X", "Bauseits AG (Übergabe an Schweißende BL-GAS-IN / BL-GAS-OUT)"],
        ["Flaches Stahlbetonfundament (12,2 x 6,3 x 0,35 m, C30/37, Frostschürze 1,2 m)", "—", "X", "Bauseits AG nach Fundamentlastplan AN; Anker M24 A4 liefert AN"],
        ["Ausbläser-Sammelleitung & Kamin S-101 (DN 80, OK +4,50 m ü. OKF)", "X", "—", "Flanschtrennung bei Z=2,0 m für LKW-Transport, Montage vor Ort"],
        ["EMSR-Feldinstrumentierung (29 Stellen, Ex ia/db) bis Klemmenleiste JB-101", "X", "—", "OHNE eichfähige Gasmengenmessung (ausdrücklich nicht gefordert)"],
        ["Stromversorgung (230 V AC / 24 V DC USV), Fernwirk-SPS & Zuleitung zu JB-101", "—", "X", "Bauseits AG bis Kabeleinführung Ex e/i an Vor-Ort-Kasten JB-101"],
        ["Wärme- & Schallschutzisolierung (50–60 mm Mineralwolle + Alublechmantel)", "X", "—", "Zwingend auf Gas-MD-Strecke (-15 dB -> 79 dB(A)) & WW-Rohren"],
        ["Korrosionsschutz C4 high (DIN EN ISO 12944), Transport (2 LKW), Montage & IBN", "X", "—", "Inkl. Kranstellung Baustelle, Druckprüfung, ZÜS-Abnahme & Doku"],
        ["Zaunanlage, Zufahrt, Blitzschutz-Fanganlage & behördliche Baugenehmigung", "—", "X", "Bauseits AG (AN liefert Erdungsfahnen V4A an beiden Skids)"],
    ]

    # Tie-In Liste aus design_data.json
    ti_hdr = ["TI-Nr.", "Schnittstelle (Battery Limit)", "Medium / Parameter", "DN / Anschluss", "Koordinaten X/Y/Z [mm]"]
    ti_rows = [
        [t["id"], t["name"], t["medium"], f"{t['dn']} — {t['rating']}", f"{t['x_mm']:.0f} / {t['y_mm']:.0f} / {t['z_mm']:.0f}"]
        for t in DATA["tie_ins"]
    ]

    # Leistungsverzeichnis (LV-Positionen 1.0 - 10.0)
    lv_hdr = ["LV-Pos.", "Leistungsbereich / Beschreibung", "Menge", "Richtpreis [EUR netto]"]
    lv_rows = [
        ["1.0", "Rohrbündel-Gasvorwärmer E-101A/B (2x 900 kW, TEMA BES, PS 70 bar, 1.4571, PED Kat. IV)", "2 Stk.", "156.000"],
        ["2.0", "Patronenfilter F-101A/B (Pietro Fiorentini HFA/5 DN 200 Cl.600, 5 µm, PED Kat. IV)", "2 Stk.", "37.000"],
        ["3.0", "Gasdruckregelung & Sicherheit (2x Reflux 819M+SB82, 2x Reflux 819+DB819, 2x VS/AM 58)", "2 Schienen", "124.000"],
        ["4.0", "Absperrarmaturen Gas & WW (Böhmer vollverschweißt DN 250/200/50/25 & PN 16 WW)", "1 Los (18 Stk.)", "74.000"],
        ["5.0", "Warmwasser-Sicherheit & Regelung (4x HEAT W-SAV SV 422 DN 100 Cl.600 + 2x SAMSON 3241)", "1 Los (6 Stk.)", "56.000"],
        ["6.0", "KKS-Monoblock-Isolierstücke IJ-101/102 (RMA IK DN 250) + Ausbläserkamin S-101 (H=4,5 m)", "1 Los", "19.500"],
        ["7.0", "Rohrleitungen, Formstücke, Flansche (P355NL1 / P235GH), Werkstattfertigung, 100 % ZfP & Hydrotest", "87,8 m / 2,84 t", "115.000"],
        ["8.0", "Skid-Stahlbau (2x HEB 200/160, S355J2, 6,5 t), Überkopf-WW-Brücke, C4-Beschichtung & Isolierung", "2 Module", "68.000"],
        ["9.0", "EMSR-Feldinstrumentierung (29 Stellen WIKA Ex ia/db), Vor-Ort-Kasten JB-101 & Werkverdrahtung", "1 Los", "64.000"],
        ["10.0", "Detail Engineering, ZÜS/TÜV-Abnahme, FAT, 2x Standard-LKW-Transport, Montage, IBN & As-Built-Doku", "1 Psch.", "105.000"],
        ["ZW.", "Zwischensumme Richtpreis Lieferumfang AN (netto, AACE Class 4, ±25 %)", "—", "818.500"],
        ["RES.", "Planungs- & Preisgleitungsreserve Basic Engineering (10 %)", "10 %", "81.850"],
        ["GES.", "GESAMTBUDGET-INDIKATION GDRA-SKID RINCHNACH (NETTO, UNVERBINDLICH)", "—", "900.350 €"],
    ]

    # Offene Punkte für Detail Engineering
    open_hdr = ["Nr.", "Klärungspunkt für Detail Engineering", "Verantwortlich", "Einfluss / Terminbedarf"]
    open_rows = [
        ["OP-01", "Verbindliche bauseitige Förderhöhe & Vordruck der WW-Umwälzpumpen (Mindestanforderung >= 0,95 bar an BL-WW-VL)", "AG (Heizhaus)", "Vor Bestellung TCV-201A/B"],
        ["OP-02", "Freigabe Wärmeträger MEG 42 Gew.-% (oder Vorgabe MPG 45 % bei Wasserschutzgebietsauflagen)", "AG / Behörde", "Vor Detailauslegung E-101"],
        ["OP-03", "Standortbezogene Schallimmissionsprognose nach TA Lärm (Abstand zur nächsten Wohnbebauung Rinchnach -> Prüfung Option Nachschalldämpfer LDB/171)", "AG / Gutachter", "Vor Freigabe Ausführungs-GA"],
        ["OP-04", "Baugrundgutachten Rinchnach (Nachweis zul. Bodenpressung >= 100 kN/m² & lokale Schneelast-Rücksprache Bauamt Regen)", "AG (Tiefbau)", "Vor Fundament-Schalplan"],
        ["OP-05", "Genaue Einbindekoordinaten & KKS-Messkonzept der bestehenden unterirdischen Gas-Transportleitung", "AG / Netzbetr.", "Vor Isometrie-Endfreigabe"],
        ["OP-06", "Signalübergabe-Protokoll an Leitwarte AG (Einzeladern 4–20 mA / NAMUR vs. Profibus/Modbus ab JB-101)", "AG (EMSR)", "Vor Stromlaufplan JB-101"],
    ]

    # Anlagenverzeichnis (alle Projekt-Deliverables)
    anl_hdr = ["Anlage", "Dateipfad im Übergabepaket", "Dokument-Nr.", "Inhalt / Format"]
    anl_rows = [
        ["Anl. 1", "01_auslegung/berechnungsbericht.pdf (.docx) + calc_01..04.py", "GDRA-RIN-CALC-001", "Vollständiger Berechnungsbericht + Python-Rechenmodule & design_data.json"],
        ["Anl. 2", "02_fliessbild/ri_fliessbild.dwg & .pdf (.dxf)", "GDRA-RIN-PID-001", "R&I-Fließbild A1 (DIN EN ISO 10628-2 / 5457 / 7200), Gas + WW + W-SAV"],
        ["Anl. 3", "03_komponenten/komponentenauswahl.pdf (.md) + datenblaetter/", "GDRA-RIN-CMP-001", "Komponentenvergleich + 13 Original-Herstellerdatenblätter (PDF)"],
        ["Anl. 4", "04_cad_3d/gdra_skid.step (.glb, .sc) + views/*.png", "GDRA-RIN-3D-001", "Kollisionsgeprüftes 3D-B-Rep-Skidmodell (73 Bodies, 0 Kollisionen) + 5 Ansichten"],
        ["Anl. 5", "05_zeichnungen_2d/draufsicht.dwg & .pdf (.dxf)", "GDRA-RIN-GA-001", "2D-Aufstellungsplan Draufsicht M 1:25 + Querschnitt A-A M 1:35 (A1)"],
        ["Anl. 6", "06_isometrie/isometrie_strang_a.dwg & .pdf (.dxf)", "GDRA-RIN-ISO-001", "Rohrisometrie Strang A nach DIN EN ISO 6412-2 inkl. Schweißnähten & MTO (A2)"],
        ["Anl. 7", "07_listen/armaturen_geraeteliste.xlsx", "GDRA-RIN-LST-001", "Formelverifizierte Excel-Mappe (8 Reiter: Geräte, Armaturen, EMSR, MTO, Budget)"],
        ["Anl. 8", "08_angebotsgrundlage/technische_spezifikation.pdf (.docx)", "GDRA-RIN-SPEC-001", "Vorliegende Technische Spezifikation, Liefergrenzen & Leistungsverzeichnis"],
    ]

    # -----------------------------------------------------------------------
    # HTML-Body für PDF
    # -----------------------------------------------------------------------
    body_html = f"""
    <h1>1. Zielsetzung &amp; Executive Summary</h1>
    <p>Diese Technische Spezifikation bildet zusammen mit den beigefügten Berechnungen, CAD-Zeichnungen (2D/3D), Listen und Original-Herstellerdatenblättern die verbindliche <b>Anfrage- und Angebotsgrundlage (Basic Engineering)</b> für die schlüsselfertige Lieferung, Montage, Prüfung und Inbetriebnahme der <b>Gasdruckregelanlage (GDRA) Rinchnach in modularer Skidbauweise</b>.</p>

    <table class="kpi-table"><tr>
      <td><div class="kpi-val">2 x 100 %</div><div class="kpi-lbl">Redundanz | 5–15 kg/s Erdgas H</div></td>
      <td><div class="kpi-val">40–60 &rarr; 30 bar(ü)</div><div class="kpi-lbl">T2 &ge; +5 °C | 2 x 900 kW Vorwärmung</div></td>
      <td><div class="kpi-val">2 x (11,40 x 2,45 m)</div><div class="kpi-lbl">Standard-LKW (&le; 2,55 m) | CL 800 mm</div></td>
      <td><div class="kpi-val">18,7 t / ~900 k€</div><div class="kpi-lbl">Trockenmasse | Richtpreis AACE Cl. 4</div></td>
    </tr></table>

    <div class="fig-box">
      <img src="04_cad_3d/views/iso.png" alt="3D CAD Isometrie GDRA Rinchnach"/>
      <div class="fig-cap">Abbildung 1: Kollisionsgeprüftes 3D-CAD-Gesamtmodell der GDRA Rinchnach (73 B-Rep-Körper, 0 Kollisionen — Datei 04_cad_3d/gdra_skid.step).</div>
    </div>

    <h1>2. Anlagenkonzept, Standort &amp; Prozess-Auslegungsbasis</h1>
    <p>Die Anlage wird am Standort <b>94269 Rinchnach (Landkreis Regen, Bayerischer Wald, 565 m ü. NN)</b> im Freien ohne Einhausung auf einer bauseitigen Stahlbeton-Fundamentplatte (12,20 &times; 6,30 &times; 0,35 m, Frostschürze 1,20 m) aufgestellt. Alle Betriebsmittel sind für Umgebungstemperaturen von <b>-20 °C bis +35 °C</b>, <b>Schneelastzone 3 (s<sub>k</sub> = 3,00 kN/m²)</b> und <b>Windzone 1 (q<sub>p</sub> = 0,50 kN/m²)</b> auszulegen.</p>
    <ul>
      <li><b>Redundanz- &amp; Regelkonzept:</b> 2 &times; 100 %-Schienen (Schiene A aktiv 30,0 bar(ü), Schiene B Hot-Standby 29,5 bar(ü)), jeweils ausgestattet mit vollverschweißtem Eingangs-/Ausgangskugelhahn, Patronenfilter (5 &mu;m), gasdruckfestem Rohrbündel-Gasvorwärmer (900 kW, PS 70 bar), Monitorregler + integriertem SAV (31,5 / 34,0 bar(ü)), Arbeitsregler + integriertem Schalldämpfer DB/819 (DN 150 Cl.600) sowie Schleichgas-SBV (32,8 bar(ü)). <b>Keine eichfähige Gasmengenmessung</b> erforderlich.</li>
      <li><b>Gasvorwärmung &amp; W-SAV-Schutz (DVGW G 499):</b> Indirekte Warmwasser-Vorwärmung mit <b>MEG 42 Gew.-% (Gefrierpunkt -26 °C, 90/70 °C, 43,0 m³/h)</b>. Jede Schiene ist an Vor- und Rücklaufstutzen unmittelbar am gasdruckfesten Vorwärmer-Mantel mit einem <b>Wasser-Sicherheitsabsperrventil W-SAV (HEAT SV 422 DN 100 Cl.600, Ansprechdruck 6,0 bar(ü))</b> abgesichert. Die Temperaturregelung erfolgt über ein Ex-Stellventil im Rücklauf (SAMSON Typ 3241 DN 100, Fail-Open) geführt über die Gas-Ausgangstemperatur (Soll &ge; +5,0 °C).</li>
      <li><b>Modulare Skid-Geometrie &amp; Ergonomie:</b> Zwei getrennte Stahlbau-Module (Skid A &amp; Skid B, HEB 200/160 S355J2, je <b>11,40 &times; 2,45 &times; 2,25 m</b> Transportmaß &le; 2,55 m StVZO), vor Ort auf dem Fundament mit 600 mm Spalt (<b>1.600 mm lichter Wartungs- &amp; Fluchtgang</b>) verschraubt und über Koppel-Passstücke (Gas-Verteiler/-Sammler) sowie eine Überkopf-WW-Brücke (&gt; 2,1 m lichte Höhe) verbunden. Einheitliche <b>Rohrmittenhöhe Gas = 800 mm über OKF</b>.</li>
    </ul>

    <div class="fig-box">
      <img src="04_cad_3d/views/top.png" alt="3D Draufsicht GDRA Rinchnach"/>
      <div class="fig-cap">Abbildung 2: 3D-Draufsicht der modularen 2-Skid-Aufstellung (Symmetrie Schiene A/B, Mittelgang, WW-Korridore, KKS Ein-/Ausgang).</div>
    </div>

    <h1>3. Liefer- &amp; Leistungsgrenzenmatrix (AN vs. AG)</h1>
    <p>Zur eindeutigen kaufmännischen Kalkulation und Vermeidung von Schnittstellenlücken gilt folgende verbindliche Abgrenzung zwischen Auftragnehmer (AN — Anlagenbauer) und Auftraggeber (AG — Betreiber/Bauherr):</p>
    {html_table(scope_hdr, scope_rows)}

    <h1>4. Schnittstellen- &amp; Tie-In-Liste (Battery Limits)</h1>
    <p>Alle geometrischen Übergabepunkte beziehen sich auf das globale Anlagenkoordinatensystem (X: West &rarr; Ost ab Skid-Westkante = 0; Y: Süd &rarr; Nord ab Skid-A-Südkante = 0; Z: Höhe über OKF = 0) und sind identisch zu 3D-CAD, Aufstellungsplan und Isometrie:</p>
    {html_table(ti_hdr, ti_rows)}

    <h1>5. Werkstoffe, Fertigung, ZfP, Korrosionsschutz &amp; Dämmung</h1>
    <ul>
      <li><b>Drucktragende Werkstoffe:</b> Gasleitungen (G-CL600 PS 70 bar, G-CL300 PS 40 bar) &amp; gasdruckfeste WW-Stutzen (WW-CL600 PS 70 bar) nahtlos aus kaltzähem <b>P355NL1 (1.0566 nach EN 10216-3, KV &ge; 27 J bei -50 °C)</b>; Schmiedeflansche <b>ASTM A350 LF2</b>; Schrauben <b>ASTM A320 L7 / A194 Gr. 7</b>; Spiraldichtungen 316L/Graphit. WW-Heizkreis nach W-SAV (PN 16): P235GH. Vorwärmer-Rohrbündel: <b>1.4571 (AISI 316Ti)</b>. Skid-Stahlbau: <b>S355J2</b> (Hebeösen S355J2+N mit 3.1-Zeugnis).</li>
      <li><b>Schweißen &amp; Zerstörungsfreie Prüfung (ZfP):</b> Schweißfachbetrieb nach DIN EN ISO 3834-2; Verfahrensprüfungen nach EN ISO 15614-1; Schweißer nach EN ISO 9606-1. ZfP-Umfang Gasleitungen (G-CL600 / G-CL300) und WW-CL600: <b>100 % Sichtprüfung (VT) + 100 % Durchstrahlungs-/Ultraschallprüfung (RT/UT) + 10 % Oberflächenrissprüfung (MT)</b>.</li>
      <li><b>Druck- &amp; Dichtheitsprüfung:</b> Wasserdruckprüfung im Werk nach DIN EN 13480-5 / DVGW G 491 mit <b>1,43 &times; PS</b> (HD = <b>100,1 bar(ü)</b>, MD = <b>57,2 bar(ü)</b>, WW-PN16 = <b>22,9 bar(ü)</b>, Haltezeit &ge; 2 h) sowie anschließende Trocknung und Dichtheitsprüfung mit trockenem Stickstoff/Luft.</li>
      <li><b>Korrosionsschutz (Außenaufstellung Bayerischer Wald):</b> Strahlentrostung Sa 2½ nach DIN EN ISO 8501-1; 3-Schicht-EP/PUR-Beschichtungssystem nach <b>DIN EN ISO 12944-5 Korrosivitätskategorie C4, Schutzdauer „hoch“ (NDFT &ge; 240 &mu;m)</b>; Farbcodierung nach DIN 2403 (Gas Gelb RAL 1021, WW-VL Rot, WW-RL Blau, Stahlbau Eisengrau RAL 7011, Hebeösen Signalgelb). Gitterroste feuerverzinkt nach DIN EN ISO 1461.</li>
      <li><b>Schall- &amp; Wärmedämmung:</b> <b>50 mm akustische Mineralwolle (&ge; 100 kg/m³) + 0,8 mm Alublechmantel</b> auf Gas-MD-Strecke nach Regler bis Ausgangssammler (zur sicheren Unterschreitung von <b>79,0 dB(A) &lt; 85 dB(A)</b>) sowie <b>60 mm Wärmedämmung + Alublech</b> auf Gasvorwärmern E-101A/B und allen Warmwasserleitungen (Regler-/W-SAV-Sensoren, Flansch-Leckageüberwachung und Typenschilder bleiben frei zugänglich!).</li>
    </ul>

    <h1>6. Technisches Leistungsverzeichnis (LV) &amp; Richtpreis-Indikation</h1>
    <p>Die folgende Gliederung dient den Bietern als verbindliche Kalkulationsstruktur für ihr technisches und kaufmännisches Angebot. Die ausgewiesenen Richtpreise stellen eine unverbindliche <b>Basic-Engineering-Budgetindikation nach AACE Class 4 (&plusmn;25 %, Preisstand 2026)</b> dar:</p>
    {html_table(lv_hdr, lv_rows, right_cols=(3,), total_last=True)}

    <div class="fig-box">
      <img src="04_cad_3d/views/side_west.png" alt="3D Westansicht GDRA Rinchnach"/>
      <div class="fig-cap">Abbildung 3: 3D-Seitenansicht (West) — symmetrische 2-Skid-Anordnung (je 2,45 m breit), 800 mm Gas-Mittellinie, Überkopf-WW-Brücke &amp; Ausbläser S-101.</div>
    </div>

    <h1>7. Qualitätssicherung, FAT, Transport, ZÜS-Prüfung &amp; Dokumentation</h1>
    <ul>
      <li><b>Werksabnahme (FAT):</b> Vollständige Funktions-, Dichtheits-, Druck- und EMSR-Loop-Prüfung (inkl. Auslöseprüfung der SAV, SBV und aller vier W-SAV) im Werk des AN in Anwesenheit von AG und ZÜS (TÜV Süd).</li>
      <li><b>Transport &amp; Baustellenmontage:</b> Lieferung auf <b>2 Standard-Sattelzügen (13,6 m, Breite 2,45 m &le; 2,55 m StVZO — kein Sondertransport!)</b>; Abladen und Positionieren per Autokran an den 4 zertifizierten Hebeösen je Modul; Verankerung mit 16&times; M24 A4; Montage der losen Koppelstücke, WW-Brücke, Erdübergangsgruppen und Ausbläser-Oberteil S-101.</li>
      <li><b>Behördliche Abnahme &amp; Inbetriebnahme:</b> Prüfung vor Inbetriebnahme gemäß BetrSichV &sect; 15 / DVGW G 491 durch eine zugelassene Überwachungsstelle (ZÜS); Inertisierung mit N<sub>2</sub>, Gasfüllung, Einstellung der Druckstaffelung (29,5 / 30,0 / 31,5 / 32,8 / 34,0 bar(ü)), Nachweis der Gasvorwärmung und 72-h-Probebetrieb.</li>
      <li><b>As-Built-Dokumentation (deutsch, 2x Papier + digital PDF/DWG/STEP):</b> Vollständige Konformitätserklärungen (CE/DGRL, ATEX), Werkstoffprüfzeugnisse EN 10204-3.1, Schweiß- &amp; ZfP-Dossier, Druckprüf- &amp; Einstellprotokolle, Betriebsanleitung, Wartungs- &amp; Ersatzteilplan (2-Jahres-Ersatzteilpaket separat als Option anbieten!).</li>
    </ul>

    <h1>8. Offene Punkte / Klärungsliste für das Detail Engineering</h1>
    {html_table(open_hdr, open_rows)}

    <h1>9. Verzeichnis der mitgeltenden Anlagen (Übergabepaket)</h1>
    {html_table(anl_hdr, anl_rows)}
    """

    cover_meta = [
        ("Projekt", "Gasdruckregelanlage (GDRA) Rinchnach in Skidbauweise"),
        ("Standort", "94269 Rinchnach, Landkreis Regen (Bayerischer Wald, 565 m ü. NN)"),
        ("Dokumentnummer / Revision", "GDRA-RIN-SPEC-001  |  Rev. 0"),
        ("Dokumentart / Phase", "Technische Spezifikation & Angebotsgrundlage (Basic Engineering)"),
        ("Ausgabedatum", "2026-12-24"),
        ("Gesamtgewicht / Budget-Indik.", f"{fmt(w['total_dry_kg'], 0)} kg trocken ({fmt(w['total_operating_kg'], 0)} kg Betrieb)  |  ~900.350 € netto (±25 %)"),
        ("Anlagenumfang", "8 vollständige Engineering-Pakete (Berechnungen, P&ID, 13 Datenblätter, 3D-STEP, 2D-GA, Iso, Excel)"),
    ]
    cover_summary = (
        "Angebotsreife Technische Spezifikation, Liefer- und Leistungsgrenzenmatrix (AN vs. AG), "
        "Schnittstellenliste (TI-01 bis TI-08), Technisches Leistungsverzeichnis (LV Pos. 1.0–10.0) "
        "und Qualitätssicherungs-Anforderungen für die schlüsselfertige Lieferung der modularen "
        "2x100 % Gasdruckregelanlage GDRA Rinchnach (40–60 -> 30 bar(ü), 5–15 kg/s, 2x 900 kW, W-SAV)."
    )

    out_pdf = ROOT / "08_angebotsgrundlage" / "technische_spezifikation.pdf"
    build_pdf_from_html(
        out_pdf=out_pdf,
        doc_no="GDRA-RIN-SPEC-001",
        title="Technische Spezifikation & Angebotsgrundlage",
        subtitle="Anfrageunterlage, Liefergrenzen (AN/AG), Schnittstellen, Leistungsverzeichnis & QS-Anforderungen",
        doc_type="Technische Spezifikation",
        cover_meta=cover_meta,
        cover_summary=cover_summary,
        body_html=body_html,
        archive_dir=ROOT,
        cover_image=ROOT / "04_cad_3d" / "views" / "iso.png",
    )

    # Matching DOCX Spec
    docx_spec = {
        "doc_no": "GDRA-RIN-SPEC-001",
        "doc_type": "Technische Spezifikation",
        "title": "Technische Spezifikation & Angebotsgrundlage",
        "subtitle": "Anfrageunterlage, Liefergrenzen (AN/AG), Schnittstellen, Leistungsverzeichnis & QS-Anforderungen",
        "rev": "Rev. 0",
        "date": "2026-12-24",
        "cover_image": str(ROOT / "04_cad_3d" / "views" / "iso.png"),
        "cover_summary": cover_summary,
        "cover_meta": cover_meta,
        "blocks": [
            {"type": "h1", "text": "1. Zielsetzung & Executive Summary"},
            {"type": "p", "text": "Diese Technische Spezifikation bildet zusammen mit Berechnungsbericht, R&I-Fließbild, Komponentenauswahl (inkl. 13 Original-Herstellerdatenblättern), kollisionsgeprüftem 3D-CAD-Modell, 2D-Aufstellungsplan, Rohrisometrie und Excel-Mengengerüst die vollständige Anfrage- und Angebotsgrundlage (Basic Engineering) für die GDRA Rinchnach in modularer Skidbauweise."},
            {"type": "callout", "text": "Schlüsseldaten: 2 x 100 % Redundanz | Erdgas H 40–60 -> 30,0 bar(ü) | 5–15 kg/s (max. 69.771 Nm³/h) | T2 >= +5,0 °C | 2 x 900 kW Gasvorwärmer (TEMA BES gasdruckfest PS 70 bar, MEG 42 %, 90/70 °C) | 4x HEAT W-SAV SV 422 | 2 Standard-LKW-Skids à 11,40 x 2,45 m (<= 2,55 m StVZO) | Rohrmittenhöhe Gas CL = 800 mm über OKF | Keine eichfähige Gasmengenmessung."},
            {"type": "h1", "text": "2. Anlagenkonzept, Standortbedingungen & 3D-Layout"},
            {"type": "p", "text": f"Standort: {sd['location']}, {sd['elevation_m_asl']:.0f} m ü. NN, freie Außenaufstellung auf flachem Stahlbetonfundament (12,20 x 6,30 x 0,35 m, Frostschürze 1,20 m). Klima: -20 bis +35 °C, Schneelastzone 3 (s_k = {sd['s_k_design_conservative_kN_m2']:.2f} kN/m²), Windzone 1 (qp = {sd['q_p_kN_m2']:.2f} kN/m²), Erdbebenzone 0."},
            {"type": "image", "path": str(ROOT / "04_cad_3d" / "views" / "top.png"), "caption": "Abbildung 1: 3D-Draufsicht der modularen 2-Skid-Anlage (Skid A & B, 1,6 m Wartungsgang, WW-Korridore, KKS Ein-/Ausgang)."},
            {"type": "image", "path": str(ROOT / "04_cad_3d" / "views" / "side_west.png"), "caption": "Abbildung 2: 3D-Seitenansicht (West) — 800 mm Gas-Mittellinie, Überkopf-WW-Brücke & Ausbläserkamin S-101."},
            {"type": "h1", "text": "3. Liefer- & Leistungsgrenzenmatrix (AN vs. AG)"},
            {"type": "table", "headers": scope_hdr, "rows": scope_rows},
            {"type": "h1", "text": "4. Schnittstellen- & Tie-In-Liste (Battery Limits)"},
            {"type": "table", "headers": ti_hdr, "rows": ti_rows},
            {"type": "h1", "text": "5. Werkstoffe, Fertigung, ZfP, Korrosionsschutz & Dämmung"},
            {"type": "bullets", "items": [
                ["Werkstoffe:", "Gasleitungen (G-CL600/300) & gasdruckfeste WW-Stutzen (WW-CL600): P355NL1 (1.0566, -50 °C); Flansche A350 LF2; Schrauben A320 L7; Vorwärmer-Rohrbündel 1.4571; WW-PN16: P235GH; Skid-Stahlbau S355J2."],
                ["Schweißen & ZfP:", "DIN EN ISO 3834-2; Gas & WW-CL600: 100 % VT + 100 % RT/UT + 10 % MT; Hydrotest 1,43 x PS (HD 100,1 / MD 57,2 / WW-PN16 22,9 barü)."],
                ["Korrosionsschutz:", "Sa 2½ + EP/PUR 3-Schichtsystem nach DIN EN ISO 12944-5 C4 high (NDFT >= 240 µm); Gitterroste feuerverzinkt DIN EN ISO 1461."],
                ["Schall- & Wärmedämmung:", "50 mm akustische Mineralwolle + Alublech auf Gas-MD-Strecke (<= 79,0 dB(A) < 85 dB(A)); 60 mm Wärmedämmung + Alublech auf Vorwärmern & WW-Rohren."],
            ]},
            {"type": "h1", "text": "6. Technisches Leistungsverzeichnis (LV) & Richtpreis-Indikation"},
            {"type": "table", "headers": lv_hdr, "rows": lv_rows, "total_last": True},
            {"type": "h1", "text": "7. Qualitätssicherung, FAT, Transport, ZÜS & Inbetriebnahme"},
            {"type": "bullets", "items": [
                ["FAT im Werk:", "Funktions-, Druck-, Dichtheits- und EMSR-Loop-Test inkl. Auslöseprüfung aller SAV, SBV und 4x W-SAV mit AG und ZÜS (TÜV Süd)."],
                ["Standard-LKW-Transport:", "2 Euro-Sattelzüge 13,6 m (11,40 x 2,45 x 2,25 m; Breite 2,45 m <= 2,55 m StVZO — kein Sondertransport!); 4-Punkt-Kranhub (SWL >= 5 t/Öse)."],
                ["ZÜS-Abnahme & IBN:", "Prüfung vor Inbetriebnahme (BetrSichV § 15 / DVGW G 491), N2-Inertisierung, Druckstaffelung, 72-h-Probebetrieb & vollständige As-Built-Doku (deutsch)."],
            ]},
            {"type": "h1", "text": "8. Offene Punkte / Klärungsliste für das Detail Engineering"},
            {"type": "table", "headers": open_hdr, "rows": open_rows},
            {"type": "h1", "text": "9. Verzeichnis der mitgeltenden Anlagen"},
            {"type": "table", "headers": anl_hdr, "rows": anl_rows},
        ],
    }
    spec_path = TMP / "spec_08_technische_spezifikation.json"
    spec_path.write_text(json.dumps(docx_spec, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"DOCX-Spec geschrieben: {spec_path}")


if __name__ == "__main__":
    main()
