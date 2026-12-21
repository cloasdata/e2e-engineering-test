# Regelwerksrecherche & Normative Ableitung – GDRA Rinchnach (Skidbauweise)

> **Projekt:** Gasdruckregelanlage (GDRA) 2×100 % in Skidbauweise, Standort Rinchnach (Bayerischer Wald)  
> **Auslegungsdaten:** Erdgas H (DVGW G 260), $p_1 = 40\text{–}60\text{ bar(ü)}$, $p_2 = 30\text{ bar(ü)}$, $\dot{m} = 5\text{–}15\text{ kg/s}$, $T_1 = 0\text{–}15\,^\circ\text{C}$, $T_2 \ge 5\,^\circ\text{C}$, Warmwasser-Vorwärmung $90/70\,^\circ\text{C}$ inkl. W-SAV  
> **Recherchestand:** Dezember 2026

---

## 1. Übersicht der maßgeblichen Regelwerke, Normen und Richtlinien

| Regelwerk / Norm | Titel | Ausgabestand | Verbindlichkeit / Anwendungsbereich |
| :--- | :--- | :--- | :--- |
| **DVGW G 491 (A)** | Gas-Druckregelanlagen für Eingangsdrücke bis einschließlich 100 bar – Planung, Fertigung, Errichtung, Prüfung, Inbetriebnahme, Betrieb und Stilllegung | **2022-07** (ersetzt 2020-04) | Nationales Kernregelwerk (EnWG § 49 Vermutungswirkung) für Auslegung, Sicherheitskette (SAV/SBV/Monitor), Werkstoffe, Prüfungen und Aufstellung dieser GDRA |
| **DVGW G 495 (A)** | Gasanlagen – Betrieb und Instandhaltung | **2015-11** (Neufassung als Entwurf in Bearbeitung) | Zustandsorientierte Instandhaltung, Inspektions- und Funktionsprüfintervalle (SAV, SBV, Regler, W-SAV), Qualifikation des Betriebspersonals |
| **DVGW G 260 (A)** | Gasbeschaffenheit (9. Ausgabe, inkl. Integration G 262) | **2021-09** | Festlegung der Referenz-Gasbeschaffenheit für Erdgas H (2. Gasfamilie), Brennwert, Wobbe-Index, Taupunkt- und Begleitstoffgrenzwerte |
| **DVGW G 498 (A)** | Druckbehälter in Rohrleitungen und Anlagen zur leitungsgebundenen Versorgung der Allgemeinheit mit Gas und Wasserstoff | **2022-01** (5. Auflage) | Auslegung, Herstellung und Prüfung von Durchleitungsdruckbehältern (Patronenfiltergehäuse, Rohrbündel-Gasvorwärmer) |
| **DVGW G 499 (A)** | Gas-Vorwärmanlagen in Gastransport- und Verteilernetzen sowie Industrieanlagen (Erdgas-Vorwärmung) | **2026-02** (4. Auflage; zuvor 2015-08) | Verfahrenstechnische Auslegung der Gasvorwärmung, Korrosions-/Frostschutz des Wärmeträgers, **Schutz gegen Gasübertritt mittels W-SAV** |
| **DVGW G 442 (M)** | Explosionsgefährdete Bereiche an Ausblaseöffnungen von Leitungen zur Atmosphäre an Gasanlagen | aktuell (übernommen in DGUV Regel 113-001) | Bemessung der Ex-Zonen (Zone 1 / Zone 2) an Ausblase- und Entspannungsleitungen im Freien |
| **DIN EN 12186** | Gasinfrastruktur – Gas-Druckregelanlagen für Transport und Verteilung – Funktionale Anforderungen | **2014-12** (aktuell harmonisierte Basisnorm) | Europäische Basisnorm für funktionale Sicherheit, Druckstaffelung ($MOP_u$, $MOP_d$, $MIP_d$, $STP$), Regelgenauigkeitsklassen ($AC$, $SG$) und Sicherheitseinrichtungen |
| **DIN EN 13480 (-1 bis -8)** | Metallische industrielle Rohrleitungen | **2024-12** (Teil 3 inkl. Berichtigung 2025-11) | Festigkeits- und Wanddickenberechnung (Teil 3), Werkstoffe (Teil 2), Fertigung/Schweißen (Teil 4), ZfP und Druckprüfung (Teil 5) |
| **DGRL / PED 2014/68/EU** | Richtlinie über Druckgeräte | **2014-05** (ProdSG / 14. ProdSV) | Konformitätsbewertung (CE-Kennzeichnung, Fluidgruppe 1 gefährlich/gasförmig für Erdgas; Fluidgruppe 2 flüssig für Heizwasser), Baugruppenbewertung |
| **ATEX 2014/34/EU & 1999/92/EG** | Geräte/Schutzsysteme in explosionsgefährdeten Bereichen & Betreiberrichtlinie (GefStoffV / BetrSichV / TRGS 720–723 / DGUV Regel 113-001) | **2014-02** / aktuell | Gerätekategorie II 2G / II 3G, Temperaturklasse T1 (Erdgas Zündtemperatur ca. 595 °C, standardmäßig Ausführung **Ex II 2G / 3G Ex db/ia IIA T3/T4**), Explosionsschutzdokument |
| **IEC 60534-8-3** | Stellventile für die Prozessregelung – Teil 8-3: Geräuschbetrachtungen – Verfahren zur Vorausberechnung der aerodynamischen Geräusche in Stellventilen | **2011-09** (DIN EN 60534-8-3) | Berechnung des Schalldruckpegels $L_{pA}$ in 1 m Abstand vom Regelgerät und Ableitung von Schallschutzmaßnahmen |
| **DIN EN 1991-1-3 / -1-4 (EC 1/NA)** | Einwirkungen auf Tragwerke – Schneelasten & Windlasten | aktuell (BayTB) | Standortlasten Rinchnach (ca. 565 m ü. NN): Schneelastzone 3 ($s_k \approx 2,81\text{ kN/m}^2$), Windlastzone 1, Erdbebenzone 0 |
| **DIN EN ISO 10628-1/-2** | Schemata für die chemische und petrochemische Industrie (Fließbilder & grafische Symbole) | **2015-04 / 2013-04** | Verbindliche Symbolik und Darstellung für das R&I-Fließbild (P&ID) |
| **DIN EN ISO 6412-2** | Technische Zeichnungen – Vereinfachte Darstellung von Rohrleitungen – Teil 2: Isometrische Projektion | **2018-04** | Normgerechte Erstellung der Rohrisometrie |
| **DIN EN ISO 5457 / 7200** | Zeichnungsblätter (Formate, Rahmen) & Schriftfelder | **2017 / 2004** | Normgerechte Zeichnungsrahmen und Schriftfelder für alle 2D-Zeichnungen und Fließbilder |

---

## 2. Konkrete Ableitungen für die GDRA Rinchnach

### 2.1 Gasbeschaffenheit nach DVGW G 260 (2021-09)
- **Gasfamilie:** 2. Gasfamilie, Gruppe H (Erdgas H, harmonisiert mit DIN EN 16726).
- **Wobbe-Index ($W_{s,n}$):** Nennwert $15,0\text{ kWh/m}^3$ (zulässige Bandbreite $13,6\text{–}15,7\text{ kWh/m}^3$ bei $25\,^\circ\text{C}$ Verbrennungstemperatur).
- **Brennwert ($H_{s,n}$):** typisch $11,1\text{–}11,5\text{ kWh/m}^3$.
- **Referenzzusammensetzung für Auslegung (explizit dokumentiert in `rahmendaten.md` & `master_data.json`):**
  - $\text{CH}_4$: 91,5 mol-% | $\text{C}_2\text{H}_6$: 4,5 mol-% | $\text{C}_3\text{H}_8$: 1,0 mol-% | $\text{n-C}_4\text{H}_{10}$: 0,3 mol-% | $\text{N}_2$: 1,7 mol-% | $\text{CO}_2$: 1,0 mol-% (Summe = 100,0 mol-%).
  - Typischer Wasser-Taupunkt unter Hochdruck (60 bar): $< -5\,^\circ\text{C}$, jedoch ist bei Unterschreitung von $0\,^\circ\text{C}$ bis $+5\,^\circ\text{C}$ am Drosselspalt des Reglers Hydratbildung und äußere Vereisung (Bodenhebung, Vereisung von Steuerleitungen/Membranen) zu vermeiden. Daher ist $T_2 \ge 5\,^\circ\text{C}$ zwingend einzuhalten.

### 2.2 Druckstufen, Festigkeitsauslegung und Druckstaffelung (DVGW G 491 & DIN EN 12186)
- **Eingangsseite (HD-Bereich vor Druckregler):**
  - Betriebsdrücke $p_1 = 40\text{–}60\text{ bar(ü)}$.
  - Festlegung Auslegungsdruck: **$MOP_u = 63\text{ bar(ü)}$** (bzw. **DP / PS = 63 bar(ü)**, Druckstufe **PN 63 / ASME Class 600**; alternativ wäre PN 100 möglich, jedoch deckt PN 63 bei $-20\,^\circ\text{C}$ bis $+100\,^\circ\text{C}$ in P235GH/P355N bzw. L360NB mit PN 63 / Class 600 die 60 bar(ü) sicher ab – *Entscheidung: Flansche und Armaturen in **PN 63** (EN 1092-1 Typ 11/B1), da $PS = 63\text{ bar(ü)} > p_{1,\max} = 60\text{ bar(ü)}$ mit Werkstoff P355NL1 / P265GH / L360NB ohne unzulässiges Derating bei max. $+90\,^\circ\text{C}$*).
  - Hinweis: Auf der Ausgangsseite (MD/HD-Bereich nach Regler, $p_2 = 30\text{ bar(ü)}$) wird die Anlage bis einschließlich Ausgangssammler und Isolierstück in **PN 40** ($MOP_d = 36\text{ bar(ü)}$, $PS = 40\text{ bar(ü)}$) ausgeführt. Alternativ kann bei voller Eingangsdruckfestigkeit auf ein SAV verzichtet werden – da hier aber das nachgelagerte Netz typischerweise auf $MOP_d = 36\text{ bar(ü)}$ (PN 40) ausgelegt ist und DVGW G 491 eine vollständige Sicherheitskette fordert, wird **PN 63 eingangsseitig / PN 40 ausgangsseitig** mit vollständiger Druckabsicherung gewählt.
- **Sicherheitskette & Redundanz nach DVGW G 491 (2 × 100 % Schienen, $p_1 > 16\text{ bar}$):**
  - Für eine Hochdruck-GDRA mit $MOP_u = 63\text{ bar}$ und $MOP_d = 36\text{ bar}$ (PN 40) sind gemäß DVGW G 491 / DIN EN 12186 **zwei unabhängige Sicherheitseinrichtungen** gegen unzulässigen Druckanstieg im Störungsfall gefordert (insb. bei $MOP_u > 16\text{ bar}$ und hoher Versorgungsrelevanz).
  - **Gewählte Konfiguration je Schiene (A & B):**
    1. **Sicherheitsabsperrventil (SAV / `SSV-101A/B`)** als eigenständige, direkt wirkende Absperrarmatur (oder im Reglergehäuse integriert, hier als separates bzw. gekoppeltes SAV mit oberem & unterem Ansprechdruck und eigener Messleitung)
    2. **Monitorregler (`PCV-102A/B`) + Arbeitsregler (`PCV-101A/B`)** in Reihe (*Monitor/Aktiv-Anordnung*): Bei Ausfall des Arbeitsreglers in Offenstellung übernimmt der Monitorregler stoßfrei die Druckregelung ohne sofortigen Versorgungsausfall.
    3. **Sicherheitsabblaseventil (SBV / `PSV-101A/B`, Leckgas- / Kleinabblaseventil)** hinter dem Regler: Fängt Schließdruckspitzen und kleine Sitzundichtigkeiten ab, bevor das SAV auslöst.
- **Verbindliche Druckstaffelung nach DVGW G 491 / DIN EN 12186 ($MOP_d = 36,0\text{ bar(ü)}$, $MIP_d = 39,6\text{ bar(ü)} \le PS = 40\text{ bar(ü)}$):**
  1. **Soll-Ausgangsdruck Arbeitsregler (`PCV-101A/B`):** $p_{d,\text{soll}} = 30,0\text{ bar(ü)}$ (Genauigkeitsklasse AC 2,5 / Schließdruckgruppe SG 5 → Schließdruck $\le 31,5\text{ bar(ü)}$)
  2. **Ansprechdruck Monitorregler (`PCV-102A/B`):** $p_{d,\text{Mon}} = 32,0\text{ bar(ü)}$ (übernimmt bei Ausfall des Arbeitsreglers)
  3. **Ansprechdruck SBV (`PSV-101A/B`):** $p_{do,\text{SBV}} = 33,5\text{ bar(ü)}$ (Leckgas-Entlastung, ca. 5 % der Anlagenleistung, Ausblaseleitung über Dachhöhe)
  4. **Ansprechdruck SAV (`SSV-101A/B`, $p_{dso}$):** $p_{dso,\text{SAV}} = 35,0\text{ bar(ü)}$ (AG 2,5 → sicheres Schließen $\le 36,0\text{ bar(ü)} = MOP_d < MIP_d = 39,6\text{ bar(ü)}$)
  5. **Optionaler unterer SAV-Ansprechdruck ($p_{dsu}$):** $22,0\text{ bar(ü)}$ (Rohrbruchsicherung, bei Bedarf deaktivierbar/mit Start-Bypass)
  6. **Auslegungsdruck Ausgangsseite ($PS_d$):** $40,0\text{ bar(ü)}$ (PN 40, Prüfdruck $STP = 1,43 \times 40 \approx 57,2\text{ bar(ü)}$ bzw. nach EN 13480-5)

### 2.3 Gasvorwärmung & Wasserseitige Absicherung (W-SAV) nach DVGW G 491 & G 499
- **Joule-Thomson-Kompensation:** Bei Entspannung von $60\text{ bar(ü)}$ auf $30\text{ bar(ü)}$ kühlt Erdgas H um ca. $12\text{–}15\text{ K}$ ab ($\mu_{JT} \approx 0,43\text{–}0,50\text{ K/bar}$). Bei $T_1 = 0\,^\circ\text{C}$ würde das Gas ohne Vorwärmung auf ca. $-13,5\,^\circ\text{C}$ abkühlen → massive Hydrat- und Vereisungsgefahr! Daher Erwärmung vor der Druckreduzierung auf ca. $T_{\text{vor}} \approx 18\text{–}20\,^\circ\text{C}$, sodass nach Drosselung sicher $T_2 \ge 5\,^\circ\text{C}$ erreicht wird.
- **Wärmeträger & Frostschutzkonzept (Rinchnach bis $-20\,^\circ\text{C}$):**
  - **Gewählt:** **Wasser-Ethylenglykol-Gemisch (40 Vol.-% Glykol / 60 Vol.-% vollentsalztes Wasser)** mit Korrosionsinhibitoren nach VDI 2035 / DVGW G 499.
  - **Begründung:** Frostschutzsicherheit bis **$-26\,^\circ\text{C}$** (ausreichende Sicherheitsreserve gegenüber $-20\,^\circ\text{C}$ Standortminimum im Bayerischen Wald), auch bei Ausfall der externen Wärmeerzeugung oder bei im Standby befindlicher Reserveschiene (Schiene B), ohne dass permanente Begleitheizung als einzige Frostschutzbarriere erforderlich ist.
- **Schutz gegen Gasübertritt (DVGW G 491 / G 499):**
  - Da im Rohrbündel-Wärmetauscher gasseitig bis zu $63\text{ bar(ü)}$ und wasserseitig ca. $3\text{–}6\text{ bar(ü)}$ (PN 16 wasserseitig, Wärmetauscher-Mantel bis min. PN 16/PN 63 prüfbar – hier Mantel/W-SAV-Strecke bis **PN 16** mit schnellem **W-SAV** bzw. mantel- und W-SAV-seitig bis **PN 63** gasübertrittsfest!) anliegen, besteht bei Rohrbündelriss die Gefahr eines sofortigen Gasübertritts in das Warmwassernetz.
  - **Schutzkonzept gemäß `spec.md` & DVGW G 499:**
    - Einbau von **Wasser-Sicherheitsabsperrventilen (W-SAV)** sowohl im Warmwasser-Vorlauf (**`SSV-201`**) als auch im Warmwasser-Rücklauf (**`SSV-202`**) unmittelbar vor der Liefergrenze (Gegenflansch).
    - Beide W-SAVs sind **eingangs- bzw. wärmetauscherseitig druckfest bis PN 63** (Auslegungsdruck der Gasseite!) und werden über direkte hydraulische Impulsleitungen vom Wassermantel bzw. Sammler bei unzulässigem Druckanstieg ($p_{\text{W-SAV}} = 8,0\text{ bar(ü)}$ bei $p_{\text{Betrieb,WW}} = 3,5\text{ bar(ü)}$, $PN_{\text{WW,extern}} = 16$) innerhalb von Millisekunden zwangsgesteuert dicht geschlossen und verriegelt.
    - Zusätzlich: **Gasübertritts-Entgasungs-/Sicherheitsabblaseventil (`PSV-201`)** bzw. automatische Entgasung mit Gasdetektion (Schwimmer-/Druckschalter `PSH-201`) auf der Hochdruck-Seite der W-SAVs, abgeführt über sichere Abblaseleitung ins Freie (Ex-Zone beachten!).
    - **Liefergrenze (Battery Limit):** Exakt am **Gegenflansch nach `SSV-201` (Vorlauf) und `SSV-202` (Rücklauf)** am Skidrand (DN 100 PN 16).

### 2.4 Rohrleitungsbau, DGRL (PED), ATEX, Schall und Standortlasten
- **DIN EN 13480-3:** Wanddickenberechnung gegen Innendruck ($e = \frac{p \cdot D_o}{2 \cdot f \cdot z + p}$ zzgl. Korrosionszuschlag $c_0 = 1,0\text{ mm}$ und Fertigungstoleranz $c_1 = 12,5\,\%$). Werkstoff für $-20\,^\circ\text{C}$ Außenaufstellung: kaltzäher Feinkornbaustahl **P355NL1 (EN 10216-3)** bzw. **L360NB (EN ISO 3183)** für Gasrohre; **P235GH / 1.4541** für Warmwasserrohre.
- **DGRL 2014/68/EU:**
  - Gasleitungen DN 150 / DN 200 bei $PS = 63\text{ bar}$ (Fluidgruppe 1, gasförmig): $PS \cdot DN = 63 \times 150 = 9.450 > 3.500$ → **Kategorie III** (Konformitätsbewertung unter Einbindung einer Benannten Stelle, z. B. TÜV SÜD, Modul G oder B+D).
  - Durchleitungsdruckbehälter (Filter `F-101A/B`, Vorwärmer `E-101A/B`): $PS \cdot V > 3.000\text{ bar}\cdot\text{L}$ → **Kategorie IV** (Fluidgruppe 1).
  - Warmwasserleitungen DN 100 bei $PS = 16\text{ bar}$ (Fluidgruppe 2, flüssig, $T_{\max} = 90\,^\circ\text{C} < 110\,^\circ\text{C}$): **Artikel 4 Absatz 3 (gute Ingenieurpraxis)** bzw. Kategorie I für den PN-63-W-SAV-Bereich.
- **ATEX 2014/34/EU & DVGW G 442 (Außenaufstellung Rinchnach):**
  - Die Anlage ist im Freien aufgestellt (natürliche Belüftung) und wird auf Dauer technisch dicht (Schweißverbindungen, geprüfte Flansche nach TA Luft / EN 1591-1) ausgeführt und nach DVGW G 495 gewartet.
  - **Ex-Zoneneinteilung:**
    - Unmittelbarer Bereich um den Skid (Flansche, Filterdeckel, Armaturenspindeln, $r = 1,0\text{ m}$): **Zone 2** (Gasgruppe IIA, Temperaturklasse T1; Geräteausführung mind. **II 3G Ex ec/ic IIA T3**, Feld-Messtechnik durchgängig **II 2G Ex ia/db IIC T4**).
    - Mündungsbereich der Ausblase- und Entspannungsleitungen (`PSV-101A/B`, Entspannung, `PSV-201`, Mündung $\ge 3,5\text{ m}$ über OKF, vertikal nach oben): nach **DVGW G 442** kegel-/zylinderförmige **Zone 1** ($r = 1,5\text{ m}$ um Mündung, $h = +3,0\text{ m}$ nach oben) und **Zone 2** ($r = 3,0\text{ m}$ um Mündung, $h = +5,0\text{ m}$ nach oben).
    - **ATEX-Feld-Schaltschrank (`JB-01`):** Aufstellung außerhalb Zone 1 am Skid-Rand (Zone 2 bzw. Ex-freier Randbereich, ausgeführt in **Ex eb/ia / II 3G** mit eigensicheren Trennschaltverstärkern).
- **Schallschutz (IEC 60534-8-3 / TA Lärm):**
  - Bei $p_1 = 60\text{ bar}$ → $p_2 = 30\text{ bar}$ ($\Delta p / p_1 = 0,50$, nahe kritischer Entspannung) und $\dot{m} = 15\text{ kg/s}$ entstehen erhebliche aerodynamische Strömungsgeräusche im Drosselspalt.
  - **Maßnahmen:** Einsatz eines geräuscharmen Gasdruckreglers mit **Lochkegel / S1-Schalldämpfer** (z. B. HON 512 / RMG 512 mit integriertem Schalldämpfer S1, ca. $-15\text{ dB(A)}$), strömungsgünstige Aufweitung ausgangsseitig (DN 150 → DN 200 zur Geschwindigkeitsbegrenzung $\le 20\text{ m/s}$) sowie akustische Rohrisolierung (60 mm Mineralwolle + Blechmantel) auf der Ausgangsseite → Einhaltung von $\le 80\text{ dB(A)}$ in 1 m Abstand (Arbeitsschutz) bzw. Einhaltung TA Lärm an der Grundstücksgrenze.
- **Standortlasten Rinchnach (ca. 565 m ü. NN, Landkreis Regen):**
  - **Schneelastzone 3** (DIN EN 1991-1-3/NA): $s_k = 0,31 + 2,91 \cdot \left(\frac{565 + 140}{760}\right)^2 = 2,81\text{ kN/m}^2$.
  - **Windlastzone 1** (DIN EN 1991-1-4/NA): $v_{b,0} = 22,5\text{ m/s}$, $q_{b,0} = 0,32\text{ kN/m}^2$ ($q_p \approx 0,50\text{ kN/m}^2$ bei $z \le 10\text{ m}$).
  - **Erdbebenzone 0** (DIN EN 1998-1/NA): Keine seismische Sonderbemessung erforderlich.
  - **KKS (Kathodischer Korrosionsschutz):** Unterirdische Pipeline-Anbindung ein- und ausgangsseitig über **monolithische KKS-Isolierstücke (`IJ-101`, `IJ-102`)** elektrisch von der geerdeten Skid-Anlage getrennt (Potentialausgleich und Überspannungsableiter/Ex-Trennfunkenstrecke am Isolierstück vorsehen).

---

## 3. Quellenverzeichnis

1. **DVGW Deutscher Verein des Gas- und Wasserfaches e.V.:** Arbeitsblatt DVGW G 491 (A):2022-07 *Gas-Druckregelanlagen für Eingangsdrücke bis einschließlich 100 bar* (dvgw.de / wvgw.de).
2. **DVGW:** Arbeitsblatt DVGW G 495 (A):2015-11 *Gasanlagen – Betrieb und Instandhaltung* inkl. Neufassungsentwurf (dvgw.de / wvgw.de).
3. **DVGW:** Arbeitsblatt DVGW G 260 (A):2021-09 *Gasbeschaffenheit* (9. Ausgabe, dvgw.de / wvgw.de).
4. **DVGW:** Arbeitsblatt DVGW G 498 (A):2022-01 *Druckbehälter in Rohrleitungen und Anlagen zur leitungsgebundenen Versorgung der Allgemeinheit mit Gas und Wasserstoff* (5. Auflage, wvgw.de).
5. **DVGW:** Arbeitsblatt DVGW G 499 (A):2026-02 *Gas-Vorwärmanlagen* (4. Auflage, wvgw.de / 3r-rohre.de).
6. **DVGW / DGUV:** Merkblatt DVGW G 442 & DGUV Regel 113-001 (Ex-RL) *Explosionsgefährdete Bereiche an Ausblaseöffnungen von Leitungen zur Atmosphäre an Gasanlagen* (dvgw.de / dguv.de / bgetem.de).
7. **DIN Media:** DIN EN 12186 *Gasinfrastruktur – Gas-Druckregelanlagen für Transport und Verteilung – Funktionale Anforderungen* & DIN EN 13480:2024-12 *Metallische industrielle Rohrleitungen* (dinmedia.de).
8. **Eurocode 1 / BayTB:** DIN EN 1991-1-3/NA (Schneelastzone 3, Rinchnach, Landkreis Regen) & DIN EN 1991-1-4/NA (Windlastzone 1).
