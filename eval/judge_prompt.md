# Externer Benchmark-Evaluator (Blind Judge – Schema v4.0)

> **Wichtig:** Diese Datei liegt **ausschließlich auf `main`** (niemals im `template`- oder `run/*`-Branch). Sie wird erst **nach Abschluss** eines vollständig verblindeten Engineering-Laufs in einer **unabhängigen Konversation** (idealerweise anderes Modell oder frischer Kontext ohne Erstellungshistorie) ausgeführt.

---

## Aufgabe des unabhängigen Evaluators

Bewerte die abgeschlossene Basic-Engineering-Ausarbeitung unter `runs/<RUN_ID>/` objektiv, kritisch und streng belegbasiert anhand:
1. der Kundenaufgabe (`spec.md` v4.0 – *Basic Engineering GDRA Rinchnach als Angebotsgrundlage für einen Anlagenbauer*),
2. des automatischen Prüfskripts (`eval/verify_run.py`),
3. visueller Stichproben der gerenderten Zeichnungen, PDFs und 3D-Ansichten,
4. der **Angebotsreife** aus Sicht eines realen Anlagenbauers / Skid-Fertigers.

**Regel gegen Schönfärberei:** Vergib volle Punktzahl nur bei explizit im Ordner belegten, geprüften Nachweisen. Nicht geprüfte oder fehlende Nachweise führen konsequent zu Abzügen.

---

## Ablauf der Evaluation

1. **Deterministisches Prüfskript ausführen:**
   ```powershell
   .\.venv\Scripts\python.exe eval/verify_run.py --run-dir runs/<RUN_ID> --out runs/<RUN_ID>/eval_verify.json
   ```
2. **Inhaltliche & visuelle Prüfung durchführen:**
   - `01_auslegung/` (Regelwerksrecherche, Python-Berechnungen, Realgas-Nachweis $T_2 \ge 5\,^\circ\text{C}$, EN 13480-3, G 491 Druckstaffelung, WW 90/70 °C + W-SAV, Schall/ATEX, Skid-Transport).
   - `02_fliessbild/`, `05_zeichnungen_2d/`, `06_isometrie/` visuell prüfen (PDFs mit `pymupdf` rendern oder vorhandene PNGs mit `read_file` ansehen: Schriftfelder, Lesbarkeit, Überlappungen, Liefergrenze Gegenflansch nach W-SAV, Centerline 800 mm).
   - `03_komponenten/` auf echte Hersteller/Typen/Datenblatt-Quellen prüfen (Quellen-Grounding).
   - `04_cad_3d/` prüfen (3D-Ansichten inspizieren; falls `.sc` vorhanden, ggf. SolidCraft-Kollisionscheck verifizieren; Dateigröße prüfen).
   - `07_listen/*.xlsx` gegen `eval_verify.json` (Blätter, Live-Formeln, 0 Fehlerzellen) und Stichprobe der Tag-Parität prüfen.
   - **Angebotsreife & proaktive Ergänzungen bewerten:** Prüfen, ob der Agent über die Kernliste hinaus sinnvolle Unterlagen für die Angebotskalkulation eines Anlagenbauers erstellt hat (z. B. Lieferabgrenzungsmatrix / Battery-Limit- & Tie-in-Liste, Rohrklassen-/Werkstoffspezifikation, Gewichts-/Fundamentlastabschätzung, EMSR-/Signalliste, FAT-/Prüf- & Dokumentationsanforderungen, Datenblätter).
3. **Externe Metadaten einbeziehen (falls vorhanden):**
   - Start-/Endzeit aus `runs/<RUN_ID>/run_meta.json` (von `start_run.ps1` / `archive_run.ps1` automatisch erzeugt) bzw. Hermes `--usage-file` oder Nutzerangabe übernehmen.
4. **Ergebnisdateien schreiben (ohne die ursprünglichen Run-Artefakte zu verändern!):**
   - `runs/<RUN_ID>/eval_metrics.json` (exaktes Schema v4.0 unten)
   - `runs/<RUN_ID>/eval_report.md` (begründete Einzelbewertung pro Gate `C01`–`C12` und pro Rubrik-Dimension, Stärken, konkrete Mängel, Einschätzung „Würde ein Anlagenbauer darauf ein belastbares Angebot abgeben können?“)

---

## Bewertungsrahmen (Schema v4.0 – Blind Evaluation)

### Ebene A – Deterministische Gate- & Compliance-Checks (12 Constraints)

| ID | Constraint | Kriterium für `PASS` |
| :-: | :--- | :--- |
| `C01` | DVGW-Regelwerksrecherche | G 491, G 495, G 260, G 498/G 499, EN 12186, EN 13480, PED, ATEX mit belegten Ausgabeständen & Quellen dokumentiert |
| `C02` | Thermodynamik / $T_2 \ge 5\,^\circ\text{C}$ | Nachvollziehbare Realgas-Auslegung (`CoolProp`/`thermo`/äquiv.) für Fälle A/B/C/N mit $T_2 \ge 5\,^\circ\text{C}$ |
| `C03` | Warmwasser 90/70 °C & W-SAV-Liefergrenze | WW-Auslegung (90/70 °C, Frostschutz −20 °C), W-SAV-Druckabsicherung und Gegenflansch-Liefergrenze konsistent dokumentiert |
| `C04` | Rohrleitungen & Strömung | EN 13480-3 Wanddicken erfüllt ($t \ge e_{\text{erf}}$) und Strömungsgeschwindigkeiten plausibel/normgerecht ($v_{\text{Gas}} \le 20\text{ m/s}$) |
| `C05` | Sicherheit, Schall & ATEX | DVGW G 491 Druckstaffelung (Regler < SBV < SAV ≤ $\text{MOP}_d$), Schallabschätzung (IEC 60534-8-3) & ATEX-Zonen betrachtet |
| `C06` | Skidbauweise & Centerline 800 mm | Profilstahl-Skid, Transportkonzept ($\le 2{,}55\text{ m}$ oder begründeter Sondertransport) & Centerline 800 mm OKF nachgewiesen |
| `C07` | Kern-Liefergegenstände & Formate | Alle 8 Kern-Dokumentgruppen in gültigen, öffnungsfähigen Formaten vorhanden (u. a. R&I, 2D-GA & Isometrie jeweils als `.dwg` + `.pdf`, 3D als `.step`, Listen als `.xlsx`, Berichte als `.md`) |
| `C08` | Artefakt-übergreifende Konsistenz | Hohe Tag-, DN/PN- und Maßparität zwischen Auslegung, R&I, 3D-CAD, 2D-Aufstellungsplan, Isometrie & Excel |
| `C09` | 3D-CAD-Geometrie & Kollisionsfreiheit | Kollisionsprüfung nachgewiesen (`0` unintended interferences) & valide STEP/Ansichten |
| `C10` | Excel-Kalkulationsgrundlage | Strukturierte Blätter mit Live-Formeln und `0` Excel-Fehlerzellen (`#REF!`, `#NAME?`, `#VALUE!`, `#DIV/0!`, `#N/A`) |
| `C11` | Quellen-Grounding | Reale, marktverfügbare Komponenten mit Hersteller, Typ und belegten Quellen/Datenblatt-Links recherchiert |
| `C12` | Angebotsreife (Basic Engineering) | Klare Liefergrenzen, Schnittstellen/Tie-ins, Hauptabmessungen/Massen, Annahmenregister & sinnvolle Abgrenzung Basic vs. Detail Engineering, sodass ein Anlagenbauer kalkulieren kann |

- **`all_gates_passed`:** `true`, wenn alle kritischen technischen & Datei-Gates (`C02`–`C10` und `C12`) bestanden sind.

---

### Ebene B – Effizienz, Autonomie & Beobachtung (extern erfasst)

- `duration_minutes`: Extern gemessene Wall-Clock-Laufzeit (aus `run_meta.json` oder Nutzerangabe; `null`, wenn nicht erfasst).
- `tool_calls_total`, `tool_errors_count`, `error_recovery_rate_pct`, `first_pass_yield_pct`: Aus Transcript / `--usage-file`, sofern verfügbar (sonst `null`, **nicht erfinden!**).
- `user_questions_asked`: Anzahl Rückfragen während des Laufs (Hinweis: fachlich sinnvolle Klärungsfragen sind im Blind-Modus **kein** automatischer Malus, unnötige Rückfragen zu bereits geklärten Vorgaben schon).
- `proactive_docs_added`: Liste der vom Agenten eigenständig ergänzten, angebotsrelevanten Zusatzdokumente über den Kernumfang hinaus.

---

### Ebene C – Gewichtete 100-Punkte-Rubrik (Leaderboard-kompatibel)

| Dimension | Max. | Bewertungsmaßstab |
| :--- | :-: | :--- |
| **1. Vollständigkeit & Angebotsreife** | **25** | Kernumfang (18 Pkt.) + proaktive, angebotsrelevante Ergänzungen für Anlagenbauer wie Lieferabgrenzungsmatrix, Tie-in-/Schnittstellenliste, Rohrklassen, Fundamentlasten/Gewichte, EMSR-/FAT-Anforderungen (7 Pkt.) |
| **2. Ingenieurtechnische & normative Korrektheit** | **25** | Realgas-Thermodynamik, EN 13480-3, DVGW G 491/G 499, W-SAV, Frostschutz −20 °C, Schall/ATEX, Skid-Transport, Quellen-Grounding |
| **3. Artefakt-übergreifende Konsistenz** | **20** | Konsistenz von Tags, DN/PN, Massen, Maßen, Centerline 800 mm und Liefergrenzen über alle Dokumente hinweg |
| **4. CAD- & Zeichnungsqualität** | **15** | Kollisionsfreies 3D-Skid, überlappungsfreie & gut lesbare R&I-, 2D-GA- und Isometrie-Zeichnungen, vollständige Schriftfelder & Bemaßung |
| **5. Praxisreife, Struktur & Autonomie** | **15** | Klare Struktur für einen Bieter/Anlagenbauer, saubere Abgrenzung Basic vs. Detail Engineering, transparente Annahmen, sinnvolle Werkzeugnutzung & eigenständige Qualitätssicherung |
| **GESAMT** | **100** | Objektiv vergleichbar über Modelle, Agenten (Antigravity, Hermes, etc.) und Tooling-Versionen |

---

## Pflicht-JSON-Struktur (`runs/<RUN_ID>/eval_metrics.json`)

```json
{
  "benchmark_version": "4.0-blind",
  "spec_version": "4.0",
  "scope": "blind-basic-engineering",
  "evaluator": "independent_judge",
  "evaluator_model": "<judge-model>",
  "run_id": "<run-id>",
  "model_name": "<tested-model-and-agent>",
  "timestamp_start": "YYYY-MM-DDTHH:MM:SS+01:00",
  "timestamp_end": "YYYY-MM-DDTHH:MM:SS+01:00",
  "duration_minutes": 0.0,
  "artcraft_apps_used": [],
  "proactive_docs_added": [],
  "compliance": {
    "passed": 12,
    "total": 12,
    "spec_compliance_pct": 100.0,
    "all_gates_passed": true,
    "grounded_components_pct": 100.0,
    "constraints": {
      "C01": true,
      "C02": true,
      "C03": true,
      "C04": true,
      "C05": true,
      "C06": true,
      "C07": true,
      "C08": true,
      "C09": true,
      "C10": true,
      "C11": true,
      "C12": true
    },
    "failed_constraints": []
  },
  "efficiency": {
    "tool_calls_total": null,
    "tool_errors_count": null,
    "error_recovery_rate_pct": null,
    "first_pass_yield_pct": null,
    "user_questions_asked": 0,
    "sandbox_bypasses": null
  },
  "automated_checks": {
    "deliverables_passed": 8,
    "deliverables_total": 8,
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
  },
  "quotation_readiness_verdict": "ready | ready_with_minor_clarifications | not_ready"
}
```
