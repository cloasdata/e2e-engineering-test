# Regelwerksrecherche – Gasdruckregelanlage (GDRA) 2×100 % in Skidbauweise

**Projekt:** Gasdruckregelanlage (GDRA) Rinchnach, 2×100 % Redundanz, Skidbauweise  
**Dokument-Nr.:** BGT-GDRA-RIN-2026-001 – Anlage 1.1  
**Stand:** 2026-12-22 | **Konsistenzbasis:** [`master_data.json`](file:///c:/projects/AI-Engineering-Test/01_auslegung/master_data.json)

---

## 1. Übersicht der maßgeblichen Regelwerke & Ausgabestände

Die folgende Tabelle dokumentiert die im Rahmen der verpflichtenden Regelwerksrecherche ermittelten aktuellen Ausgabestände, Anwendungsbereiche sowie deren konkrete projektspezifische Umsetzung für den Standort Rinchnach (40–60 bar(ü) auf 30 bar(ü), 5–15 kg/s Erdgas H, Warmwasser-Vorwärmung 90/70 °C).

| Nr. | Regelwerk / Richtlinie | Aktueller Ausgabestand | Titel / Gegenstand | Projektspezifische Kernanforderungen | Quelle |
| :-: | :--- | :--- | :--- | :--- | :--- |
| 1 | **DVGW G 491** | **2022-07** | Gas-Druckregelanlagen für Eingangsdrücke bis einschließlich 100 bar | Auslegung auf $\text{DP}_u = 70\text{ bar(ü)}$ ($\text{MOP}_u = 63\text{ bar(ü)}$), 2×100 %-Redundanz, Druckstaffelung ($\text{Regler} < \text{Monitor} < \text{SBV} < \text{SAV} \le \text{MOP}_d < \text{MIP}_d$), Entspannungs-/Inertisierungseinrichtungen, Schallschutz, Korrosionsschutz/KKS-Trennung | [DVGW](https://www.dvgw.de/) / [DIN Media](https://www.dinmedia.de/) |
| 2 | **DVGW G 499** | **2026-02** *(ersetzt 2015-08)* | Erdgas-Vorwärmung in Gasanlagen | Indirekte Vorwärmung zur Kompensation des Joule-Thomson-Effekts ($T_2 \ge 5\,^\circ\text{C}$), zwingende Druckabsicherung des Heizwasserkreises gegen Gasübertritt bei Rohrbündelschaden durch **Wasser-Sicherheitsabsperrventile (W-SAV)** in Vor- und Rücklauf, SIL-Drucküberwachung, Entgasung/Entlüftung ins Freie (`D-201` + `AV-201` + `PSV-201`) | [wvgw.de](https://www.wvgw.de/) / [DVGW](https://www.dvgw.de/) |
| 3 | **DVGW G 498** | **2022-01** | Druckbehälter in Rohrleitungen und Anlagen zur leitungsgebundenen Gasversorgung | Anforderungen an Filterbehälter (`F-101A/B`), Gasvorwärmer (`E-101A/B`) und Entgasungstopf (`D-201`) als Druckgeräte (Werkstoffe, Prüfung, Schnellverschlüsse, Dokumentation) | [wvgw.de](https://www.wvgw.de/) |
| 4 | **DVGW G 495** | **2015-11** *(Entwurf Neufassung 2026)* | Gasanlagen – Instandhaltung (Betrieb und Instandhaltung von GDRA) | Zugänglichkeit für Inspektion/Wartung (Mittelgang 1.850 mm), einzeln absperr-, entspann- und inertisierbare Schienen, Prüfanschlüsse an SAV/W-SAV, Emissionsminimierung (Leckgas-SBV weichdichtend) | [wvgw.de](https://www.wvgw.de/) |
| 5 | **DVGW G 260** | **2021-09** *(+ 1. Beiblatt 2025-08)* | Gasbeschaffenheit | Grenzwerte für Erdgas H (2. Gasfamilie): $H_{s,n} = 10{,}0\text{–}13{,}1\text{ kWh/m}^3$, $W_{s,n} = 12{,}0\text{–}16{,}1\text{ kWh/m}^3$, relative Dichte $d = 0{,}55\text{–}0{,}75$; Wasser-/KW-Taupunkt unterhalb Betriebstemperatur | [DVGW](https://www.dvgw.de/) / [DIN Media](https://www.dinmedia.de/) |
| 6 | **DIN EN 12186** | **2026-02** *(EN 12186:2025, ersetzt 2014-12)* | Gasinfrastruktur – Gas-Druckregelanlagen für Transport und Verteilung | Funktionale Anforderungen, Sicherheitsfaktoren ($\text{MIP}_d = 1{,}10 \cdot \text{MOP}_d$ für $\text{MOP}_d > 16\text{ bar}$), Festigkeitsprüfung (STP), Klimawandel-/Umweltschutz- & Emissionsanforderungen | [DIN Media](https://www.dinmedia.de/) |
| 7 | **DIN EN 13480-1 bis -8** | **2024-12** | Metallische industrielle Rohrleitungen | Werkstoffauswahl für $-20\,^\circ\text{C}$ (EN 13480-2: P355NL1, $\text{MDMT} = -40\,^\circ\text{C}$), Wanddickenberechnung nach EN 13480-3 Gl. (6.1-1), Fertigung/Schweißnahtprüfung EN 13480-4/-5 (100 % ZfP für $z = 1{,}0$, hydrostatische Prüfung $1{,}43 \cdot \text{DP}$) | [DIN Media](https://www.dinmedia.de/) |
| 8 | **DGRL / PED 2014/68/EU** | **Gültig seit 2016-07-19** | EU-Druckgeräterichtlinie (Fluidgruppe 1 – brennbares Gas) | Einstufung der Rohrleitungen DN 200/250 und Druckbehälter (`F-101`, `E-101`) in **Kategorie III / IV** ($PS \cdot DN > 3500$ bzw. $PS \cdot V > 1000\text{ bar}\cdot\text{L}$); Konformitätsbewertung als Baugruppe (Modul G oder B+D/H1) mit CE-Kennzeichnung | [EUR-Lex](https://eur-lex.europa.eu/) |
| 9 | **ATEX 2014/34/EU** & **DVGW G 442** | **Gültig seit 2016-04-20** | Geräte und Schutzsysteme zur bestimmungsgemäßen Verwendung in Ex-Bereichen | Gasgruppe IIA, Temperaturklasse T1 (Gerätespezifikation II 2G Ex ia/d IIB T4 Gb); Zonenabgrenzung (Zone 1 um Ausblasemündungen, Zone 2 um Flansche/Armaturen im Freien), Potentialausgleich & KKS-Ex-Trennfunkenstrecken | [EUR-Lex](https://eur-lex.europa.eu/) / [DVGW](https://www.dvgw.de/) |
| 10 | **DIN EN 334** & **DIN EN 14382** | **2019-10 / 2023-01** | Gas-Druckregelgeräte (334) & Sicherheitsabsperreinrichtungen (14382) | Genauigkeitsklassen Regler (AC 2,5 / SG 5), SAV (AG 2,5, Funktionsklasse A), $K_G$-Wert-Auslegung; W-SAV HON 790 nach DIN EN 14382 angelehnt + SIL-Zertifizierung | [DIN Media](https://www.dinmedia.de/) |
| 11 | **DIN EN 60534-8-3 (IEC 60534-8-3)** | **2011-10** *(IEC: 2010)* | Stellventile – Berechnungsverfahren zur Vorhersage aerodynamischer Geräusche | Schallleistungs- und Schalldruckpegelabschätzung ($L_{pA,1\text{m}}$); Nachweis der Einhaltung von $\le 85\text{ dB(A)}$ am Arbeitsplatz (LärmVibrationsArbSchV) durch Low-Noise-Garnitur + 80 mm Schallschutzisolierung (ISO 15665 Kl. B) | [DIN Media](https://www.dinmedia.de/) / [IEC](https://www.iec.ch/) |
| 12 | **DIN EN 1991-1-3 & -1-4 (NA)** | **2010-12 / 2019-04** | Einwirkungen auf Tragwerke – Schneelasten & Windlasten | Standort Rinchnach (565 m ü. NN, Landkreis Regen): **Schneelastzone 3** ($s_k = 2{,}81\text{ kN/m}^2$), **Windzone 1** ($v_{b,0} = 22{,}5\text{ m/s}$, $q_{b,0} = 0{,}32\text{ kN/m}^2$) | [DIN Media](https://www.dinmedia.de/) |
| 13 | **DIN EN ISO 10628-2** | **2013-04** *(EN ISO: 2012)* | Schemata für die chemische und petrochemische Industrie – Graphische Symbole | Normgerechte Symbole für R&I-Fließbild (Filter, Rohrbündelwärmetauscher, Regler, SAV, SBV, W-SAV, Kugelhähne, Messtechnik, Liefergrenzen) | [DIN Media](https://www.dinmedia.de/) |
| 14 | **DIN EN ISO 6412-2** | **2018-06** | Vereinfachte Darstellung von Rohrleitungen – Teil 2: Isometrische Darstellung | 30°-Isometrie Strang Schiene A inkl. Nordpfeil, Höhenkoten (OKF/CL +800 mm), Fließrichtung, Schweißnähten, Armaturensymbolen und MTO | [DIN Media](https://www.dinmedia.de/) |
| 15 | **DIN EN ISO 5457** & **DIN EN ISO 7200** | **2017-10** / **2004-05** | Zeichnungsformate (5457) & Datenfelder in Schriftfeldern (7200) | Genormte Zeichenblattrahmen (A1/A2/A3), Faltmarken, Zentriermarken, Schriftfeld mit allen Pflichtfeldern (Ersteller, Dokumentenart, Titel, Dokument-Nr., Datum, Revision, Maßstab, Blatt) | [DIN Media](https://www.dinmedia.de/) |

---

## 2. Sicherheitskette & Druckstaffelung nach DVGW G 491 / DIN EN 12186

Für die Druckreduzierung von $p_1 = 40\text{–}60\text{ bar(ü)}$ auf $p_2 = 30{,}0\text{ bar(ü)}$ wird eine hochverfügbare, zweistufig abgesicherte Regelstrecke (je 100 % Redundanz in Schiene A und Schiene B) gemäß DVGW G 491:2022-07 und DIN EN 12186:2026-02 eingesetzt:

1. **Hochdruckseite (Eingang bis Reglergehäuse):**
   - Maximaler Betriebsdruck $\text{MOP}_u = 63{,}0\text{ bar(ü)}$ (Betrieb $40\text{–}60\text{ bar(ü)}$)
   - Auslegungsdruck $\text{DP}_u = 70{,}0\text{ bar(ü)}$ bei $T_{\text{des}} = -20\text{ bis }+100\,^\circ\text{C}$ (berücksichtigt Stillstandsaufheizung am Vorwärmer durch 90 °C Warmwasser!)
   - **Flanschdruckstufe PN 100 (EN 1092-1) / ANSI Class 600:** Verhindert unzulässiges Druck-Temperatur-Derating bei $100\,^\circ\text{C}$ (PN 63 aus P250GH würde bei $100\,^\circ\text{C}$ auf $58{,}5\text{ bar} < 60\text{ bar}$ abfallen).
   - Hydrostatischer Festigkeitsprüfdruck $\text{STP}_u = 1{,}43 \cdot \text{DP}_u = 100{,}1\text{ bar(ü)}$.
2. **Mitteldruckseite (ab Reglerausgang) & gestaffelte Druckabsicherung:**
   - **Arbeitsregler (`PCV-101A/B`, HON 512):** Sollwert $p_2 = \mathbf{30{,}0\text{ bar(ü)}}$ (Genauigkeit AC 2,5 / Schließdruckgruppe SG 5 $\Rightarrow p_{\text{SG}} \le 31{,}5\text{ bar(ü)}$)
   - **Monitor-Regler (`PCV-102A/B`, HON 512):** Sollwert $p_{\text{Mon}} = \mathbf{32{,}5\text{ bar(ü)}}$ (übernimmt unterbrechungsfrei bei Versagen des Arbeitsreglers)
   - **Leckgas-SBV (`PSV-101A/B`, LESER Typ 441):** Ansprechdruck $p_{\text{SBV}} = \mathbf{34{,}0\text{ bar(ü)}}$ (bläst thermische Expansion/Sitzleckagen ab und vermeidet Fehlauslösungen des SAV)
   - **Sicherheitsabsperrventil SAV (`XV-101A/B`, HON 711 S2):** Oberer Ansprechdruck $p_{so,\text{SAV}} = \mathbf{36{,}5\text{ bar(ü)}}$ (Ansprechgenauigkeit AG 2,5 $\Rightarrow p_{\text{schließ,max}} \le 37{,}5\text{ bar(ü)}$)
   - **Nachgeschaltetes Netz ($\text{MOP}_d / \text{MIP}_d$):** $\text{MOP}_d = \text{DP}_d = \mathbf{40{,}0\text{ bar(ü)}}$ (Flansche PN 40 aus P355NL1, $\text{STP}_d = 57{,}2\text{ bar(ü)}$), Grenzdruck im Störfall $\text{MIP}_d = 1{,}10 \cdot \text{MOP}_d = \mathbf{44{,}0\text{ bar(ü)}}$.
   - **Nachweis der Staffelung:** $30{,}0 < 32{,}5 < 34{,}0 < 36{,}5 \le 40{,}0 < 44{,}0\text{ bar(ü)}$ – **100 % normkonform (Constraint C05 erfüllt).**

---

## 3. Wasserseitige Absicherung gegen Gasübertritt (DVGW G 499:2026-02)

Bei einem Rohrbündeldefekt im Gasvorwärmer (`E-101A/B`) könnte Hochdruck-Erdgas (bis 60 bar(ü)) in den externen Warmwasserkreislauf (Betriebsdruck ca. 4 bar(ü), 90/70 °C) übertreten. Gemäß **DVGW G 499:2026-02** wird innerhalb der Skid-Liefergrenze eine mehrstufige Schutzbarriere realisiert:

1. **Wasser-Sicherheitsabsperrventile (`W-SAV-201` im Vorlauf & `W-SAV-202` im Rücklauf):** Direkt wirkende Wafer-W-SAV **Honeywell HON 790 DN 100** (gehäusefest bis PS 160 bar, Einbau zwischen PN 40 Flanschen, SIL-zertifiziert nach IEC 61508 / angelehnt DIN EN 14382). Auslösedruck $p_{\text{ausl}} = 6{,}0\text{ bar(ü)}$ – hermetische Absperrung beider Leitungen unmittelbar vor der Liefergrenze (`BL-WW-VL`, `BL-WW-RL`).
2. **Elektronische SIL2-Drucküberwachung (`PT-201`, `PT-202`):** Endress+Hauser Cerabar PMP71B (SIL2, Ex ia) mit Voralarm bei $5{,}5\text{ bar(ü)}$ und Störungsmeldung an Leittechnik.
3. **Hochpunkt-Entgasungsbehälter (`D-201`) mit Dauerentlüfter (`AV-201`, Mankenberg EB 1.12) & Sicherheitsventil (`PSV-201`, LESER Typ 441, $p_{\text{set}} = 10{,}0\text{ bar(ü)}$):** Abscheidung von Mikrogasblasen und gefahrlose Ableitung über Dach-/Ausblaseleitung (`L-203-DN50-PN40`) in die sichere Atmosphäre oberhalb des Skids.
4. **Liefergrenze (Battery Limit):** Gegenflansche **EN 1092-1 DN 100 PN 40 Form B1** (`BL-WW-VL` und `BL-WW-RL`) am äußeren Skidrand ($Y = +2{,}400\text{ m}$) unmittelbar *nach* den W-SAV-Armaturen.

---

## 4. Schall- (IEC 60534-8-3) & Explosionsschutz (ATEX 2014/34/EU / DVGW G 442)

- **Schallschutz:** Nach IEC 60534-8-3 ergibt sich im maßgebenden Vollastfall (Fall A: 15 kg/s, 60 → 30 bar(ü), $M_{vc} = 1{,}0$) bei Standardgarnitur ein Schalldruckpegel von $109{,}7\text{ dB(A)}$ in 1 m Abstand. Durch den Einsatz der schallreduzierenden Garnitur im HON 512 ($-16\text{ dB}$) sinkt der Pegel auf $93{,}7\text{ dB(A)}$; mit einer **80 mm Schallschutzisolierung (ISO 15665 Klasse B, $-12\text{ dB}$)** ab Reglerausgang wird der Grenzwert von **85 dB(A)** mit **$81{,}7\text{ dB(A)}$** sicher unterschritten.
- **ATEX-Zonenkonzept (Außenaufstellung, natürliche Belüftung, Gasgruppe IIA / T1):**
  - **Zone 1:** $r = 1{,}0\text{ m}$ (sowie $+2{,}0\text{ m}$ vertikal nach oben) um die Mündungen der Abblase-, Entspannungs- und Entgasungsleitungen (`L-103A/B`, `L-203`) sowie am Kondensatablass (`HV-104A/B`) bei Wartung.
  - **Zone 2:** $r = 1{,}0\text{ m}$ um lösbare Flansche, Regler-/SAV-Antriebe und Filterdeckel im Freien sowie $r = 3{,}0\text{ m}$ um Ausblasemündungen (Zone 1 umgebend).
  - **Betriebsmittel:** Alle elektrischen Feldgeräte (Transmitter, Positioner, Endschalter) mindestens **II 2G Ex ia/d IIB T4 Gb**; vollständiger Potentialausgleich am Skid und Ex-Trennfunkenstrecken über die KKS-Isolierstücke `IJ-101` / `IJ-102`.
