# Basic Engineering: Gasdruckregelanlage (GDRA) Rinchnach in Skidbauweise

## Projektziel & Verwendungszweck

Für den Standort **Rinchnach (Bayerischer Wald, Bayern)** soll eine erdgasbetriebene **Gasdruckregelanlage (GDRA)** in **Skidbauweise** im Rahmen des **Basic Engineering** geplant werden.

**Übergeordnetes Ziel:** Die erstellten Unterlagen dienen als technisch belastbare, konsistente **Anfrage- und Angebotsgrundlage**, auf deren Basis ein Anlagenbauer bzw. Skid-Fertiger ein fundiertes technisches und kommerzielles **Angebot** für Konstruktion, Fertigung, Werksprüfung (FAT), Transport und Montage erstellen kann.

> **Hinweis zum Dokumentenumfang:** Die in Abschnitt 2 aufgeführten Unterlagen stellen den erwarteten Kernumfang dar, erheben jedoch **ausdrücklich keinen Anspruch auf Vollständigkeit**. Prüfen Sie eigenständig aus Sicht eines erfahrenen Anlagenbauers bzw. Projektingenieurs, welche zusätzlichen Dokumente, Nachweise oder Spezifikationen für eine eindeutige Angebotskalkulation ohne wesentliche Risiken oder Unklarheiten erforderlich oder hilfreich sind (z. B. Lieferabgrenzungsmatrix, Schnittstellen-/Tie-in-Liste, Rohrklassen-/Werkstoffübersicht, EMSR-/Steuerungsanforderungen, Gewichts- & Fundamentlastabschätzung, Prüf-/FAT- & Dokumentationsanforderungen), und ergänzen Sie diese nach fachlichem Ermessen.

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
| **Ausgangstemperatur ($T_2$)** | ≥ 5 °C (Soll: 5 °C) | Joule-Thomson-Abkühlung durch Vorwärmung kompensieren (Hydrat-/Vereisungsschutz) |

**Zu betrachtende Betriebsfälle:**
- **Fall A (Max. Heizleistung):** $p_1 = 60\text{ bar(ü)}$, $T_1 = 0\,^\circ\text{C}$, $\dot{m} = 15\text{ kg/s}$, $p_2 = 30\text{ bar(ü)}$, $T_2 = 5\,^\circ\text{C}$
- **Fall B (Max. Volumenstrom / Strömungsgeschwindigkeit):** $p_1 = 40\text{ bar(ü)}$, $T_1 = 15\,^\circ\text{C}$, $\dot{m} = 15\text{ kg/s}$, $p_2 = 30\text{ bar(ü)}$
- **Fall C (Teillast / Regler-Stellverhältnis):** $p_1 = 60\text{ bar(ü)}$, $T_1 = 15\,^\circ\text{C}$, $\dot{m} = 5\text{ kg/s}$, $p_2 = 30\text{ bar(ü)}$
- **Fall N (Nominalbetrieb):** $p_1 = 50\text{ bar(ü)}$, $T_1 = 8\,^\circ\text{C}$, $\dot{m} = 10\text{ kg/s}$, $p_2 = 30\text{ bar(ü)}$, $T_2 = 5\,^\circ\text{C}$

### 1.2 Prozessdaten & Liefergrenze Warmwasserversorgung (Vorwärmung)

- **Wärmeträger:** Externe Warmwasser-/Heizwasserversorgung (inkl. Frostschutzkonzept für Standort Rinchnach $-20\,^\circ\text{C}$, z. B. Wasser-Glykol-Gemisch – technisch begründen).
- **Vorlauf-/Rücklauftemperatur:** **$90\,^\circ\text{C}$ Vorlauf / $70\,^\circ\text{C}$ Rücklauf** ($\Delta T = 20\text{ K}$).
- **Liefergrenze (Battery Limit) Warmwasser:** **Gegenflansch nach der wasserseitigen Druckabsicherung**. Die Druckabsicherung gegen Gasübertritt bei Rohrbündelschaden (DVGW G 491 / G 499) erfolgt über ein **Wasser-Sicherheitsabsperrventil (W-SAV)** (inkl. Drucküberwachung/Auslösung und Entlüftung/Entgasung).
- **Auslegungsumfang Warmwasserseite innerhalb der Liefergrenze:** Warmwasser-Massen-/Volumenstrom, Nennweiten, Druckstufen, Temperaturregelventil ($T_2 \ge 5\,^\circ\text{C}$), Absperrarmaturen, W-SAV sowie Gegenflansche an der Skid-Schnittstelle.

### 1.3 Aufstellung, Standort & Skidbauweise

- **Standort:** Rinchnach (Bayerischer Wald, Bayern; ca. 565 m ü. NN; Außenklima, Wintertemperaturen bis $-20\,^\circ\text{C}$, Wind- und Schneelastzone berücksichtigen).
- **Bauweise:** **Skidbauweise** – vorgefertigter, transportfähiger Profilstahl-Grundrahmen (z. B. HEA/HEB/IPE mit Hebeösen, Rohrhalterungen, Wartungsbereichen, werksseitig verrohrt & verkabelt). Transportfähigkeit (LKW-Standardbreite $\le 2{,}55\text{ m}$ via modulare Skid-Teilung oder begründeter Sondertransport) nachweisen.
- **Aufstellung:** Außenaufstellung des Skids auf einem **flachen Betonfundament**.
- **Rohrmittenhöhe (Centerline):** **800 mm** über Oberkante Fundament (OKF) – Skid-Rahmenhöhe entsprechend einplanen.
- **Pipeline-Anbindung:** Unterirdische Anbindung ein- und ausgangsseitig (inkl. Erdübergang, Hauptabsperrarmaturen und KKS-Isolierstücken).

### 1.4 Verfahrenskonzept & Maßgebliche Regelwerke

- **Redundanzkonzept:** **2 × 100 %** (Betriebs- und Reserveschiene voll redundant, einzeln absperr-, entspann- und inertisierbar).
- **Funktionsgruppen je Schiene:**
  1. **Filtrierung:** Einfacher Patronenfilter (inkl. $\Delta p$-Überwachung, Kondensatablass, Entspannung)
  2. **Vorwärmung:** Rohrbündel-Gasvorwärmer (Warmwasser 90 / 70 °C) inkl. wasserseitiger Regelung und **W-SAV** bis Gegenflansch Liefergrenze
  3. **Druckreduzierung & Absicherung:** Gasdruckregelgerät + Sicherheitseinrichtungen nach DVGW G 491 (SAV, SBV, ggf. Monitor-Regler), inkl. **Schallabschätzung** (IEC 60534-8-3) und konzeptioneller **ATEX-Zonenbetrachtung** (keine eichfähige Gasmengenmessung erforderlich).
- **Regelwerksrecherche:** Die einschlägigen Regelwerke – insbesondere das **DVGW-Regelwerk** (**G 491**, **G 495**, **G 260**, **G 498/G 499**), **DIN EN 12186**, **DIN EN 13480**, **DGRL/PED 2014/68/EU**, **ATEX 2014/34/EU** sowie Zeichnungsnormen (**DIN EN ISO 10628-2**, **6412-2**, **5457**, **7200**) – sind anhand aktueller Quellen zu recherchieren und mit Ausgabeständen, konkreten Anforderungen und Quellenangaben zu dokumentieren.

---

## 2. Erwarteter Kernumfang der Planungsunterlagen (erweiterbar)

Alle Unterlagen müssen in sich **100 % konsistent** sein (Tag-Nummern, DN/PN, Auslegungsdaten, Hauptabmessungen, Skid-Koordinaten, Gas- und Warmwasserdaten, Schnittstellen).

Die folgende Liste beschreibt den **Mindest-Kernumfang** und eine empfohlene Ordnerstruktur. **Weitere Unterlagen, die für eine belastbare Angebotsabgabe durch den Anlagenbauer sinnvoll oder notwendig sind, sollen eigenständig ergänzt werden** (in bestehenden Ordnern oder sinnvoll nummerierten Zusatzordnern):

| Nr. | Dokument / Gewerk | Inhaltliche Anforderungen & bevorzugte Formate | Empfohlener Ablagepfad |
| :-: | :--- | :--- | :--- |
| **1** | **Regelwerksrecherche, Prozessauslegung & Basisdaten** | **a)** Recherche zu DVGW-Regelwerk & EN-Normen (Ausgabestände, Sicherheitskette, Druckstaffelung, W-SAV-Absicherung, Schall/ATEX, Quellen).<br>**b)** Nachvollziehbare, reproduzierbare Auslegungsberechnungen (z. B. in Python mit Realgas-Stoffdaten) für Gas- und Warmwasserseite (90/70 °C), Wanddicken nach EN 13480-3, Regler-$K_G$/Hub, Druckverluste, Schallabschätzung, Skid-Transportkonzept sowie Annahmenregister. | `01_auslegung/regelwerksrecherche.md`<br>`01_auslegung/rahmendaten.md`<br>`01_auslegung/calc_*.py` |
| **2** | **R&I-Fließbild (P&ID)** | Normgerecht nach **DIN EN ISO 10628-2** inkl. Legende, Schriftfeld (DIN EN ISO 7200), Gas- und Warmwasserseite (90/70 °C, **W-SAV**, **Liefergrenze Gegenflansch**), Skid-Grenze und 2×100 %-Redundanz als **`.dwg`** und **`.pdf`**. | `02_fliessbild/ri_fliessbild.dwg`<br>`02_fliessbild/ri_fliessbild.pdf` |
| **3** | **Komponenten- & Lieferantenrecherche** | Recherche realer, marktverfügbarer Hauptkomponenten (Filter, Rohrbündel-Vorwärmer, Regler, SAV, SBV, **W-SAV**, WW-Regelventil, Kugelhähne, KKS-Isolierstücke, Messtechnik) inkl. Hersteller, Typ, Kennwerten, Hauptabmessungen, Massen und belegten Quellen/Datenblatt-Links als Orientierung für die Angebotskalkulation. | `03_komponenten/komponentenrecherche.md`<br>`03_komponenten/datenblaetter/` |
| **4** | **3D-Skid-Aufstellungsmodell** | 3D-CAD-Modell der Skid-Anlage: Profilstahl-Skidrahmen, Hebeösen, Betonfundament, Centerline 800 mm, 2×100 %-Schienen, Warmwasserverrohrung mit W-SAV bis Gegenflansch, unterirdische Gas-Anbindung. Kollisionsfreiheit prüfen und nachweisen. Austauschformate `.step` + kompakte Ansicht/Mesh + aussagekräftige Ansichten (`iso`, `top`, `front`). | `04_cad_3d/gdra_skid.step` (+ nativ / Mesh)<br>`04_cad_3d/views/*.png` |
| **5** | **2D-Aufstellungsplan (Draufsicht)** | Bemaßte 2D-Draufsicht aus dem 3D-Modell als **`.dwg`** und **`.pdf`** inkl. Zeichnungsrahmen, Schriftfeld (DIN EN ISO 7200), Skid- & Fundamentmaßen, Liefergrenze Warmwasser (Gegenflansch), Transport-/Wartungsbereichen, ATEX-Hinweis und Tag-Zuordnung. | `05_zeichnungen_2d/draufsicht.dwg`<br>`05_zeichnungen_2d/draufsicht.pdf` |
| **6** | **Rohrisometrie** | Normgerechte Rohrisometrie (**DIN EN ISO 6412-2**) für Strang Schiene A als **`.dwg`** und **`.pdf`** inkl. Nordpfeil, Höhenkoten, Maßen, Schweißnähten und Stückliste (MTO). | `06_isometrie/isometrie_strang_a.dwg`<br>`06_isometrie/isometrie_strang_a.pdf` |
| **7** | **Armaturen-, Geräte- & Mengengerüst (Excel)** | Strukturierte Excel-Arbeitsmappe (**`.xlsx`**) mit getrennten Blättern (*Übersicht*, *Geräte*, *Armaturen*, *Instrumentierung*, *Rohrleitungen*, *Skid/Stahlbau*) für Gas- und Warmwasserseite (inkl. W-SAV) mit verifizierten Live-Formeln ohne Fehlerzellen als direkte Kalkulationsgrundlage. | `07_listen/armaturen_geraeteliste.xlsx` |
| **8** | **Technischer Projektbericht & Angebotsbasis** | Zusammenfassender Basic-Engineering-Bericht (`projektbericht.md`): Anlagenkonzept, wesentliche Auslegungsergebnisse, offene Punkte / Annahmen für die Detailplanung, Übersicht aller erstellten Dokumente (inkl. ergänzter angebotsrelevanter Unterlagen) sowie Ergebnis der eigenen Konsistenz- und Qualitätsprüfung. | `08_bericht/projektbericht.md` |
| **+** | **Optionale / ergänzende Angebotsunterlagen** | Vom Planer nach fachlichem Ermessen ergänzte Unterlagen, die ein Anlagenbauer für eine belastbare Angebotserstellung benötigt (z. B. Lieferabgrenzungsmatrix / Battery-Limit- & Tie-in-Liste, Rohrklassen- & Werkstoffspezifikation, Fundamentlasten & Transportgewichte, EMSR-/Signal- & Funktionsbeschreibung, Prüf-/FAT-/Dokumentationsanforderungen, Datenblätter). | Frei strukturierbar (z. B. `09_angebotsunterlagen/` oder in `01_`–`08_`) |

---

## 3. Arbeitsweise & Qualitätsanspruch

1. **Praxisorientierte Planungstiefe (Basic Engineering):** Alle Angaben sollen so präzise und eindeutig sein, dass ein erfahrener Anlagenbauer ohne zeitaufwändige Rückfragen ein belastbares Angebot erstellen kann. Detailkonstruktionen (z. B. Werkstattzeichnungen einzelner Schweißknoten oder finale Rohrstatik) sind ausdrücklich **nicht** erforderlich und sollen als Bestandteil der nachfolgenden Detail-Engineering-Phase des Auftragnehmers ausgewiesen werden.
2. **Freie Werkzeugwahl:** Sämtliche auf dem System verfügbaren CAD-, Grafik-, Tabellenkalkulations-, PDF- und Engineering-Werkzeuge sowie Python-Bibliotheken können frei nach fachlicher Eignung eingesetzt werden.
3. **Nachvollziehbare Annahmen & Rückfragen:** Fehlende technische Randbedingungen begründet nach dem Stand der Technik festlegen und transparent in einem Annahmenregister dokumentieren. Sollten wesentliche Projektvorgaben oder Systemzugriffe fehlen, aktiv rückfragen statt Ergebnisse zu fingieren.
4. **Eigenständige Qualitätsprüfung:** Berechnungen reproduzierbar ausführen, 3D-Geometrien auf Kollisionen und alle Zeichnungen/PDFs visuell auf Lesbarkeit, Überlappungen und Maßkonsistenz prüfen.
