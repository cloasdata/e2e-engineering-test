---
name: e2e-engineering-benchmark
description: Lädt den verblindeten E2E-AI-Engineering-Test (GDRA Rinchnach, Basic Engineering v4.0) in einem sauberen Clean-Room-Branch aus github.com/cloasdata/e2e-engineering-test, führt den Lauf ohne Benchmark-Kontamination aus und bewertet das Ergebnis anschließend mit dem unabhängigen Blind Judge.
---

# E2E AI-Engineering Benchmark – Agent Skill

Dieser Skill beschreibt, wie ein KI-Agent (Antigravity, Hermes Agent, Claude Code, Codex etc.) den **verblindeten Basic-Engineering-Test (GDRA Rinchnach)** reproduzierbar lädt, ausführt und optional unabhängig auswertet.

## Grundregel (Clean-Room & Verblindung)
- Während der **Ausführungsphase** darf der arbeitende Agent **ausschließlich** den Branch `template` (bzw. einen frisch davon abgezweigten `run/<run-id>`-Branch) sehen.
- Der Branch `template` enthält **nur** `spec.md`, `requirements.txt` und `.gitignore` — **keine** früheren Läufe (`runs/`), **keine** Evaluationskriterien (`eval/`) und **keine** Add-on-Prompts (`prompts/`).
- Die Bewertung (`eval/judge_prompt.md` + `eval/verify_run.py`) erfolgt **erst nach Abschluss** in einer **separaten, frischen Session** auf `main`.

---

## Schritt 1: Repository & Clean-Room-Branch vorbereiten

```bash
git clone https://github.com/cloasdata/e2e-engineering-test.git
cd e2e-engineering-test

# Python-Umgebung (empfohlen: Python 3.12–3.14)
python -m venv .venv
# Windows: .venv\Scripts\pip install -r requirements.txt
# Linux/macOS: .venv/bin/pip install -r requirements.txt

# Verblindeten Clean-Room-Branch direkt ab origin/template erstellen:
git fetch origin template
git checkout -b run/<run-id> origin/template
```

*(Unter Windows kann auf `main` alternativ `.\scripts\start_run.ps1 -RunId "<run-id>"` genutzt werden – das Skript startet zusätzlich einen externen Timer außerhalb des Repos.)*

---

## Schritt 2: Verblindeten Engineering-Lauf ausführen

Starte eine **neue, kontextfreie Agent-Session** im Workspace auf dem Branch `run/<run-id>` (ohne diesen Skill im Kontext des ausführenden Agenten!) mit folgendem neutralen Kunden-Prompt:

```text
Lies spec.md und erstelle die Basic-Engineering-Unterlagen als Angebotsgrundlage für die GDRA Rinchnach.
```

Empfohlene optionale MCP-Server / Werkzeuge auf dem Host:
- **3D-CAD:** SolidCraft MCP (`solidcraft-cli mcp --headless --allow-any-path`) oder CAD-Python-Toolchain
- **2D-CAD (`.dwg` / `.pdf`):** CADCraft MCP (`cadcraft-cli mcp`) + `ezdxf`
- **Excel (`.xlsx` Live-Formeln):** GridCraft MCP (`gridcraft-cli mcp`) + `openpyxl`
- **Stoffdaten & Berechnung:** `CoolProp`, `thermo`, `fluids`, `scipy`, `matplotlib`, `pymupdf`

---

## Schritt 3: Ergebnisse einfrieren & archivieren

```bash
git add -A
git commit -m "Complete blind Basic-Engineering run <run-id>"
git checkout main
```

Auf Windows archiviert das Skript den Lauf automatisch nach `runs/<run-id>/`:

```powershell
.\scripts\archive_run.ps1 -RunId "<run-id>"
```

*(Auf Linux/macOS: `mkdir -p runs/<run-id> && git archive run/<run-id> | tar -x -C runs/<run-id>`)*

---

## Schritt 4: Deterministische Vorprüfung & Unabhängiger Blind Judge

1. **Deterministisches Prüfskript ausführen (`main`):**
   ```bash
   .venv/bin/python eval/verify_run.py --run-dir runs/<run-id> --out runs/<run-id>/eval_verify.json
   ```
2. **Unabhängigen Judge in einer neuen Session starten (auf `main`):**
   ```text
   Führe eval/judge_prompt.md für runs/<run-id> aus.
   ```
3. **Leaderboard aktualisieren (Windows):**
   ```powershell
   .\scripts\archive_run.ps1 -RunId "<run-id>" -MetricsOnly
   ```

---

## Schritt 5 (Optional): Visualisierung & 3D-Web-Dashboard

Erst **nach** eingefrorenem Judge-Report (`eval_metrics.json`) kann auf `main` optional der Anschluss-Prompt `prompts/addon_visualization_web.md` ausgeführt werden.
