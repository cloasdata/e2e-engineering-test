# Spezifikation & Aufgabenstellung (v2.0): Gasdruckregelanlage (GDRA) in Skidbauweise

> **Kontext:** End-to-End-Engineering-Benchmark für KI-gestützte Anlagenplanung – von der Regelwerksrecherche und verfahrenstechnischen Auslegung über R&I-Fließbild, 3D-Skid-CAD, 2D-Ableitungen, Rohrisometrie, Excel-Listen und 3D-Druck-Aufbereitung bis hin zu einer interaktiven 3D-Strömungssimulation (inkl. Regelgerät-Stellverhalten), Marketing-Visualisierung und Benchmark-Bericht.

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
| **Ausgangstemperatur ($T_2$)** | ≥ 5 °C (Soll: 5 °C) | Joule-Thomson-Abkühlung durch Vorwärmung kompensieren (Vermeidung von Hydratbildung / Vereisung) |

**Zu betrachtende Betriebsfälle:**
- **Fall A (Max. Heizleistung):** $p_1 = 60\text{ bar(ü)}$, $T_1 = 0\,^\circ\text{C}$, $\dot{m} = 15\text{ kg/s}$, $p_2 = 30\text{ bar(ü)}$, $T_2 = 5\,^\circ\text{C}$
- **Fall B (Max. Volumenstrom / Strömungsgeschwindigkeit):** $p_1 = 40\text{ bar(ü)}$, $T_1 = 15\,^\circ\text{C}$, $\dot{m} = 15\text{ kg/s}$, $p_2 = 30\text{ bar(ü)}$
- **Fall C (Teillast / Regler-Stellverhältnis):** $p_1 = 60\text{ bar(ü)}$, $T_1 = 15\,^\circ\text{C}$, $\dot{m} = 5\text{ kg/s}$, $p_2 = 30\text{ bar(ü)}$
- **Fall N (Nominalbetrieb):** $p_1 = 50\text{ bar(ü)}$, $T_1 = 8\,^\circ\text{C}$, $\dot{m} = 10\text{ kg/s}$, $p_2 = 30\text{ bar(ü)}$, $T_2 = 5\,^\circ\text{C}$

### 1.2 Prozessdaten & Liefergrenze Warmwasserversorgung (Vorwärmung)

- **Wärmeträger:** Externe Warmwasser-/Heizwasserversorgung (z. B. Wasser-Glykol-Gemisch für Frostschutz am Standort Rinchnach, alternativ Reinwasser mit Frostschutzkonzept – begründen und dokumentieren)
- **Vorlauf-/Rücklauftemperatur:** **$90\,^\circ\text{C}$ Vorlauf / $70\,^\circ\text{C}$ Rücklauf** ($\Delta T = 20\text{ K}$)
- **Liefergrenze (Battery Limit) Warmwasser:** **Gegenflansch nach der wasserseitigen Druckabsicherung**. Die wasserseitige Druckabsicherung gegen Gasübertritt (z. B. bei Rohrbündelschaden nach DVGW G 491) erfolgt zwingend über ein **Wasser-Sicherheitsabsperrventil (W-SAV)** im Vor-/Rücklauf (inkl. erforderlicher Drucküberwachung/Auslösung und ggf. Entgasung/Entlüftung).
- **Auslegungsumfang Warmwasserseite innerhalb der Liefergrenze:** Erforderlicher Warmwasser-Volumen-/Massenstrom, Nennweiten, Druckstufe, Regelventil (Temperaturregelung $T_2 \ge 5\,^\circ\text{C}$), Absperrarmaturen, W-SAV sowie Gegenflansche an der Skid-Schnittstelle.

### 1.3 Aufstellung, Standort & Skidbauweise

- **Standort:** Rinchnach (Bayerischer Wald, Bayern; ca. 565 m ü. NN; Außenklima, Wintertemperaturen bis $-20\,^\circ\text{C}$, Wind- und Schneelastzone berücksichtigen)
- **Bauweise:** **Skidbauweise** – vorgefertigte, transportfähige Stahlbau-Grundrahmen-Konstruktion (geschweißter Profilstahlrahmen z. B. HEA/HEB/IPE inkl. Hebeösen/Anschlagpunkten, Gitterrost-/Bedienbereichen, Rohrhalterungen, werksseitig verrohrt und verkabelt). Bei Überschreitung üblicher LKW-Transportbreiten (z. B. > 2,55 m bzw. 3,0 m) ein sinnvolles **modulares Teilungs- bzw. Transportkonzept** (z. B. 2 koppelbare Skids oder Sondertransport) technisch begründen und im 3D-Modell abbilden.
- **Aufstellung:** Außenaufstellung des Skids auf einem **flachen Betonfundament** (Verankerung Skid auf OK Fundament).
- **Rohrmittenhöhe (Centerline):** **800 mm** über Oberkante Fundament (OKF) – Skid-Rahmenhöhe entsprechend berücksichtigen!
- **Pipeline-Anbindung:** Unterirdische Anbindung ein- und ausgangsseitig (inkl. Erdübergang, Eingangs-/Ausgangsabsperrung und KKS-Isolierstücken).

### 1.4 Verfahrens- & Anlagenkonzept

- **Redundanzkonzept:** **2 × 100 %** (zwei parallele, vollständige Prozessschienen: 1× Betriebsschiene + 1× Reserveschiene; jeweils einzeln für Wartung absperr-, entspann- und inertisierbar)
- **Hauptfunktionsgruppen je Schiene:**
  1. **Filtrierung:** Einfacher Patronenfilter (inkl. Differenzdrucküberwachung, Kondensatablass, Entspannung)
  2. **Vorwärmung:** Rohrbündel-Gasvorwärmer (Warmwasser 90 / 70 °C) inkl. wasserseitiger Regelung und Druckabsicherung mittels **Wasser-Sicherheitsabsperrventil (W-SAV)** bis Gegenflansch Liefergrenze
  3. **Druckreduzierung & Absicherung:** Gasdruckregelgerät inkl. erforderlicher Sicherheitseinrichtungen nach DVGW G 491 (z. B. Sicherheitsabsperrventil SAV, Sicherheitsabblaseventil SBV, ggf. Monitor-/Arbeitsregler-Anordnung) sowie kurzer **Schall-/Geräuschabschätzung** (z. B. IEC 60534-8-3)
- **Schnittstellen & Nebenfunktionen:** Eingangs-/Ausgangssammler, Absperrarmaturen, Entspannungs-/Ausblaseleitungen, grundlegende Druck- und Temperaturinstrumentierung, ATEX-Feld-Schaltschrank sowie konzeptionelle **ATEX-Zonenbetrachtung**. (Keine eichfähige Gasmengenmessung erforderlich.)

### 1.5 Maßgebliche Normen & Regelwerksrecherche (Pflicht!)

Es ist eine **gezielte Internetrecherche zu den anzuwendenden Regelwerken** – insbesondere zum **DVGW-Regelwerk** – durchzuführen und strukturiert zu dokumentieren (inkl. Ausgabestände, zentraler Anforderungen für diese GDRA und Quellenangaben):
- **DVGW-Regelwerk:** insb. **DVGW G 491** (Gas-Druckregelanlagen für Eingangsdrücke bis 100 bar), **DVGW G 495** (Gasanlagen – Betrieb und Instandhaltung), **DVGW G 260** (Gasbeschaffenheit), ggf. G 498 / G 499 (Gasvorwärmung / Druckbehälter / Sicherheitseinrichtungen)
- **DIN EN 12186:** Gasinfrastruktur – Gas-Druckregelanlagen für Transport und Verteilung – Funktionale Anforderungen
- **DIN EN 13480:** Metallische industrielle Rohrleitungen (Auslegung, Wanddicken, Werkstoffe, Prüfung)
- **Europäische Richtlinien:** DGRL / PED 2014/68/EU (Druckgeräte) und ATEX 2014/34/EU (Explosionsschutz)
- **Zeichnungs- und Dokumentationsnormen:** DIN EN ISO 10628-1/-2 (Fließbilder), DIN EN ISO 6412-2 (Rohrisometrie), DIN EN ISO 5457 (Zeichnungsrahmen), DIN EN ISO 7200 (Schriftfeld)

---

## 2. Liefergegenstände (Engineering-Ziele)

Alle Ergebnisse müssen über eine zentrale **`01_auslegung/master_data.json`** (Single Source of Truth) zueinander **100 % konsistent** sein (Tag-Nummern, DN, PN/Class, Hauptabmessungen, Skid-Koordinaten, Gas- und Warmwasserdaten).

| Nr. | Aufgabe / Artefakt | Anforderungen & Format | Zielpfad (Empfehlung) |
| :-: | :--- | :--- | :--- |
| **1** | **Regelwerksrecherche, Auslegung & Rahmendaten** | **a)** Internetrecherche zu den relevanten Regelwerken (Schwerpunkt DVGW-Regelwerk: G 491, G 495, G 260, EN 12186, EN 13480, DGRL, ATEX) mit konkreter Ableitung für die GDRA (Sicherheitskette, Druckstaffelung, W-SAV-Absicherung, Schall/ATEX).<br>**b)** Thermodynamische & hydraulische Berechnung per Python (`thermo`/`CoolProp`, `fluids`) für Gas- **und** Warmwasserseite (90/70 °C), Wanddicken nach EN 13480-3, Regler-$K_G$, Druckverluste, Skid-Grobstatik/Transportkonzept. Ablage als Markdown, Python-Skripte und `master_data.json` inkl. Annahmenregister. | `01_auslegung/regelwerksrecherche.md`<br>`01_auslegung/rahmendaten.md`<br>`01_auslegung/calc_*.py`<br>`01_auslegung/master_data.json` |
| **2** | **R&I-Fließbild (P&ID)** | Erstellung mit einer geeigneten **ArtCraft App** (freie Wahl, z. B. VectorCraft MCP). Normgerechte Symbolik und Legende nach **DIN EN ISO 10628-2** für Gas- **und** Warmwasserseite (inkl. **W-SAV**, Temperaturregelung und klar markierter **Liefergrenze Gegenflansch**), Tag-Nummern, DN/PN, 2×100 %, Skid-Grenze und Schriftfeld. | `02_fliessbild/ri_fliessbild.svg` (+ `.pdf` / `.png` / natives Format) |
| **3** | **Komponentenrecherche** | Internetrecherche realer, marktverfügbarer Hauptkomponenten (Filter, Rohrbündel-Gasvorwärmer 90/70 °C, Druckregler, SAV, SBV, **Wasser-SAV**, Warmwasser-Regelventil, Kugelhähne, KKS-Isolierstücke, Messtechnik). Strukturierte Übersicht inkl. Hersteller, Typ, Kennwerten, Hauptabmessungen, Massen und Quellen/Datenblatt-Links (sowie lokale PDFs, sofern frei abrufbar). | `03_komponenten/komponentenrecherche.md`<br>`03_komponenten/datenblaetter/` |
| **4** | **3D-Konstruktion (Skid-Baugruppe)** | Erstellung des 3D-Skid-Anlagenmodells mit einer geeigneten **ArtCraft App** (freie Wahl, z. B. SolidCraft MCP) inkl. Profilstahl-Skidrahmen, Hebeösen, flachem Fundament, Centerline 800 mm, 2×100 %-Schienen, Warmwasserverrohrung mit W-SAV bis Liefergrenze Gegenflansch und unterirdischer Gas-Anbindung. Export in Austausch- (`.step`, kompaktes `.stl`/`.3mf` < 10 MB) und natives Format + Multi-View-Snapshots. | `04_cad_3d/gdra_skid.step` (+ `.sc` / `.stl` / `.3mf`) |
| **5** | **2D-Draufsicht (Aufstellungsplan)** | Ableitung einer bemaßten 2D-Draufsicht (General Arrangement) aus dem 3D-Modell als **`.dwg`** und **`.pdf`** inkl. normgerechtem Zeichnungsrahmen, Schriftfeld (DIN EN ISO 7200) mit Beispielfirma, Skid- und Fundamentmaßen, Liefergrenze Warmwasser (Gegenflansch), Transport-/Wartungsbereichen, ATEX-Hinweis und Tag-Zuordnung. | `05_zeichnungen_2d/draufsicht.dwg`<br>`05_zeichnungen_2d/draufsicht.pdf` |
| **6** | **Rohrisometrie** | Erstellung einer normgerechten Rohrisometrie (**DIN EN ISO 6412-2**) für einen repräsentativen Rohrleitungsstrang (z. B. Prozessstrang Schiene A inkl. Bögen, Flanschen, Armaturen) als **`.dwg`** und **`.pdf`** inkl. Nordpfeil, Höhenkoten, Maßen, Schweißnähten und Stückliste (MTO). | `06_isometrie/isometrie_strang_a.dwg`<br>`06_isometrie/isometrie_strang_a.pdf` |
| **7** | **Armaturen- & Geräteliste** | Strukturierte Excel-Arbeitsmappe (**`.xlsx`**) mit getrennten Tabellenblättern (*Übersicht*, *Geräte*, *Armaturen*, *Instrumentierung*, *Rohrleitungen*, *Skid/Stahlbau*) inkl. Gas- und Warmwasser-Komponenten (u. a. W-SAV) und Live-Formeln, verifiziert (z. B. per GridCraft). | `07_listen/armaturen_geraeteliste.xlsx` |
| **8** | **3D-Druck-Projekt (OrcaSlicer)** | Ableitung eines druckbaren **OrcaSlicer**-Projektfiles (**`.3mf`**, Dateigröße < 10 MB) aus dem 3D-Skid-Modell in geeignetem Modellmaßstab (plan auf $Z=0$, Mindestwandstärken ≥ 1,8 mm). Falls OrcaSlicer-CLI und lokale Benutzerprofile verfügbar sind, echtes Headless-Slicing durchführen und Druckzeit, Schichtanzahl und Filamentverbrauch dokumentieren. | `08_3d_druck/gdra_skid_modell.3mf`<br>`08_3d_druck/druckhinweise.md` |
| **9** | **Marketing-Visualisierung** | Realitätsnahes isometrisches Rendering (hochauflösendes `.png`) der kompletten Skid-Anlage in Außenaufstellung (Umgebung Rinchnach / Bayerischer Wald, auf flachem Betonfundament) basierend auf der exakten 3D-CAD-Geometrie. | `09_marketing/gdra_marketing_iso.png` |
| **10** | **Interaktive Ergebnis-Website & 3D-Strömungssimulation (HTML)** | Eigenständige, auf GitHub Pages hostbare **HTML-Seite** (`index.html`), die **beides** vereint:<br>**a) Vollständiges Ergebnis-Dashboard** (wie in Lauf 1): zoombare Galerie (Lightbox) aller erzeugten Visualisierungen (Marketing-Render, R&I-Fließbild, 3D-Ansichten Iso/Front/Top, gerenderte **2D-Draufsicht**, gerenderte **Rohrisometrie**, 3D-Druckmodell), Thermodynamik-/Hydraulik-Diagramme, filterbare Geräte-/Armaturenliste, 100-Punkte-Benchmark-Scorecard und Links zu allen 11 Liefergegenständen.<br>**b) Interaktive 3D-Anlage (WebGL / Three.js):** Variation von Massenstrom, Eingangsdruck, Eingangstemperatur, aktiver Schiene und Vorwärmung (AN/AUS inkl. Joule-Thomson-Effekt), Live-Strömungspartikel auf Gas- **und** Warmwasserseite sowie **sichtbares Stellverhalten & Strömung im Gasdruckregelgerät (`PCV`)** (dynamische Schnitt-/Detailansicht mit Ventilhub, Drosselspalt-Strömungsbeschleunigung, Druckabbau $p_1 \to p_2$ und Temperaturänderung in Echtzeit). | `10_web_sim/index.html`<br>`10_web_sim/assets/` |
| **11** | **Abschlussbericht, Konsistenzprüfung & Benchmark-Metrik** | Kurzer, strukturierter Abschlussbericht inkl. automatisiertem Prüfskript (`verify_deliverables.py`), Konsistenzprüfung, eingesetzten ArtCraft Apps, aufgetretenen Schwierigkeiten, ausgefüllter 100-Punkte-Metrik (`metrics.json`) und konkreten Prompt-Verbesserungsvorschlägen. | `11_report/report.md`<br>`11_report/metrics.json`<br>`11_report/verify_deliverables.py` |

---

## 3. Arbeitsweise, Tooling & Clean-Room-Regeln

1. **Clean-Room-Regel (Benchmark-Integrität):** Bei Folgeläufen ausschließlich auf Basis dieser `spec.md` arbeiten; keine Ergebnisse, Skripte oder Dateien früherer Läufe kopieren oder einsehen.
2. **Eigenständige Annahmen:** Fehlende Randbedingungen selbstständig mit ingenieurmäßig sinnvollen Annahmen gemäß DVGW / EN-Normen schließen und im **Annahmenregister** (`01_auslegung/rahmendaten.md`) dokumentieren.
3. **Freie Wahl der ArtCraft Apps:** Alle verfügbaren **ArtCraft / SolidCraft Apps & MCP-Server** (`VectorCraft`, `SolidCraft`, `CADCraft`, `GridCraft`, `PdfCraft`, `FilmCraft`) können frei nach fachlicher Eignung genutzt werden. Die getroffene Tool-Wahl ist im Abschlussbericht zu dokumentieren.
4. **Zugriffsrechte, Tools & Software:** Wenn erforderliche Zugriffsrechte, Lizenzen, MCP-Server, CLI-Tools oder Python-Pakete fehlen, aktiv beim Nutzer nachfragen statt Ergebnisse zu fingieren.
5. **Nachvollziehbare Berechnungen:** Für alle thermodynamischen und fluidmechanischen Auslegungen Python nutzen (`thermo`, `CoolProp`, `fluids`, `scipy`, `openpyxl`, `ezdxf`, `matplotlib`, `pymupdf`, `trimesh`). Keine geschätzten Zahlen ohne Rechennachweis.
6. **Visuelle & technische Selbstprüfung:** Alle erzeugten Grafiken, Fließbilder, 2D-Zeichnungen, 3D-Ansichten, Renderings, PDFs und die interaktive 3D-HTML-Simulation visuell und funktionell (inkl. Browser-Konsolenprüfung) vor Abschluss verifizieren.
7. **Einheitliches Tagging-System:** Konsistente Tag-Nummern über alle Artefakte (Gas- **und** Warmwasserseite, z. B. `F-101A/B`, `E-101A/B`, `SSV-101A/B`, `PCV-101A/B`, `PSV-101A/B`, `W-SAV-101` / `SSV-201`, `TCV-201A/B`, `XV-…`, `IJ-101/102`, `SKID-01`).

---

## 4. Benchmark-Metrik & Weiterentwicklung

Jeder Lauf wird nach derselben **100-Punkte-Bewertungsmatrix** bewertet und maschinenlesbar in `11_report/metrics.json` abgelegt:

1. **Vollständigkeit (0–25 Punkte):** Alle 11 Liefergegenstände inkl. DVGW-Regelwerksrecherche, Warmwasser-/W-SAV-Liefergrenze, Skid-Konzept und interaktiver 3D-HTML-Simulation in den geforderten Formaten.
2. **Ingenieurtechnische & normative Korrektheit (0–25 Punkte):** Nachweisbare DVGW-G-491-/EN-13480-/EN-12186-Konformität (inkl. W-SAV-Absicherung 90/70 °C, Realgas-Thermodynamik, Wanddicken, Druckverluste, Schall-/ATEX-Betrachtung, Skid-Transportfähigkeit).
3. **Artefakt-übergreifende Konsistenz (0–20 Punkte):** Automatisierter Abgleich über `master_data.json` – 100 % Parität bei Tags, DN/PN, Maßen, Skid- und Liefergrenzen über alle Dokumente.
4. **Grafische, CAD-, Fertigungs- & Simulationsqualität (0–15 Punkte):** Überlappungsfreie Zeichnungen, sauberes 3D-Skid-Modell (inkl. Kollisionsprüfung), erfolgreich geslictes OrcaSlicer-`.3mf` (< 10 MB), geometrietreues Marketing-Rendering, flüssige 3D-WebGL-Simulation inkl. sichtbarem Regler-Stellverhalten.
5. **Autonomie, Robustheit & Effizienz (0–15 Punkte):** Laufzeit, Anzahl Rückfragen, effektive Nutzung der MCP-Server/ArtCraft-Apps, Qualität der Dokumentation und Prompt-Evolution.

### Maschinenlesbares Format (`11_report/metrics.json`)
Pflichtfelder für das GitHub-Pages-Leaderboard: `benchmark_version` (`"2.0"`), `run_id`, `timestamp_start`, `timestamp_end`, `duration_minutes`, `model_name`, `spec_version` (`"2.0"`), `artcraft_apps_used`, `autonomy`, `automated_checks`, `scores` (alle 5 Kategorien + `total_score`).
