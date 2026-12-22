# Verfahrenstechnische & Mechanische Auslegung – Rahmendaten (GDRA Rinchnach)

**Projekt:** Gasdruckregelanlage (GDRA) 2×100 % in modularer Skidbauweise  
**Standort:** Rinchnach (Landkreis Regen, Bayerischer Wald, 565 m ü. NN)  
**Rechenbasis (reproduzierbar):** [`calc_thermodynamics.py`](file:///c:/projects/AI-Engineering-Test/01_auslegung/calc_thermodynamics.py), [`calc_mechanical_safety.py`](file:///c:/projects/AI-Engineering-Test/01_auslegung/calc_mechanical_safety.py), [`calc_master_ssot.py`](file:///c:/projects/AI-Engineering-Test/01_auslegung/calc_master_ssot.py)  
**Single Source of Truth:** [`master_data.json`](file:///c:/projects/AI-Engineering-Test/01_auslegung/master_data.json)

---

## 1. Referenzzusammensetzung Erdgas H (DVGW G 260:2021-09)

Berechnet mittels CoolProp-Realgas-Zustandsgleichung (`HEOS` / GERG-2008-Äquivalent für Mehrkomponenten-Erdgas):

| Komponente | Stoffmengenanteil [mol-%] | Kennwert (DIN 1343: 0 °C, 1,01325 bar) | Berechnet | DVGW G 260 Bereich | Status |
| :--- | :-: | :--- | :-: | :-: | :-: |
| Methan ($\text{CH}_4$) | 91,50 | Molare Masse $M$ | 17,626 g/mol | – | – |
| Ethan ($\text{C}_2\text{H}_6$) | 4,50 | Normdichte $\rho_n$ | 0,7886 kg/Nm³ | – | – |
| Propan ($\text{C}_3\text{H}_8$) | 1,20 | Realgasfaktor $Z_n$ | 0,99723 | – | – |
| n-Butan ($\text{C}_4\text{H}_{10}$) | 0,40 | Relative Dichte $d$ | **0,6099** | 0,55 – 0,75 | OK |
| Stickstoff ($\text{N}_2$) | 1,40 | Brennwert $H_{s,n}$ | **11,514 kWh/Nm³** | 10,0 – 13,1 | OK |
| Kohlendioxid ($\text{CO}_2$) | 1,00 | Oberer Wobbe-Index $W_{s,n}$ | **14,743 kWh/Nm³** | 12,0 – 16,1 | OK |

---

## 2. Realgas-Thermodynamik & Betriebsfälle (A, B, C, N)

Alle Drücke beziehen sich auf Standard-Atmosphärendruck $p_{\text{atm}} = 1{,}01325\text{ bar}$ gemäß DIN 1343 / DVGW G 491 (lokaler Luftdruck Rinchnach 565 m ü. NN: $0{,}948\text{ bar}$, vernachlässigbarer Einfluss $< 0{,}2\text{ \%}$; siehe Annahmenregister).

| Parameter | Einheit | Fall A *(Max. Heizleistung)* | Fall B *(Max. Vol.-Strom)* | Fall C *(Teillast)* | Fall N *(Nominal)* |
| :--- | :-: | :-: | :-: | :-: | :-: |
| Eingangsdruck $p_1$ | bar(ü) | 60,0 | 40,0 | 60,0 | 50,0 |
| Eingangstemperatur $T_1$ | °C | 0,0 | 15,0 | 15,0 | 8,0 |
| Massenstrom $\dot{m}$ | kg/s | 15,0 | 15,0 | 5,0 | 10,0 |
| Normvolumenstrom $\dot{V}_n$ | Nm³/h | 68.475,8 | 68.475,8 | 22.825,3 | 45.650,5 |
| Ausgangsdruck $p_2$ | bar(ü) | 30,0 | 30,0 | 30,0 | 30,0 |
| **$T_2$ ohne Vorwärmung** | °C | **-17,41** | **+9,98** | **-0,31** | **-2,73** |
| JT-Abkühlung $\Delta T_{\text{JT}}$ | K | 17,41 | 5,02 | 15,31 | 10,73 |
| JT-Koeffizient $\mu_{\text{JT}}$ | K/bar | 0,580 | 0,502 | 0,510 | 0,537 |
| Vorwärm-Austritt $T_{1b}$ | °C | 19,47 | 14,52 *(aus)* | 19,69 | 14,97 |
| **Ausgangstemperatur $T_2$** | °C | **5,00** | **9,98** | **5,00** | **5,00** |
| **Netto-Heizleistung $\dot{Q}_{\text{net}}$** | **kW** | **791,29** | **0,00** | **61,94** | **180,74** |
| Realgasfaktor $Z_1$ / $Z_2$ | – | 0,8318 / 0,9196 | 0,9072 / 0,9247 | 0,8642 / 0,9196 | 0,8738 / 0,9196 |
| Dichte $\rho_1$ / $\rho_2$ | kg/m³ | 56,93 / 25,70 | 33,26 / 25,11 | 51,94 / 25,70 | 44,02 / 25,70 |
| $v_{\text{Gas}}$ HD-Rohr DN 200 (vor/nach VW) | m/s | 8,13 / 9,24 | 13,92 / **14,26** | 2,97 / 3,05 | 7,01 / 7,33 |
| $v_{\text{Gas}}$ MD-Rohr DN 250 | m/s | 10,96 | 11,22 | 3,65 | 7,31 |
| Regler-Bedarf $K_{G,\text{erf}}$ | m³/(h·bar) | 2.286,7 | 4.094,7 | 756,1 | 1.850,2 |
| **Öffnung HON 512 DN 100 Low-Noise** | **%** | **34,6 %** | **62,0 %** | **11,5 %** | **28,0 %** |
| **Gate C02 ($T_2 \ge 5\,^\circ\text{C}$) & C04 ($v \le 20\text{ m/s}$)** | – | **PASS** | **PASS** | **PASS** | **PASS** |

*Hydrat-Hinweis:* Die theoretische Hydratbildungstemperatur für wassergesättigtes Erdgas H bei 30 bar(ü) liegt nach Motiee/Sloan bei $7{,}79\,^\circ\text{C}$. Durch die Einhaltung des DVGW-G-260-Wassertaupunkts (trockenes Pipelinegas) sowie der garantierten Ausgangstemperatur $T_2 \ge 5{,}0\,^\circ\text{C}$ wird sowohl Außenvereisung als auch innere Hydratbildung zuverlässig verhindert.

---

## 3. Warmwasserseite (90 / 70 °C), Frostschutz & Rohrbündel-Gasvorwärmer

### 3.1 Wärmeträger & Frostschutzkonzept (Rinchnach $-20\,^\circ\text{C}$)
- **Wärmeträger:** **Wasser / Mono-Propylenglykol 44 Gew.-%** (z. B. Clariant *Antifrogen L*, CoolProp `INCOMP::MPG[0.44]`).
- **Begründung:** Reines Wasser würde bei Außenaufstellung in Rinchnach ($T_{\text{amb,min}} = -20\,^\circ\text{C}$) im Reservebetrieb (Schiene B) oder bei Anlagenstillstand einfrieren. Mono-Propylenglykol 44 Gew.-% bietet einen Gefrierpunkt von **$-24{,}6\,^\circ\text{C}$** (4,6 K Sicherheitsreserve), ist physiologisch unbedenklich / nicht toxisch (WGK 1, geeignet für den sensiblen Naturpark Bayerischer Wald) und korrosionsinhibiert.
- **Stoffwerte (80 °C Mitteltemperatur):** $\rho = 993{,}07\text{ kg/m}^3$, $c_p = 3{,}843\text{ kJ/(kg·K)}$, $\mu = 0{,}954\text{ mPa·s}$, $\lambda = 0{,}420\text{ W/(m·K)}$.

### 3.2 Leistungs- & Hydraulikauslegung (Warmwasser innerhalb Liefergrenze)
- **Netto-Maximalleistung (Fall A):** $\dot{Q}_{\text{net}} = 791{,}29\text{ kW}$ ($\dot{m}_{\text{ww}} = 10{,}29\text{ kg/s}$, $\dot{V}_{\text{ww}} = 37{,}32\text{ m}^3/\text{h}$)
- **Auslegungsleistung (+13,7 % Verschmutzungs-/Wärmeverlustreserve):** $\dot{Q}_{\text{des}} = \mathbf{900{,}0\text{ kW}}$ ($\dot{m}_{\text{ww,des}} = 11{,}71\text{ kg/s}$, $\dot{V}_{\text{ww,des}} = \mathbf{42{,}45\text{ m}^3/\text{h}}$)
- **Nennweite & Strömungsgeschwindigkeit:** **DN 100 (PN 40)** für Hauptsammler, Stränge, W-SAV (`HON 790 DN 100`) und Temperaturregelventile (`SAMSON 3241-7 DN 100`, $K_{vs} = 125\text{ m}^3/\text{h}$, $K_{v,\text{des}} = 63{,}1\text{ m}^3/\text{h}$ bei $\Delta p = 0{,}45\text{ bar} \Rightarrow$ Hub **82,5 %**). Strömungsgeschwindigkeit $v_{\text{ww,DN100}} = \mathbf{1{,}33\text{ m/s}}$ (geräuscharmer, erosionsfreier Betrieb).
- **Gesamtdruckverlust Warmwasser-Skid (inkl. Vorwärmer-Mantelraum & TCV):** $\Delta p_{\text{ww,Skid}} \approx \mathbf{0{,}66\text{ bar}}$ (Bereitstellung durch bauseitige Heizungspumpe vor Liefergrenze `BL-WW-VL`).

### 3.3 Rohrbündel-Gasvorwärmer (`E-101A` / `E-101B` – Funke TPL-G499 Sonderbauform)
- **Bauart:** Liegender 1-gängiger Gegenstrom-Rohrbündelwärmetauscher (TEMA BEM), Gas im Rohrraum (Edelstahl 1.4571, DP 70 bar / PN 100), Warmwasser-Glykol im Mantelraum (P355NL1, PN 40, DVGW G 499).
- **Geometrie:** 160 nahtlose Rohre $\varnothing 20 \times 2{,}0\text{ mm}$, aktive Rohrlänge $L = 2{,}000\text{ m}$, Mantel $\varnothing 457{,}2 \times 12{,}5\text{ mm}$, Gesamtlänge inkl. Hauben $2{,}600\text{ m}$, Trockenmasse $1.180\text{ kg}$ (Betriebsmasse $1.460\text{ kg}$).
- **Wärmeübertragung:** $\text{LMTD}_{\text{eff}} = 67{,}45\text{ K}$, $\alpha_{\text{Gas}} = 3.323\text{ W/(m}^2\text{K)}$, $\alpha_{\text{WW}} = 2.917\text{ W/(m}^2\text{K)}$, $U_{\text{ges}} = 749{,}9\text{ W/(m}^2\text{K)}$ (inkl. TEMA-Fouling $R_{fi} = 0{,}00018$, $R_{fo} = 0{,}00025\text{ m}^2\text{K/W}$).
- **Heizfläche & Druckverluste:** $A_{\text{vorh}} = 20{,}11\text{ m}^2$ vs. $A_{\text{erf}}(900\text{ kW}) = 17{,}79\text{ m}^2$ (**+13,0 % Flächenreserve**, Kapazität $1.017\text{ kW}$); $\Delta p_{\text{Gas}} = 0{,}082\text{ bar}$, $\Delta p_{\text{WW}} = 0{,}127\text{ bar}$.

---

## 4. Rohrleitungs-Wanddicken nach DIN EN 13480-3

Werkstoff für alle Druckleitungen am Skid: **P355NL1 (1.0566)** nach DIN EN 10216-3 (Feinkornbaustahl, Kerbschlagarbeit bis $\text{MDMT} = -40\,^\circ\text{C}$, zul. Berechnungsspannung $f_{100\,^\circ\text{C}} = 202{,}67\text{ MPa}$, $f_{50\,^\circ\text{C}} = 204{,}17\text{ MPa}$, Schweißnahtfaktor $z = 1{,}0$ bei 100 % ZfP, Korrosionszuschlag $c_0 = 1{,}0\text{ mm}$, Walztoleranz $c_1 = 12{,}5\text{ \%}$).

| Rohrleitungsgruppe | DN | $D_o$ [mm] | DP [bar] | $e_{\text{calc}}$ [mm] | $e_{\text{erf}}$ [mm] | **$t_{\text{nom}}$ [mm]** | Ausnutzung | Nachweis |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Gas HD Eingang & Schiene | 200 | 219,1 | 70,0 | 3,720 | 5,394 | **8,0** | 62,0 % | **PASS** |
| Gas HD Reglerpassstück | 100 | 114,3 | 70,0 | 1,941 | 3,361 | **6,3** | 43,0 % | **PASS** |
| Gas MD Ausgang & Schiene | 250 | 273,0 | 40,0 | 2,648 | 4,169 | **6,3** | 58,7 % | **PASS** |
| Gas Abblase-/Entspannung | 50 | 60,3 | 40,0 | 0,585 | 1,811 | **3,6** | 27,2 % | **PASS** |
| Warmwasser VL / RL Skid | 100 | 114,3 | 40,0 | 1,117 | 2,419 | **4,0** | 44,7 % | **PASS** |
| Warmwasser Regelstrecke (Ref.) | 80 | 88,9 | 40,0 | 0,869 | 2,136 | **3,6** | 40,4 % | **PASS** |

---

## 5. Standortlasten, Skid-Bauweise & Transportnachweis

- **Standort Rinchnach (565 m ü. NN):** Schneelastzone 3 ($s_k = 2{,}81\text{ kN/m}^2$ nach DIN EN 1991-1-3/NA), Windzone 1 ($v_{b,0} = 22{,}5\text{ m/s}$, $q_{b,0} = 0{,}32\text{ kN/m}^2$ nach DIN EN 1991-1-4/NA), Außenklima $-20\text{ bis }+35\,^\circ\text{C}$.
- **Modulare 2-Skid-Bauweise (StVZO § 32 / § 34 ohne Sondertransport):**
  - **Skid-Modul A** (Schiene A) & **Skid-Modul B** (Schiene B + Warmwasser-Schnittstelle mit W-SAV & Gegenflanschen), bauseits entlang der Längstrennfuge $Y = 0$ hochfest verschraubt.
  - **Abmessungen je Transportmodul:** Länge **$11{,}50\text{ m} \le 13{,}60\text{ m}$**, Breite **$2{,}40\text{ m} \le 2{,}55\text{ m}$**, Transporthöhe **$2{,}42\text{ m}$** (auf 1,20 m Tieflader/Plateau = $3{,}62\text{ m} \le 4{,}00\text{ m}$), Trockenmasse je Modul ca. **$6{,}85\text{ t} \le 24{,}0\text{ t}$**.
  - **Gesamt-Skid montiert:** $11{,}50\text{ m} \times 4{,}80\text{ m}$, Schienenabstand $2{,}40\text{ m}$ ($Y_A = -1{,}20\text{ m}$, $Y_B = +1{,}20\text{ m}$), freier Wartungs-Mittelgang $1{,}85\text{ m}$.
  - **Stahlbau & Hebeösen:** Hauptrahmen **HEB 180 (S355J2)**, Rahmenhöhe $180\text{ mm}$ über OKF, Querträger **IPE 140** mit rutschhemmenden feuerverzinkten Gitterrosten (R11). 4 Hebeösen je Modul (SWL 5 t, Abstand $6{,}5\text{ m}$): maximale Biegespannung beim 1,5-fach dynamischen Kranhub $\sigma_b = 54{,}3\text{ MPa} \ll f_d = 322{,}7\text{ MPa}$ (**PASS**).
  - **Betonfundament & Rohrmittenhöhe:** Flache Stahlbetonplatte C30/37 (XC4/XF4), **$12{,}50\text{ m} \times 5{,}80\text{ m} \times 0{,}40\text{ m}$**, OKF = $\pm 0{,}00\text{ m}$. **Rohrmittenhöhe (Centerline) = exakt 800 mm über OKF** ($Z = +800\text{ mm}$).
  - **Erdübergang & KKS:** Unterirdische Pipeline-Anbindung bei $Z = -1{,}00\text{ m}$ (1,0 m Erdüberdeckung) mit werksseitig verschweißten RMA-Monoblock-Isolierstücken (`IJ-101` DN 200, `IJ-102` DN 250) und Hauptabsperrkugelhähnen (`HV-100`, `HV-199`).

---

## 6. Annahmenregister (Assumptions Register)

| ID | Thema | Getroffene Annahme | Technische Begründung |
| :-: | :--- | :--- | :--- |
| **A01** | Gasbeschaffenheit | 6-Komponenten Erdgas H (91,5 % CH₄, 4,5 % C₂H₆, 1,2 % C₃H₈, 0,4 % n-C₄H₁₀, 1,4 % N₂, 1,0 % CO₂) | Repräsentatives H-Gas nach DVGW G 260 ($H_s = 11{,}51$, $W_s = 14{,}74$, $d = 0{,}61$) |
| **A02** | Bezugs-Atmosphärendruck | $p_{\text{atm}} = 1{,}01325\text{ bar}$ für $p_{\text{abs}}$ in Thermodynamik & Normzustand | Standard nach DIN 1343 & DVGW G 491; lokaler Druck Rinchnach (0,948 bar) verändert $\dot{Q}$ um $< 0{,}15\text{ \%}$ |
| **A03** | Auslegungsdruck HD-Seite | $\text{DP}_u = 70\text{ bar(ü)}$, Flansche PN 100 / Class 600, $T_{\text{des}} = -20/+100\,^\circ\text{C}$ | Berücksichtigt Stillstands-Aufheizung im Gasvorwärmer durch 90 °C Warmwasser (vermeidet PN 63 Derating) |
| **A04** | Nachgeschalteter MOP | $\text{MOP}_d = \text{DP}_d = 40\text{ bar(ü)}$ (PN 40), $\text{MIP}_d = 44\text{ bar(ü)}$ | Normgerechte Druckstufe für $p_2 = 30\text{ bar(ü)}$; erlaubt saubere G-491-Staffelung (Monitor 32,5 / SBV 34,0 / SAV 36,5) |
| **A05** | Wärmeträger Frostschutz | 44 Gew.-% Mono-Propylenglykol / Wasser (*Antifrogen L*), $T_{\text{freeze}} = -24{,}6\,^\circ\text{C}$ | Frostschutz für Rinchnach ($-20\,^\circ\text{C}$), nicht toxisch (WGK 1) für Naturraum Bayerischer Wald |
| **A06** | Heizkreis-Betriebsdruck | $p_{\text{ww,op}} \approx 4{,}0\text{ bar(ü)}$, bauseitige Pumpe deckt $\Delta p_{\text{Skid}} = 0{,}66\text{ bar}$ | Typischer Vordruck externer Kessel-/Nahwärmeversorgung; erlaubt W-SAV Auslösedruck $6{,}0\text{ bar(ü)}$ |
| **A07** | Regelungs-Hilfsenergie | Pneumatische Instrumentenluft (6 bar, ölfrei/getrocknet) bauseits für `TCV-201A/B` (Fail-Open) | Bewährte Ex-sichere Aktorik; bei Ausfall öffnet `TCV` voll (Frost-/Vereisungsschutz Gas), während `W-SAV` autark mechanisch absichert |
| **A08** | Erdüberdeckung Pipeline | $1{,}0\text{ m}$ unter OKF ($Z = -1{,}00\text{ m}$) für unterirdische Gas-Anbindung | Standardüberdeckung nach DVGW G 463 / frostfreie Lage für KKS-Isolierstücke |
| **A09** | Überbauung / Wetterschutz | Freiaufstellung ohne Gebäude (Außenaufstellung gem. `spec.md`); abnehmbare Ausblaserohre für Transport | Natürliche Belüftung reduziert ATEX-Zonen; Einhaltung der 4,0 m StVZO-Transporthöhe |
| **A10** | Beispielfirma Schriftfeld | *Bavaria GasTech Engineering GmbH, Regen* | Realistischer regionaler Muster-Planungsbetrieb für normgerechte ISO-7200-Schriftfelder |
