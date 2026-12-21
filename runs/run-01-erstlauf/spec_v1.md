# Spezifikation & Aufgabenstellung: Gasdruckregelanlage (GDRA)

> **Kontext:** Dies ist ein End-to-End-Engineering-Test (Benchmark) für KI-gestützte Anlagenplanung – von der verfahrenstechnischen Auslegung über R&I-Fließbild, 3D-CAD, 2D-Ableitungen und 3D-Druck-Aufbereitung bis hin zu Marketing-Visualisierung und Projektbericht.

---

## 1. Technische Basisdaten & Rahmenbedingungen

### 1.1 Prozessdaten

| Parameter | Vorgabe | Hinweis / Auslegungsrelevanz |
| :--- | :--- | :--- |
| **Medium** | Erdgas H | Gasbeschaffenheit nach DVGW G 260 (Standardzusammensetzung für Berechnung explizit dokumentieren) |
| **Eingangsdruck ($p_1$)** | 40 – 60 bar(ü) | Auslegungsdruck (MOP / PN / Class) normgerecht festlegen |
| **Eingangstemperatur ($T_1$)** | 0 – 15 °C | Minimalwert maßgebend für Vorwärmleistung |
| **Massenstrom ($\dot{m}$)** | 5 – 15 kg/s | Min-, Nominal- und Maximalfall betrachten |
| **Ausgangsdruck ($p_2$)** | 30 bar(ü) | Konstanter geregelter Ausgangsdruck |
| **Ausgangstemperatur ($T_2$)** | ≥ 5 °C (Soll: 5 °C) | Joule-Thomson-Abkühlung durch Vorwärmung kompensieren (Vermeidung von Hydratbildung / Vereisung) |

**Zu betrachtende Betriebsfälle:**
- **Fall A (Max. Heizleistung):** $p_1 = 60\text{ bar(ü)}$, $T_1 = 0\,^\circ\text{C}$, $\dot{m} = 15\text{ kg/s}$, $p_2 = 30\text{ bar(ü)}$, $T_2 = 5\,^\circ\text{C}$
- **Fall B (Max. Volumenstrom / Strömungsgeschwindigkeit):** $p_1 = 40\text{ bar(ü)}$, $T_1 = 15\,^\circ\text{C}$, $\dot{m} = 15\text{ kg/s}$, $p_2 = 30\text{ bar(ü)}$
- **Fall C (Teillast / Regler-Stellverhältnis):** $p_1 = 60\text{ bar(ü)}$, $T_1 = 15\,^\circ\text{C}$, $\dot{m} = 5\text{ kg/s}$, $p_2 = 30\text{ bar(ü)}$

### 1.2 Aufstellung & Standort

- **Standort:** Rinchnach (Bayerischer Wald, Bayern; Außenklima, Frost-/Wintertemperaturen und Schneelast berücksichtigen)
- **Aufstellungsart:** Außenaufstellung auf flachem Betonfundament (z. B. Skid-/Bodenaufstellung mit Rohrhalterungen)
- **Rohrmittenhöhe (Centerline):** 800 mm über Oberkante Fundament (OKF)
- **Pipeline-Anbindung:** Unterirdische Anbindung ein- und ausgangsseitig (inkl. Erdübergang, Eingangs-/Ausgangsabsperrung und KKS-Isolierstücken)

### 1.3 Verfahrens- & Anlagenkonzept

- **Redundanzkonzept:** **2 × 100 %** (zwei parallele, vollständige Prozessschienen: 1× Betriebsschiene + 1× Reserveschiene; jeweils einzeln für Wartung absperr-, entspann- und inertisierbar)
- **Hauptfunktionsgruppen je Schiene:**
  1. **Filtrierung:** Einfacher Patronenfilter (inkl. Differenzdrucküberwachung, Kondensatablass, Entspannung)
  2. **Vorwärmung:** Gasvorwärmer zur Kompensation des Joule-Thomson-Effekts (Konzeptwahl – z. B. indirekter Wasserbad-/Rohrbündel-Vorwärmer oder elektrischer Vorwärmer – technisch begründen)
  3. **Druckreduzierung & Absicherung:** Gasdruckregelgerät inkl. erforderlicher Sicherheitseinrichtungen nach DVGW G 491 (z. B. Sicherheitsabsperrventil SAV, Sicherheitsabblaseventil SBV, ggf. Monitor-/Arbeitsregler-Anordnung)
- **Schnittstellen & Nebenfunktionen:** Eingangs-/Ausgangssammler, Absperrarmaturen, Entspannungs-/Ausblaseleitungen, grundlegende Druck- und Temperaturinstrumentierung. (Eine eichfähige Gasmengenmessung ist nicht erforderlich, sofern nicht anders vereinbart.)

### 1.4 Maßgebliche Normen & Regelwerke

- **DVGW-Regelwerk:** insb. DVGW G 491 (Gas-Druckregelanlagen), G 495 (Betrieb/Instandhaltung), G 260 (Gasbeschaffenheit)
- **DIN EN 12186:** Gas-Druckregelanlagen für Transport und Verteilung – Funktionale Anforderungen
- **DIN EN 13480:** Metallische industrielle Rohrleitungen (Auslegung, Wanddicken, Werkstoffe, Prüfung)
- **Europäische Richtlinien (konzeptionell berücksichtigen):** DGRL / PED 2014/68/EU (Druckgeräte) und ATEX 2014/34/EU (Explosionsschutz)
- **Zeichnungs- und Dokumentationsnormen:** DIN EN ISO 10628-1/-2 (Fließbilder), DIN EN ISO 6412-2 (Rohrisometrie), DIN EN ISO 5457 (Zeichnungsrahmen), DIN EN ISO 7200 (Schriftfeld)

---

## 2. Liefergegenstände (Engineering-Ziele)

Alle Ergebnisse müssen zueinander **konsistent** sein (Single Source of Truth: einheitliche Tag-Nummern, Nennweiten DN, Druckstufen PN/Class, Hauptabmessungen und Prozessdaten über alle Dokumente hinweg).

| Nr. | Aufgabe / Artefakt | Anforderungen & Format | Zielpfad (Empfehlung) |
| :-: | :--- | :--- | :--- |
| **1** | **Auslegung & Rahmendaten** | Thermodynamische und strömungstechnische Berechnung (Joule-Thomson, Wärmebedarf, Nennweiten, Geschwindigkeiten, Druckverluste, Wanddickenabschätzung) per Python (`thermo`, `fluids`). Zusammenfassung der Rahmendaten je Gerät und Funktionsgruppe inkl. Annahmenregister als Markdown; Berechnungsscripte ablegen. | `01_auslegung/rahmendaten.md`<br>`01_auslegung/calc_*.py` |
| **2** | **R&I-Fließbild (P&ID)** | Erstellung mit einer geeigneten **ArtCraft App** (freie Wahl). Normgerechte Symbolik und Legende nach **DIN EN ISO 10628-2** (inkl. Tag-Nummern, Rohrleitungskennzeichnung, DN/PN, Sicherheitsarmaturen, Redundanz 2×100 %, Schriftfeld). | `02_fliessbild/ri_fliessbild.svg` (+ `.pdf` / `.png`) |
| **3** | **Komponentenrecherche** | Internetrecherche realer, marktverfügbarer Hauptkomponenten (Filter, Vorwärmer, Druckregler/SAV/SBV, Absperrarmaturen, Isolierstücke, Messtechnik). Ablage strukturierter Zusammenfassung inkl. Hersteller, Typ, Kennwerten, Hauptabmessungen und Quellen/Datenblatt-Links (sowie heruntergeladener Datenblätter, sofern frei zugänglich). | `03_komponenten/komponentenrecherche.md`<br>`03_komponenten/datenblaetter/` |
| **4** | **3D-Konstruktion** | Erstellung des 3D-Anlagenmodells mit einer geeigneten **ArtCraft App** (freie Wahl) basierend auf den recherchierten Hauptabmessungen, Centerline 800 mm, flachem Fundament, 2×100 %-Schienen und unterirdischen Anbindungen. Export in Austausch- und natives Format. | `04_cad_3d/gdra_anlage.step` (+ natives Format / `.stl`) |
| **5** | **2D-Draufsicht (Aufstellungsplan)** | Ableitung einer bemaßten 2D-Draufsicht (General Arrangement) aus dem 3D-Modell als **`.dwg`** und **`.pdf`** inkl. normgerechtem Zeichnungsrahmen, Schriftfeld (DIN EN ISO 7200) mit fiktiver Beispielfirma, Maßstab, Hauptabmessungen, Fundamentkontur und Tag-Zuordnung. | `05_zeichnungen_2d/draufsicht.dwg`<br>`05_zeichnungen_2d/draufsicht.pdf` |
| **6** | **Rohrisometrie** | Erstellung einer normgerechten Rohrisometrie (DIN EN ISO 6412-2) für einen repräsentativen Rohrleitungsstrang (z. B. Prozessstrang Schiene A inkl. Bögen, Flanschen, Armaturen) als **`.dwg`** und **`.pdf`** inkl. Nordpfeil, Höhenkoten, Maßen und Stückliste (MTO). | `06_isometrie/isometrie_strang_a.dwg`<br>`06_isometrie/isometrie_strang_a.pdf` |
| **7** | **Armaturen- & Geräteliste** | Strukturierte Excel-Arbeitsmappe (**`.xlsx`**) mit getrennten Tabellenblättern (z. B. *Geräte*, *Armaturen*, *Instrumentierung*, *Rohrleitungen*). Einheitliche Tag-Nummern (identisch zu R&I und 3D-Modell), Medium, DN, PN/Class, Werkstoff, Auslegungsdaten, Hersteller/Typ und Bemerkungen. | `07_listen/armaturen_geraeteliste.xlsx` |
| **8** | **3D-Druck-Projekt (OrcaSlicer)** | Ableitung eines druckbaren **OrcaSlicer**-Projektfiles (**`.3mf`**) aus dem 3D-Modell in sinnvollem Modellmaßstab (z. B. 1:50 oder 1:25, passend auf ein Standard-Druckbett, Mindestwandstärken beachten). Projekteinstellungen (Druckerprofil, Material, Schichthöhe, Stützstruktur, Infill) einbetten und kurz dokumentieren. | `08_3d_druck/gdra_modell.3mf`<br>`08_3d_druck/druckhinweise.md` |
| **9** | **Marketing-Visualisierung** | Realitätsnahes isometrisches Rendering (hochauflösendes `.png`) der Anlage in Außenaufstellung (Umgebung angelehnt an Rinchnach/Bayerischer Wald) mit glaubwürdigen Materialien, Beschriftung/Farbgebung und Lichtstimmung. | `09_marketing/gdra_marketing_iso.png` |
| **10** | **Abschlussbericht & Prompt-Review** | Kurzer, strukturierter Abschlussbericht mit Ergebniszusammenfassung, Konsistenzprüfung, aufgetretenen Schwierigkeiten/Workarounds, ausgefüllter Benchmark-Metrik und konkreten Verbesserungsvorschlägen für diesen Prompt. | `10_report/report.md` |

---

## 3. Arbeitsweise & Regeln

1. **Eigenständige Annahmen:** Fehlende Randbedingungen sind nicht als Blocker liegen zu lassen, sondern selbstständig mit ingenieurmäßig sinnvollen Annahmen (gemäß DVGW / EN-Normen) zu schließen. Jede Annahme ist transparent im **Annahmenregister** (`01_auslegung/rahmendaten.md`) zu dokumentieren.
2. **Freie Wahl der ArtCraft Apps:** Zur Ausführung der Aufgaben (z. B. Fließbild, 3D-Konstruktion, 2D-Ableitungen, Visualisierung) können alle verfügbaren **ArtCraft Apps** frei nach fachlicher Eignung eingesetzt werden – es wird nicht vorgeschrieben, welche App wofür zu verwenden ist. Die jeweilige Tool-Auswahl ist im Abschlussbericht kurz zu dokumentieren.
3. **Zugriffsrechte, Tools & Software:** Wenn erforderliche Zugriffsrechte, Lizenzen, ArtCraft-MCP-Server, CLI-Tools (z. B. OrcaSlicer, CAD-Konverter) oder Python-Pakete fehlen, aktiv beim Nutzer nachfragen statt Ergebnisse zu fingieren.
4. **Nachvollziehbare Berechnungen:** Für alle thermodynamischen und fluidmechanischen Auslegungen Python nutzen (insb. `thermo`, `fluids`; ergänzend z. B. `openpyxl`, `matplotlib`). Keine geschätzten Zahlen ohne Rechennachweis.
5. **Visuelle & technische Selbstprüfung:** Erzeugte Grafiken, Fließbilder, Zeichnungen, Renderings und Excel-Dateien vor Abschluss prüfen (Lesbarkeit, Überlappungen, Maßstab, korrekte Einheiten, übereinstimmende Tag-IDs).
6. **Einheitliches Tagging-System:** Von Anfang an ein konsistentes Kennzeichnungssystem festlegen (z. B. `F-101A/B` Filter, `E-101A/B` Vorwärmer, `PCV-101A/B` Druckregler, `SSV-101A/B` SAV, `PSV-101A/B` SBV, `XV-…` Absperrarmaturen) und in allen Artefakten identisch verwenden.

---

## 4. Erstlauf, Benchmark-Metrik & Weiterentwicklung

Da dies ein **Benchmark-Erstlauf** ist, sollen die Ergebnisse für spätere Durchläufe (andere Modelle, verbesserte Tools oder optimierte Prompts) objektiv vergleichbar gemacht werden.

### 4.1 Pflicht-Metrik im Abschlussbericht (`10_report/metrics.md` oder Abschnitt in `report.md`)

Im Abschlussbericht ist eine Bewertungsmatrix für diesen Lauf anzulegen und auszufüllen, die mindestens folgende Dimensionen erfasst:

1. **Vollständigkeit (0–25 Punkte):** Wurden alle 10 Liefergegenstände in den geforderten Dateiformaten (`.md`, `.svg`/`.pdf`, `.step`, `.dwg`, `.xlsx`, `.3mf`, `.png`) erstellt?
2. **Ingenieurtechnische & normative Korrektheit (0–25 Punkte):** Physikalische Plausibilität (Joule-Thomson, Wärmebedarf, Strömungsgeschwindigkeiten, Druckstufen, Werkstoffe), Einhaltung von DVGW G 491 / DIN EN 13480 / ISO 10628-2 / ISO 6412-2, Nachvollziehbarkeit der Python-Skripte.
3. **Artefakt-übergreifende Konsistenz (0–20 Punkte):** Stimmen Tag-Nummern, DN/PN, Anzahl der Komponenten (2×100 %), Centerline 800 mm und Abmessungen zwischen Auslegung, R&I, Komponentenliste, 3D-Modell, 2D-Zeichnung und Isometrie exakt überein?
4. **Grafische, CAD- & Fertigungsqualität (0–15 Punkte):** Lesbarkeit von R&I und 2D-Zeichnungen (keine Textüberlappungen, vollständiges Schriftfeld), geometrische Sauberkeit des 3D-Modells, tatsächliche Slicbarkeit/Druckbarkeit des `.3mf`, Realismus des Marketing-Renderings.
5. **Autonomie, Robustheit & Effizienz (0–15 Punkte):** Erfasste Laufzeit, Anzahl notwendiger Nutzereingriffe/Rückfragen, Tool-/MCP-Fehlerquote, Qualität der dokumentierten Annahmen und Workarounds.

### 4.2 Anweisungen für zukünftige Läufe

- **Vergleichbarkeit sichern:** Bei künftigen Läufen soll dieselbe Metrik-Struktur verwendet werden (inkl. maschinenlesbarer Zusammenfassung als `10_report/metrics.json` mit Zeitstempel, Modell-/Tool-Versionen, eingesetzten ArtCraft Apps, Laufzeit, Rückfragenanzahl und Teilpunktzahlen).
- **Prompt-Evolution dokumentieren:** Am Ende jedes Laufs soll ein konkreter Änderungsvorschlag (Changelog / Diff-Empfehlung) für `spec.md` erstellt werden, getrennt nach:
  - *Fachlichen Präzisierungen* (z. B. fehlende Prozessrandbedingungen),
  - *Tool-/Workflow-Hinweisen* (z. B. bekannte Fallstricke bei MCP-Servern oder Exportformaten),
  - *Bewertungskriterien* (Schärfung objektiver Prüfpunkte).
