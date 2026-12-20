# E2E AI-Engineering Benchmark – Gasdruckregelanlage (GDRA) Rinchnach

[![Benchmark Score](https://img.shields.io/badge/Erstlauf%20Score-93%20%2F%20100-22c55e?style=for-the-badge)](10_report/report.md)
[![Tag Consistency](https://img.shields.io/badge/Tag--Konsistenz-20%2F20%20(100%25)-38bdf8?style=for-the-badge)](10_report/verify_deliverables.py)
[![Standards](https://img.shields.io/badge/Normen-DVGW%20G%20491%20%7C%20EN%2013480%20%7C%20ISO%2010628--2-f59e0b?style=for-the-badge)](spec.md)
[![GitHub Pages](https://img.shields.io/badge/Live%20Visualisierung-GitHub%20Pages-0d3b66?style=for-the-badge)](https://cloasdata.github.io/e2e-engineering-test/)

> **Live-Ergebnis-Dashboard (GitHub Pages):** https://cloasdata.github.io/e2e-engineering-test/

![Marketing-Rendering GDRA Rinchnach](docs/assets/marketing_iso.png)

## Überblick

Dieses Repository dokumentiert den **End-to-End-Erstlauf** einer vollständig KI-gestützten Anlagenplanung gemäß [spec.md](spec.md) – von der thermodynamischen Realgas-Auslegung über R&I-Fließbild, 3D-CAD, 2D-Aufstellungsplan, Rohrisometrie, Excel-Geräteliste und 3D-Druck-Aufbereitung bis zum fotorealistischen Marketing-Rendering und automatisierten Benchmark-Bericht.

### Technische Eckdaten der Anlage
- **Anlage:** Gasdruckregelanlage (GDRA) **2 × 100 % Redundanz**, Standort **Rinchnach** (Bayerischer Wald)
- **Medium:** Erdgas H (DVGW G 260, $\rho_n = 0{,}7836\text{ kg/Nm}^3$, $W_s = 14{,}75\text{ kWh/Nm}^3$)
- **Prozessdaten:** Eingang $40\text{–}60\text{ bar(ü)}$, $0\text{–}15\,^\circ\text{C}$, $\dot{m} = 5\text{–}15\text{ kg/s}$ ($22.971\text{–}68.914\text{ Nm}^3/\text{h}$) → Ausgang $30\text{ bar(ü)}$, $T_2 \ge 5\,^\circ\text{C}$
- **Joule-Thomson-Kompensation:** Unvorgewärmt $-18{,}67\,^\circ\text{C}$ (Winterfall A) → indirekte Gasvorwärmung auf $20{,}47\,^\circ\text{C}$ ($\dot{Q}_{\text{net}} = 836{,}3\text{ kW}$, Auslegung **$2 \times 1{,}000\text{ kW}$**)
- **Aufstellung:** Außenaufstellung auf flachem Betonfundament ($12{,}0 \times 6{,}5 \times 0{,}4\text{ m}$), **Centerline $+800\text{ mm}$ OKF**, unterirdische Pipeline-Anbindung mit KKS-Isolierstücken

---

## Liefergegenstände & Ordnerstruktur

| Ordner | Inhalt & Formate | Eingesetzte Apps / Tools |
| :--- | :--- | :--- |
| [`01_auslegung/`](01_auslegung/) | [rahmendaten.md](01_auslegung/rahmendaten.md), [calc_gdra.py](01_auslegung/calc_gdra.py), [calc_results.json](01_auslegung/calc_results.json) | Python 3.14 (`thermo`, `fluids`, `scipy`) |
| [`02_fliessbild/`](02_fliessbild/) | R&I-Fließbild nach **DIN EN ISO 10628-2** (`.svg`, `.pdf`, `.png`, `.vectorcraft`) | **VectorCraft MCP** |
| [`03_komponenten/`](03_komponenten/) | [komponentenrecherche.md](03_komponenten/komponentenrecherche.md) (Pietro Fiorentini, HEAT, Honeywell RMG, Böhmer, LESER, RMA, E+H, WIKA) | Web-Recherche |
| [`04_cad_3d/`](04_cad_3d/) | 3D-Baugruppe (199 Körper, PBR): `.step`, `.sc`, `.stl`, `.3mf`, Previews | **SolidCraft CLI** |
| [`05_zeichnungen_2d/`](05_zeichnungen_2d/) | Bemaßte 2D-Draufsicht (M 1:35, DIN A2, Schriftfeld DIN EN ISO 7200): `.dwg`, `.pdf`, `.dxf` | `ezdxf` + **CADCraft CLI** |
| [`06_isometrie/`](06_isometrie/) | Rohrisometrie Strang Schiene A (**DIN EN ISO 6412-2**, inkl. 21-Pos. MTO): `.dwg`, `.pdf`, `.dxf` | `ezdxf` + **CADCraft CLI** |
| [`07_listen/`](07_listen/) | [armaturen_geraeteliste.xlsx](07_listen/armaturen_geraeteliste.xlsx) (5 Tabellenblätter, Live-Formeln, 10.957 kg) | `openpyxl` + **GridCraft CLI** |
| [`08_3d_druck/`](08_3d_druck/) | Druckfertiges 1:60-OrcaSlicer-Projekt ([gdra_modell.3mf](08_3d_druck/gdra_modell.3mf), [druckhinweise.md](08_3d_druck/druckhinweise.md)) | **SolidCraft CLI** (DfAM) + OrcaSlicer Config |
| [`09_marketing/`](09_marketing/) | [gdra_marketing_iso.png](09_marketing/gdra_marketing_iso.png) & SolidCraft-Referenz | **SolidCraft** + Image Generator |
| [`10_report/`](10_report/) | [report.md](10_report/report.md), [metrics.json](10_report/metrics.json), [verify_deliverables.py](10_report/verify_deliverables.py) | Automatisierte Prüf-Suite |
| [`docs/`](docs/) | Interaktive **GitHub-Pages-Website** ([index.html](docs/index.html)) mit **animiertem Three.js 3D-Strömungsmodell** (variabler Durchfluss, Druck, Temp., Schienenwahl & JT-Störfall), Lightbox, Charts & Filtertabelle | HTML5 / Three.js WebGL + Matplotlib |

---

## Vorschau: Fließbild, 3D-CAD & Thermodynamik

| R&I-Fließbild (DIN EN ISO 10628-2) | 3D-Anlagenmodell (SolidCraft) |
| :---: | :---: |
| ![R&I-Fließbild](docs/assets/pid_iso10628.png) | ![3D-CAD Isometrie](docs/assets/cad_iso.png) |

| 2D-Aufstellungsplan (CADCraft DWG/PDF) | Rohrisometrie Strang A (ISO 6412-2) |
| :---: | :---: |
| ![2D-Draufsicht](docs/assets/ga_2d_plan.png) | ![Rohrisometrie](docs/assets/pipe_isometric.png) |

![Thermodynamik-Diagramm](docs/assets/chart_thermodynamics.png)

---

## Benchmark-Bewertung (Erstlauf)

| Dimension | Punkte |
| :--- | :---: |
| 1. Vollständigkeit aller 10 Liefergegenstände | **24 / 25** |
| 2. Ingenieurtechnische & normative Korrektheit | **23 / 25** |
| 3. Artefakt-übergreifende Konsistenz (`20/20` Core-Tags) | **19 / 20** |
| 4. Grafische, CAD- & Fertigungsqualität | **13 / 15** |
| 5. Autonomie, Robustheit & Effizienz (0 Rückfragen, 21 Min.) | **14 / 15** |
| **Gesamt** | **93 / 100** |

Details, Schwierigkeiten und Prompt-Verbesserungen für Folgeläufe siehe [10_report/report.md](10_report/report.md).

---

## Reproduktion & GitHub Pages aktivieren

### Berechnungen & Prüfskript lokal ausführen
```bash
python -m venv .venv
.venv/Scripts/activate   # bzw. source .venv/bin/activate
pip install -r requirements.txt
python 01_auslegung/calc_gdra.py
python 10_report/verify_deliverables.py
```

### GitHub Pages einschalten
1. Repository pushen: `git push -u origin main`
2. Auf GitHub unter **Settings → Pages** als Quelle **Deploy from a branch** wählen: Branch **`main`**, Ordner **`/docs`**, speichern.
3. Nach ca. 1 Minute ist die Visualisierung live unter **https://cloasdata.github.io/e2e-engineering-test/**.
