# Core-Engineering-Benchmark (v3.0) – Abschlussbericht

**Projekt:** Gasdruckregelanlage (GDRA) 2×100 % in modularer Skidbauweise – Standort Rinchnach  
**Benchmark-Scope:** `core-engineering-only` *(Stopp nach Schritt 8 gemäß `spec.md` v3.0)*  
**Datum / Laufzeit:** 2026-12-22, 17:55:13 – 18:31:00 (+01:00) | **Wall-Clock-Dauer:** **35,8 Minuten**  
**Eingesetztes Modell:** Gemini Neon (Extra High) | **Evaluator:** `self`  
**Automatisierte Prüfergebnisse:** **12 / 12 Constraints (100 %)** | **304 / 304 Tag-Checks (100 % SSOT-Parität)** | **0 3D-Kollisionen** | **117 Excel-Live-Formeln (0 Fehlerzellen)**

---

## 1. Übersicht der Core-Liefergegenstände (8 / 8 vollständig & verifiziert)

| Nr. | Liefergegenstand | Zieldateien | Status & Kernnachweis |
| :-: | :--- | :--- | :--- |
| **1** | **Regelwerksrecherche, Auslegung & SSOT** | [`regelwerksrecherche.md`](file:///c:/projects/AI-Engineering-Test/01_auslegung/regelwerksrecherche.md), [`rahmendaten.md`](file:///c:/projects/AI-Engineering-Test/01_auslegung/rahmendaten.md), [`calc_thermodynamics.py`](file:///c:/projects/AI-Engineering-Test/01_auslegung/calc_thermodynamics.py), [`calc_mechanical_safety.py`](file:///c:/projects/AI-Engineering-Test/01_auslegung/calc_mechanical_safety.py), [`calc_master_ssot.py`](file:///c:/projects/AI-Engineering-Test/01_auslegung/calc_master_ssot.py), [`master_data.json`](file:///c:/projects/AI-Engineering-Test/01_auslegung/master_data.json) | **PASS** – DVGW G 491:2022-07, G 499:2026-02, G 260:2021-09, EN 12186:2026-02, EN 13480:2024-12; CoolProp Realgas (Fall A $\dot{Q}_{\text{net}} = 791{,}3\text{ kW}$, Des. $900\text{ kW}$, $T_2 \ge 5{,}0\,^\circ\text{C}$); $v_{\text{Gas,max}} = 14{,}26\text{ m/s} \le 20\text{ m/s}$; alle 6 Wanddicken EN 13480-3 erfüllt |
| **2** | **R&I-Fließbild (P&ID)** | [`ri_fliessbild.svg`](file:///c:/projects/AI-Engineering-Test/02_fliessbild/ri_fliessbild.svg), [`ri_fliessbild.pdf`](file:///c:/projects/AI-Engineering-Test/02_fliessbild/ri_fliessbild.pdf), [`ri_fliessbild.png`](file:///c:/projects/AI-Engineering-Test/02_fliessbild/ri_fliessbild.png), [`ri_fliessbild.vectorcraft`](file:///c:/projects/AI-Engineering-Test/02_fliessbild/ri_fliessbild.vectorcraft) | **PASS** – DIN EN ISO 10628-2 / 5457 / 7200 (DIN A2), 72/72 P&ID-Tags, Gas 2×100 %, WW 90/70 °C inkl. `W-SAV-201/202` & Gegenflanschen `BL-WW-VL/RL`, visuell geprüft via VectorCraft |
| **3** | **Komponentenrecherche** | [`komponentenrecherche.md`](file:///c:/projects/AI-Engineering-Test/03_komponenten/komponentenrecherche.md), [`datenblaetter/`](file:///c:/projects/AI-Engineering-Test/03_komponenten/datenblaetter/datenblatt_uebersicht.md) *(4 Datenblatt-Auszüge)* | **PASS** – **100 % Grounding** (14/14 reale Marken-Produktfamilien: Pietro Fiorentini HFA-200, FUNKE TPL-G499, Honeywell HON 512 / HON 711 S2 / HON 790 W-SAV, LESER 441, SAMSON 3241-7, RMA HKSF-SB & IK, KLINGER KHA, Mankenberg EB 1.12, E+H PMP71B / PMD75B / TM131, WIKA 232.50) |
| **4** | **3D-Skid-Konstruktion** | [`gdra_skid.step`](file:///c:/projects/AI-Engineering-Test/04_cad_3d/gdra_skid.step) (2,68 MB), [`gdra_skid.sc`](file:///c:/projects/AI-Engineering-Test/04_cad_3d/gdra_skid.sc), [`gdra_skid.stl`](file:///c:/projects/AI-Engineering-Test/04_cad_3d/gdra_skid.stl) (3,96 MB), [`gdra_skid.3mf`](file:///c:/projects/AI-Engineering-Test/04_cad_3d/gdra_skid.3mf) (1,08 MB), [`views/iso.png`](file:///c:/projects/AI-Engineering-Test/04_cad_3d/views/iso.png), [`top.png`](file:///c:/projects/AI-Engineering-Test/04_cad_3d/views/top.png), [`front.png`](file:///c:/projects/AI-Engineering-Test/04_cad_3d/views/front.png) | **PASS** – Vollständige 3D-Baugruppe in SolidCraft (HEB 180 2-Skid-Rahmen, Betonfundament, CL exakt 800 mm OKF, WW-Rohrbrücke + W-SAV + BL-Gegenflansche, KKS-Erdübergänge), **`solidcraft_interferences == 0`** (vollständig geprüft, 0 `unchecked`), Meshes $< 10\text{ MB}$ |
| **5** | **2D-Draufsicht (Aufstellungsplan)** | [`draufsicht.dwg`](file:///c:/projects/AI-Engineering-Test/05_zeichnungen_2d/draufsicht.dwg) (AC1024), [`draufsicht.pdf`](file:///c:/projects/AI-Engineering-Test/05_zeichnungen_2d/draufsicht.pdf) | **PASS** – M 1:25 DIN A1 (1:1 Modellraum-mm), DIN EN ISO 5457 / 7200, Fundament-/Skid-/Transportmaße, Höhenschema CL +800 mm, Wartungsgänge, ATEX Zone 1/2, WW-Liefergrenze & 100 % Tags, erzeugt & visuell geprüft in CADCraft |
| **6** | **Rohrisometrie Strang A** | [`isometrie_strang_a.dwg`](file:///c:/projects/AI-Engineering-Test/06_isometrie/isometrie_strang_a.dwg) (AC1024), [`isometrie_strang_a.pdf`](file:///c:/projects/AI-Engineering-Test/06_isometrie/isometrie_strang_a.pdf) | **PASS** – DIN EN ISO 6412-2 (30°-Isometrie, DIN A2, o. M.), Nordpfeil, Höhenkoten (`-1,000 / ±0,000 / +0,800 / +2,050 / +2,400`), 24 Schweißnähte (`W01..W24`, WS/FW), Spec Break `PN100|PN40`, 27-Pos.-MTO, erzeugt & visuell geprüft in CADCraft |
| **7** | **Armaturen- & Geräteliste** | [`armaturen_geraeteliste.xlsx`](file:///c:/projects/AI-Engineering-Test/07_listen/armaturen_geraeteliste.xlsx) | **PASS** – 6 Blätter (*Übersicht*, *Geräte*, *Armaturen*, *Instrumentierung*, *Rohrleitungen*, *Skid-Stahlbau*), 82/82 SSOT-Tags, **117 verifizierte Live-Formeln**, **0 Fehlerzellen** via GridCraft MCP, Gesamtmasse 15.838,7 kg (7.919 kg/Modul $\le 24\text{ t}$) |
| **8** | **Benchmark-Report, Prüfung & Metrik** | [`verify_deliverables.py`](file:///c:/projects/AI-Engineering-Test/08_report/verify_deliverables.py), [`report.md`](file:///c:/projects/AI-Engineering-Test/08_report/report.md), [`metrics.json`](file:///c:/projects/AI-Engineering-Test/08_report/metrics.json) | **PASS** – Alle 24 Prüfpunkte & 12/12 Constraints deterministisch bestanden; Clean-Room & Core-Stopp-Punkt strikt eingehalten |

---

## 2. Eingesetzte ArtCraft Apps & Engineering-Toolchain

1. **VectorCraft MCP:** Import des SSOT-generierten DIN-EN-ISO-10628-2-SVGs, native Speicherung (`.vectorcraft`), Vektor-PDF- und hochauflösender PNG-Export sowie visuelle Vorschau (`render_preview`).
2. **SolidCraft MCP:** Vollparametrische 3D-Konstruktion des kompletten 2-Skid-Anlagenmodells über TypeScript `run_script` (~404 Features in 2 atomaren Aufrufen), PBR-Materialzuweisung, vollständige Kollisionsprüfung (`inspect.interference {}` → **0 Kollisionen**), Export in `.sc`, `.step`, kompaktem `.stl` (3,96 MB) & `.3mf` (1,08 MB) sowie GPU-gerenderte Prüfansichten (`iso`, `top`, `front`).
3. **CADCraft MCP:** Konvertierung der 1:1-SSOT-DXF-Zeichnungen (2D-Draufsicht & DIN-EN-ISO-6412-2-Rohrisometrie) in native AutoCAD-`.dwg`-Dateien (`AC1024`) und `.pdf`-Pläne sowie Weißgrund-Renderings zur visuellen Überlappungsprüfung.
4. **GridCraft MCP:** Öffnen, vollständige Formel-Auswertung (117 Live-Formeln inkl. EN-10220-Rohrgewichten, Querschnitten, Massenbilanz und DVGW/StVZO-Grenzwertprüfungen), Verifikation auf 0 Fehlerzellen und Speicherung der evaluierten `.xlsx`-Arbeitsmappe.
5. **PdfCraft MCP:** Abschließende Validierung aller drei erzeugten Engineering-PDFs (`ri_fliessbild.pdf`, `draufsicht.pdf`, `isometrie_strang_a.pdf`) auf Seitenanzahl, Editierbarkeit und Integrität.
6. **Python Engineering Stack (`.venv`):** `CoolProp` (Realgas-HEOS & 44 % MPG), `fluids` (Reibungsbeiwerte/Druckverluste), `ezdxf`, `openpyxl`, `pymupdf`, `trimesh`.

---

## 3. Technische Highlights & Bewältigte Schwierigkeiten

- **W-SAV Auswahl (`HON 790` statt `W2 Typ 55`):** Die frühe Berechnung des Heizwasserstroms ($42{,}5\text{ m}^3/\text{h}$ für $900\text{ kW}$ bei $90/70\,^\circ\text{C}$ mit 44 % MPG-Frostschutz für Rinchnach $-20\,^\circ\text{C}$) ergab zwingend **DN 100**. Da der weit verbreitete W2 Typ 55 nur bis DN 50 / 60 °C zertifiziert ist, wurde durch vertiefte Recherche das **Honeywell/RMG HON 790 (DN 100, PS 160 bar, Wafer 160 mm, SIL)** als marktverfügbare G-499-Lösung identifiziert.
- **Druckstufen-Derating bei Stillstandsaufheizung:** Durch das $90\,^\circ\text{C}$-Warmwasser kann eingeschlossenes Gas im Vorwärmer bei Nullfluss auf $\approx 90\,^\circ\text{C}$ erwärmen. Flansche in PN 63 (P250GH) würden bei $100\,^\circ\text{C}$ auf $58{,}5\text{ bar} < 60\text{ bar}$ abfallen; daher konsequente Festlegung auf **$\text{DP}_u = 70\text{ bar(ü)}$ mit PN 100 / Class 600** und kältezähem Feinkornstahl **P355NL1 ($\text{MDMT} = -40\,^\circ\text{C}$)**.
- **3D-CAD B-Rep-Boolean & Mesh-Kompaktierung:** Im SolidCraft-Aufbau löste eine exakt tangentiale Kugel-Zylinder-Vereinigung am Ausgangssammler (`L_199_Header`) zunächst einen SMLib-Fehler aus. Durch *Spine-First*-Aufbau und 1,06× geschmiedete Bogen-Kugelansätze wurde dies sofort behoben (`0` Kollisionen). Beim ersten STL-Export betrug die Dateigröße 13,14 MB (`> 10 MB`); die Umstellung auf `flat_faces: "compact", curved_faces: "chord", chord: 3` reduzierte das STL auf **3,96 MB** (3MF: **1,08 MB**).
- **Visuelle Zeichnungskorrekturen:** Die verpflichtende visuelle Inspektion aller Renderings deckte im ersten Durchlauf kleinere Textüberlappungen in R&I, 2D-Draufsicht (SHX-Fontbreite im Schriftfeld) und Isometrie (Abstand zu MTO/Hinweisbox) auf, die jeweils in einem gezielten Korrekturdurchlauf sauber behoben wurden.
- **3MF-Prüfung ohne `lxml`:** In `verify_deliverables.py` benötigte `trimesh.load()` für `.3mf` das nicht vorinstallierte `lxml`-Paket; ein nativer Python-`zipfile`/`ElementTree`-Parser prüft nun direkt das `.model`-XML (83.036 Dreiecke) ohne Zusatzabhängigkeiten.

---

## 4. Prompt- & Benchmark-Feedback (v3.0)

- **Stärken der `spec.md` v3.0:** Klare Abgrenzung des Core-Scopes (Stopp nach Schritt 8), realistische ingenieurtechnische Randbedingungen (Rinchnach $-20\,^\circ\text{C}$ erzwingt Frostschutz & kältezähen Werkstoff; 90/70 °C + W-SAV + Gegenflansch-Liefergrenze prüft echtes DVGW-G-499-Verständnis; Centerline 800 mm OKF und StVZO 2,55 m erzwingen durchdachte Skid-Architektur) und eindeutige 12-Gate-Compliance-Struktur.
- **Verbesserungshinweise für zukünftige Versionen:**
  1. **Excel-Blattname `Skid/Stahlbau`:** Da Excel den Schrägstrich `/` in Tabellenblattnamen technisch verbietet, sollte die Spezifikation direkt `Skid-Stahlbau` oder `Skid_Stahlbau` vorgeben.
  2. **Definition `deliverables_passed` / `deliverables_total`:** Eindeutig festlegen, ob die 8 Haupt-Liefergegenstände (`8/8`) oder einzelne geprüfte Dateien (`24/24`) gezählt werden sollen, um die Vergleichbarkeit zwischen Läufen weiter zu schärfen.
  3. **`lxml` in `requirements.txt`:** Falls `trimesh` zur automatischen `.3mf`-Prüfung genutzt werden soll, empfiehlt sich die Aufnahme von `lxml` in `requirements.txt`.
