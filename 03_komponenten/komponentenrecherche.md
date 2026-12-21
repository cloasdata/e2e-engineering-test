# Komponentenrecherche – Reale Marktkomponenten für die GDRA Rinchnach

> **Konsistenzhinweis:** Alle Tag-Nummern, Nennweiten, Druckstufen, Baulängen und Massen entsprechen 100 % der zentralen [`master_data.json`](file:///c:/projects/AI-Engineering-Test/01_auslegung/master_data.json).

---

## 1. Hauptkomponenten Gasseite

| Tag(s) | Komponente | Hersteller | Typ / Baureihe | DN / PN | Kennwerte | Abmessungen ($L \times D / H$) | Masse [kg] | Quelle / Datenblatt |
| :--- | :--- | :--- | :--- | :---: | :--- | :---: | :---: | :--- |
| **`F-101A/B`** | Patronen-Gasfilter | **Pietro Fiorentini** | **HFA-200** (Class 600 / PN 63, TRC-Schnellverschluss) | DN 200 / PN 63 | 5 µm (99,5 %), $\Delta p_{\text{sauber}} \le 50\text{ mbar}$, $\Delta p_{\max} = 500\text{ mbar}$, Kondensatablass DN 25, DGRL Kat. IV | $900 \times \varnothing 406 \times 1630\text{ mm}$ | 580 je Stk. | [fiorentini.com – HFA High Pressure Gas Filters](https://www.fiorentini.com) |
| **`E-101A/B`** | Rohrbündel-Gasvorwärmer | **HEAT Gas Technologies** | **GVW-950** (nach DVGW G 498 / G 499) | Gas DN 200 PN 63 / WW DN 100 PN 16 | $Q_{\text{Nenn}} = 950\text{ kW}$, $A = 30,0\text{ m}^2$, WW 90/70 °C ($45,0\text{ m}^3/\text{h}$), Rohrseite Erdgas, Mantelseite Wasser-Glykol 40 % | $2000 \times \varnothing 508\text{ mm}$ | 1.450 je Stk. (trocken) | [heat.at – Gas Preheaters](https://www.heat.at) |
| **`SSV-101A/B`** | Sicherheitsabsperrventil (SAV) | **Honeywell (RMG)** | **HON 711** (mit Kontrollgerät K16) | DN 100 / PN 63 | Axialer Durchfluss, DIN EN 14382 Klasse A, $PS = 100\text{ bar}$, $p_{dso} = 35,0\text{ bar}$, $p_{dsu} = 22,0\text{ bar}$, SIL-zertifiziert | $L = 350\text{ mm}$ | 68 je Stk. | [hongastec.de – TPI HON 711](https://www.hongastec.de) |
| **`PCV-102A/B`** | Monitorregler (Überwachung) | **Honeywell (RMG)** | **HON 512** + Pilot **HON 650** | DN 100 / PN 63 | $K_G = 8.800\text{ m}^3/\text{(h}\cdot\text{bar)}$, $PS = 100\text{ bar}$, Sollwert $32,0\text{ bar(ü)}$, DIN EN 334, voll geöffnet im Normalbetrieb | $L = 350\text{ mm}$ | 95 je Stk. | [hongastec.de – TPI HON 512.00](https://www.hongastec.de) |
| **`PCV-101A/B`** | Gasdruckregelgerät (Arbeitsregler) | **Honeywell (RMG)** | **HON 512 DN 100/200** + S1-Schalldämpfer + Pilot **HON 650** | DN 100/200 / PN 63/40 | $K_G = 7.810\text{ m}^3/\text{(h}\cdot\text{bar)}$ (mit S1), Sollwert $30,0\text{ bar(ü)}$, AC 2,5 / SG 5, $-15\text{ dB(A)}$ Schallreduktion | $L = 550\text{ mm}$ | 145 je Stk. | [hongastec.de – TPI HON 512.00](https://www.hongastec.de) |
| **`PSV-101A/B`** | Sicherheitsabblaseventil (SBV) | **LESER** | **Typ 441** (High Performance Vollhub, GP240GH) | DN 50/80 / PN 40 | Ansprechdruck $p_{do} = 33,5\text{ bar(ü)}$, DIN EN ISO 4126-1, DGRL CE, Leckgas-/Stoßentlastung | $L \approx 220\text{ mm}$ (Eck) | 32 je Stk. | [leser.com – Typ 441](https://www.leser.com) |
| **`XV-101`, `102A/B`** | Kugelhähne Hochdruck | **Böhmer** | Vollverschweißter Flanschkugelhahn (EN 558) | DN 200 / PN 63 | Voller Durchgang, Fire-Safe API 607, antistatisch, Handgetriebe, P355NL1/A350 LF2 | $L = 450\text{ mm}$ | 185 je Stk. | [boehmer.de – Gas-Kugelhähne](https://www.boehmer.de) |
| **`XV-103A/B`, `104`** | Kugelhähne Ausgangsseite | **Böhmer** | Vollverschweißter Flanschkugelhahn (EN 558) | DN 200 / PN 40 | Voller Durchgang, Fire-Safe API 607, Handgetriebe | $L = 450\text{ mm}$ | 155 je Stk. | [boehmer.de – Gas-Kugelhähne](https://www.boehmer.de) |
| **`IJ-101`, `IJ-102`** | KKS-Isolierstücke | **RMA Kehl** | **Typ IK** (monolithische Isolierkupplung) | DN 200 / PN 63 bzw. PN 40 | $R_{\text{iso}} > 40\text{ M}\Omega$ (1000 V DC), Prüfspannung 5 kV AC, vollverschweißt, inkl. Ex-Trennfunkenstrecke | $L = 700\text{ mm}$ | 115 / 95 | [rma-armaturen.de – Typ IK](https://www.rma-armaturen.de) |

---

## 2. Hauptkomponenten Warmwasserseite (inkl. W-SAV bis Liefergrenze Gegenflansch)

| Tag(s) | Komponente | Hersteller | Typ / Baureihe | DN / PN | Kennwerte | Abmessungen | Masse [kg] | Quelle / Datenblatt |
| :--- | :--- | :--- | :--- | :---: | :--- | :---: | :---: | :--- |
| **`SSV-201`, `SSV-202`** | **Wasser-Sicherheitsabsperrventil (W-SAV)** | **Honeywell (RMG)** | **HON 790** (Nachfolger RMG 730, Zwischenflansch) | DN 100 / PN 63/16 ($PS = 160\text{ bar}$) | Direkt wirkend nach DIN EN 14382 & DVGW G 499, Feder F3 (3,5–16 bar), eingestellt **$p_{ds} = 8,0\text{ bar(ü)}$**, $T_{\max} = 140\,^\circ\text{C}$, Einbau unmittelbar vor Gegenflansch Liefergrenze | $L = 160\text{ mm}$ (Sandwich) | 18 je Stk. | [hongastec.de – TPI HON 790.00](https://www.hongastec.de) |
| **`TCV-201A/B`** | Temperaturregelventil WW | **Samson** | **Typ 3241** (Datenblatt T 8015) + Stellantrieb Ex | DN 100 / PN 16 | $K_{vs} = 125\text{ m}^3/\text{h}$, gleichprozentig, Stellverhältnis 30:1, GP240GH/1.4404, regelt $T_2 \ge 5\,^\circ\text{C}$ über `TT-102A/B` | $L = 350\text{ mm}$ (EN 558 R1) | 58 je Stk. | [samsongroup.com – T 8015](https://www.samsongroup.com) |
| **`PSV-201`** | Gasübertritts-Entgasungs-/SV | **LESER** | **Typ 441** | DN 25/40 / PN 63 | Ansprechdruck $10,0\text{ bar(ü)}$, sichert Wasserseite zwischen `E-101` und `SSV-201/202` über Ausblasekamin ab | $L \approx 160\text{ mm}$ | 12 | [leser.com – Typ 441](https://www.leser.com) |
| **`XV-201/202`, `203A/B`** | Warmwasser-Absperrkugelhähne | **ARI-Armaturen** | Flanschkugelhahn DN 100 PN 16 | DN 100 / PN 16 | Wartungsabsperrung Hauptleitung & Schienenrücklauf, bis $+140\,^\circ\text{C}$, glykolbeständig (PTFE/EPDM) | $L = 290\text{ mm}$ | 28 je Stk. | [ari-armaturen.com](https://www.ari-armaturen.com) |

---

## 3. Feld-Messtechnik & ATEX-Elektrik

| Tag(s) | Komponente | Hersteller | Typ / Baureihe | Messbereich / Schutzart | Einsatzort | Quelle |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`PT-101`, `102A/B`, `103`** | Prozess-Drucktransmitter | **Endress+Hauser** | **Cerabar PMP71B** | 0..100 bar / 0..60 bar, 4–20 mA HART, **II 2G Ex ia IIC T4**, SIL 2/3, Heartbeat | Ein-/Ausgangssammler & Schienen | [endress.com – PMP71B](https://www.endress.com) |
| **`PDIT-101A/B`** | Differenzdrucktransmitter | **Endress+Hauser** | **Deltabar PMD75B** | 0..1,0 bar (Alarm 0,5 bar), **Ex ia IIC T4** | Filterüberwachung `F-101A/B` | [endress.com – PMD75B](https://www.endress.com) |
| **`TT-101`, `102A/B`, `103A/B`, `201`, `202`** | Widerstandsthermometer | **Endress+Hauser** | **iTHERM ModuLine TM131** (QuickSens / QuickNeck) | Pt100, $-30..+120\,^\circ\text{C}$, **Ex ia IIC T4**, Ansprechzeit ~1,5 s (Regelkreis `TT-102` → `TCV-201`) | Gas- und Warmwasserstränge | [endress.com – TM131](https://www.endress.com) |
| **`PSH-201`** | Druckschalter Gasübertritt | **Endress+Hauser / WIKA** | Cerabar PMP71B / Ex-Druckschalter | Alarm $\ge 6,5\text{ bar(ü)}$ (Vorwarnung vor W-SAV-Auslösung bei 8,0 bar) | WW-Sammler vor `SSV-201/202` | [endress.com](https://www.endress.com) |
| **`ZSC-101A/B`, `ZSC-201`** | Stellungsrückmelder SAV / W-SAV | **Pepperl+Fuchs / Honeywell** | Induktiver NAMUR-Initiator | Binär Auf/Zu, **Ex ia IIC T6** | An `SSV-101A/B` und `SSV-201/202` | [pepperl-fuchs.com](https://www.pepperl-fuchs.com) |
| **`JB-01`** | ATEX-Feld-Schaltschrank | **R. STAHL** | **Serie 8150** Edelstahl 1.4404 | **II 3G Ex ec nC [ia Ga] IIC T4 Gc**, IP66, Schaltschrankheizung für $-20\,^\circ\text{C}$ | Auf `SKID-01A` ($X=7300, Y=-2050$) | [r-stahl.com](https://www.r-stahl.com) |

---

## 4. Hinweis zu lokalen Datenblättern (`03_komponenten/datenblaetter/`)
Aufgrund der abgeschotteten Ausführungs-Sandbox ohne direkten Dateidownload stehen Original-Hersteller-PDFs nicht als lokale Binärdateien zur Verfügung. Alle oben genannten Produktinformationen (z. B. $K_G$-Werte HON 512, Baulänge 160 mm & Federbereiche HON 790, $K_{vs}$ & Baulänge 350 mm Samson Typ 3241 T 8015, LESER 441 PN 40, RMA Typ IK) wurden direkt über die Webrecherche aus den offiziellen Herstellerdokumentationen verifiziert und sind im Index [`datenblaetter/README.md`](file:///c:/projects/AI-Engineering-Test/03_komponenten/datenblaetter/README.md) referenziert.
