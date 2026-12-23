# Rohrklassen-, Werkstoff-, Korrosionsschutz- & Dämmspezifikation

**Projekt:** Gasdruckregelanlage (GDRA) Rinchnach in Skidbauweise (2 × 100 %)  
**Dokument-Nr.:** GDRA-RIN-09-PIP-001 | **Revision:** 0 | **Datum:** 23.12.2026  
**Maßgebliche Regelwerke:** DIN EN 13480-2/-3:2024, DVGW G 491:2022-07, DVGW G 499:2026-02, DIN EN 1092-1:2018-12, ASME B16.5, DIN EN ISO 12944, AGI Q 151

---

## 1. Übersicht der Rohrklassen (Piping Class Index)

Alle Rohrleitungen der GDRA Rinchnach sind eindeutig fünf Rohrklassen zugeordnet. Die Zuordnung ist durchgängig im R&I-Fließbild (`02_fliessbild/ri_fliessbild.pdf`), in der Rohrisometrie (`06_isometrie/isometrie_strang_a.pdf`) und im Mengengerüst (`07_listen/armaturen_geraeteliste.xlsx`) hinterlegt.

| Rohrklasse | Medium / Einsatzbereich | Auslegungsdruck $DP$ [bar(ü)] | Auslegungstemp. $TS$ [°C] | Druckstufe (PN / Class) | Grundwerkstoff Rohr | Kerbschlagarbeit (Kaltzaehigkeit) | Korrosionszuschlag $c_0$ [mm] | Prüfdruck $STP$ [bar(ü)] |
| :-: | :--- | :-: | :-: | :-: | :--- | :--- | :-: | :-: |
| **`G100-CS`** | Erdgas H Hochdruckseite (`TI-01` bis Austritt Inline-Schalldämpfer `S-101/201`, Kondensat) | 63,0 | $-20$ / $+100$ | **PN 100** (Armaturen-Schnittstelle tw. Class 600) | P355NL1 (EN 10216-3) / L360NB (EN 10208-2) | $\ge 27\text{ J}$ bei $-40\,^\circ\text{C}$ (EN 10216-3) | 1,0 | **90,0** |
| **`G40-CS`** | Erdgas H Niederdruckseite (Austritt `S-101/201` bis `TI-02` unterirdisch) | 40,0 | $-20$ / $+80$ | **PN 40** (Armaturen-Schnittstelle tw. Class 300) | P355NL1 (EN 10216-3) / L360NB (EN 10208-2) | $\ge 27\text{ J}$ bei $-40\,^\circ\text{C}$ | 1,0 | **57,2** |
| **`G16-VN`** | Entspannungs-, SBV-Abblase- und Kaminleitungen (`PSV-101/201`, `PSV-301/401`, `TI-05A/B`) | 40,0 (bis SBV) / 16,0 (Kamin) | $-20$ / $+60$ | **PN 40 / PN 16** | P355NL1 (EN 10216-3) | $\ge 27\text{ J}$ bei $-40\,^\circ\text{C}$ | 1,0 | **57,2 / 23,0** |
| **`W100-CS`** | Warmwasser 90/70 °C **HD-Abschnitt** (Vorwärmer-Mantel `W-101/201` $\leftrightarrow$ W-SAV `SDV-301/401`, Entgasungstopf `D-301/401`) | 63,0 | $-20$ / $+110$ | **PN 100** (voll gasdruckfest nach DVGW G 499!) | P355NL1 (EN 10216-3) | $\ge 27\text{ J}$ bei $-40\,^\circ\text{C}$ | 1,0 | **90,0** |
| **`W16-CS`** | Warmwasser 90/70 °C **ND-Abschnitt** (nach W-SAV über `TCV-301/401` & Sammler bis Gegenflansch `TI-03`/`TI-04`) | 16,0 | $-20$ / $+110$ | **PN 16** (Regelventil `TCV`: PN 40) | P265GH (EN 10216-2, Sonderanf. $-20\,^\circ\text{C}$) alt. P355NL1 | $\ge 27\text{ J}$ bei $-20\,^\circ\text{C}$ | 1,0 | **23,0** |

> **Wichtiger Auslegungshinweis (PN 63 ausgeschlossen):** Nach DIN EN 1092-1:2018-12 fällt der zulässige Druck für Schmiedestahlflansche P250GH in PN 63 bei $T = 100\,^\circ\text{C}$ auf **$58{,}5\text{ bar(ü)} < MOP_u = 60\text{ bar(ü)}$** ab. Daher ist auf der gesamten Hochdruckseite (`G100-CS` und `W100-CS`) zwingend **PN 100** (Flanschwerkstoff P355QH1 bzw. A350 LF2 bei Class 600) vorgeschrieben.

---

## 2. Detaillierte Rohrklassen-Blätter (Bauteilspezifikation)

### 2.1 Rohrklasse `G100-CS` (Gas HD – PN 100 / Class 600) & `W100-CS` (Warmwasser HD – PN 100)

| Bauteilgruppe | Nennweiten | Norm / Ausführung | Werkstoff | Zeugnis (EN 10204) |
| :--- | :--- | :--- | :--- | :-: |
| **Nahtlose Rohre** | DN 200: $219{,}1 \times 8{,}0\text{ mm}$<br>DN 100: $114{,}3 \times 6{,}3\text{ mm}$<br>DN 80 (`W100`): $88{,}9 \times 5{,}0\text{ mm}$<br>DN 25: $33{,}7 \times 3{,}2\text{ mm}$ | DIN EN 10216-3 (auf Skid) bzw.<br>DIN EN 10208-2 (Erdübergang `TI-01`) | P355NL1 (1.0566) /<br>L360NB (1.0582) | **3.1** (ab DN 200 / PED Kat. III/IV: **3.2** wo gefordert) |
| **Rohrbögen, T-Stücke, Reduzierungen** | DN 25 – DN 200 | DIN EN 10253-2, Typ B (volle Ausnutzung), $R = 1{,}5\,D$ | P355NL1 / WPHY 52 | **3.1** |
| **Vorschweißflansche** | DN 25 – DN 200 | DIN EN 1092-1 Typ 11 Form B1 (PN 100) bzw.<br>ASME B16.5 WN RF Class 600 (an HON 512 / HON 711) | P355QH1 (1.0571) /<br>ASTM A350 LF2 Cl. 1 | **3.1** |
| **Dichtungen** | DN 25 – DN 200 | Spiraldichtung (EN 1514-2) oder Kammprofildichtung (EN 1514-6) mit Graphitauflage, Innen-/Außenring 1.4571, **TA-Luft / VDI 2290** | 1.4571 / Reingraphit | **3.1** (Konformität TA-Luft) |
| **Schrauben & Muttern** | M16 – M36 | Stiftschrauben DIN 976 / ISO 4014 + 2 Muttern; tieftemperaturgeeignet | 25CrMo4 (1.7218) / ASTM A320 L7 + A194 Gr. 7, feuerverz./PTFE | **3.1** |
| **Impulsleitungen** | Ø $12 \times 1{,}5\text{ mm}$ | Nahtlose Präzisionsrohre EN 10216-5 + Doppelklemmringverschraubungen (Swagelok / Parker) | 1.4571 / 1.4404 (316Ti / 316L) | **3.1** |

**Flanschnorm-Koordination (Detail Engineering):** Die gewählten Regler- und SAV-Referenzarmaturen (`HON 711`, `HON 512`) sowie Hauptkugelhähne sind wahlweise mit Anschlussflanschen **DIN EN 1092-1 PN 100** oder **ASME B16.5 Class 600 RF** erhältlich. Der AN hat im Detail Engineering je Flanschpaarung strikte Normengleichheit sicherzustellen (vorzugsweise durchgängig EN 1092-1 PN 100 für Europa-Lagerverfügbarkeit oder gezielte Class 600-Gegenflansche direkt an den Reglern). Der **Spec Break PN 100 | PN 40** befindet sich exakt am Ausgangsflansch des Inline-Schalldämpfers `S-101` / `S-201`.

### 2.2 Rohrklasse `G40-CS` (Gas ND – PN 40 / Class 300) & `G16-VN` (Abblase-/Entspannungsleitungen)

| Bauteilgruppe | Nennweiten | Norm / Ausführung | Werkstoff | Zeugnis (EN 10204) |
| :--- | :--- | :--- | :--- | :-: |
| **Nahtlose Rohre** | DN 250: $273{,}0 \times 6{,}3\text{ mm}$<br>DN 200: $219{,}1 \times 6{,}3\text{ mm}$<br>DN 80 (`G16-VN`): $88{,}9 \times 3{,}6\text{ mm}$<br>DN 50 (`G16-VN`): $60{,}3 \times 3{,}6\text{ mm}$ | DIN EN 10216-3 (auf Skid) bzw.<br>DIN EN 10208-2 (Erdübergang `TI-02`) | P355NL1 (1.0566) /<br>L360NB (1.0582) | **3.1** |
| **Formstücke** | DN 50 – DN 250 | DIN EN 10253-2, Typ B, $R = 1{,}5\,D$ | P355NL1 | **3.1** |
| **Vorschweißflansche** | DN 50 – DN 250 | DIN EN 1092-1 Typ 11 Form B1 (PN 40 bzw. PN 16 an Trennflansch Ausblasekamin) | P355QH1 / P250GH (-20 °C) | **3.1** |
| **Dichtungen & Schrauben** | DN 50 – DN 250 | Kammprofil-/Graphitdichtung mit Spießblecheinlage (TA-Luft); Stiftschrauben 25CrMo4 / A320 L7 (Gas) bzw. A4-70 (Kamin) | 1.4571 / Graphit | **3.1** |

### 2.3 Rohrklasse `W16-CS` (Warmwasser ND – PN 16, inkl. Battery Limit `TI-03`/`TI-04`)

| Bauteilgruppe | Nennweiten | Norm / Ausführung | Werkstoff | Zeugnis (EN 10204) |
| :--- | :--- | :--- | :--- | :-: |
| **Nahtlose Rohre** | DN 100: $114{,}3 \times 3{,}6\text{ mm}$<br>DN 80: $88{,}9 \times 3{,}6\text{ mm}$<br>DN 20 (Bypass): $26{,}9 \times 2{,}6\text{ mm}$ | DIN EN 10216-2 (Sonderanforderung Kerbschlag $-20\,^\circ\text{C}$) oder einheitlich P355NL1 (EN 10216-3) | P265GH (1.0425) /<br>alt. P355NL1 | **3.1** |
| **Formstücke & Flansche** | DN 20 – DN 100 | EN 10253-2 Typ A/B; Vorschweißflansche EN 1092-1 Typ 11 Form B1 PN 16 (an `TCV-301/401`: PN 40!) | P250GH (1.0460) / P355QH1 | **3.1** |
| **Dichtungen & Schrauben** | DN 20 – DN 100 | Reingraphit mit Spießblech (EN 1514-1, glykolbeständig, $T \ge 120\,^\circ\text{C}$); Schrauben 8.8 feuerverzinkt oder A4-70 | Graphit / 1.4404 | **2.2 / 3.1** |
| **Gegenflansche `TI-03`/`TI-04`** | 2 × DN 100 PN 16 | Vorschweißflansch EN 1092-1 Typ 11 B1, Anschlusswanddicke $3{,}6\text{ mm}$, inkl. Dichtung & Schraubensatz | P250GH (1.0460) | **3.1** |

---

## 3. Tieftemperaturanforderungen Standort Rinchnach ($-20\,^\circ\text{C}$)

Aufgrund der Lage im Bayerischen Wald ($565\text{ m ü. NN}$, Wintertemperaturen bis $-20\,^\circ\text{C}$) sowie möglicher Joule-Thomson-Abkühlung bei Störfall/Anfahren (unbeheizter Fall A theoretisch $-17{,}1\,^\circ\text{C}$) gelten folgende verbindliche Werkstoffregeln:
1. Alle drucktragenden Gas- und HD-Warmwasserbauteile (Rohre, Formstücke, Flansche, Apparatemäntel, Armaturengehäuse) sind für eine **minimale Auslegungstemperatur $TS_{\min} = -20\,^\circ\text{C}$** (bzw. Prüftemperatur $-40\,^\circ\text{C}$ bei P355NL1) gemäß DIN EN 13480-2 Anhang B nachzuweisen.
2. Für den Skid-Stahlbau (HEB 200 Grundrahmen, Hebeösen, Knotenbleche) ist zwingend **S355J2+N** ($27\text{ J}$ bei $-20\,^\circ\text{C}$, DIN EN 10025-2) einzusetzen; Baustahl S235JR ist ausschließlich für nicht-tragende Nebenteile (z. B. Gitterroste) zulässig.
3. Alle Elastomerdichtungen in Reglern, SAV, W-SAV (`HON 790`) und Kugelhähnen müssen für **$-20\,^\circ\text{C}$ bis $+110\,^\circ\text{C}$** sowie bei Warmwasserkontakt für **Monoethylenglykol (40 Gew.-%) + Korrosionsinhibitoren** (z. B. EPDM-Peroxid / HNBR tieftemperaturbeständig) freigegeben sein.

---

## 4. Korrosionsschutz & Beschichtung (DIN EN ISO 12944)

Aufgrund der Außenaufstellung im Mittelgebirgsklima (Streusalz-/Tauwassereinfluss, hohe Luftfeuchte, Schneelast) wird Korrosivitätskategorie **C4 (hoch)** mit **Schutzdauer H (> 15 Jahre)** nach DIN EN ISO 12944-5 vorgeschrieben:

| Bauteilbereich | Oberflächenvorbereitung | Beschichtungssystem | Sollschichtdicke (DFT) | Farbton (Farbkennzeichnung DIN 2403) |
| :--- | :--- | :--- | :-: | :--- |
| **Skid-Stahlbau (HEB 200, Stützen, Halter)** | Feuerverzinkung nach DIN EN ISO 1461 ($\ge 85\,\mu\text{m}$) + Sweep-Strahlen | Duplex-System: 1 × 2K-EP-Haftgrund + 1 × 2K-EP-Zwischen + 1 × 2K-PUR-Decklack | Verz. $\ge 85\,\mu\text{m}$ + $160\,\mu\text{m}$ Lack | RAL 7016 (Anthrazitgrau) / RAL 7035 |
| **Gasleitungen & Apparate ungedämmt (bis $+100\,^\circ\text{C}$)** | Strahlen Sa 2½ (ISO 8501-1), Rauheit $R_z = 40\text{–}70\,\mu\text{m}$ | 1 × 2K-EP-Zinkstaub ($70\,\mu\text{m}$) + 1 × 2K-EP-Eisenglimmer ($120\,\mu\text{m}$) + 1 × 2K-PUR-Decklack ($60\,\mu\text{m}$) | **$\ge 250\,\mu\text{m}$** | **RAL 1021 (Rapsgelb)** – Erdgas (DIN 2403) |
| **Rohre & Apparate unter Dämmung (CUI-Schutz)** | Strahlen Sa 2½ | 2 × 2K-EP-Phenolharz / temperaturbeständige CUI-Beschichtung (bis $150\,^\circ\text{C}$) | **$\ge 200\,\mu\text{m}$** | Oxidrot / Grau (unter Alublechmantel) |
| **Erdübergänge (`TI-01` & `TI-02` bis $+300\text{ mm}$ ü. OKF)** | Strahlen Sa 2½ | Werkseitige 3-Schicht-PE-Umhüllung (DIN 30670) bzw. PUR/EP-Dickschichtumhüllung (DIN EN 10290) + Schutzrohr bei Fundamentdurchführung | $\ge 2{,}5\text{ mm}$ (PE) | Schwarz / Gelb; Übergangsbereich mit Schrumpfmanschette |
| **Ausblasekamine (`TI-05A/B`)** | Feuerverzinkung DIN EN ISO 1461 | Feuerverzinkt, optional Decklackierung | $\ge 85\,\mu\text{m}$ | Verzinkt + Warnmarkierung oben |

---

## 5. Wärme- und Schallschutz-Dämmung (AGI Q 151 / VDI 2055)

Alle Dämmungen sind für **Außenaufstellung** wasserdicht, schneelastsicher und UV-beständig mit einem **Stucco- oder Glatt-Aluminiumblechmantel** ($t = 0{,}8\text{ mm}$ bei Rohren, $t = 1{,}0\text{ mm}$ bei Apparaten, überlappend gefalzt, Silikon-abgedichtet, tiefste Stellen mit Kondensatablaufbohrungen) auszuführen:

1. **Gasvorwärmer `W-101` / `W-201`:** **$60\text{ mm}$** nichtbrennbare Mineralwolle-Drahtnetzmatte (Euroklasse A1, hydrophobiert, chloridarm nach AGI Q 132 für Edelstahl-Stutzen, $\lambda_{50\,^\circ\text{C}} \le 0{,}040\text{ W/(m}\cdot\text{K)}$) + Alublechmantel $1{,}0\text{ mm}$. Stutzen, Typenschild (ausgeführt auf Stiel!), Entlüftung und Entleerung bleiben frei zugänglich.
2. **Warmwasserleitungen DN 80 / DN 100 (`W100-CS`, `W16-CS`):** **$40\text{ mm}$** Mineralwolle-Rohrschale (hydrophobiert, $\lambda \le 0{,}038\text{ W/(m}\cdot\text{K)}$) + Alublechmantel $0{,}8\text{ mm}$ mit grüner Medienkennzeichnung nach DIN 2403 (Pfeile Vorlauf 90 °C / Rücklauf 70 °C). Armaturen (`W-SAV`, `TCV`, Handkugelhähne) erhalten abnehmbare, spannverschlussgesicherte Dämmkappen; die Auslösemechanik und optische Stellungsanzeige der W-SAV (`HON 790`) müssen jederzeit frei einsehbar und zugänglich bleiben!
3. **Akustikdämmung Gas-Niederdruckseite (DN 200 & DN 250 oberirdisch ab `PCV-101/201` bis Erdübergang `TI-02`):** **$50\text{ mm}$** schwergewichtige Schallschutz-Mineralwolle ($\rho \ge 100\text{ kg/m}^3$) + $2\text{ mm}$ Schwerschichtfolie / $1{,}0\text{ mm}$ Alublechmantel (**Körperschall-entkoppelt**, Einfügungsdämmmaß $\ge 8\text{ dB(A)}$ bei $4\text{–}8\text{ kHz}$ nach DIN EN ISO 15665 Klasse B2). Alle Rohrhalterungen im Akustikbereich erhalten elastische Schallschutz-Rohrschellen / Gummi-Metall-Einlagen.
