# Optionales Add-on: 3D-Druck-Aufbereitung (OrcaSlicer)

> **Hinweis:** Dieser Prompt ist **optional** und wird nur auf ausdrücklichen Wunsch des Nutzers ausgeführt – unabhängig vom Core-Engineering-Benchmark (`spec.md`). Die Benchmark-Dateien `08_report/metrics.json` und `08_report/report.md` werden dabei nicht verändert.

---

## Ziel

Ableitung eines direkt druckbaren **OrcaSlicer-Projektfiles (`.3mf`)** aus dem bestehenden 3D-Skid-CAD-Modell (`04_cad_3d/gdra_skid.sc` bzw. `.step`), zugeschnitten auf den lokal installierten 3D-Drucker.

---

## Anforderungen

1. **Druckgerechte Aufbereitung (DfAM):**
   - Sinnvoller Modellmaßstab passend zum Ziel-Druckbett (z. B. **1 : 50** für Anycubic Chiron $400 \times 400\text{ mm}$ oder **1 : 60** für Standard-Druckbett $220 \times 220\text{ mm}$).
   - **Planare Auflage auf $Z = 0{,}0\text{ mm}$:** Unterirdische Rohrabschnitte unterhalb OK/UK Fundament entfernen bzw. bündig abschließen, sodass das Modell vollflächig aufliegt.
   - **Mindestwandstärke / -durchmesser:** Feine Geometrien (Ausblaseleitungen, Handräder, Stützen) auf mindestens **$1{,}8\text{ mm}$** (≥ 4 Wandlinien bei $0{,}4\text{ mm}$-Düse) verstärken.
   - **Kompaktes Mesh (< 10 MB):** Export mit sinnvoller Sehnentoleranz (z. B. `--chord 0.12 --flat-faces compact --curved-faces chord`), Manifold-/Geometrieprüfung per `trimesh`.

2. **Headless-Slicing mit OrcaSlicer CLI:**
   - Lokale OrcaSlicer-Installation (`C:\Program Files\OrcaSlicer\orca-slicer.exe`) und Benutzerprofile unter `%APPDATA%\OrcaSlicer\user\default\` verwenden (Standard auf dieser Maschine: **Anycubic Chiron 0.4 nozzle - Orca Default**, **Generic PLA @Anycubic - Kopieren**, **0.20mm Standard @Anycubic Chiron - Kopieren** – bzw. gewünschtes Profil des Nutzers).
   - Echtes Headless-Slicing ausführen (`--datadir`, `--load-settings`, `--load-filaments`, `--arrange 1`, `--slice 0`, `--export-3mf`).
   - Aus dem erzeugten G-Code exakt auslesen und dokumentieren:
     - Anzahl Schichten (`total layer number`)
     - Geschätzte Druckzeit (`estimated printing time`)
     - Filamentverbrauch in Gramm und Metern (`filament used [g] / [mm]`)
   - Temporäre G-Code-Dateien nach dem Auslesen wieder entfernen (nur das kompakte `.3mf` behalten).

---

## Liefergegenstände

- `11_3d_druck/gdra_skid_modell.3mf` (fertiges OrcaSlicer-Projektfile < 10 MB)
- `11_3d_druck/gdra_skid_print.stl` (aufbereitetes DfAM-Mesh < 10 MB)
- `11_3d_druck/druckhinweise.md` (Maßstab, DfAM-Anpassungen, Drucker-/Materialprofil, Slicing-Kennwerte, Stützstruktur- und Nachbearbeitungshinweise)
- `11_3d_druck/preview_print.png` (Isometrische Vorschau des aufbereiteten Druckmodells)
