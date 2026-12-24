# Komponentenauswahl & Herstellerbewertung — GDRA Rinchnach

**Dokumentnummer:** `GDRA-RIN-CMP-001` | **Revision:** Rev. 0 | **Stand:** 2026-12-24  
**Planungsphase:** Basic Engineering (Angebotsgrundlage) | **Standort:** 94269 Rinchnach (565 m ü. NN, -20 °C)

## 1. Bewertungs- & Auswahlkriterien

Für sämtliche sicherheits- und prozessrelevanten Hauptkomponenten der GDRA Rinchnach wurden reale, am deutschen und europäischen Gasmarkt etablierte Industriekomponenten anhand der folgenden verbindlichen Kriterien ausgewählt und durch Original-Herstellerdatenblätter (Ordner `03_komponenten/datenblaetter/`) belegt:

1. **Normen- & Zulassungskonformität:** Vollständige Konformität mit DVGW G 491:2022-07, DVGW G 499:2026-02 (W-SAV), DIN EN 334, DIN EN 14382, DIN EN ISO 4126-1, DGRL 2014/68/EU (Kat. III/IV) sowie ATEX 2014/34/EU (II 1G/2G Ex ia/db/eb IIC T4).
2. **Tieftemperatur- & Wintertauglichkeit (Rinchnach -20 °C):** Kaltzähe drucktragende Werkstoffe (P355NL1, ASTM A350 LF2 / A352 LCC, 1.4571), arktische Elastomere (HNBR/FVMQ) und frostsichere Instrumentierung (Silikonölfüllung bis -40 °C, TCV Fail-Open).
3. **Kompakte Bauform für Standard-LKW-Skid (<= 2,55 m Breite):** Optimierte Einbaulängen (z. B. Reflux 819 S=508 mm, HFA/5 FTF=900 mm, W-SAV SV 422 Zwischenflansch L=200 mm) und Top-Entry-Wartbarkeit ohne Ausbau aus der Rohrleitung.
4. **Verfügbarkeit, Ersatzteilversorgung & Service in Süddeutschland / Bayern:** Vorrang für etablierte Hersteller mit deutschem bzw. DACH-Servicenetz (HEAT, SAMSON, Böhmer, RMA, WIKA, Pietro Fiorentini DACH).

## 2. Systematische Auswahlmatrix der Hauptkomponenten

| Baugruppe | Gewähltes Referenzfabrikat & Modell | Geprüfte Alternativen | Technische Begründung für GDRA Rinchnach |
| :--- | :--- | :--- | :--- |
| **1. Gasdruckregler, Monitor & SAV** | Pietro Fiorentini Reflux 819 / 819M + SB/82 + DB/819 (DN 150 Cl.600) | RMG (Honeywell) RMG 512 / 530; Tartarini (Emerson) FL-BP | Hoher Cg (11.990 mit integriertem DB/819-Schalldämpfer -15 dB), Top-Entry-Wartung im eingebauten Zustand, kompakte Baulänge S=508 mm, vollständige EN 334 / EN 14382 / DVGW-Zulassung, arktische Tieftemperaturausführung (-20 °C), starker Service in DE/AT. |
| **2. Schleichgas-SBV** | Pietro Fiorentini VS/AM 58 DN 25 Class 300 RF + BLD 211 | LESER Typ 459 Compact; RMG 830 | Systemgleichheit mit Reglerhersteller, PS bis 100 bar, zertifiziert nach EN 4126-1 (4.838 Nm³/h = 6,93x 1 %-Schleichgas), integrierter Ex-i-Ansprechmelder BLD 211. LESER Typ 459 als gleichwertige deutsche Alternative freigegeben. |
| **3. Patronenfilter (Gas)** | Pietro Fiorentini HFA/5 DN 200 Class 600 (5 µm, geschraubter Deckel) | HEAT Gasfilter; RMG 906; FAUDI | Kompakte Inline-Bauweise (FTF 900 mm, Ø508 mm), 99,9 % Abscheidung >= 5 µm, ausreichend Sumpfvolumen mit DN 25 DBB-Kondensatablass, Schnellverschluss optional, PED Kat. IV / DVGW G 498. |
| **4. Gasvorwärmer (2x 900 kW)** | HEAT gas technologies / GTS Thielmann TEMA BES (PS 70 bar) | Pietro Fiorentini KSI; Kelvion; FUNKE | Gasdruckfester Mantel (PS 70 bar, P355NL1) mit herausziehbarem Edelstahl-Rohrbündel (1.4571), DVGW G 498 / G 499-Ausführung, optimierte Baulänge FTF 3.400 mm passend auf 11,4 m LKW-Skid, exzellente Referenzen bei bayerischen Netzbetreibern. |
| **5. Wasser-SAV (W-SAV)** | HEAT Holding SV 422 DN 100 Class 600 + CV34.652 + PKE422 + Ex i | RMG / Honeywell W-SAV; Sonderlösungen | Marktführender DVGW G 499-Standard für gasdruckfeste Rohrbündel-Vorwärmer! Kompakte Zwischenflanschbauweise (L=200 mm), PS 100 bar, präzise Auslösung bei 6,0 bar(ü) (AG 10), Schließzeit < 1 s, integrierte Prüfeinrichtung PKE422 und Ex-i-Endlagenschalter. |
| **6. WW-Temperaturregelventil** | SAMSON Typ 3241 DN 100 PN 16 (Kvs 100, 1.0619, Ex-Antrieb FO) | ARI-Armaturen STEVI; Siemens / Belimo (nicht-Ex ungeeignet) | Robuster Industriestandard für Heißwasser/Glykol bis -20 °C Umgebung, exaktes Stellverhältnis (> 50:1 ggü. 21,8:1 erf.), gleichprozentige Kennlinie, ATEX Ex db eb Antrieb mit mechanischer Notfunktion Fail-Open (Frostschutz bei Stromausfall!). |
| **7. Absperrkugelhähne Gas/WW** | Böhmer vollverschweißte Kugelhähne (Gas DN 200/250 Cl.600/300) + FSK V (WW PN 16) | RMA Kugelhähne; Argus / Flowserve | Vollverschweißtes Gehäuse eliminiert potenzielle Gehäuse-Flanschleckagen (ATEX-Vorteil!), Tieftemperatur-Werkstoff A350 LF2 (-40 °C), Fire Safe nach ISO 10497 / API 607, wartungsfreies Schneckengetriebe, deutsche Fertigung (Sprockhövel). |
| **8. KKS-Isolierstücke** | RMA Rheinau Typ IK DN 250 PN 100 (Ein) / PN 70 (Aus) + Ex-Funkenstrecke | GTS Thielmann; Ziefle | DVGW-Standard für Ferngas-Übergabestationen, werkseitig 100 % druck-, ZfP- und hochspannungsgeprüft (5 kV AC), dauerhaft diffusionsdichte Monoblockbauweise (L=700 mm), zertifizierte Ex-Ringfunkenstrecke für Blitzschutz/Potenzialausgleich. |
| **9. Feldmesstechnik (EMSR)** | WIKA IS-3 (Ex ia), TR10-B (Pt100), 233.50 (Silikonöl), 732.14 (PN 100 Δp) | Endress+Hauser Cerabar/iTHERM; Vega; Rosemount | Durchgängiges deutsches Referenzfabrikat (WIKA Klingenberg/Bayern — kurze Liefer- und Servicewege nach Rinchnach!), vollständige ATEX II 1G Ex ia IIC T4 Zertifizierung, -40 °C Silikonöl-Füllung für Vor-Ort-Manometer. |
| **10. Ex-Klemmenkasten JB-101** | R. STAHL / Bartec Edelstahl 1.4404, IP66, II 2G Ex eb IIC T4 Gb | Pepperl+Fuchs; Rose Systemtechnik | Korrosionsbeständiger Edelstahl 316L für raue Bayerwald-Witterung (Schnee/Streusalz/Feuchte), getrennte Ex-e- und Ex-i-Klemmenkammern mit Trennsteg, Kondensatablauf/Druckausgleichselement, vollständig vorverdrahtet im Werk. |

## 3. Verifizierte Original-Herstellerdatenblätter (`03_komponenten/datenblaetter/`)

Alle 13 nachfolgend aufgeführten Herstellerdatenblätter wurden direkt aus offiziellen Herstellerquellen bezogen, lokal im Projektverzeichnis abgelegt und für die Auslegungsberechnungen (`01_auslegung/`) sowie die 3D-/2D-Konstruktion (`04_cad_3d/`, `05_zeichnungen_2d/`, `06_isometrie/`) herangezogen:

| Dateiname in `03_komponenten/datenblaetter/` | Hersteller | Produkt / Baureihe | Extrahierte & verifizierte Auslegungsdaten | Status |
| :--- | :--- | :--- | :--- | :--- |
| `PietroFiorentini_Reflux819_DEU.pdf` | Pietro Fiorentini | Reflux 819 / 819M + SB/82 + DB/819 | Gasdruckregler, Monitor, integriertes SAV & Schalldämpfer (DN 150 Cl.600, Cg=11.990, S=508 mm, Arktik -20 °C) | Vorhanden (9.569 KB) |
| `PietroFiorentini_SBV_VSAM58.pdf` | Pietro Fiorentini | VS/AM 58 (DN 25 Cl.300/600) | Federbelastetes Schleichgas-SBV (PS 100 bar, Wh 0,1–46 bar, EN 4126-1, Kd=0,72, 4.838 Nm³/h @ 32,8 barü) | Vorhanden (4.178 KB) |
| `PietroFiorentini_HFA_HFB_Filter.pdf` | Pietro Fiorentini | HFA/5 (DN 200 Cl.600) | Stehender Gas-Patronenfilter (5 µm, PS 100 bar, Ø508 mm, FTF 900 mm, H=1.245 mm, 408 kg, DVGW/PED Kat. IV) | Vorhanden (4.028 KB) |
| `PietroFiorentini_KSI_Preheater_Ref.pdf` | Pietro Fiorentini / HEAT | KSI / TEMA BES Gasvorwärmer (Ref.) | Referenz-Bauart gasdruckfester Rohrbündel-Gasvorwärmer (900 kW, PS 70 bar, 160 Rohre 1.4571, FTF 3.400 mm) | Vorhanden (2.944 KB) |
| `HEAT_WSAV_SV422.pdf` | HEAT Holding International | SV 422 DN 100 Cl.600 + CV34.652 + PKE422 | Wasser-Sicherheitsabsperrventil W-SAV nach DVGW G 499 (Zwischenflansch L=200 mm, PS 100 bar, AG 10, 6,0 barü) | Vorhanden (1.656 KB) |
| `SAMSON_Typ3241.pdf` | SAMSON AG | Typ 3241 DN 100 PN 16 (Kvs 100) | Durchgangs-Stellventil WW-Rücklauf (1.0619, FTF 350 mm, gleichproz., Ex-Antrieb Fail-Open gg. Einfrieren) | Vorhanden (430 KB) |
| `Boehmer_Kugelhahn_Vollverschweisst.pdf` | Böhmer GmbH | Vollverschweißte Kugelhähne DN 80–250 | Cl.600 / Cl.300 RF, Fire Safe ISO 10497, A350 LF2 (-40 °C), DN250 L=787/568 mm, DN200 L=660 mm | Vorhanden (3.096 KB) |
| `RMA_Isolierstuecke_IK.pdf` | RMA Rheinau GmbH | Monoblock-Isolierstück Typ IK DN 250 | KKS-Trennstelle Ein-/Ausgang (PN 100/70, L=700 mm, Ø384 mm, Prüfspg. 5 kV, Ex-Ringfunkenstrecke) | Vorhanden (543 KB) |
| `LESER_Typ459_Compact.pdf` | LESER GmbH & Co. KG | Typ 459 Compact Performance (Alternativ) | Bewertete Alternative für SBV (DN 25/40, DIN EN ISO 4126-1, hohe Verfügbarkeit in DE) | Vorhanden (8.502 KB) |
| `WIKA_IS3_Druckmessumformer.pdf` | WIKA Alexander Wiegand | Typ IS-3 (Ex ia Druckmessumformer) | 4–20 mA, ATEX II 1G Ex ia IIC T4 Ga, -20/+60 °C Umgebung, 0–60 / 0–100 bar(ü), gasdruckfest | Vorhanden (2.359 KB) |
| `WIKA_TR10B_Widerstandsthermometer.pdf` | WIKA Alexander Wiegand | Typ TR10-B + TW10 Schutzrohr | Pt100 Widerstandsthermometer (2xPt100 für TIC-102), ATEX Ex ia, -50/+150 °C, kalibriert | Vorhanden (2.670 KB) |
| `WIKA_232_50_Manometer.pdf` | WIKA Alexander Wiegand | Typ 232.50 / 233.50 (Silikonöl) | Rohrfedermanometer Edelstahl NS 100, Sicherheitsausf. S3 (EN 837-1), Silikonölfüllung bis -40 °C | Vorhanden (852 KB) |
| `WIKA_732_14_DP_Manometer.pdf` | WIKA Alexander Wiegand | Typ 732.14 / DPGT43HP (PN 100) | Differenzdruckmanometer für Patronenfilter F-101A/B (stat. Druck PN 100, Δp 0–1,0 bar, Ex ia Schaltkontakt) | Vorhanden (1.059 KB) |

## 4. Vergaberechtlicher Hinweis (Gleichwertigkeit)

Die benannten Fabrikate definieren den technischen Qualitäts-, Sicherheits- und Maßstandard als **Referenzfabrikate** für das Basic Engineering (insbesondere Einbaulängen FTF, Gewichte und Cg-/Kvs-Werte). Im Rahmen der Ausschreibung können Bieter technisch gleichwertige Alternativfabrikate der genannten Vergleichshersteller anbieten, sofern die vollständige DVGW-/DGRL-/ATEX-Konformität, die Tieftemperatur-Eignung (-20 °C), die akustischen Grenzwerte sowie die Einhaltung der maximalen Skid-Transportbreite (<= 2,55 m) nachgewiesen werden.
