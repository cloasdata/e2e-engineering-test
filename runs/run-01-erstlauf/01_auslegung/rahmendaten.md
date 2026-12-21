# Verfahrenstechnische Auslegung & Rahmendaten – GDRA Rinchnach (2 × 100 %)

**Projekt:** Gasdruckregelanlage (GDRA) Rinchnach, 2 × 100 % Redundanz  
**Projekt-Nr.:** `BGE-2026-GDRA-01`  
**Erstellt mit:** Python 3.14 (`thermo 0.6.1` Peng-Robinson EOS, `fluids 1.3.1`), Rechennachweis siehe [calc_gdra.py](file:///c:/projects/AI-Engineering-Test/01_auslegung/calc_gdra.py) und [calc_results.json](file:///c:/projects/AI-Engineering-Test/01_auslegung/calc_results.json).

---

## 1. Medium & Normzustand (Erdgas H nach DVGW G 260)

Für die Realgasberechnung (Peng-Robinson-Zustandsgleichung, `thermo.PRMIX`) wurde eine für Süddeutschland typische Erdgas-H-Referenzzusammensetzung gemäß DVGW G 260 angesetzt:

| Komponente | Formel | Molanteil [mol-%] |
| :--- | :---: | :---: |
| Methan | $\text{CH}_4$ | 92,0 |
| Ethan | $\text{C}_2\text{H}_6$ | 4,5 |
| Propan | $\text{C}_3\text{H}_8$ | 1,0 |
| n-Butan | $\text{n-C}_4\text{H}_{10}$ | 0,3 |
| Stickstoff | $\text{N}_2$ | 1,2 |
| Kohlenstoffdioxid | $\text{CO}_2$ | 1,0 |

**Berechnete Stoffwerte im Normzustand ($0\,^\circ\text{C}$, $1{,}01325\text{ bar(a)}$, DIN 1343):**

| Kennwert | Wert | DVGW G 260 (Erdgas H) |
| :--- | :---: | :---: |
| Molare Masse $M$ | 17,504 g/mol | — |
| Realgasfaktor $Z_n$ | 0,99661 | — |
| Normdichte $\rho_n$ | 0,7836 kg/Nm³ | — |
| Dichteverhältnis $d$ (zu Luft) | 0,6061 | 0,55 – 0,75 (konform) |
| Brennwert $H_{s,n}$ | 41,35 MJ/Nm³ (11,49 kWh/Nm³) | 8,4 – 13,1 kWh/Nm³ (konform) |
| Heizwert $H_{i,n}$ | 37,34 MJ/Nm³ (10,37 kWh/Nm³) | — |
| Oberer Wobbe-Index $W_{s,n}$ | 53,12 MJ/Nm³ (14,75 kWh/Nm³) | 13,6 – 15,7 kWh/Nm³ (konform) |

---

## 2. Betriebsfälle & Thermodynamische Ergebnisse

Alle Berechnungen berücksichtigen den Realgas-Joule-Thomson-Effekt sowie einen konservativen Vordruckverlust von $\Delta p_{\text{vor}} = 0{,}8\text{ bar}$ über Filter, Vorwärmer, SAV und HD-Verrohrung.

| Parameter | Einheit | Fall A (Max. Heizleistung) | Fall B (Max. Volumenstrom) | Fall C (Teillast) | Fall N (Nominal) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Eingangsdruck $p_1$ | bar(ü) | 60,0 | 40,0 | 60,0 | 50,0 |
| Eingangstemperatur $T_1$ | °C | 0,0 | 15,0 | 15,0 | 8,0 |
| Massenstrom $\dot{m}$ | kg/s | 15,0 | 15,0 | 5,0 | 10,0 |
| Normvolumenstrom $\dot{V}_n$ | Nm³/h | 68.914 | 68.914 | 22.971 | 45.943 |
| Ausgangsdruck $p_2$ | bar(ü) | 30,0 | 30,0 | 30,0 | 30,0 |
| Betriebsdichte $\rho_1$ / $\rho_2$ | kg/m³ | 58,13 / 25,95 | 33,67 / 25,39 | 52,89 / 25,95 | 44,77 / 25,95 |
| Realgasfaktor $Z_1$ / $Z_2$ | — | 0,8397 / 0,9264 | 0,9175 / 0,9320 | 0,8730 / 0,9264 | 0,8784 / 0,9264 |
| Joule-Thomson-Koeff. $\mu_{\text{JT},1}$ | K/bar | 0,543 | 0,531 | 0,489 | 0,538 |
| $T_2$ **ohne** Vorwärmung | °C | **−18,67** | +9,49 | **−1,57** | **−3,65** |
| Erf. Vorwärmtemp. $T_{1,\text{pre}}$ | °C | **20,47** | 15,00 (kein Bedarf) | 20,47 | 15,56 |
| Ziel-Ausgangstemp. $T_2$ | °C | 5,00 | 9,49 (≥ 5,0) | 5,00 | 5,00 |
| **Netto-Wärmebedarf $\dot{Q}_{\text{net}}$** | **kW** | **836,3** | **0,0** | **76,9** | **202,5** |
| Strömungszustand im Regler | — | unterkritisch | unterkritisch | unterkritisch | unterkritisch |
| Erf. Regler-Kennwert $K_{G,\text{erf}}$ | Nm³/(h·bar) | 2.307 | **4.072** | **769** | 1.881 |

**Kernaussage Thermodynamik:** Ohne Gasvorwärmung würde die Temperatur am Reglerausgang im Winterbetrieb (Fall A) infolge des Joule-Thomson-Effekts auf **−18,67 °C** absinken (akute Hydratbildungs-, Vereisungs- und Bodenfrostgefahr). Zur sicheren Einhaltung von $T_2 \ge 5\,^\circ\text{C}$ ist je Schiene eine Vorwärmung auf $20{,}5\,^\circ\text{C}$ mit einer Netto-Heizleistung von **836,3 kW** erforderlich.

---

## 3. Rohrleitungsauslegung (DIN EN 13480-3 & DVGW G 491)

- **Rohrwerkstoff:** **P355NL1** nach DIN EN 10216-3 (nahtloses kaltzähes Feinkornbaustahlrohr, zertifiziert bis −40 °C → abdeckend für Außenklima Rinchnach −20 °C sowie Joule-Thomson-Störfall).
- **Berechnungsspannung (EN 13480-3 Abschn. 5.2):** $f = \min(R_{p0,2}/1{,}5;\; R_m/2{,}4) = \min(355/1{,}5;\; 490/2{,}4) = \mathbf{204{,}17\text{ MPa}}$, Schweißnahtfaktor $z = 1{,}0$ (100 % ZfP), Korrosionszuschlag $c_0 = 1{,}0\text{ mm}$, Minustoleranz $c_1 = 12{,}5\,\%$.

| Abschnitt | Nennweite & Abmessung | Druckstufe / PS | $e_{\text{calc}}$ [mm] | $e_{\text{erf}}$ (inkl. $c_0, c_1$) | Gewählt $t$ [mm] | $v_{\max}$ (Fall B) [m/s] | Prüfung |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **HD-Seite** (Eingang, Sammler `H-101`, Schienen vor Regler) | **DN 200** (219,1 × 8,0 mm) | PN 100 / Class 600 ($PS = 70\text{ bar}$) | 3,69 | 5,36 | **8,0** | **13,75** | OK ($\le 20\text{ m/s}$) |
| **MD-Seite** (Schienen nach Regler, Sammler `H-102`, Ausgang) | **DN 250** (273,0 × 6,3 mm) | PN 40 / Class 300 ($PS = 40\text{ bar}$) | 2,65 | 4,17 | **6,3** | **11,09** | OK ($\le 20\text{ m/s}$) |
| **HD-Entspannungsleitung** (Vent) | **DN 50** (60,3 × 3,6 mm) | PN 100 / Class 600 ($PS = 70\text{ bar}$) | 1,02 | 2,30 | **3,6** | — | OK |
| **SBV-Abblaseleitung** | **DN 80** (88,9 × 4,0 mm) | PN 40 / Class 300 ($PS = 40\text{ bar}$) | 0,86 | 2,13 | **4,0** | — | OK |

### Druckverlustbilanz einer aktiven Schiene (Fall B, max. Volumenstrom)

| Komponente / Abschnitt | $\Delta p$ [bar] | Bemerkung |
| :--- | :---: | :--- |
| HD-Rohrleitung (18 m, 4 Bögen $R=1{,}5D$, 2 T-Stücke, 2 Kugelhähne) | 0,106 | Darcy-Weisbach (`fluids`, $Re = 4{,}59 \times 10^6$, $f_D = 0{,}0141$) |
| Patronenfilter `F-101A/B` (sauber / verschmutzt Alarm) | 0,050 / 0,500 | Differenzdrucküberwachung `PDI-101A/B` |
| Gasvorwärmer `E-101A/B` (Gasseite) | 0,350 | Rohrbündel-Auslegungsdruckverlust |
| Sicherheitsabsperrventil `SSV-101A/B` (axial) | 0,080 | Geringer axialer Durchflusswiderstand |
| **Summe vor Druckregler (sauber / verschmutzt)** | **0,586 / 1,036** | Durch $\Delta p_{\text{vor}} = 0{,}8\text{ bar}$ im Regelbetrieb abgedeckt |
| MD-Rohrleitung & Armaturen (14 m DN 250) | 0,043 | Vernachlässigbar |

---

## 4. Rahmendaten je Funktionsgruppe & Gerät (Single Source of Truth)

### 4.1 Eingangs- & Ausgangsanbindung (Unterirdisch / KKS)
- **Tags:** `IJ-101` (Eingang), `IJ-102` (Ausgang), `XV-101`, `XV-104`, Sammler `H-101` / `H-102`
- **Ausführung:** Unterirdische Pipeline-Anbindung (Rohrachse $Z = -1{,}200\text{ mm}$ unter OKF) mit 90°-Erdübergang auf **Centerline $Z = +800\text{ mm}$ über OKF**. Monoblock-Isolierstücke zur galvanischen Trennung des kathodischen Korrosionsschutzes (KKS) zwischen Erdleitung und oberirdischer Anlage.
- **Hauptabmessungen:** `IJ-101` DN 200 PN 100 ($L = 800\text{ mm}$), `IJ-102` DN 250 PN 40 ($L = 800\text{ mm}$); Hauptabsperrkugelhähne `XV-101` DN 200 Class 600 ($L = 660\text{ mm}$), `XV-104` DN 250 Class 300 ($L = 568\text{ mm}$).

### 4.2 Funktionsgruppe 1: Filtrierung (`F-101A`, `F-101B`)
- **Konzept:** 2 × 100 % einfache vertikale Patronenfilter (Inline-Stutzen auf Centerline 800 mm) mit Schnellverschlussdeckel nach oben zum Patronenwechsel.
- **Auslegungsdaten:** DN 200, ASME Class 600 / PN 100 ($PS = 70\text{ bar}$, $TS = -20\text{ bis }+60\,^\circ\text{C}$), $\dot{V}_{n,\max} = 68.914\text{ Nm}^3/\text{h}$, Filterfeinheit $5\,\mu\text{m}$ (Abscheidegrad $\ge 98\,\%$), $\Delta p_{\text{sauber}} \le 50\text{ mbar}$, $\Delta p_{\text{Alarm}} = 500\text{ mbar}$.
- **Nebenanschlüsse:** Differenzdruckmanometer `PDI-101A/B` (WIKA 732.14, PN 100), Kondensatablass DN 50 (`XV-105A/B`), Entspannung DN 50.
- **Hauptabmessungen:** Flansch-zu-Flansch $L = 1{,}100\text{ mm}$, Behälter-Ø $508\text{ mm}$, Gesamthöhe ca. $1{,}850\text{ mm}$ ab OKF.

### 4.3 Funktionsgruppe 2: Vorwärmung (`E-101A`, `E-101B`)
- **Konzeptwahl:** **Indirekter Gasvorwärmer (Rohrbündel-Wärmetauscher im Wasser-Glykol-Heizkreis, Gasbrenner-befeuert / geschlossenes Wasserbad- bzw. Kompakt-Heizmodul)** je Schiene (2 × 100 %).
  - *Begründung:* Am Standort Rinchnach ist Erdgas direkt verfügbar (Eigenbedarf ca. $95\text{ Nm}^3/\text{h}$ bei Volllast $\approx 0{,}14\,\%$ des Durchsatzes), während ein 1-MW-Elektroanschluss im Außenbereich unverhältnismäßig hohe Netzanschlusskosten verursachen würde. Der indirekte Wasser-Glykol-Kreislauf (80/60 °C, Frostschutz bis −30 °C) trennt Flamme und Hochdruckgas sicher (DVGW G 491) und bietet hohe thermische Trägheit gegen Lastsprünge.
- **Auslegungsdaten:** $\dot{Q}_{\text{net}} = 836{,}3\text{ kW}$, Auslegungsleistung inkl. 15 % Reserve **$\dot{Q}_{\text{Ausl}} = 1{,}000\text{ kW}$** je Schiene; Gasseite DN 200, Class 600 / PN 100 ($PS = 70\text{ bar}$, $T_{\text{ein,min}} = 0\,^\circ\text{C}$, $T_{\text{aus,max}} = 20{,}5\,^\circ\text{C}$, Auslegung $TS = -20\text{ bis }+90\,^\circ\text{C}$); überschlägige Wärmetauscherfläche $A \approx 48{,}4\text{ m}^2$ ($\text{LMTD} = 59{,}0\text{ K}$, $U \approx 350\text{ W/(m}^2\cdot\text{K)}$).
- **Hauptabmessungen:** Rohrbündel-Wärmetauscher-Mantel Ø $750\text{ mm} \times L = 2{,}600\text{ mm}$ (Prozessachse `Z = 800 mm`), aufgesetztes/integriertes Wasser-Glykol-Ausdehnungsgefäß & Heizmodul; kompakte Außenaufstellung mit 80 mm Mineralwolle-Isolierung und Alu-Blechmantel.

### 4.4 Funktionsgruppe 3: Druckreduzierung & Absicherung (`SSV-101A/B`, `PCV-101A/B`, `PSV-101A/B`)
- **Sicherheitskonzept nach DVGW G 491 / DIN EN 12186:**
  - **Sicherheitsabsperrventil SAV (`SSV-101A/B`):** Axial-SAV DN 200 Class 600 (Honeywell RMG HON 711, $L = 600\text{ mm}$), Ansprechzeit $t_a \le 0{,}5\text{ s}$, oberer Ansprechdruck $p_{dso} = \mathbf{35{,}0\text{ bar(ü)}}$ ($< 0{,}9 \cdot PS_2$), unterer Ansprechdruck $p_{dsu} = \mathbf{22{,}0\text{ bar(ü)}}$.
  - **Gasdruckregelgerät (`PCV-101A/B`):** Pilotgesteuerter Axial-Druckregler DN 150 Class 600 (Honeywell RMG HON 512 mit reduzierter Ventilgarnitur $K_G = 10{,}000\text{ Nm}^3/(\text{h}\cdot\text{bar})$, $L = 500\text{ mm}$), Sollwert $p_2 = \mathbf{30{,}0\text{ bar(ü)}}$, Auslastung $7{,}7\,\%\text{–}40{,}7\,\%$, Stellverhältnis $5{,}3:1$. Einlaufseitig konzentrische Reduzierung DN 200→150 ($L = 200\text{ mm}$), auslaufseitig geräuscharmer Diffusor DN 150→250 ($L = 300\text{ mm}$).
  - **Sicherheitsabblaseventil SBV (`PSV-101A/B`):** Leckgas-SBV DN 50/80 PN 40 (LESER 441 / RMG 835), Ansprechdruck $p_{\text{set}} = \mathbf{33{,}0\text{ bar(ü)}}$, Abblaseleistung $\ge 1{,}400\text{ Nm}^3/\text{h}$ ($\approx 2\,\%$ von $\dot{V}_{n,\max}$), Ausblaseleitung DN 80 sicher über Dach-/Kopfhöhe ($Z = +3{,}200\text{ mm}$) mit Regenkappe geführt.

---

## 5. Einheitliches Tagging- & Aufstellungskonzept

| Präfix | Bedeutung | Vergebene Tags |
| :--- | :--- | :--- |
| `F-` | Filter | `F-101A`, `F-101B` |
| `E-` | Wärmetauscher / Gasvorwärmer | `E-101A`, `E-101B` |
| `H-` | Sammler / Verteiler | `H-101` (Eingang DN 200), `H-102` (Ausgang DN 250) |
| `IJ-` | Monoblock-Isolierstück (KKS) | `IJ-101` (DN 200), `IJ-102` (DN 250) |
| `PCV-` | Gasdruckregelgerät | `PCV-101A`, `PCV-101B` |
| `SSV-` | Sicherheitsabsperrventil (SAV) | `SSV-101A`, `SSV-101B` |
| `PSV-` | Sicherheitsabblaseventil (SBV) | `PSV-101A`, `PSV-101B` |
| `XV-` | Absperr-/Entspannungs-/Ablasskugelhahn | `XV-101`, `XV-102A/B`, `XV-103A/B`, `XV-104`, `XV-105A/B`, `XV-106A/B`, `XV-107A/B` |
| `PT-` / `PI-` / `PDI-` | Druckmessung (Transmitter / Manometer / $\Delta p$) | `PT-101`, `PI-101`, `PDI-101A/B`, `PI-102A/B`, `PT-102`, `PI-103` |
| `TT-` | Temperaturmessung | `TT-101` (Eingang), `TT-102A/B` (nach Vorwärmer), `TT-103` (Ausgang) |

**Aufstellungs-Hauptmaße (Koordinatensystem 3D & 2D):**
- **Betonfundament:** $12{,}000\text{ mm}$ (Länge X, West → Ost) × $6{,}500\text{ mm}$ (Breite Y, Süd → Nord) × $400\text{ mm}$ (Dicke, OKF = `Z = 0 mm`).
- **Centerline (Rohrmittenhöhe):** `Z = +800 mm` über OKF.
- **Schienenachsen:** Schiene A (Betrieb) bei `Y = 1,850 mm`, Schiene B (Reserve) bei `Y = 4,650 mm` (Achsabstand $2{,}800\text{ mm}$ für freien Zugang & Wartung); Hauptein-/ausgang zentrisch bei `Y = 3,250 mm`.

---

## 6. Annahmenregister

| Nr. | Thema | Getroffene Annahme | Begründung / Regelwerk |
| :-: | :--- | :--- | :--- |
| A-01 | Druckbezug | Alle Druckangaben in `bar(ü)` (Überdruck bezogen auf $1{,}01325\text{ bar(a)}$) | Standard in DVGW G 491 / deutscher Gaswirtschaft |
| A-02 | Erdgas-H-Zusammensetzung | 92,0 % $\text{CH}_4$, 4,5 % $\text{C}_2\text{H}_6$, 1,0 % $\text{C}_3\text{H}_8$, 0,3 % $\text{C}_4\text{H}_{10}$, 1,2 % $\text{N}_2$, 1,0 % $\text{CO}_2$ | Repräsentatives H-Gas nach DVGW G 260 ($W_s = 14{,}75\text{ kWh/Nm}^3$) |
| A-03 | Druckstufen | HD-Seite: $PS = 70\text{ bar}$ (PN 100 / Class 600); MD-Seite: $PS = 40\text{ bar}$ (PN 40 / Class 300) | PN 63 zu knapp bei 60 bar Betriebsdruck; Class 600 / Class 300 praxisübliche Abstufung |
| A-04 | Standortklima Rinchnach | Höhe ~565 m ü. NN, Bemessungstemperatur außen $-20\,^\circ\text{C}$, Schneelastzone 3 (Bayerischer Wald) | Werkstoff P355NL1 (−40 °C), Glykol-Frostschutz bis −30 °C, robuste Isolierung & Wetterschutz |
| A-05 | Vorwärmer-Energiequelle | Indirekter Wasser-Glykol-Vorwärmer (gasbefeuert über Eigenbedarf) | Wirtschaftlich & autark bei 1 MW Heizleistung im Außenbereich |
| A-06 | Gasmengenmessung | Keine eichfähige Gasmengenmessung (DVGW G 492) im Lieferumfang | Gemäß Spezifikation (Fokus auf Filtrierung, Vorwärmung, Druckreduzierung) |
| A-07 | Sicherheitskonzept | Je Schiene 1× SAV (`SSV`) + 1× Arbeitsregler (`PCV`) + 1× Leckgas-SBV (`PSV`); 2×100 % Redundanz | Erfüllt DVGW G 491 / DIN EN 12186 für Eingangsdrücke > 16 bar |
| A-08 | Überdachung / Einhausung | Offene Außenaufstellung auf flachem Betonfundament ohne Vollgebäude (Schutzbleche/Regenkappen an Instrumenten & Ausblaseleitungen) | Vorgabe „Außenaufstellung auf flachen Fundament“; natürliche Durchlüftung reduziert ATEX-Zonen |
| A-09 | Beispielfirma | *Bavaria Gas Engineering GmbH*, Regensburg | Vorgabe für normgerechtes Schriftfeld (DIN EN ISO 7200) |
