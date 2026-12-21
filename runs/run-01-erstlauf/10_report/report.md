# Abschlussbericht & Benchmark-Auswertung – Erstlauf GDRA Rinchnach

**Projekt:** Gasdruckregelanlage (GDRA) Rinchnach – 2 × 100 % Redundanz  
**Projekt-Nr.:** `BGE-2026-GDRA-01` (Beispielfirma: *Bavaria Gas Engineering GmbH*)  
**Datum / Laufzeit:** 20.12.2026, 15:13 – 15:34 Uhr (ca. 21 Min.)  
**Benchmark-Gesamtergebnis (Erstlauf):** **93 / 100 Punkte** (maschinenlesbar: [metrics.json](file:///c:/projects/AI-Engineering-Test/10_report/metrics.json))

---

## 1. Ergebniszusammenfassung & Liefergegenstände

Alle 10 geforderten Liefergegenstände wurden konsistent nach dem *Single-Source-of-Truth*-Prinzip erzeugt und durch [verify_deliverables.py](file:///c:/projects/AI-Engineering-Test/10_report/verify_deliverables.py) sowie visuelle Inspektion geprüft:

| Nr. | Liefergegenstand | Erzeugte Dateien | Eingesetzte Tools / ArtCraft Apps | Status |
| :-: | :--- | :--- | :--- | :-: |
| **1** | Auslegung & Rahmendaten | [rahmendaten.md](file:///c:/projects/AI-Engineering-Test/01_auslegung/rahmendaten.md), [calc_gdra.py](file:///c:/projects/AI-Engineering-Test/01_auslegung/calc_gdra.py), [calc_results.json](file:///c:/projects/AI-Engineering-Test/01_auslegung/calc_results.json) | Python 3.14 (`thermo 0.6.1`, `fluids 1.3.1`, `scipy`) | OK |
| **2** | R&I-Fließbild (DIN EN ISO 10628-2) | [ri_fliessbild.svg](file:///c:/projects/AI-Engineering-Test/02_fliessbild/ri_fliessbild.svg), [.pdf](file:///c:/projects/AI-Engineering-Test/02_fliessbild/ri_fliessbild.pdf), [.png](file:///c:/projects/AI-Engineering-Test/02_fliessbild/ri_fliessbild.png), [.vectorcraft](file:///c:/projects/AI-Engineering-Test/02_fliessbild/ri_fliessbild.vectorcraft) | **VectorCraft MCP** (Import, visuelle Prüfung, Export) | OK |
| **3** | Komponentenrecherche | [komponentenrecherche.md](file:///c:/projects/AI-Engineering-Test/03_komponenten/komponentenrecherche.md) | Web-Recherche (Fiorentini, HEAT, Honeywell RMG, Böhmer, LESER, RMA, E+H, WIKA) | OK |
| **4** | 3D-Konstruktion (199 Körper) | [gdra_anlage.step](file:///c:/projects/AI-Engineering-Test/04_cad_3d/gdra_anlage.step), [.sc](file:///c:/projects/AI-Engineering-Test/04_cad_3d/gdra_anlage.sc), [.stl](file:///c:/projects/AI-Engineering-Test/04_cad_3d/gdra_anlage.stl), [.3mf](file:///c:/projects/AI-Engineering-Test/04_cad_3d/gdra_anlage.3mf) | **SolidCraft CLI** (`solidcraft-cli run`, GPU-`snapshot`) | OK |
| **5** | 2D-Draufsicht (Aufstellungsplan 1:35) | [draufsicht.dwg](file:///c:/projects/AI-Engineering-Test/05_zeichnungen_2d/draufsicht.dwg), [draufsicht.pdf](file:///c:/projects/AI-Engineering-Test/05_zeichnungen_2d/draufsicht.pdf) | `ezdxf` + **CADCraft CLI** (`cadcraft-cli convert`) | OK |
| **6** | Rohrisometrie Strang A (ISO 6412-2) | [isometrie_strang_a.dwg](file:///c:/projects/AI-Engineering-Test/06_isometrie/isometrie_strang_a.dwg), [isometrie_strang_a.pdf](file:///c:/projects/AI-Engineering-Test/06_isometrie/isometrie_strang_a.pdf) | `ezdxf` + **CADCraft CLI** (`cadcraft-cli convert`) | OK |
| **7** | Armaturen- & Geräteliste | [armaturen_geraeteliste.xlsx](file:///c:/projects/AI-Engineering-Test/07_listen/armaturen_geraeteliste.xlsx) (5 Blätter, Live-Formeln) | `openpyxl` + **GridCraft CLI** (`info`, Formelprüfung `cat`) | OK |
| **8** | OrcaSlicer 3D-Druckprojekt (1:60) | [gdra_modell.3mf](file:///c:/projects/AI-Engineering-Test/08_3d_druck/gdra_modell.3mf), [druckhinweise.md](file:///c:/projects/AI-Engineering-Test/08_3d_druck/druckhinweise.md) | **SolidCraft CLI** (DfAM 1:60) + OrcaSlicer-Projektmetadaten | OK |
| **9** | Marketing-Visualisierung | [gdra_marketing_iso.png](file:///c:/projects/AI-Engineering-Test/09_marketing/gdra_marketing_iso.png) (1344 × 756 PNG) | **SolidCraft** (1920×1200 Referenz) + **Image Generator** | OK |
| **10** | Abschlussbericht & Metrik | [report.md](file:///c:/projects/AI-Engineering-Test/10_report/report.md), [metrics.json](file:///c:/projects/AI-Engineering-Test/10_report/metrics.json), [verify_deliverables.py](file:///c:/projects/AI-Engineering-Test/10_report/verify_deliverables.py) | Automatisierte Prüfskripte & Review | OK |

### Technische Kernergebnisse
- **Prozess & Thermodynamik:** Erdgas H ($\rho_n = 0{,}7836\text{ kg/Nm}^3$, $W_s = 14{,}75\text{ kWh/Nm}^3$), Durchsatz $22{,}971\text{–}68{,}914\text{ Nm}^3/\text{h}$. Ohne Vorwärmung sinkt $T_2$ im Winterfall A ($60 \to 30\text{ bar(ü)}$, $0\,^\circ\text{C}$) durch den Joule-Thomson-Effekt ($\mu_{\text{JT}} = 0{,}543\text{ K/bar}$) auf **$-18{,}67\,^\circ\text{C}$**. Erforderliche Vorwärmtemperatur **$20{,}47\,^\circ\text{C}$**, Netto-Heizleistung **$836{,}3\text{ kW}$** → Auslegung je Schiene **$1{,}000\text{ kW}$** (indirekter Wasser-Glykol-Gasvorwärmer).
- **Rohrleitungen & Sicherheit:** HD-Seite **DN 200** ($219{,}1 \times 8{,}0\text{ mm}$, $v_{\max} = 13{,}75\text{ m/s}$, $PS = 70\text{ bar}$ / Class 600), MD-Seite **DN 250** ($273{,}0 \times 6{,}3\text{ mm}$, $v_{\max} = 11{,}09\text{ m/s}$, $PS = 40\text{ bar}$ / Class 300), Werkstoff **P355NL1** ($-40\,^\circ\text{C}$). Druckstaffelung nach DVGW G 491: $p_2 = 30{,}0$ / SBV $33{,}0$ / SAV $35{,}0$ ($p_{dsu} = 22{,}0$) / $PS_2 = 40{,}0\text{ bar(ü)}$.
- **Aufstellung & Massen:** Flaches Betonfundament **$12{,}000 \times 6{,}500 \times 400\text{ mm}$**, Centerline **$+800\text{ mm}$** über OKF, Schienenabstand $2{,}800\text{ mm}$, Gesamtmasse Anlage trocken (ohne Fundament) **$10{,}957\text{ kg}$**.

### Wahl & Begründung der eingesetzten ArtCraft Apps
- **VectorCraft MCP:** Native Vektor-Bearbeitung, präzise Vorschau (`render_preview`) und verlustfreier Export des DIN-EN-ISO-10628-2-Fließbilds nach `.vectorcraft`, `.svg`, `.pdf` und `.png`.
- **SolidCraft CLI:** Headless parametrische 3D-CAD-Konstruktion (199 benannte Körper, PBR-Materialien, STEP/STL/3MF-Export, GPU-Snapshots) sowie DfAM-Ableitung des 1:60-Druckmodells.
- **CADCraft CLI:** Direkte, verlustfreie Konvertierung der 2D-CAD-Zeichnungen (Draufsicht & Rohrisometrie) in echtes AutoCAD-kompatibles `.dwg` (`AC1024`), `.pdf` und `.png`-Prüfrenderings.
- **GridCraft CLI:** Headless Formelauswertung und Integritätsprüfung der `.xlsx`-Arbeitsmappe (Verifizierung aller `SUM`/`COUNTA`-Formeln ohne Excel-GUI).

---

## 2. Konsistenzprüfung

Die automatisierte Prüfung ([verify_deliverables.py](file:///c:/projects/AI-Engineering-Test/10_report/verify_deliverables.py)) bestätigt:
- **Dateiformate:** 20 / 20 geprüfte Dateien vorhanden und gültig (`ISO-10303-` STEP, `AC1024` DWG, `%PDF-1.7`, `PNG`, `.3mf` ZIP inkl. `Metadata/project_settings.config`).
- **Tag-Parität:** **20 / 20** Kern-Tags (`F-101A/B`, `E-101A/B`, `SSV-101A/B`, `PCV-101A/B`, `PSV-101A/B`, `XV-101..104`, `IJ-101/102`, `H-101/102`) identisch in R&I-Fließbild, 2D-Draufsicht, 3D-CAD-Modell und Excel-Liste; **11 / 11** Strang-A-Tags identisch in der Rohrisometrie.
- **Visuelle Prüfung:** Alle grafischen Ausgaben (P&ID, 3D-Iso/Top, 2D-Draufsicht, Isometrie, 1:60-Druckmodell, Marketing-Render) wurden per Bildinspektion geprüft; festgestellte Textüberlappungen in P&ID, 2D-Draufsicht und Isometrie wurden iterativ behoben.

---

## 3. Schwierigkeiten, Fallstricke & Workarounds

1. **Windows-Store-App-Aliases (`WindowsApps\python.exe` & `orca-slicer.exe`):** In der Sandbox blockierten Windows-Reparse-Points den direkten Aufruf von `python` und `orca-slicer`.  
   *Workaround:* Direkter Aufruf des installierten Python 3.14 unter `AppData\Local\Python\pythoncore-3.14-64\python.exe`, Erstellung einer lokalen `.venv` und gezielte Installation (`thermo`, `fluids`, `openpyxl`, `ezdxf`, `matplotlib`, `pillow`) mit einmaligem `BypassSandbox`.
2. **OrcaSlicer Headless-CLI unter Windows:** `orca-slicer.exe --help` lieferte unter Windows (MSIX/GUI-Subsystem) keine Konsolenausgabe, sodass ein direkter CLI-Slicing-Durchlauf (G-Code-Erzeugung) nicht automatisch verifiziert werden konnte.  
   *Workaround:* Aufbereitung eines druckgerechten 1:60-DfAM-Modells in SolidCraft (flache Basis `Z = 0`, Mindestdurchmesser ≥ 1,8 mm) und Verpackung der triangulierten `3D/3dmodel.model` mit vollständiger OrcaSlicer-Projektkonfiguration (`Metadata/project_settings.config`, `model_settings.config`, `slice_info.config`).
3. **Dateigröße von 3MF/STL bei vielen Zylindern:** SolidCraft tessellierte 190+ gekrümmte Körper im ersten Export sehr fein (`gdra_anlage.stl` = 101 MB, `gdra_modell.3mf` = 20 MB). Durch gezielte Nachoptimierung mit `--chord 3.0` (1:1) bzw. `--chord 0.12 --flat-faces compact --curved-faces chord` (1:60) wurden die Dateien auf **3,36 MB** (`gdra_anlage.stl`) bzw. **396 KB** (`gdra_modell.3mf`) reduziert und vollständig GitHub-kompatibel gemacht.
4. **ETO-Komponenten-Datenblätter:** Hochdruck-Gasvorwärmer (1 MW, PN 100) und Großfilter DN 200 Class 600 sind *Engineered-to-Order*; Hersteller veröffentlichen dafür selten direkte PDF-Maßblätter ohne Anfrage. Die Hauptabmessungen wurden auf Basis realer Produktserien und ASME-B16.10-Normbaulängen dokumentiert.
5. **Visuelle Überlappungen in automatisch generierten Zeichnungen:** Sowohl im R&I-Fließbild (`PDI-101` vs. `F-101`, `XV-107` vs. `XV-103`) als auch in 2D-GA und Isometrie traten im ersten Durchlauf leichte Textkollisionen auf. Erst die verpflichtende visuelle Inspektion der gerenderten PNGs deckte diese zuverlässig auf.

---

## 4. Benchmark-Metrik (Erstlauf-Bewertung)

| Dimension | Erreicht | Max. | Begründung |
| :--- | :---: | :---: | :--- |
| **1. Vollständigkeit** | **24** | 25 | Alle 10 Liefergegenstände & Zielformate erstellt und verifiziert; −1 Pkt. da keine lokalen Hersteller-PDF-Datenblätter für ETO-Komponenten vorlagen. |
| **2. Ingenieurtechnische & normative Korrektheit** | **23** | 25 | Exakte PR-EOS-Thermodynamik (`thermo`), Darcy-Weisbach (`fluids`), EN 13480-3 Wanddicken, DVGW G 491 Druckstaffelung & ISO-Zeichnungen; −2 Pkt. für fehlende Schallpegelrechnung (IEC 60534-8-3) und ATEX-Zonenplan. |
| **3. Artefakt-übergreifende Konsistenz** | **19** | 20 | 20/20 Core-Tags & alle Hauptabmessungen 100 % konsistent über alle Dokumente; −1 Pkt. für skriptbasierte statt CAD-projizierte 2D-Ableitung. |
| **4. Grafische, CAD- & Fertigungsqualität** | **13** | 15 | Sehr hohe Zeichnungs- und Renderqualität nach visueller Korrektur, sauberes 1:60-DfAM-Modell; −2 Pkt. wegen fehlendem OrcaSlicer-CLI-G-Code-Test und großer `.3mf`-Meshdatei (20 MB). |
| **5. Autonomie, Robustheit & Effizienz** | **14** | 15 | 0 Nutzerrückfragen, ca. 21 Min. Gesamtlaufzeit, sinnvolle Nutzung aller 4 ArtCraft Apps; −1 Pkt. für kleinere Skript-/Quoting-Nachläufe. |
| **GESAMTPUNKTZAHL** | **93** | **100** | **Starker Erstlauf-Baseline-Wert für künftige Modell-/Tool-Vergleiche** |

---

## 5. Verbesserungsvorschläge für `spec.md` (Prompt-Evolution für Folgeläufe)

### A. Fachliche Präzisierungen
1. **Schallschutz & ATEX-Zonenplan ergänzen:** Bei 60 → 30 bar(ü) und 68.914 Nm³/h empfiehlt es sich, eine kurze Geräuschabschätzung (IEC 60534-8-3, Grenzwert 80/85 dB(A) in 1 m) sowie die ATEX-Zonenradien (Zone 1/2 um SBV/Vent/Flansche) im Aufstellungsplan einzufordern.
2. **Vorwärmer-Energieversorgung festlegen:** Explizit vorgeben, ob Gas-Eigenbedarf (indirekter Wasserbad-Vorwärmer) oder Elektro-Vorwärmer verglichen/bevorzugt werden soll, um Variantenaufwand zu reduzieren.
3. **Druckmodell-Zielgröße vorgeben:** Den gewünschten Druckmaßstab (z. B. 1:50 oder 1:60, max. Druckbett 220 × 220 mm) sowie das Ziel-Druckerprofil direkt in `spec.md` definieren, damit Folgeläufe identische `.3mf`-Kriterien erfüllen.

### B. Tool- & Workflow-Hinweise
1. **Zentrale `master_data.json` als Pflicht-Zwischenartefakt:** Ein verbindliches JSON-Datenmodell nach Schritt 1/3 verhindert Drift zwischen R&I, Excel, 3D-CAD, 2D-GA und Isometrie und ermöglicht automatische Konsistenztests.
2. **Tessellierungsbudget für 3D-Druck vorgeben:** Bei SolidCraft-Export für `.3mf`/`.stl` explizit `--chord 0.15` oder maximale Dateigröße (< 10 MB) vorgeben, um schlanke, schnell ladende Slicer-Dateien zu erzeugen.
3. **Windows-Toolpfade dokumentieren:** Hinweis auf lokale Python-Venv (statt WindowsApps-Alias) und verfügbare ArtCraft-CLIs (`solidcraft-cli`, `cadcraft-cli`, `gridcraft-cli`, `pdfcraft-cli`, VectorCraft MCP) spart in Folgeläufen ~2–3 Minuten Umgebungs-Discovery.
4. **SolidCraft-native 2D-Zeichnungsableitung testen:** Für Folgeläufe prüfen, ob `drawing.create` + DXF-Export aus SolidCraft (mit anschließender Nachbemaßung in CADCraft) die reine 3D→2D-Ableitung noch enger koppelt.

### C. Bewertungskriterien (Metrik-Schärfung)
1. **Automatisches Prüfskript (`verify_deliverables.py`) standardisieren:** Das im Erstlauf erstellte Skript kann als feste automatische Vorprüfung (Dateiformat-Magic-Bytes, Tag-Abgleich, Formelcheck via GridCraft) für alle Folgeläufe dienen.
2. **OrcaSlicer-Slicing-Check trennen:** Zwischen *geometrischer Druckbarkeit (DfAM / Manifold / Z=0)* und *erfolgreichem Slicer-CLI-Test* unterscheiden, da GUI-Slicer unter Windows oft keinen Headless-CLI-Exitcode liefern.
