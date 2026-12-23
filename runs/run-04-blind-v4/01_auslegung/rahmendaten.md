# Prozessauslegung & Technische Rahmendaten – GDRA Rinchnach

| Projekt | Gasdruckregelanlage (GDRA) Rinchnach in Skidbauweise |
| :--- | :--- |
| **Dokumenten-Nr.** | `GDRA-RIN-01-AUS-001` |
| **Projektphase** | Basic Engineering (Anfrage- und Angebotsgrundlage) |
| **Revision / Datum** | Rev. 0 / 23.12.2026 |
| **Rechennachweis** | Reproduzierbar generiert via `calc_01`–`calc_04` + `run_all_calcs.py` → `design_data.json` (CoolProp 8.1.0 HEOS & `fluids` 1.3.1) |

---

## 1. Auslegungsbasis & Stoffdaten

### 1.1 Referenzzusammensetzung Erdgas H (DVGW G 260:2021-09)
Zur realgasgenauen Abbildung des Joule-Thomson-Effekts (isenthalpe Drosselung) wurde eine für das süddeutsche Ferngasnetz repräsentative H-Gas-Zusammensetzung nach DVGW G 260 (2. Gasfamilie, Gruppe H) mit der Helmholtz-Mehrfachfluid-Zustandsgleichung (**CoolProp 8.1.0 `HEOS`**, äquivalent zu GERG-2008) modelliert:

| Komponente | Molanteil [Mol-%] | Berechnete Gas-Kenngröße (Normzustand 0 °C / 1,01325 bar) | Wert | DVGW G 260 Grenzwert | Status |
| :--- | :---: | :--- | :---: | :---: | :---: |
| Methan ($\text{CH}_4$) | 92,50 | Molare Masse $M$ | **17,434 g/mol** | — | — |
| Ethan ($\text{C}_2\text{H}_6$) | 4,00 | Normdichte $\rho_n$ | **0,7799 kg/Nm³** | 0,71 – 0,97 kg/Nm³ | ✅ |
| Propan ($\text{C}_3\text{H}_8$) | 1,00 | Realgasfaktor $Z_n$ | **0,99755** | — | — |
| n-Butan ($\text{C}_4\text{H}_{10}$) | 0,30 | Relative Dichte $d$ (Luft = 1) | **0,6032** | 0,55 – 0,75 | ✅ |
| Stickstoff ($\text{N}_2$) | 1,20 | Brennwert $H_{s,n}$ | **11,396 kWh/Nm³** (41,02 MJ/Nm³) | 8,4 – 13,1 kWh/Nm³ | ✅ |
| Kohlendioxid ($\text{CO}_2$) | 1,00 | Heizwert $H_{i,n}$ | **10,306 kWh/Nm³** | — | — |
| **Summe** | **100,00** | **Wobbeindex $W_{s,n}$** | **14,674 kWh/Nm³** (52,83 MJ/Nm³) | **13,6 – 15,4 kWh/Nm³** | ✅ |

### 1.2 Wärmeträger Warmwasser 90 / 70 °C & Frostschutzkonzept Rinchnach
- **Standortbedingung:** Außenaufstellung in Rinchnach (565 m ü. NN, Bayerischer Wald), Bemessungs-Minimalaußentemperatur **$-20\,^\circ\text{C}$**.
- **Auswahl & Begründung:** Reines Heizwasser scheidet wegen unmittelbarer Frostsprenggefahr (insbesondere in der ruhenden Reserveschiene B oder bei Ausfall der externen Wärmezufuhr) aus. Gewählt wird ein **inhibiertes Wasser-Monoethylenglykol-Gemisch 60 / 40 Gew.-%** (z. B. Clariant *Antifrogen N* 40 Gew.-%, CoolProp `INCOMP::MEG-40%`).
  - **Gefrierpunkt:** **$-23{,}8\,^\circ\text{C}$** (Sicherheitsabstand $3{,}8\text{ K}$ unter $-20\,^\circ\text{C}$).
  - **Vorteil gegenüber Propylenglykol (MPG):** Geringere dynamische Viskosität (besserer Wärmeübergang, geringerer Pumpen-Druckverlust) und höhere Wärmekapazität im geschlossenen industriellen Heizkreis ohne Trinkwasserkontakt.
  - **Stoffdaten bei Mitteltemperatur $80\,^\circ\text{C}$ ($p_{\text{op}} = 3{,}5\text{ bar(ü)}$):** $\rho = 1015{,}4\text{ kg/m}^3$, $c_p = 3733{,}8\text{ J/(kg}\cdot\text{K)}$ (zum Vergleich reines Wasser: $4197\text{ J/(kg}\cdot\text{K)}$ → ca. 12 % höherer Massenstrom gegenüber reinem Wasser berücksichtigt!), $\mu = 0{,}695\text{ mPa}\cdot\text{s}$, $\lambda = 0{,}459\text{ W/(m}\cdot\text{K)}$, $Pr = 5{,}65$.
  - **Ergänzender aktiver Frostschutz:** Über einen gedrosselten Mindest-Warmhaltebypass (DN 20, ca. 3–5 % Durchsatz) bzw. Mindestöffnung des Temperaturregelventils bei $T_{\text{amb}} < +5\,^\circ\text{C}$ bleibt die Reserveschiene B frostfrei und unmittelbar betriebsbereit (Hot Standby ohne Thermoschock).

---

## 2. Thermodynamische Auslegung der Betriebsfälle (A, B, C, N)

| Parameter | Einheit | Fall A *(Max. Heizleistung)* | Fall B *(Max. Volumenstrom)* | Fall C *(Teillast / Turndown)* | Fall N *(Nominalbetrieb)* |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Massenstrom $\dot{m}$ | kg/s | 15,0 | 15,0 | 5,0 | 10,0 |
| Normvolumenstrom $\dot{V}_n$ | Nm³/h | 69.240 | 69.240 | 23.080 | 46.160 |
| Eingangsdruck $p_1$ | bar(ü) | 60,0 | 40,0 | 60,0 | 50,0 |
| Eingangstemperatur $T_1$ | °C | 0,0 | 15,0 | 15,0 | 8,0 |
| Eintrittsdichte $\rho_1$ / Realgasfaktor $Z_1$ | kg/m³ / – | 56,57 / 0,836 | 33,10 / 0,911 | 51,60 / 0,869 | 43,72 / 0,874 |
| Betriebsvolumenstrom Eingang $\dot{V}_{b,1}$ | Bm³/h | 954,5 | 1.631,5 | 348,8 | 823,4 |
| **Austritt $T_{2,\text{unbeheizt}}$ (ohne Vorwärmung)** | **°C** | **$-17{,}14$** | **$+10{,}04$** | **$-0{,}08$** | **$-2{,}58$** |
| Mittl. Joule-Thomson-Koeff. $\bar{\mu}_{JT}$ (unbeh.) | K/bar | 0,571 | 0,496 | 0,503 | 0,529 |
| **Erf. Vorwärm-Austrittstemperatur $T_{\text{vor}}$** | **°C** | **19,53** | **15,00** *(keine Hzg.)* | **19,53** | **14,99** |
| Erforderliche Aufheizspanne $\Delta T_{\text{vor}}$ | K | +19,53 | 0,00 | +4,53 | +6,99 |
| Ausgangsdruck $p_2$ | bar(ü) | 30,0 | 30,0 | 30,0 | 30,0 |
| Ausgangstemperatur $T_2$ (Ist) | °C | **5,00** | **10,04** | **5,00** | **5,00** |
| Austrittsdichte $\rho_2$ / Betriebsvol. $\dot{V}_{b,2}$ | kg/m³ / Bm³/h | 25,65 / 2.105,3 | 25,05 / 2.155,7 | 25,65 / 701,8 | 25,65 / 1.403,5 |
| **Netto-Heizleistung $\dot{Q}_{\text{net}}$** | **kW** | **784,2** | **0,0** | **59,5** | **177,7** |
| **Auslegungs-Heizleistung $\dot{Q}_{\text{des}}$ (+15 %)** | **kW** | **901,8** | **0,0** | **68,5** | **204,4** |
| Warmwasser-Massenstrom $\dot{m}_{\text{WW,net}}$ (90/70 °C) | kg/s | 10,50 | 0,00 | 0,80 | 2,38 |
| Warmwasser-Volumenstrom $\dot{V}_{\text{WW,net}}$ | m³/h | 37,23 | 0,00 | 2,83 | 8,44 |
| **Warmwasser-Volumenstrom Auslegung (+15 %)** | **m³/h** | **42,82** | **0,00** | **3,25** | **9,70** |

> **Festgelegte Bestell-/Auslegungsleistung je Gasvorwärmer (`W-101` / `W-201`):**
> **$\dot{Q}_{\text{spec}} = 910\text{ kW}$** (+16 % Reserve über Fall A netto) → Auslegungs-Warmwasserstrom **$\dot{m}_{\text{WW}} = 12{,}19\text{ kg/s}$** (**$\dot{V}_{\text{WW}} = 43{,}20\text{ m}^3\text{/h}$** bei 90/70 °C, 40 Gew.-% MEG).

---

## 3. Rohrleitungsdimensionierung, Wanddicken (EN 13480-3) & Druckverluste

### 3.1 Nennweiten, Wanddicken und Strömungsgeschwindigkeiten
Berechnung nach **DIN EN 13480-3:2024** Gl. (6.1-1) mit $c_0 = 1{,}0\text{ mm}$ (Korrosion), $c_1 = 12{,}5\,\%$ (nahtlose Minustoleranz EN 10216-3), $z = 1{,}0$, Werkstoff **P355NL1 (1.0566)** ($f_{100\,^\circ\text{C}} = 202{,}67\text{ MPa}$, $f_{80\,^\circ\text{C}} = 204{,}17\text{ MPa}$, Kerbschlagarbeit $\ge 27\text{ J}$ bei $-40\,^\circ\text{C}$) bzw. **P265GH** für WW-Niederdruck ($f_{110\,^\circ\text{C}} = 148{,}0\text{ MPa}$):

| Abschnitt | Rohrklasse | DN | $D_o \times t_n$ [mm] | PN / $DP$ [bar] | $e_{\text{calc}}$ [mm] | $e_{\text{ord}}$ [mm] | $p_{\text{zul}}$ [bar] | Ausl. [%] | $v_{\max}$ [m/s] | Grenzwert [m/s] | Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Gas-Eingangssammler & Erdübergang | `G100-CS` | 200 | 219,1 × 8,0 | PN 100 / 63 | 3,35 | 4,97 | 114,1 | 55,2 | **14,11** *(Fall B)* | $\le 20{,}0$ | ✅ |
| Gas-Schiene HD (Filter → Vorwärmer) | `G100-CS` | 200 | 219,1 × 8,0 | PN 100 / 63 | 3,35 | 4,97 | 114,1 | 55,2 | **14,11** *(Fall B)* | $\le 20{,}0$ | ✅ |
| Gas-Reglerstrecke (SAV → Monitor → Regler) | `G100-CS` | 100 | 114,3 × 6,3 | PN 100 / 63 | 1,75 | 3,14 | 166,6 | 37,8 | **56,26** *(Fall B)* | $\le 70{,}0^*$ | ✅ |
| Gas-Schiene ND (Regler → Ausgangsarmatur) | `G40-CS` | 200 | 219,1 × 6,3 | PN 40 / 40 | 2,12 | 3,57 | 85,9 | 46,6 | **18,07** *(Fall B)* | $\le 20{,}0$ | ✅ |
| Gas-Ausgangssammler & Erdübergang | `G40-CS` | 250 | 273,0 × 6,3 | PN 40 / 40 | 2,65 | 4,17 | 68,6 | 58,3 | **11,36** *(Fall B)* | $\le 20{,}0$ | ✅ |
| Entspannungs- & SBV-Abblaseleitung | `G16-VN` | 50 | 60,3 × 3,6 | PN 40 / 40 | 0,58 | 1,81 | 151,0 | 26,5 | — *(Abblasung)* | $\le 100$ | ✅ |
| Warmwasser Schiene HD (Vorwärmer ↔ W-SAV) | `W100-CS` | 80 | 88,9 × 5,0 | PN 100 / 63 | 1,36 | 2,70 | 160,0 | 39,4 | **2,45** *(910 kW)* | $\le 2{,}5$ | ✅ |
| Warmwasser Schiene ND (W-SAV ↔ Sammler) | `W16-CS` | 80 | 88,9 × 3,6 | PN 16 / 16 | 0,48 | 1,69 | 73,4 | 21,8 | **2,29** *(910 kW)* | $\le 2{,}5$ | ✅ |
| Warmwasser Hauptsammler (bis Battery Limit) | `W16-CS` | 100 | 114,3 × 3,6 | PN 16 / 16 | 0,61 | 1,84 | 56,7 | 28,2 | **1,33** *(910 kW)* | $\le 2{,}0$ | ✅ |

*\*Kurzstrecke in der Armaturen-Engstelle (SAV/Monitor/Regler DN 100, Mach-Zahl $0{,}13$); sofortige Querschnittserweiterung am Reglerausgang auf DN 200.*

### 3.2 Druckverlustbilanz (Gasseite Fall B & Warmwasserseite 910 kW)
- **Gasseite (maßgebender Fall B: $p_1 = 40\text{ bar(ü)} \to p_2 = 30\text{ bar(ü)}$, $\Delta p_{\text{verfügbar}} = 10{,}00\text{ bar}$):**
  - HD-Rohrleitung & Formstücke (DN 200): **0,098 bar**
  - Patronenfilter `F-101` (sauber / verschmutzt Alarmgrenze): **0,077 bar** / **0,500 bar**
  - Gasvorwärmer `W-101` (gasseitig, inkl. Stutzen): **0,240 bar**
  - SAV `SDV-101` (HON 711 DN 100, axial): **0,286 bar**
  - ND-Rohrleitung, Erweiterung & Ausgangssammler: **0,091 bar**
  - **Gesamt-Druckverlust Strang (sauber / verschmutzt):** **0,791 bar** / **1,215 bar** → verbleibender Netto-Differenzdruck für Monitor + Arbeitsregler im verschmutzten Zustand: **$8{,}785\text{ bar}$** ($p_{1,\text{Reg}} = 38{,}88\text{ bar(ü)}$, $p_{2,\text{Reg}} = 30{,}09\text{ bar(ü)}$).
- **Warmwasserseite innerhalb Liefergrenze (`TI-03` → `TI-04` bei Auslegung $\dot{V}_{\text{WW}} = 43{,}20\text{ m}^3\text{/h}$):**
  - Hauptsammler DN 100 (VL + RL): **0,042 bar**
  - Schienenverrohrung DN 80 (VL + RL): **0,138 bar**
  - W-SAV Vorlauf (`HON 790` DN 80, $K_v = 99\text{ m}^3\text{/h}$): **0,193 bar**
  - W-SAV Rücklauf (`HON 790` DN 80, $K_v = 114\text{ m}^3\text{/h}$): **0,146 bar**
  - Vorwärmer Mantelseite: **0,300 bar**
  - Temperaturregelventil `TCV-301` (`Samson 3241` DN 65, $K_{vs} = 63\text{ m}^3\text{/h}$): **0,477 bar** (Ventilautorität **$a = 0{,}37 \ge 0{,}30$** ✅)
  - **Gesamt-Druckverlust WW-Skid:** **1,297 bar** → **Schnittstellenanforderung an bauseitige WW-Umwälzpumpe: $\Delta p_{\text{min}} \ge 1{,}50\text{ bar}$** an `TI-03`/`TI-04`!

---

## 4. Regler-, Wärmeübertrager- & Schallauslegung

### 4.1 Gasdruckregelgerät (`PCV-101`/`201`) & Monitor (`PCV-101M`/`201M`)
Gewählte Kombination je Schiene: **Honeywell RMG HON 512 DN 100** (Monitor, $K_{G,\text{Mon}} = 8.800\text{ m}^3\text{/(h}\cdot\text{bar)}$) in Reihe mit **HON 512 DN 100/200 Low-Noise** (Arbeitsregler, $K_{G,\text{Work}} = 7.500\text{ m}^3\text{/(h}\cdot\text{bar)}$) → effektiver Reihenschaltungs-Wert **$K_{G,\text{eff}} = 5.708\text{ m}^3\text{/(h}\cdot\text{bar)}$**. Erforderliches Stellverhältnis über alle Betriebsfälle: **$5{,}55 : 1$**.

| Fall | Strömungszustand | $p_{1,\text{Reg}}$ [bar(a)] | $p_{2,\text{Reg}}$ [bar(a)] | $K_{G,\text{req}}$ [m³/(h·bar)] | $C_{v,\text{req}}$ | Auslastung $K_{G,\text{eff}}$ [%] | Schätzhub (gl.-%) [%] | Bewertung |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A** | unterkritisch (grenznah) | 60,12 | 31,10 | 2.164 | 59,8 | **37,9 %** | 75,2 % | ✅ Optimal |
| **B** | unterkritisch *(maßgebend)* | 39,89 | 31,10 | 3.977 | 109,9 | **69,7 %** | 90,8 % | ✅ Optimal (Reserve 30 %) |
| **C** | unterkritisch *(Teillast)* | 60,48 | 31,02 | 717 | 19,8 | **12,6 %** | 47,0 % | ✅ Stabil ($\ge 10\,\%$) |
| **N** | unterkritisch *(Nominal)* | 50,30 | 31,05 | 1.772 | 48,9 | **31,0 %** | 70,1 % | ✅ Optimal |

### 4.2 Warmwasser-Temperaturregelventil (`TCV-301` / `TCV-401`)
Gewählt: **Samson Typ 3241 DN 65 PN 40**, $K_{vs} = 63\text{ m}^3\text{/h}$, gleichprozentig, Stellverhältnis 30:1 (min. regelbares $K_v = 2{,}10\text{ m}^3\text{/h}$).
- Fall A (netto 784 kW): $K_{v,\text{req}} = 45{,}23\text{ m}^3\text{/h}$ (**71,8 %** Auslastung, 90,3 % Hub) | Auslegung 910 kW: $K_v = 63{,}0$ (**99 %**).
- Fall N (178 kW): $K_{v,\text{req}} = 7{,}56\text{ m}^3\text{/h}$ (**12,0 %** Auslastung, 37,7 % Hub).
- Fall C (59,5 kW): $K_{v,\text{req}} = 2{,}51\text{ m}^3\text{/h}$ (**4,0 %** Auslastung, $> 3{,}3\,\%$ Mindestgrenze).
- Fall B (0 kW): Regelventil geschlossen (nur Frostschutz-Mindestbypass bei $T_{\text{amb}} < +5\,^\circ\text{C}$).

### 4.3 Rohrbündel-Gasvorwärmer (`W-101` / `W-201`, TEMA BEM, 1-gängig Gegenstrom)
- **Leistung:** $\dot{Q}_{\text{spec}} = 910\text{ kW}$ (rechnerische Reservekapazität mit gewählter Geometrie: **1.201 kW**), $\Delta T_{\text{lm}} = 69{,}0\text{ K}$.
- **Rohrseite (Erdgas HD PN 100):** 160 gerade Rohre **$20{,}0 \times 2{,}0\text{ mm}$** (Edelstahl **1.4571**, $L = 2.600\text{ mm}$), $v_{\text{Gas}} = 8{,}35\text{ m/s}$, $h_i = 1.693\text{ W/(m}^2\cdot\text{K)}$, $\Delta p_{\text{Rohre}} = 0{,}091\text{ bar}$ (inkl. Stutzen/Hauben $\le 0{,}24\text{ bar}$).
- **Mantelseite (Wasser-Glykol 90/70 °C, voll gasdruckfest PN 100):** Mantel **DN 450 ($457{,}2 \times 12{,}5\text{ mm}$, P355NL1**, $e_{\text{ord}} = 9{,}14\text{ mm} \le 12{,}5\text{ mm}$ ✅), 11 Segment-Umlenkbleche (220 mm Abstand), $h_o = 3.214\text{ W/(m}^2\cdot\text{K)}$.
- **Wärmedurchgang & Fläche:** $U_o = 665{,}9\text{ W/(m}^2\cdot\text{K)}$ (inkl. TEMA-Verschmutzung $R_{f,i} = 1{,}8\cdot 10^{-4}$, $R_{f,o} = 2{,}5\cdot 10^{-4}\text{ m}^2\text{K/W}$), $A_{\text{erf}} = 19{,}81\text{ m}^2$ vs. **$A_{\text{inst}} = 26{,}14\text{ m}^2$ (+32 % Flächenreserve)**.
- **Hauptabmessungen & Massen:** Gesamtlänge **$3.200\text{ mm}$**, Mantel-AD inkl. 60 mm Mineralwolle/Alublech **$577\text{ mm}$**, Wasserinhalt ca. 250 L, Masse trocken **1.150 kg** (+90 kg Dämmung = 1.240 kg), Betriebsgewicht **1.490 kg** (inkl. Dämmung & Glykol).

### 4.4 Aerodynamische Schallabschätzung (DIN EN 60534-8-3 & DIN ISO 9613-2)

| Fall | Regime | $W_{\text{mech}}$ [kW] | $L_{p,i}$ innen [dB] | $L_{pA,1\text{m}}$ ungedämpft [dB(A)] | **$L_{pA,1\text{m}}$ gedämpft (-30 dB)** [dB(A)] | $L_{pA,10\text{m}}$ [dB(A)] | $L_{pA,50\text{m}}$ [dB(A)] | $L_{pA,100\text{m}}$ [dB(A)] |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A** | Regime II ($M_j=0{,}98$) | 956,4 | 164,0 | **93,8** | **63,8** | 50,3 | **36,3** | 30,3 |
| **B** | Regime I (Unterschall) | 604,0 | 154,1 | 84,8 | **54,8** | 41,2 | 27,3 | 21,2 |
| **C** | Regime II ($M_j=0{,}99$) | 328,7 | 159,5 | 89,2 | **59,2** | 45,7 | 31,7 | 25,7 |
| **N** | Regime II ($M_j=0{,}83$) | 629,0 | 159,0 | 88,7 | **58,7** | 45,2 | 31,2 | 25,2 |

---

## 5. Skid-Konzept, Transportnachweis & Standortlasten Rinchnach

- **Modulare 2-Skid-Bauweise (Transportnachweis ohne Sonderbreite!):**
  - **Skid-Modul A (Schiene A):** $10{,}00\text{ m} \times 2{,}40\text{ m} \times 2{,}15\text{ m}$ (L×B×H ohne demontierbaren oberen Abblasekamin), Transportgewicht trocken **8.559 kg** (Schwerpunkt bei $X = 5.675\text{ mm}$, Versatz nur $-125\text{ mm}$ zur Rahmenmitte).
  - **Skid-Modul B (Schiene B):** $10{,}00\text{ m} \times 2{,}40\text{ m} \times 2{,}15\text{ m}$, Transportgewicht trocken **8.468 kg**.
  - **StVZO-Nachweis:** Modulbreite **$2{,}40\text{ m} \le 2{,}55\text{ m}$** und Nutzlast **$8{,}6\text{ t} \ll 24{,}0\text{ t}$** → Versand auf **2 Standard-Sattelzügen (13,6 m)** ohne § 70 StVZO-Sondertransportgenehmigung! Eingangs-/Ausgangssammler, Erdübergänge, KKS-Isolierstücke und obere Abblasekamin-Schüsse (2.265 kg gesamt) werden als vorgefertigte Montage-Spools beigepackt und vor Ort verflanscht.
  - **Rohrmittenhöhe (Centerline):** Exakt **$Z = +800\text{ mm}$ über OKF**; Skid-Grundrahmen aus **HEB 200** ($Z = 0\text{ bis }+200\text{ mm}$) mit begehbaren verzinkten Gitterrosten und **$1{,}90\text{ m}$ breitem zentralem Bediengang** zwischen Schiene A ($Y = -1.250\text{ mm}$) und Schiene B ($Y = +1.250\text{ mm}$).
- **Standortlasten Rinchnach (565 m ü. NN):**
  - Schneelastzone 3 (DIN EN 1991-1-3/NA): $s_k = 0{,}31 + 2{,}91 \cdot \left(\frac{565+140}{760}\right)^2 = \mathbf{2{,}81\text{ kN/m}^2}$ (Flachfläche $\mu_1 \cdot s_k = 2{,}25\text{ kN/m}^2$).
  - Windlastzone 1 (DIN EN 1991-1-4/NA): Böengeschwindigkeitsdruck $q_p = \mathbf{0{,}65\text{ kN/m}^2}$, horizontale Windlast auf Skid ca. **$9{,}9\text{ kN}$**.
  - **Flaches Betonfundament (bauseitig):** $14{,}40\text{ m} \times 5{,}90\text{ m} \times 0{,}40\text{ m}$ ($A = 84{,}96\text{ m}^2$, umlaufende Frostschürze bis $-1{,}20\text{ m}$, Beton C30/37, ca. $43{,}4\text{ m}^3$).
  - **Gesamtgewicht Anlage:** trocken **19.292 kg**, Betrieb **19.992 kg** ($196{,}1\text{ kN}$), Hydrotest **21.452 kg** ($210{,}4\text{ kN}$). Charakteristische Bodenpressung inkl. Fundament & Schnee: **$17{,}3\text{ kN/m}^2 \ll 150\text{ kN/m}^2$** (unproblematisch für normalen Baugrund).

---

## 6. Annahmenregister (Assumptions Register)

Alle nicht explizit in `spec.md` vorgegebenen Randbedingungen sind nachfolgend nach dem Stand der Technik festgelegt und für die Detail-Engineering-Phase bzw. Auftragsvergabe transparent dokumentiert:

| ID | Thema / Bereich | Getroffene Basic-Engineering-Annahme | Begründung / Normbezug | Klärungsbedarf bis Detail Engineering |
| :-: | :--- | :--- | :--- | :--- |
| **A-01** | Gasbeschaffenheit | Erdgas H: 92,5 % CH₄, 4,0 % C₂H₆, 1,0 % C₃H₈, 0,3 % n-C₄H₁₀, 1,2 % N₂, 1,0 % CO₂ ($W_{s,n}=14{,}67\text{ kWh/Nm}^3$) | Typisches süddeutsches H-Gas nach DVGW G 260; konservativer JT-Effekt ($\sim 0{,}57\text{ K/bar}$) | Aktuelle Gasanalyse (inkl. ggf. zukünftigem $\text{H}_2$-Anteil bis 20 % / H₂-Readiness) vom Netzbetreiber bestätigen lassen. |
| **A-02** | Nachgeschaltetes Netz $MOP_d$ | Auslegung ND-Teil auf PN 40 ($DP_d = 40\text{ bar}$); SAV OPSO auf $34{,}0\text{ bar(ü)}$ (max. $34{,}85\text{ bar}$) | Deckt sowohl $MOP_d = 32\text{ bar}$ ($MIP_d = 35{,}2\text{ bar}$) als auch $MOP_d = 36\text{ bar}$ ($MIP_d = 39{,}6\text{ bar}$) ab | Exakten $MOP_d$ / $MIP_d$ der nachgeschalteten Abgangsleitung durch AG bestätigen. |
| **A-03** | Frostschutzmittel Warmwasser | Wasser / Monoethylenglykol 60/40 Gew.-% (inhibiert, $T_{\text{freeze}} = -23{,}8\,^\circ\text{C}$) | Außenaufstellung Rinchnach ($-20\,^\circ\text{C}$), geringere Viskosität als Propylenglykol | Abstimmung mit Betreiber der externen Heizungsanlage (Werkstoff- und Kesselverträglichkeit, WGK 1). |
| **A-04** | Externe WW-Pumpe / Vordruck | Betriebsdruck externer Heizkreis $3{,}5\text{ bar(ü)}$, verfügbares $\Delta p \ge 1{,}50\text{ bar}$ an `TI-03`/`TI-04` | Deckt Skid-Druckverlust ($1{,}30\text{ bar}$ bei 910 kW) inkl. 0,2 bar Reserve | Druck- und Förderhöhendiagramm der externen WW-Versorgung vor Detailplanung übergeben. |
| **A-05** | Schienen-Umschaltung | Automatisches Hot Standby durch Sollwertstaffelung (Schiene A: 30,0 bar, Schiene B: 29,2 bar), kein motorisiertes Umschaltventil | Bewährter, hilfsenergiefreier DVGW-G-491-Standard mit höchster Verfügbarkeit | Prüfen, ob AG fernbediente elektrische Antriebe an Haupt-/Schienenkugelhähnen wünscht (Option). |
| **A-06** | UPSO (Unterdruck-SAV) | Keine aktive Unterdruck-Abschaltung am SAV; Unterdruck-Alarmierung über `PT-102`/`PT-202` | Verhindert gegenseitiges Abschalten bei Schienenumschaltung | Bestätigung durch Netzbetreiber / Risikoanalyse der Abgangsleitung. |
| **A-07** | Leitungsanschluss unterirdisch | Ein- und Ausgangsleitung in $-1{,}20\text{ m}$ Achstiefe (frostfrei), Anschweißende BW DN 200 (Eingang) / DN 250 (Ausgang) | Frosttiefe Bayerischer Wald $\ge 1{,}0\text{ m}$; KKS-Isolierstücke oberirdisch zugänglich | Exakte Trassenlage, Leitungs-DN und Tiefenlage der Bestands-/Anschlussleitungen vermessen. |
| **A-08** | Grundstücks- & Nachbarschaftslärm | TA Lärm Immissionsrichtwert Nacht $45\text{ dB(A)}$ (Mischgebiet) in $\ge 50\text{ m}$ Entfernung | Gedämpfte Anlage erreicht $36{,}3\text{ dB(A)}$ in 50 m Abstand (sicher unter 45 und 40 dB(A)) | Abstand zur nächsten Wohnbebauung und ggf. schalltechnisches Gutachten (BImSchG/TA Lärm) prüfen. |
| **A-09** | Schneelast-Sonderzone | Standardformel Zone 3 bei 565 m ü. NN ($s_k = 2{,}81\text{ kN/m}^2$) angesetzt | Amtliche DIBt-Zuordnung Gemeinde Rinchnach (94269) | Genaue Parzellenhöhe und etwaige lokale Zone-3a-Festlegung beim Landratsamt Regen verifizieren. |
| **A-10** | Baugrund / Fundament | Tragfähiger Baugrund ($\sigma_{\text{zul}} \ge 150\text{ kN/m}^2$), frostfrei gegründet; Betonfundament bauseitige Leistung (AG) | Tatsächliche Bodenpressung nur $17{,}3\text{ kN/m}^2$ | Baugrundgutachten durch AG; finale Ankerpläne vom Skid-Lieferanten (AN) in Detailphase. |
| **A-11** | Elektrische Energie & Leittechnik | Schaltschrank (230/400 V AC, USV, SPS/Fernwirkanbindung) bauseits außerhalb Ex-Zone; Skid-Lieferung endet an Ex-Klemmkästen `JB-01`/`JB-02` | Klare Lieferabgrenzung für Outdoor-Skid ohne eigenes Betriebsgebäude | Schnittstellenprotokoll (z. B. 4–20 mA HART / IEC 60870-5-104 / Modbus TCP) und Kabelwege festlegen. |
| **A-12** | Kondensat-Entsorgung | Trockenes Ferngas nach G 260 → nur sporadischer Kondensatanfall; manuelle Entleerung (`TI-06`) in mobilen Sammelbehälter | Kein dauerhafter Abwasseranschluss erforderlich; doppelte Absperrung (Block & Bleed) | Prüfen, ob Öl-/Kondensat-Auffangwanne unter Filter oder Bodenversiegelung (AwSV) gefordert wird. |
| **A-13** | Werkstoff-Tieftemperatur | Durchgehend kaltzähe Feinkornbaustähle P355NL1 / L360NB (27 J bei $-40\,^\circ\text{C}$), Flansche P355QH1 / A350 LF2 | Sichere Abdeckung von $-20\,^\circ\text{C}$ Außentemperatur und Kaltentspannung bei Heizungsausfall | Keine Abweichung auf Standard-S235/P235GH ohne $-20\,^\circ\text{C}$-Kerbschlagprüfnachweis zulässig. |
| **A-14** | Korrosionsschutz | Stahlbau feuerverzinkt + 2K-EP/PUR (DIN EN ISO 12944 C4 hoch, Schutz > 15 J.); ungedämmte Rohre C4 hoch, gedämmte Rohre CUI-Beschichtung | Raue Winterbedingungen Bayerischer Wald (Tausalz/Feuchte/Temperaturwechsel) | Farbton-Vorgaben (z. B. RAL 1021 Gas Gelb / RAL 7035 Lichtgrau) mit Betreiber abstimmen. |
| **A-15** | Rohrbündel-Ausbauplatz | Filterpatronen vertikal nach oben ziehbar; Rohrbündel-Vorwärmer `W-101`/`W-201` (TEMA BEM) Reinigung/Ausbau bei Wartung nach Demontage Spool bzw. komplett aushebbar | Kompakte 10,0 m Skid-Länge ohne unnötige Überlänge | Prüfen, ob Betreiber ausziehbares U-Rohr-Bündel mit seitlichem Ausziehraum (3 m) bevorzugt. |
| **A-16** | Keine eichfähige Messung | Gemäß `spec.md` §1.4 keine eichfähige Gasmengenmessung vorgesehen | Nur betriebliche Prozessüberwachung (PT, TT, PDT, Endlagen) | Optionale spätere Nachrüstbarkeit (z. B. Ultraschallzähler) auf Wunsch über freien Passstück-Platz abklären. |
