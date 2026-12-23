# Post-Benchmark Add-on: Marketing-Visualisierung & Interaktive Web-Plattform

> **Wichtige Regel (Benchmark-Integrität):** Dieser Prompt wird **erst nach Abschluss des Basic-Engineering-Laufs (`spec.md`) und idealerweise nach der unabhängigen Judge-Bewertung (`eval/judge_prompt.md`)** auf `main` bzw. im archivierten Run-Ordner ausgeführt. Die ursprünglichen Engineering-Dokumente sowie `eval_metrics.json` / `08_report/metrics.json` bleiben **unverändert eingefroren**.

---

## Ziel

Auf Basis der bereits erzeugten Engineering-Artefakte (`01_auslegung/`, `02_fliessbild/`, `04_cad_3d/`, `05_zeichnungen_2d/`, `06_isometrie/`, `07_listen/`, `08_bericht/` bzw. `08_report/`) eine präsentationsfähige **Marketing-Visualisierung** sowie eine eigenständige, auf GitHub Pages hostbare **Ergebnis- & 3D-Simulations-Webseite** erstellen.

---

## Liefergegenstände

### 1. Fotorealistisches Marketing-Rendering (`09_marketing/gdra_marketing_iso.png`)
- Grundlage ist der hochauflösende isometrische 3D-CAD-Snapshot aus `04_cad_3d/views/`.
- Realitätsnahes isometrisches Außen-Rendering der kompletten **Skid-Anlage** auf flachem Betonfundament in der Umgebung **Rinchnach / Bayerischer Wald** (glaubwürdige Materialien, gelbe Gas- und isolierte Warmwasserleitungen, W-SAV, Schaltschrank, natürliche Lichtstimmung, keine Text-Overlays).

### 2. Interaktive Ergebnis-Website & 3D-Strömungssimulation (`10_web_sim/index.html` + `10_web_sim/assets/`)
Die HTML-Seite muss **beide Bereiche** vollständig abdecken (Zero-Build-Step, direkt auf GitHub Pages lauffähig):

#### A. Interaktive 3D-Anlage & Live-Strömungssimulation (WebGL / Three.js)
- Exakte Geometrie der GDRA-Skid-Anlage aus `01_auslegung/master_data.json` (inkl. Stahlbau-Skidrahmen, 2×100 %-Schienen, Centerline +800 mm, Gas- **und** Warmwasserseite 90/70 °C inkl. W-SAV).
- Interaktive Regler & Presets:
  - Betriebsfälle (**Fall A / B / C / Nominal**) + freie Slider für **Massenstrom $\dot{m}$**, **Eingangsdruck $p_1$**, **Eingangstemperatur $T_1$**
  - **Aktive Schiene** (Schiene A / Schiene B / Umschaltung)
  - **Vorwärmung AN / AUS** (sichtbarer Joule-Thomson-Temperatursturz inkl. Frost-/Hydratwarnung)
  - **Kamera-Presets** (*Isometrie*, *Draufsicht*, *Front CL +800*, *Regler-Zoom*, *Warmwasser/W-SAV*) + Glasrohr-Modus
- **Animierte Strömungspartikel** mit physikalischer Geschwindigkeit und Temperatur-Farbkodierung auf Gas- **und** Warmwasserseite.
- **Sichtbares Stellverhalten & Strömung im Gasdruckregelgerät (`PCV`):** Dynamische Schnitt-/Detailansicht (PiP und/oder eigener Vollbild-Tab), die Ventilhub / Stellgliedbewegung, Drosselspalt-Weite, Strömungsbeschleunigung im Spalt, Druckabbau ($p_1 \to p_2$) und Joule-Thomson-Abkühlung live zum gewählten Durchfluss & Vordruck animiert.

#### B. Vollständiges Ergebnis-Dashboard (vergleichbar über alle Läufe)
- **Alle Zeichnungen & Ansichten als zoombare Galerie (Vollbild-Lightbox):**
  - Marketing-Rendering (`gdra_marketing_iso.png`)
  - Gerendertes **R&I-Fließbild** (aus `02_fliessbild/ri_fliessbild.pdf` per `pymupdf` mit 180 DPI bzw. vorhandenes PNG)
  - Gerenderte **2D-Draufsicht** (aus `05_zeichnungen_2d/draufsicht.pdf` per `pymupdf` mit 180 DPI)
  - Gerenderte **Rohrisometrie Strang A** (aus `06_isometrie/isometrie_strang_a.pdf` per `pymupdf` mit 180 DPI)
  - 3D-CAD-Ansichten (`view_iso.png`, `view_front.png`, `view_top.png`)
- **Engineering-Diagramme** (Thermodynamik / Joule-Thomson / Vorwärmleistung & Druckverlust / Massenverteilung, per `matplotlib` aus `01_auslegung/` erzeugt)
- **Durchsuch- und filterbare Geräte-, Armaturen- & Rohrleitungsliste** (Gas + Warmwasser + W-SAV + Skid)
- **Benchmark-Scorecard** aus `eval_metrics.json` (v4.0 Blind Judge) bzw. `08_report/metrics.json` (v3.0) (100-Punkte-Rubrik + Compliance-/Effizienz-Kennzahlen)
- **Direktlinks** zu allen Engineering-Liefergegenständen (inkl. ggf. ergänzter Angebotsunterlagen) sowie `← Alle Läufe`-Zurück-Link (`../../index.html`) zum Leaderboard.

---

## Qualitätssicherung
- Alle eingebundenen Bilder in `10_web_sim/assets/` auf Existenz und Lesbarkeit prüfen.
- `10_web_sim/index.html` über lokalen HTTP-Server im Browser testen: **0 JavaScript-/Konsolenfehler**, WebGL-Canvas sichtbar, Regler-Schnitt reagiert live auf Slider/Presets.
