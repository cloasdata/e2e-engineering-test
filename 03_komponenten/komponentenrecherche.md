# Komponenten- & Lieferantenrecherche – GDRA Rinchnach

| Projekt | Gasdruckregelanlage (GDRA) Rinchnach in Skidbauweise |
| :--- | :--- |
| **Dokumenten-Nr.** | `GDRA-RIN-03-KOM-001` |
| **Projektphase** | Basic Engineering (Orientierung für Anfrage- und Angebotskalkulation) |
| **Revision / Datum** | Rev. 0 / 23.12.2026 |

> **Hinweis zur Herstellerneutralität:** Die nachfolgend recherchierten, real am Markt verfügbaren Hauptkomponenten und Referenzfabrikate dienen als technisch verifizierte **Richt- und Kalkulationsbasis** für den Anlagenbauer (Skid-Fertiger). Gleichwertige Fabrikate anderer anerkannter Hersteller (z. B. Pietro Fiorentini, Emerson/Tartarini, RMA, FAUDI, Kelvion, FUNKE, Ari-Armaturen, Vega) sind zulässig, sofern sämtliche Leistungs-, Anschluss-, Druck-, Temperatur-, PED-, ATEX- und DVGW-Anforderungen nachweislich erfüllt werden.

---

## 1. Übersicht der recherchierten Hauptkomponenten

| Tag-Nr. | Komponente | Anz. | Referenzhersteller & Typ | Nennweite / Druckstufe | Maßgebliche Kennwerte | Hauptabmessungen (ca.) | Masse trocken [kg] | Zulassungen / Normen |
| :--- | :--- | :-: | :--- | :---: | :--- | :--- | :-: | :--- |
| `F-101`<br>`F-201` | **Patronen-Gasfilter** *(HD)* | 2 | **HEAT Energy** Serie HPF *(alt.: Pietro Fiorentini HFA / FAUDI / RMA)* | DN 200 / PN 100<br>(Mantel DN 400) | $Q_{\max} = 69.240\text{ Nm}^3\text{/h}$, Feinheit $5\,\mu\text{m}$ ($\ge 99{,}9\,\%$), $\Delta p_{\text{sauber}} \approx 0{,}08\text{ bar}$, Schnellverschluss mit Schwenkarm | F-to-F 900 mm, $\varnothing 406\text{ mm}$, $H = 1.450\text{ mm}$ *(+900 mm Ausziehhöhe oben)* | 480 | PED Kat. IV, DVGW G 498, AD 2000, ATEX (mech.) |
| `W-101`<br>`W-201` | **Rohrbündel-Gasvorwärmer** *(WW 90/70 °C)* | 2 | **HEAT Gas Technologies** / **Kelvion** / **FUNKE** *(Sonderauslegung TEMA BEM nach DVGW G 499)* | Gas: DN 200 / PN 100<br>WW: DN 80 / PN 100 | $\dot{Q}_{\text{spec}} = 910\text{ kW}$ ($A_{\text{inst}} = 26{,}1\text{ m}^2$), 160 Rohre 20×2,0 mm (1.4571), Mantel P355NL1 voll gasdruckfest bis 63 bar(ü), 60 mm Dämmung | $L = 3.200\text{ mm}$, Mantel $\varnothing 457\text{ mm}$ *(inkl. Dämmung $\varnothing 577\text{ mm}$)* | 1.240 *(inkl. Dämmung; Betrieb 1.490)* | PED Kat. IV, DVGW G 499:2026-02, G 498, EN 13445 / AD 2000 |
| `SDV-101`<br>`SDV-201` | **Gas-Sicherheitsabsperrventil (SAV)** | 2 | **Honeywell RMG HON 711** mit Kontrollgerät **K 10a / K 16** + Endschalter „ZU“ | DN 100 / PN 100 *(Class 600 RF)* | $PS = 100\text{ bar}$, axialer Durchgang, $p_{do} = 34{,}0\text{ bar(ü)}$, $AG\,2{,}5$, $t_s \le 0{,}3\text{ s}$, Funktionsklasse A, $-20\text{ bis }+60\,^\circ\text{C}$ | F-to-F **352 mm** *(ASME Cl. 600)*, $H \approx 520\text{ mm}$ | 115 | DIN EN 14382, PED CE, SIL 2/3, ATEX (Schalter Ex ia) |
| `PCV-101M`<br>`PCV-201M` | **Monitor-Gasdruckregler** *(Überwachungsregler)* | 2 | **Honeywell RMG HON 512** + Pilot **HON 650** + Steuerfilter **HON 905** | DN 100 / PN 100 *(Class 600 RF)* | $PS = 100\text{ bar}$, $K_G = 8.800\text{ m}^3\text{/(h}\cdot\text{bar)}$, Sollwert $31{,}5\text{ bar(ü)}$, $AC\,2{,}5 / SG\,5$, im Normalbetrieb voll offen | F-to-F **352 mm**, $H \approx 480\text{ mm}$ | 110 | DIN EN 334, DVGW G 491, PED CE |
| `PCV-101`<br>`PCV-201` | **Arbeits-Gasdruckregler** *(Low-Noise)* | 2 | **Honeywell RMG HON 512** (schallreduzierendes Ausgangsteil) + Pilot **HON 650** + **HON 905** | DN 100/200 / PN 100 *(Class 600 RF)* | $PS = 100\text{ bar}$, $K_G = 7.500\text{ m}^3\text{/(h}\cdot\text{bar)}$, Sollwert A: $30{,}0\text{ bar(ü)}$ / B: $29{,}2\text{ bar(ü)}$, $AC\,1 / SG\,2{,}5$, Low-Noise $-12\text{ dB}$ | F-to-F **450 mm** *(mit schallred. Ausgang)*, $H \approx 520\text{ mm}$ | 145 | DIN EN 334, DVGW G 491, PED CE |
| `S-101`<br>`S-201` | **Inline-Schalldämpfer** *(Gasseite)* | 2 | **Honeywell RMG** / **Büro/Industrie-Schalldämpfer** *(z. B. Kaefer / Faist / RMG-Absorber)* | DN 200 / PN 100 → PN 40 *(Spec Break)* | Absorptions-/Lochrohr-Schalldämpfer, Einfügungsdämpfung $\ge 10\text{ dB}$ bei 1–4 kHz, inkl. Druckstufenübergang PN 100/PN 40 | $L = 425\text{ mm}$, $\varnothing 324\text{ mm}$ | 165 | PED Kat. III, DIN EN 13480, DVGW G 491 |
| `PSV-101`<br>`PSV-201` | **Gas-Sicherheitsabblaseventil (SBV)** | 2 | **LESER Typ 441** High Performance *(Stahlguss 1.0619 / 1.4408)* | DN 25 × DN 50 / PN 40 | Vollhubsicherheitsventil, Ansprechdruck $p_{so} = 32{,}5\text{ bar(ü)}$, Schleichgas- & Thermikentlastung in Ausblasekamin | Eckform $105 \times 110\text{ mm}$, $H = 420\text{ mm}$ | 28 | DIN EN ISO 4126-1, AD 2000 A2, PED Kat. IV, TÜV |
| `SDV-301A/B`<br>`SDV-401A/B` | **Wasser-Sicherheitsabsperrventil (W-SAV)** | 4 | **Honeywell RMG HON 790** *(Vorlauf & Rücklauf je Schiene)* + Endschalter „ZU“ | DN 80 / Zwischenflansch PN 100 / PN 16 | $PS = 160\text{ bar}$, $T_{\max} = 140\,^\circ\text{C}$, $K_v = 99\text{ m}^3\text{/h}$ (VL) / $114\text{ m}^3\text{/h}$ (RL), Feder F3: $p_{\text{set}} = 6{,}0\text{ bar(ü)}$, Funktionsklasse A | Einbaulänge **160 mm** *(Zwischenflansch)*, $H \approx 410\text{ mm}$ | 38 | DIN EN 14382, DVGW G 499:2026-02, PED CE, SIL |
| `TCV-301`<br>`TCV-401` | **WW-Temperaturregelventil** | 2 | **Samson Typ 3241** mit Antrieb Typ 3271/5824 (Ex) + Stellungsregler Typ 3730-3 | DN 65 / PN 40 *(Flansch EN 1092-1)* | $K_{vs} = 63\text{ m}^3\text{/h}$, gleichprozentig, Stellverhältnis 30:1, Stahlguss 1.0619 ($-20\text{ bis }+220\,^\circ\text{C}$), Fail-Safe **AUF** (Heizsicherheit bei Ausfall!) | F-to-F **290 mm** *(EN 60534-3-2)*, $H \approx 680\text{ mm}$ | 62 | DIN EN 60534, PED, ATEX II 2G Ex ia/db IIC T4 |
| `PSV-301`<br>`PSV-401` | **WW-Sicherheitsventil** *(HD-Abschnitt vor W-SAV)* | 2 | **LESER Typ 441** *(1.4408 Edelstahl)* | DN 25 × DN 40 / PN 100 × PN 16 | Ansprechdruck $8{,}0\text{ bar(ü)}$, Entlastung bei Gasübertritt nach W-SAV-Schließung in Ausblase-/Entgasungsleitung | Eckform $105 \times 110\text{ mm}$, $H = 380\text{ mm}$ | 22 | DIN EN ISO 4126-1, PED Kat. IV, DVGW G 499 |
| `HV-001`<br>`HV-101/201` | **HD-Kugelhähne (Haupt & Schiene Eingang)** | 3 | **Böhmer** Typ FSK/KHG *(alt.: RMA Kehl HKSF)*, vollverschweißt / Split-Body | DN 200 / PN 100 *(Class 600 RF)* | Voller Durchgang, doppelt gelagerte Kugel (Trunnion), DBB (Double Block & Bleed), Fire-Safe API 607 / ISO 10497, Handgetriebe | F-to-F **559 mm** *(ASME B16.10 / EN 558)* | 295 | DVGW G 491, EN 13942, API 6D, Fire-Safe, TA Luft |
| `HV-102/202`<br>`HV-002` | **ND-Kugelhähne (Schiene Ausgang & Haupt)** | 2 + 1 | **Böhmer** / **RMA Kehl**, Trunnion DBB, Fire-Safe, Handgetriebe | DN 200 / PN 40 *(2×)*<br>DN 250 / PN 40 *(1×)* | Voller Durchgang, DBB, Fire-Safe ISO 10497, $-20\,^\circ\text{C}$ kaltzähe Ausführung, Endlagenschalter AUF/ZU (Ex ia) | DN 200: **457 mm**<br>DN 250: **568 mm** | 195 / 340 | DVGW G 491, EN 13942, Fire-Safe, TA Luft |
| `IS-001`<br>`IS-002` | **KKS-Isolierstücke** *(oberirdisch am Erdübergang)* | 1 + 1 | **RMA Kehl Typ IK** *(alt.: PSI / Nuovagiungas)* + Ex-Trennfunkenstrecke **DEHN EXFS 100** | DN 200 / PN 100 *(IS-001)*<br>DN 250 / PN 40 *(IS-002)* | Wartungsfrei vollverschweißt, Anschweißenden (BW), Durchschlagsfestigkeit $\ge 5\text{ kV}$, Isolationswiderstand $> 10\text{ M}\Omega$, inkl. Ex-Funkenstrecke | $L = 600\text{ mm}$ | 145 / 165 | DVGW G 491, VP 612, GW 24, PED Kat. III |
| `PT-*` / `PDT-*` | **Druck- & Differenzdrucktransmitter** | 8 + 2 | **Endress+Hauser Cerabar PMP51B** & **Deltabar PMD55B** | G 1/2" / Ventilblock 3-/5-fach | 4–20 mA HART, metallische Messzelle, Genauigkeit $\pm 0{,}075\,\%$, $-40\text{ bis }+85\,^\circ\text{C}$ | Kompaktfeldgehäuse IP68 | 3,5 | ATEX II 1/2G Ex ia IIC T4, SIL 2/3 |
| `TT-*` | **Temperaturtransmitter & Pt100-Tauchhülse** | 9 | **Endress+Hauser iTHERM TM131** (Pt100 Kl. A, Kopftransmitter TMT72) | Flansch DN 25 PN 100/40/16 | 4–20 mA HART, Einschraub-/Flansch-Schutzrohr EN 10204 3.1, Messbereich $-30\text{ bis }+120\,^\circ\text{C}$ | Tauchhülse 160–220 mm | 2,5 | ATEX II 1/2G Ex ia IIC T4, SIL 2 |
| `PI-*` / `TI-*` | **Vor-Ort-Manometer & Bimetall-Thermometer** | 14 + 6 | **WIKA Typ 233.50** (NG 100, flüssigkeitsgefüllt, S3) & **WIKA Typ A55** | G 1/2" + Absperrventil | CrNi-Stahl 1.4571, Sicherheitsausführung S3 nach EN 837-1 (bruchsichere Trennwand + Ausblasrückwand), Kl. 1,0 | $\varnothing 100\text{ mm}$ | 1,2 | EN 837-1 (S3), EN 13190, ATEX (mech.) |

---

## 2. Detailbewertung kritischer Komponenten

### 2.1 Gasdruckregelstrecke (`SDV-101` + `PCV-101M` + `PCV-101`)
- **Warum DN 100 statt DN 150/200?**
  Ein DN 150 Regler (`HON 512`, $K_G = 19.800$) wäre im Teillastfall C ($K_{G,\text{req}} = 717$) mit unter 4 % extrem unterbelastet (Regelschwingungen/Sitzverschleiß). Mit **DN 100** ($K_{G,\text{eff}} = 5.708$) arbeiten Monitor + Arbeitsregler über den gesamten Bereich von **12,6 % (Fall C)** bis **69,7 % (Fall B, verschmutzter Filter)** exakt im optimalen Regelbereich. Durch die unmittelbare Erweiterung auf DN 200 am Low-Noise-Ausgangsteil bleiben die Strömungsgeschwindigkeiten in der ND-Rohrleitung sicher unter $18{,}1\text{ m/s}$.
- **Hinweis zur Flansch-Kompatibilität:** Honeywell liefert `HON 711` und `HON 512` für 100 bar standardmäßig mit **ASME B16.5 Class 600 RF** Flanschen (während europäische Rohrleitungen oft PN 100 nach EN 1092-1 nutzen). In den Rohrklassen (`09_angebotsunterlagen/rohrklassen_werkstoffe.md`) ist daher die **einheitliche Gegenflansch-Koordination** (z. B. Class 600 RF an der Reglerstrecke DN 100, Übergang über Vorschweißflansche) explizit festgelegt, sodass bei der Fertigung keine Flanschlochkreis-Konflikte entstehen!

### 2.2 Wasser-Sicherheitsabsperrventil (`HON 790` DN 80)
- Das **Honeywell RMG HON 790** ist das am weitesten verbreitete, speziell für **DVGW G 499** entwickelte W-SAV am deutschen Markt.
- Die **Zwischenflanschbauweise (160 mm)** erlaubt den direkten Übergang zwischen einem PN 100-Flansch (Vorwärmerseite, $PS \le 160\text{ bar}$) und einem PN 16-Flansch (Heizungsseite) — oder die beidseitige Einspannung zwischen PN 100-Flanschen mit nachgeschaltetem Spec Break. Im vorliegenden Konzept wird für höchste mechanische Zuverlässigkeit der Zwischenflansch-Einspannung **beidseitig PN 100 am W-SAV** eingesetzt, und der Druckstufenübergang PN 100 → PN 16 erfolgt unmittelbar am geschweißten Übergangsstück (Spool) hinter dem W-SAV!

### 2.3 Rohrbündel-Gasvorwärmer (`W-101` / `W-201`)
- Maßgeschneiderte Auslegung als Druckbehälter Kat. IV durch anerkannte Spezialisten (**HEAT Gas Technologies**, **Kelvion**, **FUNKE**).
- Die Vorwärmer erhalten **Edelstahl-Rohrbündel (1.4571)** zur dauerhaften Korrosionsbeständigkeit gegen etwaige Gaskondensate und Wasser-Glykol sowie einen **PN 100-Mantel (P355NL1)** für volle Gasdruckfestigkeit gemäß DVGW G 499:2026-02. Alternative Doppelrohr-Sicherheitswärmetauscher sind bei Einsatz des W-SAV nach G 499 nicht zwingend erforderlich und würden Baugröße und Druckverlust erheblich erhöhen.

---

## 3. Belegte Hersteller- & Datenblattquellen

1. **Honeywell Process Solutions / RMG Gas Technologies (HON 512, HON 650, HON 711, HON 790, HON 905):**
   - Produktdokumentation / TPI `HON 512`, `HON 650`, `HON 711`, `HON 790` (TI 790.00): `https://www.hongastec.de` und `https://process.honeywell.com`
2. **HEAT Energy / HEAT Gas Technologies (Patronenfilter Serie HPF & Rohrbündel-Gasvorwärmer):**
   - Produktübersicht Gasvorwärmung & Hochdruck-Gasfiltration: `https://www.heat.at` / `https://www.heatgroup.at`
3. **Pietro Fiorentini (Alternativfabrikat Filter HFA/HFB & Regler Aperflux/Reval):**
   - `https://www.fiorentini.com`
4. **Kelvion / FUNKE Wärmeaustauscher (Rohrbündel-Wärmeübertrager):**
   - `https://www.kelvion.com`, `https://www.funke.de`
5. **Böhmer GmbH & RMA Pipeline Equipment Kehl (Kugelhähne Class 600 / PN 100 & KKS-Isolierstücke Typ IK):**
   - `https://www.boehmer.de`, `https://www.rma-armaturen.de`
6. **SAMSON AG (Durchgangs-Regelventil Typ 3241, Datenblatt T 8015):**
   - `https://www.samsongroup.com`
7. **LESER GmbH & Co. KG (Sicherheitsventil Typ 441 High Performance):**
   - `https://www.leser.com`
8. **Endress+Hauser (Cerabar PMP51B, Deltabar PMD55B, iTHERM TM131) & WIKA (Typ 232.50 / 233.50, Datenblatt PM 02.02):**
   - `https://www.endress.com`, `https://www.wika.com`

Die ausgearbeiteten **Anfragedatenblätter (RFQ Specification Sheets)** für alle Hauptkomponenten liegen im Unterordner `03_komponenten/datenblaetter/`.
