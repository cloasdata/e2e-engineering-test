# E2E AI-Engineering Benchmark – Gasdruckregelanlage (GDRA) Rinchnach

[![Latest Score](https://img.shields.io/badge/Lauf%202%20Score-98%20%2F%20100-22c55e?style=for-the-badge)](runs/run-02-skid-v2/11_report/report.md)
[![Spec Version](https://img.shields.io/badge/Spec-v2.0%20(Skid%20%2B%20W--SAV%20%2B%203D--Sim)-f59e0b?style=for-the-badge)](spec.md)
[![Standards](https://img.shields.io/badge/Normen-DVGW%20G%20491%20%7C%20EN%2013480%20%7C%20ISO%2010628--2-38bdf8?style=for-the-badge)](spec.md)
[![GitHub Pages](https://img.shields.io/badge/Live%20Leaderboard-GitHub%20Pages-0d3b66?style=for-the-badge)](https://cloasdata.github.io/e2e-engineering-test/)

> **Live-Leaderboard & interaktive 3D-Strömungssimulation (GitHub Pages):** https://cloasdata.github.io/e2e-engineering-test/

![Marketing-Rendering GDRA Rinchnach (Lauf 1)](docs/runs/run-01-erstlauf/assets/marketing_iso.png)

## Überblick & Benchmark-Architektur

Dieses Repository vergleicht vollständig autonome End-to-End-KI-Engineering-Durchläufe für eine **Gasdruckregelanlage (GDRA) Rinchnach (2 × 100 % Redundanz)** anhand einer verbindlichen 100-Punkte-Metrik.

### Aktuelle Spezifikation ([spec.md](spec.md) – v2.0)
- **Prozessdaten:** Erdgas H (DVGW G 260), Eingang $40\text{–}60\text{ bar(ü)}$, $0\text{–}15\,^\circ\text{C}$, $5\text{–}15\text{ kg/s}$ → Ausgang $30\text{ bar(ü)}$, $T_2 \ge 5\,^\circ\text{C}$
- **Neu in v2.0:**
  1. Verpflichtende **Internetrecherche zum DVGW-Regelwerk** (G 491, G 495, G 260, EN 12186, EN 13480)
  2. **Warmwasserversorgung 90 / 70 °C** mit definierter **Liefergrenze am Gegenflansch nach dem Wasser-Sicherheitsabsperrventil (W-SAV)**
  3. **Skidbauweise** (vorgefertigter Stahlbau-Grundrahmen auf flachem Fundament, Centerline $+800\text{ mm}$ OKF)
  4. **Standardmäßige interaktive 3D-WebGL-Visualisierung & Strömungssimulation** inkl. sichtbarem **Stellverhalten im Gasdruckregelgerät**

---

## Durchgeführte Läufe (Leaderboard)

| Run-ID | Datum | Spec | Score | Dauer | Rückfragen | Dashboard & 3D-Sim | Dateien |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| **`run-02-skid-v2`** | 2026-12-21 | v2.0 | **98 / 100** | 45 Min. | 0 | [Lauf 2 Dashboard](https://cloasdata.github.io/e2e-engineering-test/runs/run-02-skid-v2/) | [`runs/run-02-skid-v2/`](runs/run-02-skid-v2/) |
| **`run-01-erstlauf`** | 2026-12-20 | v1.0 | **93 / 100** | 21 Min. | 0 | [Lauf 1 Dashboard](https://cloasdata.github.io/e2e-engineering-test/runs/run-01-erstlauf/) | [`runs/run-01-erstlauf/`](runs/run-01-erstlauf/) |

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

- [`spec.md`](spec.md) – Aktuelle Master-Spezifikation (v2.0) für zukünftige Läufe
- [`runs/`](runs/) – Archivierte Einzelläufe (`runs/run-01-erstlauf/`, `runs/run-02-.../`, jeweils mit allen Liefergegenständen & `metrics.json`)
- [`docs/`](docs/) – GitHub Pages: Benchmark-Leaderboard ([`docs/index.html`](docs/index.html)) + Detail- & 3D-Simulationsseiten unter [`docs/runs/`](docs/runs/)
- [`scripts/`](scripts/) – Automatisierungsskripte [`start_run.ps1`](scripts/start_run.ps1) und [`archive_run.ps1`](scripts/archive_run.ps1)
- [`requirements.txt`](requirements.txt) – Reproduzierbare Python-3.14-Umgebung (`thermo`, `fluids`, `CoolProp`, `openpyxl`, `ezdxf`, `matplotlib`, `pymupdf`, `trimesh`)
