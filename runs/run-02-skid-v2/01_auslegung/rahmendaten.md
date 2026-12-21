# Verfahrenstechnische Auslegung, Rahmendaten & Annahmenregister – GDRA Rinchnach

> **Single Source of Truth:** Alle Kennwerte, Nennweiten, Druckstufen, Tag-Nummern und 3D-Koordinaten sind maschinenlesbar in [`master_data.json`](file:///c:/projects/AI-Engineering-Test/01_auslegung/master_data.json) hinterlegt und mittels [`calc_thermo_hydraulics.py`](file:///c:/projects/AI-Engineering-Test/01_auslegung/calc_thermo_hydraulics.py) (`CoolProp 8.1` Realgas-HEOS & `fluids 1.3`) berechnet.

---

## 1. Referenzzusammensetzung Erdgas H (DVGW G 260) & Wärmeträger

### 1.1 Gasbeschaffenheit (Erdgas H, 2. Gasfamilie)
| Komponente | Molanteil [mol-%] | Normkennwert (0 °C / 1,01325 bar) | Berechneter Wert | DVGW G 260 Zielbereich |
| :--- | :---: | :--- | :---: | :---: |
| Methan ($\text{CH}_4$) | 91,5 | Molmasse $M$ | 17,564 g/mol | typ. 16,5–18,5 g/mol |
| Ethan ($\text{C}_2\text{H}_6$) | 4,5 | Normdichte $\rho_n$ | 0,7858 kg/Nm³ | 0,72–0,85 kg/Nm³ |
| Propan ($\text{C}_3\text{H}_8$) | 1,0 | Dichteverhältnis $d$ | 0,6077 | 0,55–0,75 |
| n-Butan ($\text{C}_4\text{H}_{10}$) | 0,3 | Realgasfaktor $Z_n$ | 0,99727 | — |
| Stickstoff ($\text{N}_2$) | 1,7 | Brennwert $H_{s,n}$ | **11,423 kWh/Nm³** (41,12 MJ/Nm³) | 10,0–13,1 kWh/Nm³ |
| Kohlendioxid ($\text{CO}_2$) | 1,0 | Wobbe-Index $W_{s,n}$ | **14,654 kWh/Nm³** | **13,6–15,7 kWh/Nm³** (Nennwert 15,0) |

### 1.2 Wärmeträger Warmwasserseite (Frostschutzkonzept Rinchnach)
- **Medium:** **40 Vol.-% Ethylenglykol / 60 Vol.-% vollentsalztes Wasser** (42,64 Massen-%, inhibiert nach VDI 2035 / DVGW G 499).
- **Gefrierpunkt:** **$-26,7\,^\circ\text{C}$** → sichere Frostschutzreserve gegen das Standortminimum $-20\,^\circ\text{C}$ in Rinchnach (Bayerischer Wald), auch für die im Standby befindliche Reserveschiene und bei kurzzeitigem Ausfall der externen Wärmeerzeugung.
- **Stoffwerte bei $80\,^\circ\text{C}$ (mittlere Temperatur $90/70\,^\circ\text{C}$):** $\rho_w = 1018,4\text{ kg/m}^3$, $c_{p,w} = 3694,4\text{ J/(kg}\cdot\text{K)}$, $\mu_w = 0,824\text{ mPa}\cdot\text{s}$.

---

## 2. Thermodynamische & Hydraulische Betriebsfälle (Realgas CoolProp HEOS)

| Parameter | Fall A (Max. Heizleistung) | Fall B (Max. Volumenstrom) | Fall C (Teillast) | Fall N (Nominal) |
| :--- | :---: | :---: | :---: | :---: |
| Eingangsdruck $p_1$ [bar(ü)] | 60,0 | 40,0 | 60,0 | 50,0 |
| Eingangstemperatur $T_1$ [°C] | 0,0 | 15,0 | 15,0 | 8,0 |
| Massenstrom $\dot{m}$ [kg/s] | 15,0 | 15,0 | 5,0 | 10,0 |
| Normvolumenstrom $\dot{V}_n$ [Nm³/h] | 68.723 | 68.723 | 22.908 | 45.815 |
| Ausgangsdruck $p_2$ [bar(ü)] | 30,0 | 30,0 | 30,0 | 30,0 |
| Realgasfaktor $Z_1$ / $Z_2$ | 0,842 / 0,928 | 0,913 / 0,938 | 0,873 / 0,928 | 0,879 / 0,928 |
| **$T_2$ ohne Vorwärmung (JT-Effekt)** [°C] | **−17,2** (Vereisung!) | +10,0 | −0,1 (Vereisung!) | −2,6 (Vereisung!) |
| **Erforderliche Vorwärmtemp. $T_{\text{pre}}$** [°C] | **19,6** | 15,0 (kein Heizen) | **19,6** | **15,0** |
| **Ausgangstemperatur $T_2$ (mit VW)** [°C] | **5,0** | **10,0** | **5,0** | **5,0** |
| Mittlerer JT-Koeffizient $\mu_{JT}$ [K/bar] | 0,486 | 0,502 | 0,486 | 0,501 |
| **Erforderliche Heizleistung $\dot{Q}_{\text{req}}$** [kW] | **782,4** | 0,0 | 59,9 | 177,7 |
| Warmwasserstrom (90/70 °C) [m³/h] | **37,4** | 0,0 | 2,9 | 8,5 |
| Gasgeschw. Eingang DN 200 PN 63 [m/s] | 9,2 | **14,0** ($\le 20$) | 3,1 | 7,3 |
| Gasgeschw. Ausgang DN 200 PN 40 [m/s] | 17,5 | **17,9** ($\le 20$) | 5,8 | 11,7 |
| Erforderlicher Regler-$K_G$ [m³/(h·bar)] | 2.269 | **3.900** | **756** | 1.838 |
| **Regleröffnung `PCV-101` (HON 512 DN 100/200 S1)** [%] | **29,1 %** | **49,9 %** | **9,7 %** | **23,5 %** |
| Schalldruckpegel $L_{pA}$ (1 m, mit S1 + Dämmung) [dB(A)] | **59,0** | 44,6 | 54,2 | 52,2 |

### Auslegungsfazit Gas- & Warmwasserseite
1. **Rohrbündel-Gasvorwärmer (`E-101A/B`):** Maximalbedarf $782,4\text{ kW} \times 1,20$ (15 % Fouling + 5 % Wärmeverlust) $= 938,9\text{ kW} \to$ gewählt **`950 kW` Nennleistung** (`HEAT Gas Technologies GVW-950`, $LMTD = 70,2\text{ K}$, $U = 580\text{ W/(m}^2\cdot\text{K)}$, $F = 0,92 \implies A_{\text{erf}} = 25,1\text{ m}^2 \to$ gewählt **$30,0\text{ m}^2$**).
2. **Warmwasser-Hydraulik innerhalb Liefergrenze (`BL-WW-VL/RL`):** Auslegungsstrom $45,0\text{ m}^3/\text{h}$ ($12,72\text{ kg/s}$), durchgängig **DN 100** ($v = 1,39\text{ m/s} \le 2,0\text{ m/s}$), Druckverlust innerhalb Liefergrenze $\Delta p_{\text{WW,ges}} = 0,703\text{ bar}$ (Rohr/Armaturen 0,153 + WT 0,250 + TCV 0,300 bar). Temperaturregelventil **`TCV-201A/B`** (`Samson Typ 3241 DN 100 PN 16`, $K_{vs} = 125\text{ m}^3/\text{h}$, Auslegungsöffnung 66,3 %).
3. **Gasseitiger Druckverlust (Fall B, ohne Reglerdrosselung):** Sauberer Filter $\Delta p = 0,840\text{ bar}$, verschmutzter Filter ($\Delta p_F = 0,50\text{ bar}$) $\Delta p = 1,290\text{ bar} \implies$ verbleibender Regler-Vordruck $38,71\text{ bar(ü)} \gg 30,0\text{ bar(ü)}$ (Reserve $8,71\text{ bar}$).
4. **Regler-Stellverhältnis & Schallschutz:** Mit dem `HON 512 DN 100/200` ($K_G = 7.810\text{ m}^3/\text{(h}\cdot\text{bar)}$ inkl. integriertem S1-Lochkegel-Schalldämpfer) liegt die Ventilöffnung über alle Betriebsfälle im optimalen Regelbereich **9,7 % – 49,9 %** (Stellverhältnis 5,2 : 1). Der Schalldruckpegel reduziert sich von $84,0\text{ dB(A)}$ (blank) durch S1-Schalldämpfer ($-15\text{ dB}$) und 60 mm Akustikdämmung ($-10\text{ dB}$) auf **$59,0\text{ dB(A)}$** in 1 m Abstand.

---

## 3. Druckstaffelung nach DVGW G 491 / DIN EN 12186

| Stufe | Einrichtung / Tag | Druckwert [bar(ü)] | Funktion |
| :---: | :--- | :---: | :--- |
| 1 | Soll-Ausgangsdruck Arbeitsregler (`PCV-101A/B`) | **30,0** | Normalbetrieb (AC 2,5 / SG 5, Schließdruck $\le 31,5\text{ bar}$) |
| 2 | Ansprechdruck Monitorregler (`PCV-102A/B`) | **32,0** | Stoßfreie Übernahme bei Ausfall des Arbeitsreglers |
| 3 | Öffnungsdruck SBV (`PSV-101A/B`) | **33,5** | Leckgas- und Druckstoßentlastung (Ausblasekamin $Z = 3,8\text{ m}$) |
| 4 | Oberer Ansprechdruck SAV (`SSV-101A/B`, $p_{dso}$) | **35,0** | Zwangsgesteuerte, dichte Absperrung ($\le MOP_d = 36,0\text{ bar}$) |
| 5 | Unterer Ansprechdruck SAV (`SSV-101A/B`, $p_{dsu}$) | **22,0** | Rohrbruchsicherung (mit Start-Bypass) |
| 6 | Auslegungsdruck Ausgangsseite ($PS_d$ / $MIP_d$) | **40,0** ($MIP_d = 39,6$) | Nenndruckstufe **PN 40** (Eingang: $PS_u = 63,0\text{ bar}$, **PN 63**) |
| W-1 | Betriebsdruck Warmwasserkreislauf | **3,5** | Normale externe Warmwasserversorgung (PN 16) |
| W-2 | Ansprechdruck W-SAV (`SSV-201` VL & `SSV-202` RL) | **8,0** | Sofortige Absperrung bei Gasübertritt im Vorwärmer (HON 790, $PS = 160\text{ bar}$) |
| W-3 | Öffnungsdruck Gasübertritts-Entgasung (`PSV-201`) | **10,0** | Sichere Abführung eingedrungenen Gases über Ausblasekamin |

---

## 4. Wanddickenberechnung nach DIN EN 13480-3

Formel: $e = \frac{p \cdot D_o}{2 \cdot f \cdot z + p}$, Bestellwanddicke $e_{\text{ord}} = \frac{e + c_0}{1 - c_1}$ mit $c_0 = 1,0\text{ mm}$ Korrosionszuschlag, $c_1 = 12,5\,\%$ Fertigungstoleranz, $z = 1,0$ (nahtlos EN 10216). Zulässige Spannung bei $100\,^\circ\text{C}$: P355NL1 $f = 202,67\text{ MPa}$, P235GH $f = 132,0\text{ MPa}$.

| Rohrklasse | DN | PN | $PS$ [bar] | $D_o$ [mm] | Werkstoff | $e_{\text{calc}}$ [mm] | $e_{\text{ord}}$ [mm] | **Gewählt $t$ [mm]** | $D_i$ [mm] | DGRL-Kat. | Status |
| :--- | :---: | :---: | :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `G-63-200` | 200 | 63 | 63 | 219,1 | P355NL1 | 3,35 | 4,98 | **8,0** | 203,1 | Kat. III | OK |
| `G-63-100` | 100 | 63 | 63 | 114,3 | P355NL1 | 1,75 | 3,14 | **5,0** | 104,3 | Kat. III | OK |
| `G-40-200` | 200 | 40 | 40 | 219,1 | P355NL1 | 2,14 | 3,59 | **6,3** | 206,5 | Kat. III | OK |
| `G-40-50` | 50 | 40 | 40 | 60,3 | P355NL1 | 0,59 | 1,82 | **3,6** | 53,1 | Kat. II | OK |
| `W-63-100` | 100 | 63 | 63 | 114,3 | P355NL1 | 1,75 | 3,14 | **5,0** | 104,3 | Kat. I | OK |
| `W-16-100` | 100 | 16 | 16 | 114,3 | P235GH | 0,69 | 1,93 | **3,6** | 107,1 | Art. 4 Abs. 3 | OK |
| `W-63-25` | 25 | 63 | 63 | 33,7 | P355NL1 | 0,52 | 1,73 | **3,2** | 27,3 | Kat. I | OK |

---

## 5. Skid-Konzept, Transportfähigkeit & Grobstatik (Standort Rinchnach)

### 5.1 Modulares Teilungs- & Transportkonzept (Begründung nach StVZO)
Eine monolithische 2×100 %-Skid-Anlage in DN 200 inkl. Warmwasser-Verteiler/W-SAV-Station und ausreichendem Wartungsgang zwischen den Schienen (1.600 mm Achsabstand) erfordert eine Gesamtbreite von **4,40 m** und überschreitet damit die zulässige LKW-Standardtransportbreite nach § 32 StVZO (**2,55 m**) erheblich.
- **Lösung:** Längsteilung entlang der Mittelachse (`Y = 0`) in **zwei werksseitig vollständig verrohrte, geprüfte und schraubbare Skid-Module**:
  - **`SKID-01A`:** $8,80\text{ m} \times 2,40\text{ m}$ ($\le 2,55\text{ m}$ StVZO!), Trockenmasse **6.120 kg** — umfasst Schiene A, Warmwasser-/W-SAV-Verteiler bis Liefergrenze Gegenflansch und ATEX-Feld-Schaltschrank `JB-01`.
  - **`SKID-01B`:** $8,80\text{ m} \times 2,00\text{ m}$ ($\le 2,55\text{ m}$ StVZO!), Trockenmasse **5.380 kg** — umfasst Schiene B und die Sammler-Hälften.
- **Vorteil:** Standard-LKW-Transport ohne Schwer-/Sondertransportgenehmigung (§ 70 StVZO) bis Rinchnach; vor Ort einfache Verschraubung beider Rahmen auf dem Betonfundament (`FUND-01`: $9,80 \times 5,40 \times 0,30\text{ m}$) und Herstellung von nur **4 Flansch-Koppelstellen** (Eingangssammler, Ausgangssammler, WW-VL/RL zu `E-101B`).
- **Rohrmittenhöhe (Centerline):** Exakt **`800 mm` über OK Fundament (`Z = 0`)**. Rahmenbauhöhe **HEB 200** (`Z = 0..200 mm`, Gitterrost-Oberkante `200 mm`), Rohrlager- und Sattelhöhe `600 mm` bis Centerline (genügend Bodenfreiheit unter DN-200-PN-63-Flanschen $D_a = 415\text{ mm}$ und WT-Mantel $D_a = 508\text{ mm}$).

### 5.2 Standortlasten & Grobstatik-Nachweis
- **Standort:** Rinchnach (ca. 565 m ü. NN), Schneelastzone 3 ($s_k = 2,81\text{ kN/m}^2$ nach DIN EN 1991-1-3/NA), Windlastzone 1 ($q_p = 0,50\text{ kN/m}^2$), Erdbebenzone 0, Umgebungstemperatur $-20\,^\circ\text{C}$ bis $+35\,^\circ\text{C}$.
- **Kranhub-Nachweis (`SKID-01A`, 6,12 t, Dynamikfaktor 1,5, Spannweite 6,6 m zwischen 4 Anschlagösen):**
  - Biegespannung HEB 200 (S355J2): $\sigma_b = 47,4\text{ MPa} \ll 235\text{ MPa}$ zul. (Auslastung 20 %) — **OK**.
  - Durchbiegung beim Hub: $f_{\max} = 10,2\text{ mm} < L/300 = 22,0\text{ mm}$ — **OK**.
  - Last je Anschlagöse (konservativ 3-von-4 tragend, $60^\circ$ Neigung): $F_{\text{Öse}} = 34,7\text{ kN} \implies$ **4× Anschlagöse WLL 5 t (50 kN)** je Modul — **OK**.
- **Bodenpressung Fundament (`FUND-01`, inkl. 12,18 t Betriebsgewicht + Beton + Schneelast):** $12,1\text{ kN/m}^2 \ll 150\text{ kN/m}^2$ zul. — **OK**.

---

## 6. Annahmenregister

| ID | Bereich | Getroffene Annahme | Begründung / Normbezug |
| :-: | :--- | :--- | :--- |
| A-01 | Gasbeschaffenheit | Referenzzusammensetzung Erdgas H: 91,5 % CH₄, 4,5 % C₂H₆, 1,0 % C₃H₈, 0,3 % n-C₄H₁₀, 1,7 % N₂, 1,0 % CO₂ | Liefert $W_{s,n} = 14,65\text{ kWh/Nm}^3$ (mittig im DVGW G 260 Band 13,6–15,7 kWh/Nm³) |
| A-02 | Druckstufen | Eingang **PN 63** ($PS = 63\text{ bar}$), Ausgang **PN 40** ($MOP_d = 36\text{ bar}, PS = 40\text{ bar}$) | Wirtschaftliche, normgerechte Abstufung nach DVGW G 491; PN 63 deckt $p_{1,\max} = 60\text{ bar}$ ohne unzulässiges Derating bei P355NL1 ab |
| A-03 | Sicherheitskette | Monitorregler + Arbeitsregler + SAV + Leckgas-SBV je Schiene | Standard für hochverfügbare HD-GDRA $> 16\text{ bar}$ nach DVGW G 491 / EN 12186 (zwei unabhängige Sicherheitseinrichtungen) |
| A-04 | Wärmeträger | 40 Vol.-% Ethylenglykol / 60 Vol.-% VE-Wasser (Gefrierpunkt $-26,7\,^\circ\text{C}$) | Sicherer passiver Frostschutz für Rinchnach ($-20\,^\circ\text{C}$), insbesondere für Standby-Schiene B (DVGW G 499) |
| A-05 | Warmwasser-Betriebsdruck | $p_{\text{WW,Betr}} = 3,5\text{ bar(ü)}$, externes Netz PN 16, W-SAV-Auslösung bei $8,0\text{ bar(ü)}$ | Typischer Fernwärme-/Heizkreisdruck; W-SAV HON 790 ist gasübertrittsfest bis $PS = 160\text{ bar}$ |
| A-06 | Wärmetauscher-Auslegung | Sicherheitszuschlag +20 % (15 % Fouling, 5 % Verlust), $U = 580\text{ W/(m}^2\cdot\text{K)}$ | Branchenüblicher Gesamtwärmedurchgang für Hochdruck-Erdgas (60 bar, Rohrseite) gegen Wasser-Glykol (Mantelseite) |
| A-07 | Beispielfirma | Auftraggeber: *Bayerwald Gasnetz GmbH*, Planer: *AlpenGas Anlagenbau GmbH* | Für normgerechte Schriftfelder nach DIN EN ISO 7200 |
| A-08 | Erdbodenüberdeckung | Unterirdische Pipeline-Anbindung auf $Z = -1200\text{ mm}$ unter OKF | Frostfreie Verlegetiefe im Bayerischen Wald ($\ge 1,0\text{ m}$ Überdeckung nach DVGW G 463) |
