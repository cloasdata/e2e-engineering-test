# E2E AI-Engineering Benchmark – Gasdruckregelanlage (GDRA) Rinchnach

[![Latest Score](https://img.shields.io/badge/Lauf%202%20Score-98%20%2F%20100-22c55e?style=for-the-badge)](runs/run-02-skid-v2/11_report/report.md)
[![Spec Version](https://img.shields.io/badge/Core--Spec-v3.0%20(Domäne%20only%20%2B%20SCR%2FFPY)-f59e0b?style=for-the-badge)](spec.md)
[![Standards](https://img.shields.io/badge/Normen-DVGW%20G%20491%20%7C%20EN%2013480%20%7C%20ISO%2010628--2-38bdf8?style=for-the-badge)](spec.md)
[![GitHub Pages](https://img.shields.io/badge/Live%20Leaderboard-GitHub%20Pages-0d3b66?style=for-the-badge)](https://cloasdata.github.io/e2e-engineering-test/)

> **Live-Leaderboard & interaktive 3D-Strömungssimulation (GitHub Pages):** https://cloasdata.github.io/e2e-engineering-test/

![Marketing-Rendering GDRA Rinchnach (Lauf 1)](docs/runs/run-01-erstlauf/assets/marketing_iso.png)

## Überblick & Benchmark-Architektur

Dieses Repository vergleicht vollständig autonome End-to-End-KI-Engineering-Durchläufe für eine **Gasdruckregelanlage (GDRA) Rinchnach (2 × 100 % Redundanz)** anhand einer verbindlichen 100-Punkte-Metrik.

### Modularer Prompt-Aufbau ab v3.0 (Saubere Benchmark-Trennung)
- **Core-Engineering-Benchmark ([`spec.md`](spec.md) – v3.0):** Enthält ausschließlich die **8 eigentlichen Engineering-Domänen-Aufgaben** (DVGW-Regelwerksrecherche, Realgas- & Warmwasser-Auslegung 90/70 °C + W-SAV, R&I-Fließbild, Komponentenrecherche, 3D-Skid-CAD, 2D-Draufsicht, Rohrisometrie, Excel-Listen) und **stoppt direkt nach `08_report/report.md` & `metrics.json`** (erweitert um branchenübliche Metriken: *Specification Compliance Rate*, *Binary Functional Pass*, *First-Pass Yield*, *Tool-Call- & Error-Recovery-Rate*, *Quellen-Grounding*).
- **Post-Benchmark Visualisierung & Website ([`prompts/addon_visualization_web.md`](prompts/addon_visualization_web.md)):** Optional nach dem eingefrorenen Benchmark-Report – erzeugt Marketing-Rendering, vollständige Ergebnis-Galerie & Three.js 3D-Strömungssimulation inkl. Regler-Stellverhalten (`PCV`), ohne die Benchmark-Laufzeit oder Domänen-Scores zu beeinflussen.
- **Optionaler 3D-Druck ([`prompts/addon_3d_print.md`](prompts/addon_3d_print.md)):** Nur auf expliziten Nutzer-Prompt – DfAM-Aufbereitung & Headless-Slicing per OrcaSlicer CLI (Anycubic Chiron).

---

## Durchgeführte Läufe (Leaderboard)

| Run-ID | Datum | Spec | Score | SCR | Dauer | Rückfragen | Dashboard & 3D-Sim | Dateien |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| **`run-03-core-v3`** | 2026-12-22 | v3.0 (Core) | **96 / 100** | **100 %** | 36 Min. | 0 | [Lauf 3 Dashboard](https://cloasdata.github.io/e2e-engineering-test/runs/run-03-core-v3/) | [`runs/run-03-core-v3/`](runs/run-03-core-v3/) |
| **`run-02-skid-v2`** | 2026-12-21 | v2.0 | **98 / 100** | — | 45 Min. | 0 | [Lauf 2 Dashboard](https://cloasdata.github.io/e2e-engineering-test/runs/run-02-skid-v2/) | [`runs/run-02-skid-v2/`](runs/run-02-skid-v2/) |
| **`run-01-erstlauf`** | 2026-12-20 | v1.0 | **93 / 100** | — | 21 Min. | 0 | [Lauf 1 Dashboard](https://cloasdata.github.io/e2e-engineering-test/runs/run-01-erstlauf/) | [`runs/run-01-erstlauf/`](runs/run-01-erstlauf/) |

---

## Clean-Room-Workflow für neue Läufe (Option A)

Um sicherzustellen, dass ein neuer Lauf **keine alten Ergebnisse sieht** (Clean Room), nutzt das Repository einen isolierten `template`-Branch (enthält ausschließlich `spec.md`, `.gitignore` und `requirements.txt`):

```powershell
# 1. Clean-Room-Branch ab 'template' anlegen (synchronisiert automatisch aktuelle spec.md):
.\scripts\start_run.ps1 -RunId "run-02-skid-v2"

# 2. Antigravity neu starten (lädt alle 6 MCP-Server & PATH) und NEUE Konversation öffnen:
#    Prompt: "Lies spec.md und führe den Lauf durch."

# 3. Nach Abschluss auf dem Run-Branch committen, auf 'main' wechseln und archivieren:
git add -A
git commit -m "Complete benchmark run run-02-skid-v2"
git checkout main
.\scripts\archive_run.ps1 -RunId "run-02-skid-v2"
git add -A
git commit -m "Archive benchmark run run-02-skid-v2"
git push -u origin main
```

---

## Repository-Struktur (`main`)

- [`spec.md`](spec.md) – Fokussierter Core-Engineering-Benchmark (v3.0, Stopp nach `08_report/`)
- [`prompts/`](prompts/) – Optionale Post-Benchmark-Prompts ([`addon_visualization_web.md`](prompts/addon_visualization_web.md), [`addon_3d_print.md`](prompts/addon_3d_print.md))
- [`runs/`](runs/) – Archivierte Einzelläufe (`runs/run-01-erstlauf/`, `runs/run-02-skid-v2/`, …)
- [`docs/`](docs/) – GitHub Pages: Benchmark-Leaderboard ([`docs/index.html`](docs/index.html)) + Detail- & 3D-Simulationsseiten unter [`docs/runs/`](docs/runs/)
- [`scripts/`](scripts/) – Automatisierungsskripte [`start_run.ps1`](scripts/start_run.ps1) und [`archive_run.ps1`](scripts/archive_run.ps1)
- [`requirements.txt`](requirements.txt) – Reproduzierbare Python-3.14-Umgebung (`thermo`, `fluids`, `CoolProp`, `openpyxl`, `ezdxf`, `matplotlib`, `pymupdf`, `trimesh`)
