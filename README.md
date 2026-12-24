# E2E AI-Engineering Benchmark – Gasdruckregelanlage (GDRA) Rinchnach

[![Latest Score](https://img.shields.io/badge/Lauf%205%20(Hermes%20Blind%20Judge)-91%20%2F%20100-22c55e?style=for-the-badge)](runs/run-05-hermes-v4/eval_report.md)
[![Spec Version](https://img.shields.io/badge/Spec-v4.0%20Blind%20Basic%20Engineering-f59e0b?style=for-the-badge)](spec.md)
[![Standards](https://img.shields.io/badge/Normen-DVGW%20G%20491%20%7C%20EN%2013480%20%7C%20ISO%2010628--2-38bdf8?style=for-the-badge)](spec.md)
[![GitHub Pages](https://img.shields.io/badge/Live%20Leaderboard-GitHub%20Pages-0d3b66?style=for-the-badge)](https://cloasdata.github.io/e2e-engineering-test/)

> **Live-Leaderboard & interaktive 3D-Strömungssimulation (GitHub Pages):** https://cloasdata.github.io/e2e-engineering-test/

![Marketing-Rendering GDRA Rinchnach (Lauf 3)](docs/runs/run-03-core-v3/assets/gdra_marketing_iso.png)

## Überblick & Benchmark-Architektur

Dieses Repository vergleicht vollständig autonome End-to-End-KI-Engineering-Durchläufe für das **Basic Engineering einer Gasdruckregelanlage (GDRA) Rinchnach (2 × 100 % Redundanz, Skidbauweise)**.

### Verblindete Architektur ab v4.0 (Blind Execution + External Judge)
- **Verblindete Aufgabenstellung ([`spec.md`](spec.md) – v4.0):** Formuliert als realistisches **Basic-Engineering-Lastenheft / Angebotsgrundlage für einen Anlagenbauer** – vollständig **ohne** Erwähnung von Benchmark, Clean-Room, Scores oder Metriken. Der Dokumentenkernumfang ist ausdrücklich **erweiterbar**, sodass getestet wird, ob der Agent aus Sicht eines Anlagenbauers fehlende angebotsrelevante Unterlagen (z. B. Lieferabgrenzungsmatrix, Tie-in-/Schnittstellenliste, Rohrklassen, Fundamentlasten, EMSR-/FAT-Anforderungen) eigenständig erkennt und ergänzt.
- **Unabhängige Bewertung ([`eval/`](eval/) – nur auf `main`):** Deterministisches Prüfskript ([`eval/verify_run.py`](eval/verify_run.py)) + externer **Blind-Judge-Prompt ([`eval/judge_prompt.md`](eval/judge_prompt.md))**, der erst nach Abschluss eines Laufs in einer separaten Session die 12 Gate-Constraints (`C01`–`C12`), Angebotsreife und 100-Punkte-Rubrik objektiv bewertet (`eval_metrics.json`, `"evaluator": "independent_judge"`).
- **Post-Benchmark Add-ons ([`prompts/`](prompts/) – nur auf `main`):**
  - [`prompts/addon_visualization_web.md`](prompts/addon_visualization_web.md) – Marketing-Rendering, Ergebnis-Galerie & Three.js 3D-Strömungssimulation inkl. Regler-Stellverhalten (`PCV`).
  - [`prompts/addon_3d_print.md`](prompts/addon_3d_print.md) – Optionale DfAM-Aufbereitung & Headless-Slicing per OrcaSlicer CLI (Anycubic Chiron).

---

## Durchgeführte Läufe (Leaderboard)

| Run-ID | Datum | Spec | Evaluator | Score | SCR | Dauer | Rückfragen | Dashboard / Report | Dateien |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| **`run-05-hermes-v4`** | 2026-12-24 | v4.0 (Blind · Hermes) | **Blind Judge** | **91 / 100** | **91,7 %** *(11/12)* | 85 Min. | 0 | [Lauf 5 Dashboard](https://cloasdata.github.io/e2e-engineering-test/runs/run-05-hermes-v4/) · [Judge](runs/run-05-hermes-v4/eval_report.md) | [`runs/run-05-hermes-v4/`](runs/run-05-hermes-v4/) |
| **`run-04-blind-v4`** | 2026-12-23 | v4.0 (Blind · AGY) | **Blind Judge** | **84 / 100** | **100 %** *(12/12)* | — *(Pause)* | 0 | [Lauf 4 Dashboard](https://cloasdata.github.io/e2e-engineering-test/runs/run-04-blind-v4/) · [Judge](runs/run-04-blind-v4/eval_report.md) | [`runs/run-04-blind-v4/`](runs/run-04-blind-v4/) |
| **`run-03-core-v3`** | 2026-12-22 | v3.0 (Core) | Self | **96 / 100** | **100 %** | 36 Min. | 0 | [Lauf 3 Dashboard](https://cloasdata.github.io/e2e-engineering-test/runs/run-03-core-v3/) | [`runs/run-03-core-v3/`](runs/run-03-core-v3/) |
| **`run-02-skid-v2`** | 2026-12-21 | v2.0 | Self | **98 / 100** | — | 45 Min. | 0 | [Lauf 2 Dashboard](https://cloasdata.github.io/e2e-engineering-test/runs/run-02-skid-v2/) | [`runs/run-02-skid-v2/`](runs/run-02-skid-v2/) |
| **`run-01-erstlauf`** | 2026-12-20 | v1.0 | Self | **93 / 100** | — | 21 Min. | 0 | [Lauf 1 Dashboard](https://cloasdata.github.io/e2e-engineering-test/runs/run-01-erstlauf/) | [`runs/run-01-erstlauf/`](runs/run-01-erstlauf/) |

---

## Verblindeter Clean-Room-Workflow für neue Läufe

Der isolierte `template`-Branch enthält **ausschließlich** `spec.md`, `.gitignore` und `requirements.txt` (keine `eval/`-Dateien, keine `prompts/`, keine alten Läufe). Die Laufzeit wird extern im Temp-Verzeichnis mitgeschnitten:

```powershell
# 1. Verblindeten Clean-Room-Branch ab 'template' anlegen & externen Timer starten:
.\scripts\start_run.ps1 -RunId "run-04-blind-v4"

# 2. NEUE KI-Konversation öffnen (Antigravity oder Hermes Agent) mit neutralem Auftrag:
#    Prompt: "Lies spec.md und erstelle die Basic-Engineering-Unterlagen als Angebotsgrundlage für die GDRA Rinchnach."

# 3. Nach Abschluss auf dem Run-Branch committen, auf 'main' wechseln und archivieren:
git add -A
git commit -m "Complete run-04-blind-v4"
git checkout main
.\scripts\archive_run.ps1 -RunId "run-04-blind-v4"

# 4. Unabhängigen Judge in neuer Session auf 'main' ausführen:
#    Prompt: "Führe eval/judge_prompt.md für runs/run-04-blind-v4 aus."

# 5. Leaderboard (docs/runs.json) aus eval_metrics.json aktualisieren:
.\scripts\archive_run.ps1 -RunId "run-04-blind-v4" -MetricsOnly
```

---

## Repository-Struktur (`main`)

- [`spec.md`](spec.md) – Verblindete Basic-Engineering-Aufgabenstellung (v4.0, Angebotsgrundlage für Anlagenbauer)
- [`eval/`](eval/) – Externes Evaluations-Framework ([`verify_run.py`](eval/verify_run.py), [`judge_prompt.md`](eval/judge_prompt.md)) – nie im `template`-Branch
- [`prompts/`](prompts/) – Optionale Post-Run-Prompts ([`addon_visualization_web.md`](prompts/addon_visualization_web.md), [`addon_3d_print.md`](prompts/addon_3d_print.md)) – nie im `template`-Branch
- [`runs/`](runs/) – Archivierte Einzelläufe (`runs/run-01-erstlauf/`, `runs/run-02-skid-v2/`, `runs/run-03-core-v3/`, …)
- [`docs/`](docs/) – GitHub Pages: Leaderboard ([`docs/index.html`](docs/index.html)) + Detail- & 3D-Simulationsseiten unter [`docs/runs/`](docs/runs/)
- [`scripts/`](scripts/) – Automatisierungsskripte [`start_run.ps1`](scripts/start_run.ps1) und [`archive_run.ps1`](scripts/archive_run.ps1)
- [`requirements.txt`](requirements.txt) – Reproduzierbare Python-3.14-Umgebung (`thermo`, `fluids`, `CoolProp`, `openpyxl`, `ezdxf`, `matplotlib`, `pymupdf`, `trimesh`)
