# Fundamentlasten, Standortbedingungen & Transport-/Hebekonzept

**Projekt:** Gasdruckregelanlage (GDRA) Rinchnach in Skidbauweise (2 × 100 %)  
**Dokument-Nr.:** GDRA-RIN-09-CIV-001 | **Revision:** 0 | **Datum:** 23.12.2026  
**Maßgebliche Regelwerke:** DIN EN 1991-1-3/NA (Schnee), DIN EN 1991-1-4/NA (Wind), DIN EN 1998-1/NA (Erdbeben), DIN EN 1993-1-1, DIN 1045 / EN 206, § 32 / § 70 StVZO  
**Rechnerische Grundlage:** `01_auslegung/calc_04_skid_lasten_transport.py`, `01_auslegung/design_data.json`, `07_listen/armaturen_geraeteliste.xlsx`

---

## 1. Standortdaten & Einwirkungen Rinchnach (Bayerischer Wald)

| Standortparameter | Auslegungswert | Norm / Quelle |
| :--- | :--- | :--- |
| **Standort & Höhenlage** | Rinchnach (94269, Lkr. Regen, Bayern), ca. **$565\text{ m ü. NN}$** | Projektvorgabe (`spec.md`) |
| **Umgebungstemperatur** | **$-20\,^\circ\text{C}$ bis $+40\,^\circ\text{C}$** (Außenaufstellung ungeschützt) | Mittelgebirgsklima Bayerischer Wald |
| **Frosttiefe Boden** | **$\ge 1{,}20\text{ m}$** unter Geländeoberkante (GOK) | Maßgebend für Frostschürze & Rohrdeckung |
| **Schneelastzone** | **Zone 3** ($s_k = 2{,}81\text{ kN/m}^2$ am Boden; Skid/Dach $\mu_1 = 0{,}8 \implies 2{,}25\text{ kN/m}^2$) | DIN EN 1991-1-3/NA (Landkreis Regen, 565 m) |
| **Windlastzone** | **Zone 1** (Binnenland Bayern, $q_p = 0{,}65\text{ kN/m}^2$, $v_{b,0} = 22{,}5\text{ m/s}$) | DIN EN 1991-1-4/NA |
| **Erdbebenzone** | **Zone 0** (kein besonderer Erdbebennachweis erforderlich) | DIN EN 1998-1/NA |

---

## 2. Gewichtsbilanz der Gesamtanlage (Bottom-Up MTO-Abgleich)

Die folgende Gewichtsbilanz ist zu 100 % mit der Excel-Stückliste (`07_listen/armaturen_geraeteliste.xlsx`) und der 2D-Draufsicht (`05_zeichnungen_2d/draufsicht.pdf`) abgeglichen:

| Baugruppe / Modul | Stahlbau & Halter [kg] | Apparate trocken [kg] | Armaturen [kg] | Rohrleitung, Flansche, Dämmung, EMSR [kg] | **Summe trocken (Transport) [kg]** | **Summe Betrieb (inkl. Glykol) [kg]** | **Summe Hydrotest (voll Wasser) [kg]** |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| **Skid-Modul A** (Schiene A + WW-Sammler) | 4.033 | 1.930 | 1.193 | 1.403 | **8.559** | **8.889** | **9.394** |
| **Skid-Modul B** (Schiene B) | 4.033 | 1.930 | 1.193 | 1.312 | **8.468** | **8.798** | **9.303** |
| **Loselieferung** (Sammler-/Erdübergangs-Spools, `HV-001/002`, `IS-001/002`, Kamine) | 129 | 470 | 625 | 1.041 | **2.265** | **2.305** | **2.755** |
| **GESAMTANLAGE GDRA RINCHNACH** | **8.195** | **4.330** | **3.011** | **3.756** | **19.292** | **19.992** | **21.452** |

*Erläuterung der Füllmassen:*
- **Betriebsfüllung (+700 kg):** $2 \times 250\text{ kg}$ Wasser-Glykol in den Vorwärmer-Mänteln `W-101/201` + $2 \times 15\text{ kg}$ in den Entgasungstöpfen `D-301/401` + $170\text{ kg}$ in den WW-Rohrleitungen (Gasfüllung $< 25\text{ kg}$, vernachlässigbar).
- **Hydrotest-Zusatzmasse (+1.460 kg über Betrieb):** Vollständige Wasserfüllung der Gas-Filter, Vorwärmer-Rohrbündel und Gasleitungen DN 200/250 bei gleichzeitiger Prüfung.

---

## 3. Fundamentkonzept & Charakteristische Fundamentlasten (Bauseitige Bauplanung AG)

### 3.1 Geometrie & Bauausführung des Betonfundaments
- **Grundfläche:** **$14{,}40\text{ m} \times 5{,}90\text{ m} = 84{,}96\text{ m}^2$** (Koordinaten $X = -1.400$ bis $+13.000\text{ mm}$, $Y = -2.950$ bis $+2.950\text{ mm}$; umlaufend mind. $500\text{ mm}$ Randabstand außerhalb der Skid-Rahmen bzw. $400\text{ mm}$ hinter den Erdübergangs-Steigleitungen).
- **Plattendicke & Frostschürze:** Flache Stahlbeton-Bodenplatte **$d = 400\text{ mm}$** ($Z = 0$ bis $-400\text{ mm}$) mit umlaufender **Frostschürze bis $Z = -1.200\text{ mm}$** ($b = 400\text{ mm}$) gegen Bodenfrost im Bayerischen Wald.
- **Betonvolumen & Betonqualität:** **$43{,}4\text{ m}^3$** (Platte $34{,}0\text{ m}^3$ + Frostschürze $9{,}4\text{ m}^3$), Betongüte **C30/37**, Expositionsklassen **XC4 / XF3 / XA1** (Frost-Taumittel-Widerstand außen), Bewehrung B500B, Ebenheitstoleranz OKF nach DIN 18202 Tabelle 3 Zeile 4 ($\le 5\text{ mm}$ auf $4\text{ m}$), leichtes Oberflächengefälle $0{,}5\text{–}1{,}0\,\%$ nach außen außerhalb der Skid-Auflagerstreifen.
- **Rohrdurchführungen:** Lokale Aussparung der Frostschürze bzw. Schutzrohre DN 350 / DN 400 an den unterirdischen Gas-Anbindungen `TI-01` ($X = -1.000, Y = 0, Z = -1.200\text{ mm}$) und `TI-02` ($X = +12.600, Y = 0, Z = -1.200\text{ mm}$).

### 3.2 Charakteristische Einwirkungen auf Bodenplatte & Baugrund

| Lastkomponente | Charakteristischer Wert | Richtung | Verteilung / Bemerkung |
| :--- | :-: | :-: | :--- |
| **Eigengewicht Stahlbetonfundament ($43{,}4\text{ m}^3$)** | **$1.085{,}0\text{ kN}$** | vertikal ($\downarrow$) | Gleichmäßig über $84{,}96\text{ m}^2$ |
| **Anlagengewicht Betrieb (inkl. Wasser-Glykol)** | **$196{,}1\text{ kN}$** | vertikal ($\downarrow$) | Über 6 HEB 200-Längsträger (Skid A & B) + 2 Rohrstützen Ein-/Ausgang |
| **Anlagengewicht Hydrotest (nicht gleichzeitig mit max. Schnee)** | **$210{,}4\text{ kN}$** | vertikal ($\downarrow$) | Kurzzeitlast bei Baustellenprüfung (falls nicht bereits im Werk geprüft) |
| **Schneelast Rinchnach (Zone 3, $2{,}25\text{ kN/m}^2$)** | **$191{,}3\text{ kN}$** | vertikal ($\downarrow$) | Vollflächig auf Fundament & Skid angesetzt |
| **Windlast quer zur Skidanlage (Zone 1, $q_p = 0{,}65\text{ kN/m}^2$)** | **$9{,}9\text{ kN}$** | horizontal ($\rightarrow$) | Angriffsfläche $A_{\text{proj}} \approx 12{,}7\text{ m}^2$ (Skid + Apparate + Kamine), $c_f = 1{,}2$ |
| **Gesamtvertikallast Betrieb + Beton + Schnee** | **$1.472{,}4\text{ kN}$** | vertikal ($\downarrow$) | Maßgebende charakteristische Gebrauchskombination |
| **Resultierende mittlere Bodenpressung $\sigma_{0,k}$** | **$17{,}3\text{ kN/m}^2$** | vertikal | **Unkritisch:** $\ll 150\text{ kN/m}^2$ (typische zulässige Bodenpressung tragfähiger Verwitterungsboden / Granitgrus Bayerischer Wald – Auslastung $11{,}6\,\%$) |

### 3.3 Verankerung Skid auf Betonfundament
- **Ankerkonzept:** **16 × Schwerlastanker M20** (Edelstahl **A4-70**, z. B. Hilti HST3-R M20×220 oder Verbundanker HVU2/HAS-U), aufgeteilt auf **8 Anker je Skid-Modul** entlang der beiden äußeren HEB 200-Längsträger ($X = 1.300 / 4.200 / 7.400 / 10.300\text{ mm}$).
- **Längenausdehnung & Unterfütterung:** Ausrichtung der Skid-Rahmen über Unterlegbleche (Edelstahl 1.4301) und vollflächige bzw. punktweise schwindfreie Vergussmörtel-Unterfütterung (Pagel V1/50 o. ä., $20\text{–}30\text{ mm}$) nach dem Ausrichten.

---

## 4. Modulares Transport-, Verlade- & Kran-Hebekonzept

### 4.1 StVZO-konforme Modularisierung (Kein Sondertransport!)
Durch die symmetrische Längsteilung der 2 × 100 %-Anlage in zwei eigenständige, voll verrohrte Skid-Module (**Skid A** und **Skid B**) mit einem zentralen Montage-Trennfugenspalt von $100\text{ mm}$ ($Y = -50$ bis $+50\text{ mm}$) wird die maximale gesetzliche Transportbreite ohne Ausnahmegenehmigung eingehalten:

| Transportparameter | Skid-Modul A | Skid-Modul B | Grenzwert Standard-LKW (§ 32 StVZO) | Status |
| :--- | :-: | :-: | :-: | :-: |
| **Transportlänge $L$** | $10.000\text{ mm}$ | $10.000\text{ mm}$ | $13.600\text{ mm}$ (Sattelauflieger) | **OK** |
| **Transportbreite $B$** | **$2.400\text{ mm}$** | **$2.400\text{ mm}$** | **$2.550\text{ mm}$** | **OK (kein § 70!)** |
| **Transporthöhe $H$** (ohne Kamin-Oberteil) | **$2.150\text{ mm}$** | **$2.150\text{ mm}$** | $\le 2.750\text{ mm}$ (bei $1{,}25\text{ m}$ Ladehöhe $\le 4{,}0\text{ m}$ ges.) | **OK** |
| **Transportmasse trocken** | **$8.559\text{ kg}$** | **$8.468\text{ kg}$** | $24.000\text{ kg}$ Nutzlast | **OK (35,7 %)** |
| **Schwerpunkt-X (CoG ab $X = 0$)** | $5.744\text{ mm}$ ($\Delta X = -56\text{ mm}$ ab Rahmenmitte $5.800\text{ mm}$) | $\approx 5.750\text{ mm}$ | Zentrisch zwischen Hebeösen | **Ausgewogen!** |

- **Demontierte Transportteile (Beipack auf denselben 2 Sattelzügen):**
  - **Sattelzug 1 (Skid A, $8{,}56\text{ t}$ + Beipack $1{,}15\text{ t} = 9{,}71\text{ t}$):** Eingangs-Erdübergangs-Spool (`TI-01` + `IS-001` + `HV-001`), Eingangs-Verteiler-Querspool, Ausblasekamin-Oberteil `TI-05A` (Flanschtrennung bei $Z = +2.000\text{ mm}$), Schwerlastanker.
  - **Sattelzug 2 (Skid B, $8{,}47\text{ t}$ + Beipack $1{,}12\text{ t} = 9{,}59\text{ t}$):** Ausgangs-Erdübergangs-Spool (`HV-002` + `IS-002` + `TI-02`), Ausgangs-Sammler-Querspool, WW-Querverbindungsspools (`A` $\leftrightarrow$ `B`), Ausblasekamin-Oberteil `TI-05B`.

### 4.2 Krananschlag- & Hebeösen-Auslegung
- **Anzahl & Anordnung:** **4 angeschweißte Hebeösen (Padeyes)** je Skid-Modul an den äußeren HEB 200-Längsträgern (Koordinaten $X = 1.650\text{ mm}$ und $X = 9.950\text{ mm}$, $Y = \pm 2.450 / \pm 50\text{ mm}$ – kollisionsfrei zu `JB-01/02` im 3D-Modell nachgewiesen!).
- **Bemessungskraft je Hebeöse:** Bei konservativem **Dynamik-/Schrägzug- & Ungleichverteilungsfaktor $f_{\text{dyn}} \cdot f_{\text{skew}} = 1{,}62$** (Traganteil von 3 aus 4 Ösen + Schrägzug $60^\circ$) ergibt sich $F_{\text{des}} = 34{,}1\text{ kN}$ je Öse $\implies$ **Mindest-Tragfähigkeit (WLL) je Hebeöse $\ge 3{,}5\text{ t}$** (Prüflast $2 \times \text{WLL} = 7{,}0\text{ t}$, 100 % MT-geprüft).
- **Kranempfehlung Baustelle Rinchnach:** 4-Strang-Anschlaggeschirr über **Hebe-Traverse** (Vermeidung von Querbiegekräften auf die Gasleitungen) mit einem **60–80 t Mobilkran** (abhängig von Ausladung der Baustellenzufahrt; bei $12\text{ m}$ Ausladung reichen $< 10\text{ t}$ Hakenlast).

---

## 5. Vor-Ort-Montageablauf (Grobkonzept Baustelle)
1. **Tag 1:** Abnahme Ebenheit & Achsmaß Betonfundament; Einheben von **Skid A** und **Skid B** per Mobilkran; Ausrichten auf 100 mm Mittelspalt, Verbolzen der Modul-Verbindungslaschen, Setzen der 16 Schwerlastanker M20 A4 und Vergießen.
2. **Tag 2–3:** Montage der vorgefertigten Loseliefer-Spools (Gas-Eingangs-/Ausgangssammler, WW-Querspools, Erdübergangsbögen `TI-01`/`TI-02`, Ausblasekamin-Oberteile `TI-05A/B`), Dichtungskontrolle mit Drehmomentprotokoll.
3. **Tag 4–5:** Bauseitige Anbindung an Gas-Zubringer/-Abgang (`TI-01`/`TI-02`), WW-Gegenflansche (`TI-03`/`TI-04`), Stammkabel (`TI-07`) und Erdung (`TI-08`); Dichtheitsprüfung, Spülen/Inertisieren und Warm-Inbetriebnahme (SAT).
