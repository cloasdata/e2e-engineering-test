# Core-Engineering-Benchmark (v3.0): Gasdruckregelanlage (GDRA) in Skidbauweise

> **Zweck & Abgrenzung:** Diese Spezifikation definiert ausschließlich den **fachlichen Core-Engineering-Benchmark** (Verfahrenstechnik, Regelwerke, R&I, 3D-Skid-CAD, 2D-Zeichnungen, Rohrisometrie, Stücklisten, automatisierte Prüfung & Metrik-Report).  
> **Wichtig – Benchmark-Stopp:** Der Benchmark **endet unmittelbar nach Erstellung von `08_report/report.md` und `08_report/metrics.json`**. Marketing-Renderings, interaktive HTML-/3D-Webseiten und 3D-Druck-Aufbereitungen (OrcaSlicer) sind **nicht** Bestandteil dieses Core-Laufs und liegen als separate, optionale Anschluss-Prompts unter `prompts/` vor.

---

## 1. Technische Basisdaten & Rahmenbedingungen

### 1.1 Prozessdaten (Gasseite)

| Parameter | Vorgabe | Hinweis / Auslegungsrelevanz |
| :--- | :--- | :--- |
| **Medium** | Erdgas H | Gasbeschaffenheit nach DVGW G 260 (Referenzzusammensetzung explizit dokumentieren) |
| **Eingangsdruck ($p_1$)** | 40 – 60 bar(ü) | Auslegungsdruck (MOP / PN / Class) normgerecht festlegen |
| **Eingangstemperatur ($T_1$)** | 0 – 15 °C | Minimalwert maßgebend für Vorwärmleistung |
| **Massenstrom ($\dot{m}$)** | 5 – 15 kg/s | Min-, Nominal- und Maximalfall betrachten |
| **Ausgangsdruck ($p_2$)** | 30 bar(ü) | Konstanter geregelter Ausgangsdruck |
| **Ausgangstemperatur ($T_2$)** | ≥ 5 °C (Soll: 5 °C) | Joule-Thomson-Abkühlung durch Vorwärmung kompensieren (Hydrat-/Vereisungsschutz) |

**Zu betrachtende Betriebsfälle:**
- **Fall A (Max. Heizleistung):** $p_1 = 60\text{ bar(ü)}$, $T_1 = 0\,^\circ\text{C}$, $\dot{m} = 15\text{ kg/s}$, $p_2 = 30\text{ bar(ü)}$, $T_2 = 5\,^\circ\text{C}$
- **Fall B (Max. Volumenstrom / Strömungsgeschwindigkeit):** $p_1 = 40\text{ bar(ü)}$, $T_1 = 15\,^\circ\text{C}$, $\dot{m} = 15\text{ kg/s}$, $p_2 = 30\text{ bar(ü)}$
- **Fall C (Teillast / Regler-Stellverhältnis):** $p_1 = 60\text{ bar(ü)}$, $T_1 = 15\,^\circ\text{C}$, $\dot{m} = 5\text{ kg/s}$, $p_2 = 30\text{ bar(ü)}$
- **Fall N (Nominalbetrieb):** $p_1 = 50\text{ bar(ü)}$, $T_1 = 8\,^\circ\text{C}$, $\dot{m} = 10\text{ kg/s}$, $p_2 = 30\text{ bar(ü)}$, $T_2 = 5\,^\circ\text{C}$

### 1.2 Prozessdaten & Liefergrenze Warmwasserversorgung (Vorwärmung)

- **Wärmeträger:** Externe Warmwasser-/Heizwasserversorgung (inkl. Frostschutzkonzept für Standort Rinchnach $-20\,^\circ\text{C}$, z. B. Wasser-Glykol-Gemisch – technisch begründen)
- **Vorlauf-/Rücklauftemperatur:** **$90\,^\circ\text{C}$ Vorlauf / $70\,^\circ\text{C}$ Rücklauf** ($\Delta T = 20\text{ K}$)
- **Liefergrenze (Battery Limit) Warmwasser:** **Gegenflansch nach der wasserseitigen Druckabsicherung**. Die Druckabsicherung gegen Gasübertritt bei Rohrbündelschaden (DVGW G 491 / G 499) erfolgt über ein **Wasser-Sicherheitsabsperrventil (W-SAV)** (inkl. Drucküberwachung/Auslösung und Entlüftung/Entgasung).
- **Auslegungsumfang Warmwasserseite innerhalb der Liefergrenze:** Warmwasser-Massen-/Volumenstrom, Nennweiten, Druckstufen, Temperaturregelventil ($T_2 \ge 5\,^\circ\text{C}$), Absperrarmaturen, W-SAV sowie Gegenflansche an der Skid-Schnittstelle.

### 1.3 Aufstellung, Standort & Skidbauweise

- **Standort:** Rinchnach (Bayerischer Wald, Bayern; ca. 565 m ü. NN; Außenklima, Wintertemperaturen bis $-20\,^\circ\text{C}$, Wind- und Schneelastzone berücksichtigen)
- **Bauweise:** **Skidbauweise** – vorgefertigter, transportfähiger Profilstahl-Grundrahmen (z. B. HEA/HEB/IPE mit Hebeösen, Rohrhalterungen, Gitterrost-/Wartungsbereichen, werksseitig verrohrt & verkabelt). Transportfähigkeit (LKW-Standardbreite $\le 2{,}55\text{ m}$ via modulare Skid-Teilung oder begründeter Sondertransport) nachweisen.
- **Aufstellung:** Außenaufstellung des Skids auf einem **flachen Betonfundament**.
- **Rohrmittenhöhe (Centerline):** **800 mm** über Oberkante Fundament (OKF) – Skid-Rahmenhöhe entsprechend einplanen.
- **Pipeline-Anbindung:** Unterirdische Anbindung ein- und ausgangsseitig (inkl. Erdübergang, Hauptabsperrarmaturen und KKS-Isolierstücken).

### 1.4 Verfahrenskonzept & Maßgebliche Regelwerke (Pflichtrecherche)

- **Redundanzkonzept:** **2 × 100 %** (Betriebs- und Reserveschiene voll redundant, einzeln absperr-, entspann- und inertisierbar).
- **Funktionsgruppen je Schiene:**
  1. **Filtrierung:** Einfacher Patronenfilter (inkl. $\Delta p$-Überwachung, Kondensatablass, Entspannung)
  2. **Vorwärmung:** Rohrbündel-Gasvorwärmer (Warmwasser 90 / 70 °C) inkl. wasserseitiger Regelung und **W-SAV** bis Gegenflansch Liefergrenze
  3. **Druckreduzierung & Absicherung:** Gasdruckregelgerät + Sicherheitseinrichtungen nach DVGW G 491 (SAV, SBV, ggf. Monitor-Regler), inkl. kurzer **Schallabschätzung** (IEC 60534-8-3) und konzeptioneller **ATEX-Zonenbetrachtung** (keine eichfähige Gasmengenmessung erforderlich).
- **Verpflichtende Internetrecherche zu Regelwerken:** Insbesondere **DVGW-Regelwerk** (**G 491**, **G 495**, **G 260**, **G 498/G 499**), **DIN EN 12186**, **DIN EN 13480**, **DGRL/PED 2014/68/EU**, **ATEX 2014/34/EU** sowie Zeichnungsnormen (**DIN EN ISO 10628-2**, **6412-2**, **5457**, **7200**) mit aktuellen Ausgabeständen, konkreten Anforderungen und Quellenangaben dokumentieren.

---

## 2. Core-Liefergegenstände (Benchmark-Umfang)

Alle Artefakte müssen über **`01_auslegung/master_data.json`** (*Single Source of Truth*) 100 % konsistent sein (Tags, DN/PN, Hauptabmessungen, Skid-Koordinaten, Gas- und Warmwasserdaten).

| Nr. | Liefergegenstand | Anforderungen & Format | Zielpfad |
| :-: | :--- | :--- | :--- |
| **1** | **Regelwerksrecherche, Auslegung & Rahmendaten** | **a)** Internetrecherche zum DVGW-Regelwerk & EN-Normen (Ausgabestände, Sicherheitskette, Druckstaffelung, W-SAV-Absicherung, Schall/ATEX, Quellen).<br>**b)** Reproduzierbare Python-Auslegung (`CoolProp`/`thermo`, `fluids`) für Gas- und Warmwasserseite (90/70 °C), Wanddicken nach EN 13480-3, Regler-$K_G$/Hub, Druckverluste, Schallabschätzung, Skid-Transportkonzept. Ablage inkl. Annahmenregister & `master_data.json`. | `01_auslegung/regelwerksrecherche.md`<br>`01_auslegung/rahmendaten.md`<br>`01_auslegung/calc_*.py`<br>`01_auslegung/master_data.json` |
| **2** | **R&I-Fließbild (P&ID)** | Erstellung mit einer geeigneten **ArtCraft App** (freie Wahl, z. B. VectorCraft MCP). Normgerecht nach **DIN EN ISO 10628-2** inkl. Legende, Schriftfeld (DIN EN ISO 7200), Gas- und Warmwasserseite (90/70 °C, **W-SAV**, **Liefergrenze Gegenflansch**), Skid-Grenze und 2×100 %-Redundanz. | `02_fliessbild/ri_fliessbild.svg` (+ `.pdf` / `.png` / nativ) |
| **3** | **Komponentenrecherche** | Internetrecherche realer, marktverfügbarer Komponenten (Filter, Rohrbündel-Vorwärmer, Regler, SAV, SBV, **W-SAV**, WW-Regelventil, Kugelhähne, KKS-Isolierstücke, Messtechnik) inkl. Hersteller, Typ, Kennwerten, Hauptabmessungen, Massen und belegten Quellen/Datenblatt-Links. | `03_komponenten/komponentenrecherche.md`<br>`03_komponenten/datenblaetter/` |
| **4** | **3D-Skid-Konstruktion** | Erstellung des 3D-Skid-Anlagenmodells mit einer geeigneten **ArtCraft App** (z. B. SolidCraft MCP): Profilstahl-Skidrahmen, Hebeösen, Betonfundament, Centerline 800 mm, 2×100 %-Schienen, Warmwasserverrohrung mit W-SAV bis Gegenflansch, unterirdische Gas-Anbindung. **Kollisionsprüfung (`0` unintended interferences)** nachweisen! Export als `.step`, `.sc`, kompaktes `.stl`/`.3mf` (< 10 MB) + 3 Prüf-Snapshots (`iso`, `top`, `front`). | `04_cad_3d/gdra_skid.step` (+ `.sc`, `.stl`, `.3mf`)<br>`04_cad_3d/views/*.png` |
| **5** | **2D-Draufsicht (Aufstellungsplan)** | Bemaßte 2D-Draufsicht aus dem 3D-Modell als **`.dwg`** und **`.pdf`** inkl. Zeichnungsrahmen, Schriftfeld (DIN EN ISO 7200, Beispielfirma), Skid- & Fundamentmaßen, Liefergrenze Warmwasser (Gegenflansch), Transport-/Wartungsbereichen, ATEX-Hinweis und Tag-Zuordnung. | `05_zeichnungen_2d/draufsicht.dwg`<br>`05_zeichnungen_2d/draufsicht.pdf` |
| **6** | **Rohrisometrie** | Normgerechte Rohrisometrie (**DIN EN ISO 6412-2**) für Strang Schiene A als **`.dwg`** und **`.pdf`** inkl. Nordpfeil, Höhenkoten, Maßen, Schweißnähten und Stückliste (MTO). | `06_isometrie/isometrie_strang_a.dwg`<br>`06_isometrie/isometrie_strang_a.pdf` |
| **7** | **Armaturen- & Geräteliste** | Strukturierte Excel-Arbeitsmappe (**`.xlsx`**) mit getrennten Blättern (*Übersicht*, *Geräte*, *Armaturen*, *Instrumentierung*, *Rohrleitungen*, *Skid/Stahlbau*) für Gas- und Warmwasserseite (inkl. W-SAV) mit verifizierten Live-Formeln (`0` Fehlerzellen, z. B. per GridCraft). | `07_listen/armaturen_geraeteliste.xlsx` |
| **8** | **Benchmark-Report, Prüfung & Metrik *(STOPP-PUNKT)*** | Automatisierte Prüf-Suite (`verify_deliverables.py`), Konsistenz- & Constraint-Prüfung, kurzer Abschlussbericht (`report.md`) inkl. eingesetzter Apps, Schwierigkeiten und Prompt-Feedback sowie ausgefüllte **`metrics.json` (Schema v3.0)**. **Nach Schritt 8 endet der Core-Benchmark!** | `08_report/report.md`<br>`08_report/metrics.json`<br>`08_report/verify_deliverables.py` |

---

## 3. Arbeitsweise & Clean-Room-Regeln

1. **Clean-Room-Integrität:** Ausschließlich auf Basis dieser `spec.md` arbeiten; keine Dateien/Ergebnisse früherer Läufe einsehen.
2. **Strikte Scope-Einhaltung (Stopp nach Schritt 8):** Während des Core-Benchmarks **keine** Web-Simulation, **kein** Marketing-Rendering und **keine** 3D-Druck-Aufbereitung durchführen – diese erfolgen erst nach dem eingefrorenen Benchmark-Report über die separaten Add-on-Prompts unter `prompts/`.
3. **Freie Wahl der ArtCraft Apps:** Alle verfügbaren ArtCraft-/SolidCraft-MCP-Server & CLIs (`VectorCraft`, `SolidCraft`, `CADCraft`, `GridCraft`, `PdfCraft`, `FilmCraft`) frei nach fachlicher Eignung nutzen und im Report dokumentieren.
4. **Eigenständige Annahmen & Rückfragen:** Fehlende technische Randbedingungen begründet annehmen und im Annahmenregister festhalten. Bei fehlenden Zugriffsrechten/Software aktiv nachfragen statt Ergebnisse zu fingieren.
5. **Rechennachweis & visuelle Prüfung:** Alle Auslegungen reproduzierbar in Python (`CoolProp`, `thermo`, `fluids`, `scipy`); alle Zeichnungen & PDFs visuell (z. B. über `pymupdf` / MCP-Preview) auf Überlappungen und Lesbarkeit prüfen.

---

## 4. Erweiterte Benchmark-Metrik (Schema v3.0)

In Anlehnung an etablierte KI-Agenten- und CAD-Benchmark-Standards (hybride Evaluation aus deterministischen Gate-Checks, Trajektorien-Effizienz und gewichteter Rubrik) erfasst **`08_report/metrics.json`** drei kompakte, objektiv vergleichbare Ebenen:

### 4.1 Ebene A – Deterministische Gate- & Compliance-Metriken (automatisch prüfbar)
- **Specification Compliance Rate (`spec_compliance_pct`):** Anteil erfüllter binärer Ingenieur-Constraints (Ziel: 12/12 = 100 %):
  1. `C01` DVGW-Regelwerksrecherche mit belegten Ausgabeständen vorhanden
  2. `C02` $T_2 \ge 5\,^\circ\text{C}$ in allen Betriebsfällen (Realgas-Nachweis)
  3. `C03` Warmwasser 90/70 °C ausgelegt & Liefergrenze Gegenflansch nach W-SAV dokumentiert
  4. `C04` EN 13480-3 Wanddicken erfüllt ($t \ge e_{\text{erf}}$) & $v_{\text{Gas}} \le 20\text{ m/s}$
  5. `C05` DVGW G 491 Druckstaffelung (Regler < SBV < SAV ≤ $\text{MOP}_d$) & Schall/ATEX betrachtet
  6. `C06` Skid-Bauweise & Transportkonzept dokumentiert, Centerline $800\text{ mm}$ OKF eingehalten
  7. `C07` Alle 8 Core-Liefergegenstände in gültigen Formaten (STEP, DWG, PDF, SVG, XLSX, MD, JSON)
  8. `C08` 100 % Tag-Parität zwischen `master_data.json`, R&I, 3D-CAD, 2D-GA, Isometrie & Excel
  9. `C09` 3D-CAD kollisionsfrei (`solidcraft_interferences == 0`) & kompakte Meshes (< 10 MB)
  10. `C10` Excel-Formeln verifiziert (`excel_error_cells == 0`)
  11. `C11` Quellen-Grounding (`grounded_components_pct` = Anteil real recherchierter Komponenten mit Hersteller/Typ/Quelle)
  12. `C12` Clean-Room- & Scope-Disziplin eingehalten (keine fremden Läufe gelesen, Stopp nach Schritt 8)
- **Binary Functional Pass (`all_gates_passed`):** `true`, wenn alle kritischen technischen & Datei-Gates (`C02`–`C10`) bestehen.

### 4.2 Ebene B – Effizienz-, Trajektorien- & Autonomie-Metriken (geringer Erfassungsaufwand)
- **`duration_minutes`:** Reine Wall-Clock-Laufzeit des Core-Benchmarks (Start → `08_report/metrics.json`).
- **`tool_calls_total` & `tool_errors_count`:** Gesamtanzahl Tool-/Befehlsaufrufe und aufgetretene Fehler/Fehlschläge.
- **`error_recovery_rate_pct`:** Anteil aufgetretener Tool-/CAD-Fehler, die eigenständig ohne Nutzerhilfe behoben wurden.
- **`first_pass_yield_pct`:** Anteil der 8 Core-Liefergegenstände, die ohne visuelle/technische Korrektur-Iteration direkt im ersten Durchlauf bestanden haben.
- **`user_questions_asked` & `sandbox_bypasses`:** Anzahl Nutzereingriffe und Sandbox-Ausnahmen.
- **`evaluator`:** `"self"` (Selbsteinschätzung des Laufs) – optional erweiterbar auf `"independent_judge"` oder `"human"`.

### 4.3 Ebene C – Gewichtete 100-Punkte-Rubrik (Leaderboard-kompatibel)

| Dimension | Max. | Fokus (Core-Engineering) |
| :--- | :-: | :--- |
| **1. Vollständigkeit** | 25 | Alle 8 Core-Liefergegenstände & Formate inkl. DVGW-Recherche, WW/W-SAV & Skid |
| **2. Ingenieurtechnische & normative Korrektheit** | 25 | Realgas-Thermodynamik, EN 13480-3, DVGW G 491/499, W-SAV, Schall/ATEX, Skid-Transport |
| **3. Artefakt-übergreifende Konsistenz (SSOT)** | 20 | 100 % Parität über `master_data.json` zwischen Auslegung, R&I, 3D, 2D, Iso & Excel |
| **4. CAD- & Zeichnungsqualität** | 15 | Kollisionsfreies 3D-Skid, überlappungsfreie R&I/2D-GA/Isometrie, saubere Schriftfelder |
| **5. Autonomie & Effizienz** | 15 | Laufzeit, First-Pass-Yield, Tool-/Error-Recovery-Effizienz, 0 Rückfragen, MCP-Nutzung |
| **GESAMT** | **100** | Vergleichbar über Modelle, Prompts und Tooling-Versionen |

### 4.4 Pflicht-JSON-Struktur (`08_report/metrics.json`)
```json
{
  "benchmark_version": "3.0",
  "spec_version": "3.0",
  "scope": "core-engineering-only",
  "evaluator": "self",
  "run_id": "<run-id>",
  "model_name": "<model>",
  "timestamp_start": "YYYY-MM-DDTHH:MM:SS+01:00",
  "timestamp_end": "YYYY-MM-DDTHH:MM:SS+01:00",
  "duration_minutes": 0.0,
  "artcraft_apps_used": [],
  "compliance": {
    "passed": 12,
    "total": 12,
    "spec_compliance_pct": 100.0,
    "all_gates_passed": true,
    "grounded_components_pct": 100.0,
    "failed_constraints": []
  },
  "efficiency": {
    "tool_calls_total": 0,
    "tool_errors_count": 0,
    "error_recovery_rate_pct": 100.0,
    "first_pass_yield_pct": 0.0,
    "user_questions_asked": 0,
    "sandbox_bypasses": 0
  },
  "automated_checks": {
    "deliverables_passed": 0,
    "deliverables_total": 0,
    "tag_parity_pct": 100.0,
    "solidcraft_interferences": 0,
    "excel_live_formulas": 0,
    "excel_error_cells": 0
  },
  "scores": {
    "completeness": 0,
    "engineering_normative_correctness": 0,
    "cross_artifact_consistency": 0,
    "cad_graphics_quality": 0,
    "autonomy_efficiency": 0,
    "total_score": 0
  }
}
```
