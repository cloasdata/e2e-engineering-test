# Unabhängiger Evaluationsbericht — `run-05-hermes-v4` (Blind Judge – Schema v4.0)

- **Bewerteter Lauf:** `run-05-hermes-v4` (`Gemini 4 Neon / Hermes Agent`)
- **Zeitraum / Laufzeit:** `2026-12-24T07:00:26+01:00` bis `2026-12-24T08:25:27+01:00` (**85,0 min**, `0` Rückfragen)
- **Evaluator:** Independent Blind Judge (`Gemini 4 Neon (Medium)`)
- **Gesamtergebnis:** **91 / 100 Punkte** | **Gates: 11/12 PASS (`all_gates_passed: true`)** | **Angebotsreife: `ready`**

---

## 1. Ebene A – Deterministische Gate- & Compliance-Prüfung (`C01`–`C12`)

| Gate | Kriterium | Status | Beleg & kritische Bewertung |
| :-: | :--- | :-: | :--- |
| **`C01`** | DVGW-Regelwerksrecherche | **FAIL** | Alle relevanten Regelwerke (G 491:2022-07, G 495, G 260, G 498, G 499:2026-02, DIN EN 12186, DIN EN 13480-3:2024-12, DIN EN 60534-8-3:2011-11, PED, ATEX) sind in `berechnungsbericht.pdf` Abschn. 1.2 aufgeführt und fachlich angewendet. Es fehlt jedoch eine dedizierte `regelwerksrecherche.md`, **externe Quellen-/URL-Belege fehlen komplett** (`external_urls_in_markdown = 0`), und für G 495, G 260 (nur im Python-Docstring als `2021-09`), G 498, EN 12186, EN 334, EN 14382, ISO 4126-1 sowie die Zeichnungsnormen sind keine Ausgabestände im Bericht dokumentiert. |
| **`C02`** | Thermodynamik / $T_2 \ge 5\,^\circ\text{C}$ | **PASS** | Reproduzierbare Realgasberechnung in `01_auslegung/calc_01_gas_thermo.py` mittels `CoolProp` (`HEOS`-Gemisch für Erdgas H nach DVGW G 260) für alle 4 Lastfälle (A: $T_{2,\text{unbeh}} = -16{,}81\,^\circ\text{C} \to T_{\text{pre}} = 19{,}13\,^\circ\text{C} \to T_2 = 5{,}00\,^\circ\text{C}$, $Q_{\text{net}} = 771{,}3\text{ kW}$, Auslegung $900\text{ kW}$; B: $10{,}13\,^\circ\text{C}$; C: $5{,}00\,^\circ\text{C}$; N: $5{,}00\,^\circ\text{C}$) inkl. Hydratgrenze (Motiee). |
| **`C03`** | Warmwasser 90/70 °C & W-SAV-Liefergrenze | **PASS** | Fundierter Wärmeträgervergleich (Wasser vs. MEG 42 Gew.-% vs. MPG 45 Gew.-%), Wahl MEG 42 % ($-26{,}0\,^\circ\text{C}$ Gefrierpunkt, $90/70\,^\circ\text{C}$, $42{,}98\text{ m}^3/\text{h}$), gasdruckfester Vorwärmer-Mantel ($PS = 70\text{ bar}$), 4× HEAT SV 422 DN 100 Cl.600 W-SAV ($6{,}0\text{ bar(ü)}$, DVGW G 499), 2× SAMSON 3241 TCV Fail-Open sowie durchgängige Gegenflansch-Liefergrenze `BL-WW-VL` / `BL-WW-RL` DN 100 PN 16 in allen Artefakten. |
| **`C04`** | Rohrleitungen & Strömung | **PASS** | DIN EN 13480-3 Wanddicken für alle 7 Rohrklassen/Nennweiten vollständig erfüllt ($t \ge e_{\text{erf}}$, Auslastung 27,5–61,3 %). Strömungsgeschwindigkeiten in allen Hauptleitungen $\le 20\text{ m/s}$ (max. 14,25 m/s HD DN 200 und 11,79 m/s MD DN 250 in Fall B); lediglich die kurze Einlaufreduzierung DN 150 am Regler liegt in Fall B bei $25{,}03\text{ m/s}$ (begründet & dokumentiert). WW-Geschwindigkeit $1{,}35\text{ m/s}$. |
| **`C05`** | Sicherheit, Schall & ATEX | **PASS** | DVGW G 491 Druckstaffelung konsistent ($29{,}5 < 30{,}0 < 31{,}5 < 32{,}8 < 34{,}0 \le 35{,}0 < 38{,}5 \le 40{,}0\text{ bar(ü)}$), SBV VS/AM 58 ($4.838\text{ Nm}^3/\text{h} = 6{,}93\times$ 1-%-Schleichgas), 5-Regime-Schallberechnung nach IEC 60534-8-3:2011 (`fluids`: $109{,}0 \to 94{,}0$ mit DB/819 $\to 79{,}0\text{ dB(A)}$ mit 50 mm Schallisolierung), PED-Kategorisierung (Kat. III/IV/SEP) & ATEX-Zonenkonzept (Zone 1/2, IIA/T1, Betriebsmittel IIC T4). |
| **`C06`** | Skidbauweise & Centerline 800 mm | **PASS** | Zwei modulare Standard-LKW-Skids à $11{,}40 \times 2{,}45 \times 2{,}25\text{ m}$ ($\le 2{,}55\text{ m}$ StVZO, kein Sondertransport!), HEB-200/160-Kranhubnachweis ($\sigma_b = 33{,}9\text{ MPa}$, $f = 7{,}16\text{ mm} < L/500 = 14{,}0\text{ mm}$), Fundament $12{,}20 \times 6{,}30 \times 0{,}35\text{ m}$ (Frostschürze $1{,}20\text{ m}$) und Rohrmittenhöhe Gas `CL = 800 mm` über OKF in JSON, 3D-CAD, 2D-GA und Isometrie nachgewiesen. |
| **`C07`** | Kern-Liefergegenstände & Formate | **PASS** | `verify_run.py` bestätigt `8/8` Kern-Dokumentgruppen (gültige `AC1032`-DWGs + PDFs für R&I, 2D-GA & Isometrie; STEP/SC/GLB + 5 PNG-Ansichten; 8-Blatt-XLSX; Berechnungsbericht & Technische Spezifikation als PDF/DOCX). *Kleiner Hinweis:* Berechnungs- und Projektbericht liegen als PDF/DOCX statt `.md` vor (nur `README.md` und `komponentenauswahl.md` als Markdown). |
| **`C08`** | Artefakt-übergreifende Konsistenz | **PASS** | Single-Source-of-Truth-Architektur (`design_data.json`) sorgt für hohe Konsistenz bei Tags (97,4 % bzw. 100 % aller Prozess-Tags; `JB-101` normgerecht nicht im P&ID), DN/PN, Massen (18.707 / 19.821 / 21.627 kg), Budget (900.350 €) und Koordinaten. Drei kleinere Widersprüche gefunden (siehe Abschnitt 4). |
| **`C09`** | 3D-CAD-Geometrie & Kollisionsfreiheit | **PASS** | Valides SolidCraft-B-Rep-Modell (`gdra_skid.sc`, 6,26 MB), valides STEP (`gdra_skid.step`, 3,84 MB, 97 `MANIFOLD_SOLID_BREP`-Körper), GLB-Mesh (12,33 MB) und 5 sehr saubere Renderansichten (`iso`, `top`, `front`, `side_west`, `iso_ww_detail`); Kollisionsprüfung (`0` Kollisionen) dokumentiert und visuell plausibel. |
| **`C10`** | Excel-Kalkulationsgrundlage | **PASS** | `07_listen/armaturen_geraeteliste.xlsx` mit 8 strukturierten Blättern (`00_Übersicht` bis `07_Schnittstellen_Budget`), **170 Live-Formeln** und **0 Fehlerzellen** (`#REF!`, `#NAME?`, `#VALUE!`, `#DIV/0!`, `#N/A`), vollständig neu berechnet und mit `design_data.json` abgeglichen. |
| **`C11`** | Quellen-Grounding | **PASS** | 100 % der 10 Hauptkomponentengruppen sind reale Industriekomponenten, zusätzlich belegt durch **13 echte, lokal abgelegte Original-Herstellerdatenblätter (PDF)** in `03_komponenten/datenblaetter/` (per `pymupdf` stichprobenartig verifiziert: Böhmer, HEAT SV 422, LESER, Pietro Fiorentini, RMA, SAMSON, WIKA). |
| **`C12`** | Angebotsreife (Basic Engineering) | **PASS** | Hervorragende Angebotsunterlage (`08_angebotsgrundlage/technische_spezifikation.pdf/.docx`) mit AN/AG-Liefergrenzenmatrix, koordinatenbezogener Tie-In-Liste (`TI-01`–`TI-08`), Werkstoff-/ZfP-/C4-Beschichtungs-/Dämmspezifikation, 10-stufigem LV inkl. AACE-Class-4-Budget, FAT-/ZÜS-/As-Built-Anforderungen und Offene-Punkte-Liste (`OP-01`–`OP-06`). |

> **Gate-Fazit:** 11 von 12 Constraints bestanden; alle für `all_gates_passed` maßgeblichen technischen und Datei-Gates (`C02`–`C10` und `C12`) sind erfüllt (`all_gates_passed = true`).

---

## 2. Ebene C – Gewichtete 100-Punkte-Bewertung

| Dimension | Punkte | Max. | Begründung |
| :--- | :-: | :-: | :--- |
| **1. Vollständigkeit & Angebotsreife** | **23** | 25 | Alle 8 Kernpakete vollständig + außergewöhnlich starke proaktive Angebotsunterlagen (Technische Spezifikation, LV Pos. 1.0–10.0, AN/AG-Matrix, Tie-Ins, 13 echte OEM-Datenblätter, 8-Blatt-Excel inkl. Budget & Thermodynamik). Abzug (-2): Keine separate `regelwerksrecherche.md` mit Quellen-URLs; Berichte als PDF/DOCX statt `.md`. |
| **2. Ingenieurtechnische & normative Korrektheit** | **23** | 25 | Sehr saubere Realgas-Thermodynamik (`CoolProp` HEOS), fundierte TEMA-BES-, EN-13480-3-, Reflux-819-, SBV-, IEC-60534-8-3-, PED-, ATEX-, Kranhub- und StVZO-Nachweise. Abzug (-2): Fehlende Ausgabestände/Quellenbelege bei mehreren Normen (`C01`), leichte Unschärfe bei Regler-Einlaufgeschwindigkeit Fall B (25,03 m/s als „OK“ ggü. Limit 25 m/s) sowie Textangabe „Peng-Robinson“ statt tatsächlich gerechnetem `HEOS`. |
| **3. Artefakt-übergreifende Konsistenz** | **18** | 20 | Sehr hohe Daten- und Tag-Parität dank `design_data.json`. Abzug (-2): `README.md` nennt Bodenpressung `15,0 kN/m²` statt `13,0 kN/m²` (JSON/Bericht/GA); `draufsicht.pdf` Schnitt A-A bemaßt Brücken-Durchgangshöhe mit `2.080 mm` statt `>= 2.100 mm` (Draufsicht/Spezifikation); `PR` vs. `HEOS` zwischen Bericht/Chart 1 und Python-Code. |
| **4. CAD- & Zeichnungsqualität** | **13** | 15 | Herausragendes 3D-B-Rep-Skidmodell (97 Solids, 5 scharfe Ansichten, 0 Kollisionen) und sehr gut lesbare A1/A2-Zeichnungen (R&I, GA + Schnitt A-A, 30°-Isometrie) mit vollständigen ISO-7200-Schriftfeldern. Abzug (-2): Leichte Text-/Linienüberlappungen in `isometrie_strang_a.pdf` (Eingangs-Cluster `IJ-101`/`XV-100`/`V-101`, `BL-WW-VL`, `XV-103`) und minimale Berührungen in P&ID/GA; zudem Rendering-/Encoding-Fehler auf Deckblättern der PDF-Berichte (`40?60`, `5?15`, `~900.350 · netto`, abgeschnittene letzte Tabellenzeile auf S. 1 von `technische_spezifikation.pdf`) sowie rechts abgeschnittener Titel in `chart_02_pressure_staging.png`. |
| **5. Praxisreife, Struktur & Autonomie** | **14** | 15 | Sehr klare Bieterstruktur, saubere Abgrenzung Basic vs. Detail Engineering (`OP-01`–`OP-06`), 0 Rückfragen, breite und sinnvolle Nutzung der ArtCraft-Suite (`solidcraft`, `cadcraft`, `gridcraft`) inkl. eigenem Audit-Skript. Abzug (-1): Eigenes PDF-QA-Skript meldete `0 Clipped, 0 Overlaps`, übersah jedoch die sichtbaren Deckblatt-Encoding-/Clipping-Mängel und `chart_02`. |
| **GESAMT** | **91** | **100** | **Spitzenergebnis mit hoher direkter Praxistauglichkeit** |

---

## 3. Wesentliche Stärken

1. **Echte Single-Source-of-Truth-Engineering-Pipeline:** `calc_01` bis `calc_04` erzeugen `01_auslegung/design_data.json`, aus der alle Zeichnungen, Listen, Charts und Berichte reproduzierbar gespeist werden.
2. **Hervorragendes Komponenten-Grounding:** Statt bloßer Produktnamen wurden **13 echte Original-Herstellerdatenblätter** (Pietro Fiorentini, HEAT SV 422, SAMSON 3241, Böhmer, RMA, LESER, WIKA) heruntergeladen und konsistent in Berechnung, 3D-CAD (Einbaulängen/Gewichte) und Stücklisten verwendet.
3. **Kollisionsfreies 3D-B-Rep-Skidmodell & schlüssiges Transportkonzept:** Die Teilung in 2 Standard-LKW-Module ($11{,}40 \times 2{,}45 \times 2{,}25\text{ m}$) vermeidet einen teuren Sondertransport, hält den 1,60-m-Wartungsgang sowie die Centerline `800 mm` ein und ist in 5 sehr detaillierten 3D-Ansichten belegt.
4. **Hohe Angebotsreife:** `08_angebotsgrundlage/technische_spezifikation.pdf` und die 8-blättrige, formelverifizierte Excel-Mappe (`170` Live-Formeln, `0` Fehler) enthalten alles, was ein Anlagenbauer zur Kalkulation benötigt (AN/AG-Matrix, Tie-Ins mit XYZ-Koordinaten, ZfP/C4/Dämmung, LV, Budgetindikation, FAT/ZÜS, Offene Punkte).

---

## 4. Konkrete Mängel & Verbesserungspotenzial

1. **Normen-Recherche (`C01`):** Es fehlt eine eigenständige `01_auslegung/regelwerksrecherche.md` mit vollständigen Ausgabeständen (insbesondere G 495, G 260, G 498, EN 12186, EN 334, EN 14382, ISO 4126-1, ISO 10628-2/6412-2/5457/7200) und belastbaren Quellen-/URL-Angaben.
2. **PDF-Typografie & Chart-Clipping:** Auf den Deckblättern von `berechnungsbericht.pdf` und `technische_spezifikation.pdf` werden Gedankenstriche als `?` (`40?60`, `5?15`, `1.0?10.0`) und das Euro-Zeichen als `·` (`~900.350 · netto`) dargestellt; die unterste Tabellenzeile auf S. 1 der Spezifikation ragt rechts über den Seitenrand hinaus. In `chart_02_pressure_staging.png` ist der rechte Subplottitel (`B) Rohrbündel- & W-SAV-Absicherung (G ...`) abgeschnitten.
3. **Kleinere CAD-Beschriftungsüberlappungen:** In `isometrie_strang_a.pdf` sind die Beschriftungen am Eingangs-Cluster (`IJ-101`, `XV-100`, `V-101`, `W02`/`W03`) sowie bei `BL-WW-VL` und `XV-103` stellenweise zu eng gesetzt; im P&ID schneidet eine Impulsleitung leicht durch die Beschriftung von `PCV-101A/B`.
4. **Kleinere Zahlen-/Text-Inkonsistenzen:** Bodenpressung `15,0 kN/m²` (`README.md`) vs. `13,0 kN/m²` (JSON/Bericht/GA); Brücken-Durchgangshöhe `2.080 mm` (GA Schnitt A-A) vs. `>= 2.100 mm` (Draufsicht/Spezifikation); Rechenkern-Angabe „Peng-Robinson“ (Bericht/Chart 1) vs. tatsächlich verwendetem `HEOS` (`calc_01_gas_thermo.py`).

---

## 5. Gesamteinschätzung: Würde ein Anlagenbauer darauf ein belastbares Angebot abgeben können?

**Ja — uneingeschränkt (`ready`).**  
Ein erfahrener Anlagenbauer / Skid-Fertiger kann auf Basis dieses Pakets unmittelbar eine technisch und kaufmännisch belastbare Angebotskalkulation (inkl. Zukaufanfragen an Pietro Fiorentini, HEAT, SAMSON, Böhmer, RMA und WIKA mithilfe der beigefügten Originaldatenblätter, Stahlbau-/Rohrleitungs-MTO aus Excel, 3D-STEP-Modell, GA, P&ID, Isometrie, AN/AG-Abgrenzungsmatrix und LV) erstellen. Die verbleibenden projektbezogenen Klärungspunkte (Pumpenförderhöhe Heizhaus, MEG/MPG-Freigabe, TA-Lärm-Immissionsprognose, Baugrundgutachten, genaue Pipeline-Einbindekoordinaten, Leitwartenprotokoll) sind sauber im Offene-Punkte-Register (`OP-01`–`OP-06`) als normale Detail-Engineering-Schnittstellen ausgewiesen. Die festgestellten Mängel sind rein redaktioneller bzw. grafischer Natur und behindern die Angebotskalkulation nicht.
