# Prüf-, Qualitäts-, FAT- & Dokumentationsanforderungen (ITP / QAP)

**Projekt:** Gasdruckregelanlage (GDRA) Rinchnach in Skidbauweise (2 × 100 %)  
**Dokument-Nr.:** GDRA-RIN-09-QAP-001 | **Revision:** 0 | **Datum:** 23.12.2026  
**Maßgebliche Regelwerke:** DGRL/PED 2014/68/EU, DVGW G 491:2022-07, DVGW G 495:2015-11, DVGW G 498/G 499, DIN EN 13480-5:2024, DIN EN 12186:2026-02, DIN EN 10204

---

## 1. DGRL / PED 2014/68/EU Konformitätsbewertung & Sachverständige

Die GDRA Rinchnach stellt als vorgefertigte Skidanlage mit Gas (Fluidgruppe 1, gefährlich) und $PS = 63\text{ bar(ü)}$, $DN = 200\text{–}250$ eine **Baugruppe nach Art. 14 der Druckgeräterichtlinie (DGRL / PED 2014/68/EU)** dar:
- **Druckgeräte-Kategorie:** Einzelapparate (`F-101/201`, `W-101/201`) und Sicherheitsausrüstungen (`SDV-101/201`, `PSV-101/201`, `SDV-301/401`, `PSV-301/401`) fallen in **Kategorie IV**; HD-/ND-Gasrohrleitungen (`G100-CS`: $PS \cdot DN = 12.600 > 3.500$; `G40-CS`: $PS \cdot DN = 10.000 > 3.500$) fallen in **Kategorie III** (Tabelle 6 Anhang II PED).
- **Pflicht des Auftragnehmers (AN):** Der AN übernimmt die vollständige Herstellerverantwortung für die **Gesamtbaugruppe** (Konformitätsbewertungsverfahren z. B. **Modul G – Einzelprüfung** oder **Modul B + D/F** unter Einschaltung einer **Benannten Stelle** [TÜV / DEKRA / Bureau Veritas]) einschließlich **EU-Konformitätserklärung** und **CE-Kennzeichnung** der Gesamtanlage.
- **DVGW-Sachverständigenprüfung:** Zusätzlich zur PED-Abnahme sind die prüffähigen Planungsunterlagen (Vorprüfung) sowie die Werks- und Baustellenprüfungen mit dem vom AG benannten **DVGW-Sachverständigen nach G 491 / G 495** abzustimmen.

---

## 2. Inspektions- und Prüfplan (ITP – Inspection & Test Plan)

**Prüfkennzeichen:** **H** = Hold Point (Freigabepunkt – Weiterarbeit erst nach schriftlicher Freigabe) | **W** = Witness Point (Anwesenheitspunkt – Einladung 14 Tage vorab) | **R** = Review (Dokumentenprüfung)

| Phase / Prüfschritt | Prüfgrundlage / Akzeptanzkriterium | Prüfumfang | AN | Ben. Stelle (NoBo) | AG / DVGW-SV |
| :--- | :--- | :-: | :-: | :-: | :-: |
| **1. Design Review & Vorprüfung** | Detail-R&I, 3D-Modell, Isometrien, Festigkeit, PED-Gefahrenanalyse | 100 % | H | H | **H** |
| **2. Werkstoff- & Zeugniskontrolle** | EN 10204 3.1 (bzw. 3.2 wo gefordert), Umstempelbescheinigung, Kerbschlag $-20/-40\,^\circ\text{C}$ | 100 % drucktr. | H | W / R | R |
| **3. Schweißaufsicht, WPQR & Schweißer** | DIN EN ISO 15614-1, EN ISO 9606-1 (PED-anerkannt), Schweißplan & Nahtliste | 100 % | H | H | R |
| **4. Zerstörungsfreie Prüfung (ZfP / NDT)** | EN ISO 17636 (RT), EN ISO 17640 (UT), EN ISO 17638 (MT), EN ISO 17637 (VT); Bewertung EN ISO 5817 **Stufe B** | s. Tabelle § 3 | H | R / W | R |
| **5. Maß-, Ausricht- & Spool-Anprobe** | Maßhaltigkeit CL $800 \pm 3\text{ mm}$, Modul-Trennbreite $\le 2.400\text{ mm}$, Probemontage Loseliefer-Spools | 100 % | H | — | **W** |
| **6. Hydrostatische Festigkeitsprüfung** | DIN EN 13480-5 / DVGW G 491; Haltezeit $\ge 60\text{ min}$ (ab $p_{\text{stab}}$), 0 Druckabfall / 0 Leckage | 100 % (s. § 4) | H | **H** | **W** |
| **7. Trocknung & Pneumatische Dichtheitsprüfung** | Restfeuchte / Taupunkt $\le -10\,^\circ\text{C}$; $p = 1{,}1 \times MOP$ bzw. $5\text{ bar}$ N₂ + Lecksuchspray EN 14291 | 100 % Flansche | H | W | **W** |
| **8. Werks-Funktionsprüfung (FAT)** | Ansprech-/Schließdruck SAV, Monitor, Regler, SBV, **W-SAV (`HON 790`)**, `TCV`-Hub & Fail-Open, Loop-Check bis `JB-01/02` | 100 % | H | W | **H** |
| **9. Korrosionsschutz & Dämmung** | Sa 2½, DFT-Messung ($\ge 250\,\mu\text{m}$), Haftfestigkeit, Porenprüfung Erdübergang, Dämmstärke | 100 % | H | — | W / R |
| **10. Konservierung & Versandfreigabe** | N₂-Inertisierung $0{,}5\text{ bar(ü)}$, Flanschdeckel, Hebeösen-Prüfzeugnis (2×WLL), Packliste | 100 % | H | — | **H** |
| **11. Baustellenabnahme (SAT) & Inbetriebnahme** | Fundamentverankerung, Dichtheitsprüfung unter Betriebsdruck, Warm-Funktionstest, Enddokumentation | 100 % | H | — | **H** |

---

## 3. Umfang der zerstörungsfreien Werkstoffprüfung (ZfP / NDT)

| Rohrklasse / Bauteil | Sichtprüfung (VT) | Durchstrahlung / Ultraschall (RT / UT) | Magnetpulver / Farbeindring (MT / PT) | Bewertungsnorm |
| :--- | :-: | :-: | :-: | :--- |
| **`G100-CS` (Gas HD DN 200 / 100)** – Stumpfnähte | **100 %** | **100 % RT** (oder PAUT) | 100 % an Stutzen / Kehlnähten | EN ISO 5817 **B** |
| **`G40-CS` (Gas ND DN 250 / 200)** – Stumpfnähte | **100 %** | **100 % RT** (oder PAUT) | 100 % an Stutzen / Kehlnähten | EN ISO 5817 **B** |
| **`W100-CS` (Warmwasser HD DN 80)** – Stumpfnähte | **100 %** | **100 % RT** (gasdruckfest!) | 100 % an Stutzen / Kehlnähten | EN ISO 5817 **B** |
| **`G16-VN` (SBV / Abblaseleitungen)** – Stumpfnähte | **100 %** | **25 % RT** (100 % vor SBV) | 10 % (100 % vor SBV) | EN ISO 5817 **B / C** |
| **`W16-CS` (Warmwasser ND DN 100 / 80)** – Stumpfnähte | **100 %** | **10 % RT** (mind. 2 Nähte/Schweißer) | 10 % | EN ISO 5817 **C** |
| **Skid-Stahlbau (HEB 200 Hauptknoten)** | **100 %** | — | 10 % der Hauptknoten | EN ISO 5817 **C** (EXC2/3) |
| **Hebeösen / Padeyes (8 Stück, WLL $\ge 3{,}5\text{ t}$)** | **100 %** | — | **100 % MT** (vor & nach Probebelastung) | EN ISO 5817 **B** |

---

## 4. Druckprüfdrücke & Werksabnahme (FAT-Checkliste)

### 4.1 Hydrostatische Festigkeitsprüfdrücke (DIN EN 13480-5 / DVGW G 491)
Prüfmedium: sauberes Trinkwasser mit Chloridgehalt $< 50\text{ mg/L}$ (Schutz der Edelstahl-Wärmetauscherrohre 1.4571!), Temperatur $\ge +10\,^\circ\text{C}$.

| Prüfabschnitt | Rohrklasse | $DP$ [bar(ü)] | Prüfdruck $STP$ [bar(ü)] | Bemerkung |
| :--- | :-: | :-: | :-: | :--- |
| **Gas Hochdruckseite** (`TI-01` bis `S-101/201` inkl. Filter & Rohrbündel `W-101/201`) | `G100-CS` | 63,0 | **90,0** ($\ge 1{,}43 \times DP$) | Regler/SAV/Manometer ausgebaut oder abgetrennt, soweit $PS$ überschritten |
| **Gas Niederdruckseite** (`S-101/201` bis `TI-02`) | `G40-CS` | 40,0 | **57,2** ($\ge 1{,}43 \times DP$) | SBV `PSV-101/201` abgeblindet |
| **Warmwasser HD-Abschnitt** (Mantel `W-101/201` bis W-SAV `SDV-301/401` + `D-301/401`) | `W100-CS` | 63,0 | **90,0** ($\ge 1{,}43 \times DP$) | Nachweis volle Gasdruckfestigkeit nach DVGW G 499; `PSV-301/401` abgeblindet |
| **Warmwasser ND-Abschnitt** (nach W-SAV über `TCV` bis `TI-03`/`TI-04`) | `W16-CS` | 16,0 | **23,0** ($\ge 1{,}43 \times DP$) | Gemeinsamer Prüfdruck inkl. Hauptsammler bis Gegenflansch |

> **Zwingende Trocknung nach Hydrotest:** Nach der Wasserdruckprüfung sind sämtliche Gasräume vollständig zu entleeren, mit ölfreier trockener Luft bzw. Stickstoff auszublasen und bis zu einem **Taupunkt $\le -10\,^\circ\text{C}$** zu trocknen (Korrosions- & Hydratschutz!).

### 4.2 Verbindliche FAT-Funktionsprüfungen im Werk des AN
1. **Regel- und Sicherheitskette Gas (mit Stickstoff / Druckluft):**
   - Nachweis Sollwert & Schließverhalten Arbeitsregler `PCV-101` ($30{,}0\text{ bar}$) und `PCV-201` ($29{,}2\text{ bar}$) inkl. Hot-Standby-Umschaltung.
   - Nachweis Monitor-Übernahme `PCV-101M/201M` bei $31{,}5\text{ bar(ü)}$.
   - Nachweis SBV-Ansprechdruck `PSV-101/201` bei $32{,}5\text{ bar(ü)}$ (Prüfstandsnachweis Hersteller + Einbauprüfung).
   - Nachweis Gas-SAV-Auslösung `SDV-101/201` bei $34{,}0\text{ bar(ü)}$ (Toleranz AG 2,5 $\le 34{,}85\text{ bar}$), Dichtheit im geschlossenen Zustand, Funktion NAMUR-Endschalter `ZSC-101/201`.
2. **Wasserseitige Sicherheitskette (W-SAV):**
   - Nachweis Ansprechdruck & dichte Absperrung aller 4 **W-SAVs** (`SDV-301A/B`, `SDV-401A/B`, HON 790) bei **$6{,}0\text{ bar(ü)}$** (Prüfdruck beaufschlagt über Prüfanschluss am HD-Abschnitt), Funktion der 4 Endschalter `ZSC-301/401` sowie Alarmpunkt `PT-301/401` ($5{,}0\text{ bar}$).
   - Prüfung Stellverhalten `TCV-301/401` (0–100 % Hub, Kennlinie, **Fail-Open-Test bei Strom-/Signaltrennung**).
3. **EMSR-Kaltprüfung (I/O-Loop-Check & Ex-Prüfung):**
   - Durchgangs-, Isolations- und Funktionstest aller 41 Signale von jedem Feldgerät bis auf die zugeordnete Klemme in `JB-01` / `JB-02` inkl. HART-Konfigurationsprotokoll.
   - Potentialausgleichsmessung ($R < 1\,\Omega$) zwischen allen Apparaten, Rohrleitungen und den 4 Erdungsfahnen `TI-08`.
4. **Spool-Anprobe & Verwiegung:**
   - Probemontage der beiden Skid-Module im Werk inkl. Anprobe der loszuliefernden Verbindungs- und Sammlerspools (Passgenauigkeit garantiert!).
   - **Kranwaagen-Verwiegung** beider fertigen Transportmodule (Sollwert Modul A $\approx 8.559\text{ kg}$, Modul B $\approx 8.468\text{ kg}$) inkl. Bestimmung des tatsächlichen Schwerpunkts (CoG) für die Kranabnahme.

---

## 5. Konservierung, Verpackung & Versand
- **Gasräume:** Befüllung mit trockenem **Stickstoff ($0{,}5\text{ bar(ü)}$ Überdruck)**, Überwachung über Transportmanometer; Warnaufkleber „Achtung – unter Stickstoff-Schutzgas!“.
- **Warmwasserräume:** Vollständig entleert und getrocknet (oder bei Winterversand konserviert mit zugelassenem Glykol-Inhibitorfilm).
- **Öffnungen & Instrumente:** Alle offenen Flansche und Anschweißenden (`TI-01`–`TI-04`) mit stabilen Holz-/Stahl-Schutzkappen (min. 4 Schrauben) verschlossen; empfindliche Manometer/Transmitter stoßgeschützt bzw. in Transportkiste beigelegt.

---

## 6. Anforderungen an die Enddokumentation (As-Built)

Die vollständige Anlagendokumentation in **deutscher Sprache** ist **2 Wochen vor FAT** als Vorabzug und **spätestens 4 Wochen nach SAT** als finale As-Built-Dokumentation zu übergeben (**1 × digital** strukturiert als durchsuchbare PDF + native CAD/Excel-Dateien `.dwg`, `.step`, `.xlsx` sowie **2 × gebundene Papierordner** wetterfest gelabelt):
1. **Konformität & Bescheinigungen:** EU-Konformitätserklärung Gesamtbaugruppe (PED 2014/68/EU + ATEX 2014/34/EU), Prüfbescheinigungen der Benannten Stelle & des DVGW-Sachverständigen, Einzel-CE-Erklärungen aller Apparate und Sicherheitsarmaturen.
2. **As-Built-Zeichnungen & Berechnungen:** R&I-Fließbild, 3D-STEP-Modell, Aufstellungsplan, sämtliche Rohrisometrien mit Schweißnahtnummern, Rohrstatik, Skid-Stahlbaustatik, Hebeösen- & Krananschlagplan, Stromlauf-/Klemmenpläne `JB-01/02`.
3. **Qualitäts- & Werkstoffnachweise (Manufacturing Data Book):** Schweißnahtbuch mit 100 %-Rückverfolgbarkeit (Naht-Nr. $\leftrightarrow$ Schweißer $\leftrightarrow$ WPQR $\leftrightarrow$ Werkstoffzeugnis EN 10204 3.1/3.2 $\leftrightarrow$ ZfP-Bericht RT/UT/MT/VT), Druckprüf-, Trocknungs-, Beschichtungs- und FAT-/SAT-Protokolle, Wiegeschein.
4. **Betriebs-, Wartungs- & Ersatzteilhandbuch:** Inbetriebnahme-, Betriebs-, Umschalt- (Schiene A $\leftrightarrow$ B), Inertisierungs- und Wartungsanleitung nach DVGW G 495, Hersteller-Betriebsanleitungen aller Zukaufkomponenten, Ersatzteil- & Verschleißteilliste mit 2-Jahres-Empfehlung.
