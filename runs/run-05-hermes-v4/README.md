# Gasdruckregelanlage (GDRA) Rinchnach — Basic Engineering (Angebotsgrundlage)

Dieses Repository enthält das vollständige, konsistente und normenkonforme **Basic-Engineering-Paket** als Angebots- und Anfragegrundlage für die **Gasdruckregelanlage (GDRA) Rinchnach in modularer Skidbauweise**.

## Projekteckdaten (Single Source of Truth: `01_auslegung/design_data.json`)

| Parameter | Auslegungswert | Nachweis / Quelle |
| :--- | :--- | :--- |
| **Standort & Aufstellung** | 94269 Rinchnach (Bayerischer Wald, 565 m ü. NN), freie Außenaufstellung auf flachem Betonfundament | `-20 bis +35 °C`, Schnee Zone 3 (`3,00 kN/m²`), Wind Zone 1 (`0,50 kN/m²`), Frost `1,20 m` |
| **Medium & Durchsatz** | Erdgas H nach DVGW G 260 (`Hs,n = 11,26 kWh/Nm³`), **5 – 15 kg/s** (`23.257 – 69.771 Nm³/h`) | **2 × 100 % Redundanz** (Schiene A aktiv `30,0 barü`, Schiene B Standby `29,5 barü`) |
| **Druckregelung** | Eingang `40 – 60 bar(ü)` (`MOPu 60 / DPu 70`) → Ausgang `30,0 bar(ü)` konst. (`MOPd 35 / DPd 40`) | `Reflux 819 + DB/819` DN 150 Cl.600 + Monitor/SAV `Reflux 819/M + SB/82` + SBV `VS/AM 58` |
| **Gasvorwärmung & W-SAV** | `2 × 900 kW` Rohrbündel-WT (`TEMA BES`, gasdruckfester Mantel `PS 70 bar`, `A = 26,14 m²`, `+25,2 %`) | **MEG 42 Gew.-%** (`-26 °C` Gefrierpkt., `90/70 °C`, `43,0 m³/h`), **4× HEAT W-SAV SV 422** (`6,0 barü`, DVGW G 499), **2× SAMSON 3241** TCV |
| **Schallschutz** | `109,0 dB(A)` ungedämpft → `94,0 dB(A)` mit `DB/819` → **`79,0 dB(A)`** mit `50 mm` Schallisolierung (Fall A, 1 m) | IEC / DIN EN 60534-8-3:2011 (`< 85 dB(A)` Arbeitsschutz; Nominalbetrieb `74,0 dB(A)`) |
| **Skid- & Transportkonzept** | **2 Standard-LKW-Module** à **`11,40 × 2,45 × 2,25 m`** (`<= 2,55 m` StVZO, **kein Sondertransport!**) | Rohrmittenhöhe Gas **`CL = 800 mm`** über OKF; 1,60 m Wartungsgang; HEB 200/160 (`S355J2`) |
| **Gewichte & Fundament** | Trocken **`18.707 kg`** (Skid A `8.075 kg`, Skid B `7.954 kg`, Feld `2.678 kg`) \| Betrieb `19.821 kg` \| Hydro `21.627 kg` | Bauseitige Betonplatte `12,20 × 6,30 × 0,35 m` (`C30/37`, Bodenpressung `15,0 kN/m² << 100`) |
| **Budget-Indikation (AACE Cl. 4)** | **818.500 € netto** Lieferumfang AN + 10 % Reserve = **900.350 € netto** (±25 %, unverbindlich) | Ohne bauseitiges Fundament, Heizhaus/Wärmeerzeugung & Tiefbau |

---

## Ordner- & Dokumentenverzeichnis

| Ordner / Datei | Dokument-Nr. | Beschreibung |
| :--- | :--- | :--- |
| **`01_auslegung/`** | | **Verfahrenstechnische, hydraulische, Festigkeits-, Sicherheits- & Statikberechnungen** |
| `01_auslegung/berechnungsbericht.pdf` / `.docx` | `GDRA-RIN-CALC-001` | Vollständiger Auslegungs- & Berechnungsbericht inkl. 4 Engineering-Diagrammen (300 DPI) |
| `01_auslegung/calc_01_gas_thermo.py` (`out_01_*.json`) | — | Realgas-Thermodynamik (CoolProp/PR, DVGW G 260, JT-Abkühlung, 4 Lastfälle, MEG 42 %) |
| `01_auslegung/calc_02_hydraulics_piping.py` (`out_02_*.json`) | — | Wanddicken (DIN EN 13480-3:2024-12), Gas-/WW-Hydraulik, Vorwärmer TEMA BES & TCV 3241 |
| `01_auslegung/calc_03_regulator_safety_noise.py` (`out_03_*.json`) | — | Druckstaffelung (DVGW G 491), Reflux 819 Sizing (EN 334), SBV, Schall (IEC 60534-8-3:2011), PED/ATEX |
| `01_auslegung/calc_04_skid_structural_layout.py` (`out_04_*.json`) | — | Parametrisches Skid-Layout, HEB 200 Kranhub-Nachweis, Gewichte, Fundament & Transport |
| `01_auslegung/design_data.json` | — | Konsolidierte **Single-Source-of-Truth**-Datenbasis für alle Zeichnungen, Listen & Berichte |
| `01_auslegung/charts/*.png` | — | 4 hochauflösende Matplotlib-Auslegungsdiagramme (300 DPI) |
| **`02_fliessbild/`** | | **R&I-Fließbild (P&ID)** |
| `02_fliessbild/ri_fliessbild.dwg` / `.pdf` / `.dxf` | `GDRA-RIN-PID-001` | Normgerechtes P&ID (A1, DIN EN ISO 10628-2 / 62424 / 5457 / 7200) für Gas, WW & W-SAV |
| **`03_komponenten/`** | | **Komponentenauswahl & Original-Herstellerdatenblätter** |
| `03_komponenten/komponentenauswahl.md` / `.pdf` | `GDRA-RIN-CMP-001` | Herstellervergleich & Auswahlbegründung für alle 10 Hauptkomponentengruppen |
| `03_komponenten/datenblaetter/*.pdf` (13 PDFs) | — | Originaldatenblätter: Pietro Fiorentini, HEAT SV 422, SAMSON 3241, Böhmer, RMA, LESER, WIKA |
| **`04_cad_3d/`** | | **Kollisionsgeprüftes 3D-CAD-Skidmodell (SolidCraft B-Rep)** |
| `04_cad_3d/gdra_skid.step` / `.glb` / `.sc` | `GDRA-RIN-3D-001` | Parametrisches 3D-B-Rep-Modell (**73 Körper, 169 Paare geprüft, 0 Kollisionen!**) |
| `04_cad_3d/views/*.png` (5 Ansichten) | — | Hochauflösende 3D-Ansichten (`iso`, `top`, `front`, `side_west`, `iso_ww_detail`) |
| **`05_zeichnungen_2d/`** | | **2D-Aufstellungsplan (Draufsicht & Querschnitt)** |
| `05_zeichnungen_2d/draufsicht.dwg` / `.pdf` / `.dxf` | `GDRA-RIN-GA-001` | Maßstäbliche Draufsicht M 1:25 + Querschnitt A-A M 1:35 (A1, Maße, ATEX, Wartungszonen) |
| **`06_isometrie/`** | | **Rohrisometrie Strang A** |
| `06_isometrie/isometrie_strang_a.dwg` / `.pdf` / `.dxf` | `GDRA-RIN-ISO-001` | Normgerechte 30°-Isometrie nach DIN EN ISO 6412-2 (A2) inkl. Schweißnähten W01–W14 & MTO |
| **`07_listen/`** | | **Strukturierte Excel-Listen & Mengengerüst** |
| `07_listen/armaturen_geraeteliste.xlsx` | `GDRA-RIN-LST-001` | 8-Reiter-Arbeitsmappe mit geprüften Live-Formeln (Geräte, Armaturen, EMSR, MTO, Stahlbau, Budget) |
| **`08_angebotsgrundlage/`** | | **Angebotsreife Technische Spezifikation & Leistungsverzeichnis** |
| `08_angebotsgrundlage/technische_spezifikation.pdf` / `.docx` | `GDRA-RIN-SPEC-001` | Vollständige Anfrageunterlage, Liefergrenzenmatrix (AN/AG), Tie-Ins, LV Pos. 1.0–10.0 & Offene Punkte |
| **`scripts/`** | — | Vollständig reproduzierbare Generierungs- & QA-Prüfskripte für Zeichnungen, Excel, Charts & Berichte |

---

## Reproduzierbarkeit & Qualitätssicherung

Alle Berechnungen und Generatoren können mit der Projektspezifischen Python-Umgebung (`.venv`) reproduziert und gegen das automatisierte Konsistenz-Audit geprüft werden:

```bash
# 1. Alle 4 Berechnungsmodule + Single-Source-of-Truth design_data.json neu rechnen
.venv/Scripts/python.exe 01_auslegung/calc_01_gas_thermo.py
.venv/Scripts/python.exe 01_auslegung/calc_02_hydraulics_piping.py
.venv/Scripts/python.exe 01_auslegung/calc_03_regulator_safety_noise.py
.venv/Scripts/python.exe 01_auslegung/calc_04_skid_structural_layout.py

# 2. Konsistenz-, Vollständigkeits- & PDF-Qualitätsprüfung ausführen
.venv/Scripts/python.exe scripts/audit_project.py
```
