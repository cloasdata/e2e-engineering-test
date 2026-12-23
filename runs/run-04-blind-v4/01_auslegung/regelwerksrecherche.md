# Regelwerksrecherche & Genehmigungsrahmen – GDRA Rinchnach

| Projekt | Gasdruckregelanlage (GDRA) Rinchnach in Skidbauweise |
| :--- | :--- |
| **Dokumenten-Nr.** | `GDRA-RIN-01-REG-001` |
| **Projektphase** | Basic Engineering (Anfrage- und Angebotsgrundlage) |
| **Revision / Datum** | Rev. 0 / 23.12.2026 |
| **Standort** | Rinchnach (94269, Lkr. Regen, Bayerischer Wald, Bayern; ca. 565 m ü. NN) |

---

## 1. Übersicht der maßgeblichen Regelwerke & Ausgabestände

Die nachstehende Tabelle fasst die zum Zeitpunkt der Basic-Engineering-Planung (Stand: 2026) maßgeblichen EU-Richtlinien, europäischen Normen (DIN EN / ISO) sowie deutschen DVGW-Regelwerke mit Ausgabestand, Kerninhalten und konkreter Auslegungsrelevanz für die GDRA Rinchnach zusammen.

| Regelwerk / Norm | Aktueller Ausgabestand | Titel / Gegenstand | Konkrete Auslegungsrelevanz für GDRA Rinchnach |
| :--- | :--- | :--- | :--- |
| **DVGW G 491** | **2022-07** *(ersetzt 2020-04)* | Gas-Druckregelanlagen für Eingangsdrücke bis einschließlich 100 bar – Planung, Fertigung, Errichtung, Prüfung, Inbetriebnahme, Betrieb | Nationales Hauptregelwerk: 2×100 %-Redundanz, 2 unabhängige Sicherheitseinrichtungen bei $MOP_u > 16\text{ bar}$ (Monitor + SAV + SBV), Strömungsgeschwindigkeiten ($v \le 20\text{ m/s}$), Absperrung/Entspannung/Inertisierung, KKS-Isolierstücke, Werkstoffzähigkeit bei $-20\,^\circ\text{C}$, Ex-Zonen-Abgrenzung. |
| **DVGW G 495** | **2015-11** *(Neufassung als Entwurf in Bearbeitung)* | Gasanlagen – Instandhaltung von Gas-Druckregelanlagen und -messanlagen | Wartungszugänglichkeit im Skid (Filterpatronenwechsel, Funktionsprüfung SAV/SBV/Monitor/W-SAV, Prüf- und Entspannungsanschlüsse, Revisionsabstände, Kalibrierbarkeit der Instrumentierung). |
| **DVGW G 260** | **2021-09** *(+ Beiblatt 1: 2025-08)* | Gasbeschaffenheit | Definition Erdgas H (2. Gasfamilie): Wobbeindex $W_{s,n} = 13{,}6\text{–}15{,}4\text{ kWh/Nm}^3$, relative Dichte $d = 0{,}55\text{–}0{,}75$, Wassertaupunkt, Kondensatfreiheit; Basis der dokumentierten Referenzzusammensetzung. |
| **DVGW G 498** | **2022-01** | Druckbehälter in Rohrleitungen und Anlagen zur leitungsgebundenen Versorgung der Allgemeinheit mit Gas und Wasserstoff | Auslegung, Prüfung, Ausrüstung und Schnellverschluss-Sicherheit für Patronenfilter (`F-101`/`F-201`) und Rohrbündel-Gasvorwärmer (`W-101`/`W-201`) ergänzend zur DGRL/AD 2000. |
| **DVGW G 499** | **2026-02** *(vollständig neu überarbeitet)* | Erdgas-Vorwärmung in Gasanlagen – Planung, Fertigung, Errichtung, Prüfung, Inbetriebnahme und Betrieb | Indirekte Warmwasser-Vorwärmung (90/70 °C), **Absicherung gegen Gasübertritt bei Rohrbündelschaden** mittels **Wasser-Sicherheitsabsperrventil (W-SAV)** in Vor- und Rücklauf, volle Gasdruckfestigkeit ($PN\,100$) des Vorwärmer-Mantels bis zum W-SAV, Entgasung/Entlüftung, wasserseitiges Sicherheitsventil (WW-SBV) und Frostschutzkonzept. |
| **DVGW G 442** | **2015-11** | Ausblaseleitungen an Anlagen der öffentlichen Gasversorgung | Bemessung der Ausblasekamine (`TI-05`), Ausblasehöhe ($Z \ge +3{,}80\text{ m}$ ü. OKF), Regenhaube/Vogelschutz, Ex-Zonen-Geometrie um Ausblaseöffnungen (SBV & Entspannung). |
| **DIN EN 12186** | **2026-02** *(EN 12186:2025, ersetzt 2014-12)* | Gasinfrastruktur – Gas-Druckregelanlagen für Transport und Verteilung – Funktionale Anforderungen | Europäische Funktionsnorm für Druckstaffelung ($MOP_u$, $MOP_d$, $MIP_d \le 1{,}10 \cdot MOP_d$, $STP$), Zuverlässigkeit der Sicherheitskette, Emissionsminimierung (Methanemissionen bei Entspannung/SBV begrenzen). |
| **DIN EN 334** | **2019-10** | Gas-Druckregelgeräte für Eingangsdrücke bis 100 bar | Definition von $K_G$-Wert, Genauigkeitsklasse ($AC\,1 / AC\,2{,}5$), Schließdruckklasse ($SG\,2{,}5 / SG\,5$), Bauartprüfung der Gasdruckregelgeräte (`PCV-101/201`, `PCV-101M/201M`). |
| **DIN EN 14382** | **2023-07** | Gas-Sicherheitsabsperreinrichtungen für Eingangsdrücke bis 100 bar | Auslegung, Ansprechzeit ($\le 0{,}5\text{ s}$), Genauigkeitsgruppe ($AG\,2{,}5$), Funktionsklasse A für Gas-SAV (`SDV-101/201`) sowie sinngemäß für W-SAV (`SDV-301A/B`, `SDV-401A/B`). |
| **DIN EN 13480-3** | **2024** *(EN 13480-3:2024, ersetzt 2017+A5:2022)* | Metallische industrielle Rohrleitungen – Teil 3: Konstruktion und Berechnung | Wanddickenberechnung ($e = \frac{p_c D_o}{2 f z + p_c}$, Zuschläge $c_0$, $c_1$), Werkstoff-Berechnungsspannung $f$ (P355NL1 / P265GH), Nachweis gegen Sprödbruch bei $-20\,^\circ\text{C}$ (EN 13480-2 Anh. B). |
| **DIN EN 1092-1** | **2018-12** | Flansche und ihre Verbindungen – Runde Flansche für Rohre, Armaturen, Formstücke und Zubehörteile, nach PN bezeichnet – Teil 1: Stahlflansche | Druck-Temperatur-Zuordnung (Anhang G): Nachweis, dass **PN 63** bei $T_S = 100\,^\circ\text{C}$ in P250GH auf $58{,}5\text{ bar} < 60\text{ bar}$ abgemindert wird → zwingende Wahl von **PN 100** (HD) und **PN 40** (ND). |
| **DGRL / PED 2014/68/EU** | **2014/68/EU** *(14. ProdSV)* | Druckgeräterichtlinie (Pressure Equipment Directive) | Einstufung nach Fluidgruppe 1 (Erdgas, gefährlich/entzündbar): HD-Rohrleitung DN 200 × PS 63 bar ($PS \cdot DN = 12.600 > 3.500$) → **Kategorie III**; Druckbehälter (Filter, Vorwärmer) $PS \cdot V > 1.000\text{ bar}\cdot\text{L}$ → **Kategorie IV**; Baugruppen-Konformitätsbewertung (CE-Kennzeichnung durch Skid-Lieferant, Modul G oder B+D/F). |
| **ATEX 2014/34/EU** | **2014/34/EU** *(11. ProdSV)* + **BetrSichV / TRGS 720–722** | Geräte und Schutzsysteme in explosionsgefährdeten Bereichen & Betriebssicherheitsverordnung | Gasgruppe **IIA** (Methan/Erdgas), Temperaturklasse **T1** (Zündtemperatur Methan $\approx 595\,^\circ\text{C}$; Geräte mind. **II 2G Ex ia/db IIA T3** oder **IIB T4** für Marktstandard), Zonenfestlegung (Zone 2 um Flansche/Armaturen, Zone 1 an Ausblaseöffnungen/Kondensatablass), Blitzschutz & Potentialausgleich (TRBS 2153). |
| **DIN EN 60534-8-3** *(IEC 60534-8-3)* | **2011-10** *(Ber. 1: 2013-01; IEC 2010)* | Stellventile für die Prozessregelung – Teil 8-3: Geräuschbetrachtungen – Berechnungsverfahren zur Vorhersage der aerodynamischen Geräusche | Schallleistungs- und Schalldruckpegelberechnung der Druckreduzierung, Nachweis der erforderlichen Schallschutzmaßnahmen (Low-Noise-Regler + Inline-Schalldämpfer + Akustikdämmung) gegen ArbStättV (80 dB(A)) und **TA Lärm**. |
| **DIN EN 1991-1-3/NA & 1991-1-4/NA** | **2019-04 / 2010-12** | Eurocode 1: Einwirkungen auf Tragwerke – Schneelasten & Windlasten (Nationaler Anhang Deutschland) | Standort Rinchnach (94269, 565 m ü. NN): **Schneelastzone 3** ($s_k = 2{,}81\text{ kN/m}^2$ am Boden), **Windlastzone 1** ($q_p = 0{,}65\text{ kN/m}^2$), Frosttiefe $1{,}20\text{ m}$. |
| **DIN EN ISO 10628-2** | **2013-04** *(ISO 10628-2:2012)* | Schemata für die chemische und petrochemische Industrie – Teil 2: Graphische Symbole | Normgerechte Symbole für das R&I-Fließbild (`02_fliessbild/ri_fliessbild.dwg/.pdf`). |
| **DIN EN ISO 6412-2** | **2018-06** *(ISO 6412-2:2017)* | Technische Produktdokumentation – Vereinfachte Darstellung von Rohrleitungen – Teil 2: Isometrische Darstellung | Normgerechte Rohrisometrie Strang Schiene A (`06_isometrie/isometrie_strang_a.dwg/.pdf`). |
| **DIN EN ISO 5457** | **2017-10** | Formate und Gestaltung von Zeichnungsvordrucken | Zeichnungsrahmen, Faltmarken, Koordinatennetz (A1/A3 Querformat) aller 2D-CAD-Zeichnungen. |
| **DIN EN ISO 7200** | **2004-05** | Datenfelder in Schriftfeldern und Dokumentenstammdaten | Einheitliche Schriftfelder in R&I-Fließbild, 2D-Aufstellungsplan und Rohrisometrie. |

---

## 2. Sicherheitskette & Druckstaffelung (DVGW G 491 / DIN EN 12186)

### 2.1 Erfordernis zweier unabhängiger Sicherheitseinrichtungen
Bei einem eingangsseitigen maximal zulässigen Betriebsdruck von $MOP_u = 60\text{ bar(ü)}$ und einem geregelten Ausgangsdruck von $p_d = 30\text{ bar(ü)}$ überschreiten sowohl $MOP_u > 16\text{ bar}$ als auch $MOP_u > MIP_d$ die Schwellenwerte der **DIN EN 12186:2026-02** und **DVGW G 491:2022-07**. Daraus folgt zwingend der Einsatz von **zwei unabhängigen, voll wirksamen Sicherheitseinrichtungen je Schiene** (zuzüglich eines Sicherheitsabblaseventils gegen Schleichgas):

1. **1. Sicherheitseinrichtung – Monitor-Regler (`PCV-101M` / `PCV-201M`):** Aktiv in Reihe vorgeschaltet, im Normalbetrieb voll geöffnet. Übernimmt bei Versagen des Arbeitsreglers (`PCV-101`/`201`) sofort und unterbrechungsfrei die Druckregelung auf $31{,}5\text{ bar(ü)}$ (maximaler Schließdruck bei $SG\,5$: $33{,}08\text{ bar(ü)}$).
2. **2. Sicherheitseinrichtung – Sicherheitsabsperrventil SAV (`SDV-101` / `SDV-201`):** Direkt wirkendes, hilfsenergiefreies SAV (DIN EN 14382, Funktionsklasse A, Genauigkeitsgruppe $AG\,2{,}5$) stromaufwärts des Monitors. Sperrt die betroffene Schiene bei Überschreitung von $p_{do} = 34{,}0\text{ bar(ü)}$ innerhalb $\le 0{,}3\text{ s}$ gasdicht ab und verriegelt mechanisch (manuelle Entriegelung nach Störungsbeseitigung). Die Reserveschiene B übernimmt nahtlos (Hot Standby bei $29{,}2\text{ bar(ü)}$).
3. **Ergänzende Einrichtung – Sicherheitsabblaseventil SBV (`PSV-101` / `PSV-201`):** Kleines federbelastetes Sicherheitsventil (DN 25/50) nach dem Arbeitsregler mit Ansprechdruck $p_{so} = 32{,}5\text{ bar(ü)}$. Bläst geringfügige Leckagemengen (Schleichgas bei Nullabnahme) oder thermische Ausdehnung kontrolliert über den Ausblasekamin (`TI-05`, $Z = +3{,}80\text{ m}$) ab und verhindert unnötige SAV-Fehlauslösungen.

### 2.2 Verbindliche Druckstaffelung (Ausgangsseite & Eingangsseite)

| Druckstufe / Gerät | Kennwert / Sollwert | Max. Toleranz / Grenzwert | Regelwerksbezug / Begründung |
| :--- | :---: | :---: | :--- |
| **Eingangsdruck Betrieb ($p_1$)** | 40,0 – 60,0 bar(ü) | $MOP_u = 60{,}0\text{ bar(ü)}$ | Vorgabe `spec.md` |
| **Auslegungsdruck HD ($DP_u / PS_u$)** | **63,0 bar(ü)** | Flansche **PN 100** ($92{,}8\text{ bar}$ @ $100\,^\circ\text{C}$) | DIN EN 1092-1 (PN 63 bei $100\,^\circ\text{C}$ nur $58{,}5\text{ bar}$ → unzulässig!) |
| **Festigkeitsprüfdruck HD ($STP_u$)** | **90,0 bar(ü)** | $1{,}43 \times DP_u = 90{,}1\text{ bar}$ | DGRL 2014/68/EU / DVGW G 491 |
| **Ausgangsdruck Reserveschiene B ($p_{d,B}$)** | **29,2 bar(ü)** | AC 1 ($\pm 0{,}3\text{ bar}$) | Automatische Hot-Standby-Übernahme bei Ausfall Schiene A |
| **Ausgangsdruck Betriebsschiene A ($p_{d,A}$)** | **30,0 bar(ü)** | AC 1 / SG 2,5 → Schließdruck $\le 30{,}75\text{ bar(ü)}$ | Vorgabe `spec.md` (konstanter geregelter Ausgangsdruck) |
| **Monitor-Regler (`PCV-101M/201M`)** | **31,5 bar(ü)** | AC 2,5 / SG 5 → Schließdruck $\le 33{,}08\text{ bar(ü)}$ | 1. Sicherheitseinrichtung nach DVGW G 491 |
| **Sicherheitsabblaseventil SBV (`PSV-101/201`)** | **32,5 bar(ü)** | Schleichgas-/Thermikentlastung | Liegt zwischen Betrieb/Monitor und SAV-Ansprechdruck |
| **SAV Obergrenze OPSO (`SDV-101/201`)** | **34,0 bar(ü)** | AG 2,5 → max. Auslösung **$34{,}85\text{ bar(ü)}$** | 2. Sicherheitseinrichtung; sicher $< MIP_d$ |
| **Max. Störungsdruck Ausgang ($MIP_d$)** | **35,2 bar(ü)** *(bei $MOP_d = 32$)*<br>**39,6 bar(ü)** *(bei $MOP_d = 36$)* | $MIP_d \le 1{,}10 \cdot MOP_d$ | DIN EN 12186:2026-02; SAV-Grenze $34{,}85\text{ bar}$ erfüllt beide Netzklassen! |
| **Auslegungsdruck ND ($DP_d / PS_d$)** | **40,0 bar(ü)** | Flansche **PN 40** ($38{,}0\text{ bar}$ @ $80\,^\circ\text{C}$) | Einheitliche ND-Rohrklasse `G40-CS` ab Spec Break nach Regler |
| **Festigkeitsprüfdruck ND ($STP_d$)** | **57,2 bar(ü)** | $1{,}43 \times DP_d$ | DGRL 2014/68/EU / DVGW G 491 |

> **Hinweis zu Unterdruckabschaltung (UPSO):** Auf eine aktive SAV-Unterdruckauslösung (UPSO) wird im Standardbetrieb verzichtet bzw. eine Überwachung erfolgt über die Drucktransmitter `PT-102`/`PT-202` in der Leittechnik, damit bei Umschaltung zwischen Betriebs- und Reserveschiene keine kaskadierende Fehlauslösung beider Schienen auftritt (Standardpraxis bei 2×100 %-GDRA nach DVGW G 491).

---

## 3. Wasserseitige Druckabsicherung (W-SAV) nach DVGW G 499:2026-02

Bei einem Rohrbündelschaden im Gasvorwärmer (`W-101`/`W-201`) könnte Erdgas mit bis zu $60\text{ bar(ü)}$ in den externen Warmwasserkreislauf ($p_{\text{op}} \approx 3{,}5\text{ bar(ü)}$, PN 16) übertreten. Gemäß **DVGW G 499:2026-02** wird das folgende mehrstufige Schutzkonzept umgesetzt:

1. **Volle Gasdruckfestigkeit des Vorwärmers:** Sowohl die gasführende Rohrseite als auch die wasserführende Mantelseite der Vorwärmer `W-101`/`W-201` sowie die unmittelbar anschließenden Warmwasser-Rohrleitungen bis zum W-SAV (Rohrklasse `W100-CS`) sind für den vollen Gas-Auslegungsdruck **$DP = 63\text{ bar(ü)}$ (PN 100)** ausgelegt.
2. **Schienenweise Wasser-Sicherheitsabsperrventile (W-SAV):** In **Vorlauf und Rücklauf** jedes Vorwärmers wird je ein direkt wirkendes, hilfsenergiefreies Wasser-Sicherheitsabsperrventil (**Honeywell RMG HON 790**, DN 80, Zwischenflansch PN 100/PN 16, $PS = 160\text{ bar}$, SIL-zertifiziert) installiert (`SDV-301A/B` für Schiene A; `SDV-401A/B` für Schiene B).
   - **Ansprechdruck W-SAV:** $p_{\text{W-SAV}} = 6{,}0\text{ bar(ü)}$ (Feder F3: 3,5–16 bar; sicher oberhalb des normalen Heizkreisdrucks von 3,5 bar(ü) und weit unterhalb PN 16).
   - **Verfügbarkeitsvorteil:** Durch die schienenweise Anordnung sperrt im Leckagefall nur der betroffene Vorwärmer ab; die Reserveschiene bleibt uneingeschränkt heiz- und betriebsbereit (echte 2×100 %-Verfügbarkeit).
   - **Meldung:** Induktive Endlagenschalter („ZU“, Ex ia NAMUR) melden eine Auslösung unverzüglich an die Leittechnik (`ZSC-301A/B`, `ZSC-401A/B`) und schließen optional über Magnetventil die gasseitige Schiene.
3. **Entgasung, Drucküberwachung & Wasserseitiges Sicherheitsventil (WW-SBV):** Zwischen Vorwärmermantel und W-SAV (innerhalb des PN 100-Bereichs) sitzen ein lokaler Drucktransmitter (`PT-301`/`PT-401`), ein Entgasungs-/Entlüftungstopf (`D-301`/`D-401`) mit automatischer Gasdetektion/Handentlüftung sowie ein federbelastetes Sicherheitsventil (`PSV-301`/`PSV-401`, Ansprechdruck $8{,}0\text{ bar(ü)}$), das im Havariefall nach Schließen der W-SAV eventuell nachströmendes Gas sicher über die Abblaseleitung ins Freie abführt.
4. **Liefergrenze (Battery Limit):** Die Liefergrenze des Skids liegt am **Gegenflansch nach der wasserseitigen Druckabsicherung** (`TI-03` Vorlauf DN 100 PN 16 und `TI-04` Rücklauf DN 100 PN 16, inkl. Gegenflansche, Dichtungen und Schraubenbolzen am südwestlichen Skid-Rand). Das Temperaturregelventil (`TCV-301`/`TCV-401`, PN 40) liegt geschützt auf der Niederdruckseite hinter dem Rücklauf-W-SAV.

---

## 4. Konzeptionelle ATEX-Zonenbetrachtung & Schallschutz

### 4.1 Explosionsschutz (ATEX 2014/34/EU, BetrSichV, TRGS 720–722, DVGW G 491 & G 442)
- **Aufstellung:** Freie Außenaufstellung (natürliche Belüftung dauerhaft wirksam, keine umschlossenen Räume/Gruben auf dem Skid).
- **Stoffdaten Erdgas H (Methan):** Explosionsgruppe **IIA**, Temperaturklasse **T1** (Zündtemperatur ca. $595\,^\circ\text{C}$, UEG 4,4 Vol.-%, OEG 16,5 Vol.-%, leichter als Luft: $d = 0{,}603$). Alle elektrischen/EMSR-Betriebsmittel auf dem Skid werden einheitlich mind. für **II 2G Ex ia/db IIB T4** (übererfüllt IIA T1) spezifiziert.
- **Zoneneinteilung (konzeptionell, final im Explosionsschutzdokument durch Betreiber zu bestätigen):**
  - **Zone 0:** Nicht vorhanden (geschlossenes unter Überdruck stehendes Gassystem).
  - **Zone 1:**
    - Unmittelbarer Ausblasebereich um die Mündungen der Abblasekamine `TI-05` ($Z = +3{,}80\text{ m}$): Radius $R = 3{,}0\text{ m}$ um Ausblasemündung und bis $5{,}0\text{ m}$ nach oben (gemäß DVGW G 442).
    - Nahbereich der manuellen Kondensatablass- und Entspannungsstellen (`TI-06`, Filter `F-101`/`F-201` bei Öffnung des Schnellverschlusses): Radius $R = 1{,}0\text{ m}$.
  - **Zone 2:**
    - Um lösbare Rohrverbindungen (Flansche), Armaturenspindeln, Reglerpiloten/Atmungsöffnungen und den gesamten gasführenden Skid-Bereich: horizontal $R = 2{,}0\text{ m}$ um gasführende Flansche/Armaturen, vertikal bis $Z = +3{,}0\text{ m}$ über OKF (bzw. Anschluss an Zone 1 der Ausblasekamine).
  - **Ex-freier Bereich:** Schaltschrank/Steuerung sowie externe Heizungsanlage liegen außerhalb der Ex-Zonen (Abstand $\ge 5\text{ m}$ vom Skid-Rand empfohlen).
- **Blitzschutz & Potentialausgleich:** Durchgängiger Potentialausgleich aller Rohrleitungen, Behälter, Flanschbrücken und des Skid-Stahlbaus an 4 Erdungsfahnen (`TI-08`); Ex-Trennfunkenstrecken über den KKS-Isolierstücken `IS-001` und `IS-002` gemäß DVGW GW 24 / AfK Nr. 5.

### 4.2 Schallschutz (IEC 60534-8-3 & TA Lärm)
- **Ausgangslage:** Im Volllast-Maximaldruckfall (Fall A: $60 \to 30\text{ bar}$, $15\text{ kg/s}$) erzeugt ein ungedämpfter Standardregler ca. **$93{,}8\text{ dB(A)}$** in 1 m Abstand (Überschreitung des oberen Auslösewerts der LärmVibrationsArbSchV von $85\text{ dB(A)}$).
- **Kombiniertes Schallschutzkonzept (im Basic Engineering vorgesehen):**
  1. Gasdruckregler mit integriertem Low-Noise-Ausgangsteil (`HON 512` DN 100/200): **$-12\text{ dB}$**
  2. Nachgeschalteter Inline-Absorptionsschalldämpfer (`S-101`/`S-201`, DN 100/200): **$-10\text{ dB}$**
  3. Akustische Rohrleitungsdämmung (50 mm Mineralwolle + Schwerfolie + 1 mm Alublech) auf der ND-Strecke bis Ausgangssammler: **$-8\text{ dB}$**
- **Ergebnis:** Mit $-30\text{ dB}$ Gesamtdämpfung sinkt der Pegel auf **$63{,}8\text{ dB(A)}$** in 1 m Abstand (kein Gehörschutzbereich), **$36{,}3\text{ dB(A)}$** in 50 m Abstand (hält TA Lärm Nachtwert für Mischgebiete $45\text{ dB(A)}$ und allgemeine Wohngebiete $40\text{ dB(A)}$ ein) und **$30{,}3\text{ dB(A)}$** in 100 m Abstand (hält selbst reines Wohngebiet Nacht $35\text{ dB(A)}$ ein).

---

## 5. Quellenverzeichnis

1. **DVGW e.V. / DIN Media (Beuth):** Arbeitsblätter DVGW G 491:2022-07, G 495:2015-11, G 260:2021-09 (+ Beiblatt 1:2025-08), G 498:2022-01, G 499:2026-02, G 442:2015-11 — `https://www.dvgw.de`, `https://www.dinmedia.de`, `https://www.wvgw.de`
2. **DIN Media / CEN:** DIN EN 12186:2026-02, DIN EN 13480-3:2024, DIN EN 1092-1:2018-12, DIN EN 334:2019-10, DIN EN 14382:2023-07, DIN EN 60534-8-3:2011-10 — `https://www.dinmedia.de`
3. **DIN ISO Zeichnungsnormen:** DIN EN ISO 10628-2:2013-04, DIN EN ISO 6412-2:2018-06, DIN EN ISO 5457:2017-10, DIN EN ISO 7200:2004-05 — `https://www.din.de`
4. **DIBt / Eurocode 1 (Schnee- & Windlasten Bayern):** DIN EN 1991-1-3/NA (Zone 3, Landkreis Regen / Gemeinde Rinchnach 94269) & DIN EN 1991-1-4/NA (Zone 1) — `https://www.dibt.de`, `https://www.schneelast.info`
5. **EU-Rechtsvorschriften:** Richtlinie 2014/68/EU (DGRL/PED) & Richtlinie 2014/34/EU (ATEX), Amtsblatt der Europäischen Union; BetrSichV & TRGS 720–722 (BAuA) — `https://www.baua.de`
