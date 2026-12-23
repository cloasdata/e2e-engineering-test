# Technischer Projektbericht & Basic-Engineering-Zusammenfassung

**Projekt:** Gasdruckregelanlage (GDRA) Rinchnach in Skidbauweise (2 × 100 %)  
**Standort:** Rinchnach (94269, Landkreis Regen, Bayerischer Wald, Bayern, ca. 565 m ü. NN)  
**Planungsphase:** Basic Engineering – Anfrage- und Angebotsgrundlage  
**Dokument-Nr.:** GDRA-RIN-08-REP-001 | **Revision:** 0 | **Datum:** 23.12.2026

---

## 1. Management Summary & Anlagenkonzept

Im Rahmen dieses Basic Engineering wurde eine vollständige, technisch belastbare und in sich 100 % konsistente **Anfrage- und Angebotsgrundlage** für die erdgasbetriebene **Gasdruckregelanlage (GDRA) Rinchnach** erarbeitet. Auf Basis dieses Unterlagenpakets kann ein erfahrener Anlagenbauer bzw. Skid-Fertiger ohne wesentliche Kalkulationsrisiken ein verbindliches Angebot für Detail Engineering, Beschaffung, Fertigung, Werksprüfung (FAT), Transport, Montage und Inbetriebnahme erstellen.

### Kernmerkmale des gewählten Anlagenkonzepts
- **Vollredundante 2 × 100 %-Anlage (Hot Standby):** Zwei symmetrische Regel- und Vorwärmschienen (Schiene A = Betrieb $30{,}0\text{ bar(ü)}$, Schiene B = heiße Reserve $29{,}2\text{ bar(ü)}$), jeweils vollständig absperr-, entspann- und inertisierbar. Keine eichfähige Gasmengenmessung erforderlich.
- **StVZO-konforme 2-Modul-Skidbauweise:** Zwei vorgefertigte, werksseitig verrohrte, gedämmte und vorverdrahtete Profilstahl-Skids (**Modul A & Modul B**, je **$10{,}00 \times 2{,}40 \times 2{,}15\text{ m}$**, Transportgewicht **$8.559\text{ kg}$** bzw. **$8.468\text{ kg}$**) auf HEB 200-Grundrahmen (S355J2+N). Durch die Modulbreite $2{,}40\text{ m} \le 2{,}55\text{ m}$ entfällt ein kosten- und genehmigungsintensiver Sondertransport nach § 70 StVZO vollständig (2 × Standard-Sattelzug).
- **Aufstellung & Geometrie:** Ungeschützte Außenaufstellung ($T_{\text{amb}} = -20\text{ bis }+40\,^\circ\text{C}$) auf einem flachen Stahlbetonfundament ($14{,}40 \times 5{,}90 \times 0{,}40\text{ m}$ + Frostschürze $-1{,}20\text{ m}$). Exakte **Rohrmittenhöhe (Centerline) $+800\text{ mm}$ ü. OKF**, zentraler freier Bedien- und Wartungsgang ($1{,}90\text{ m}$ breit), unterirdische Gas-Anbindung ein- und ausgangsseitig (`TI-01`/`TI-02` auf $Z = -1{,}20\text{ m}$) inkl. KKS-Isolierstücken (`IS-001/002`) und Hauptabsperrkugelhähnen (`HV-001/002`).
- **Warmwasser-Vorwärmung 90/70 °C & W-SAV-Absicherung:** Zwei Rohrbündel-Gasvorwärmer (`W-101/201`, je **$910\text{ kW}$** Auslegungsleistung, TEMA BEM, beidseitig voll gasdruckfest **PN 100 / $DP = 63\text{ bar}$** nach DVGW G 499:2026-02). Betrieb mit **Wasser/Monoethylenglykol 60/40 Gew.-%** ($T_{\text{freeze}} = -23{,}8\,^\circ\text{C}$). Die wasserseitige Druckabsicherung gegen Gasübertritt erfolgt durch **4 eigenmediumbetätigte Wasser-SAVs (`Honeywell RMG HON 790`, $p_{\text{set}} = 6{,}0\text{ bar(ü)}$)** in Vor- und Rücklauf beider Schienen inkl. Entgasungstöpfen (`D-301/401`), `WW-PSV` ($8{,}0\text{ bar}$) und Druckfrüherkennung (`PT-301/401`, $5{,}0\text{ bar}$). Die **Liefergrenze Warmwasser (`TI-03`/`TI-04`)** liegt exakt an den **im AN-Umfang enthaltenen Gegenflanschen DN 100 PN 16** hinter der W-SAV-Absicherung.

---

## 2. Zusammenfassung der maßgeblichen Auslegungsergebnisse

Sämtliche Prozess-, Festigkeits-, Komponenten-, Schall- und Lastberechnungen wurden reproduzierbar in Python (`01_auslegung/calc_01` bis `calc_04`, Realgas-Stoffdaten **CoolProp 8.1.0 `HEOS`** für Erdgas H nach DVGW G 260 sowie `INCOMP::MEG-40%`) berechnet und automatisiert gegen 11 Engineering-Akzeptanzkriterien verifiziert (`run_all_calcs.py`: **11/11 PASS**).

### 2.1 Gasbeschaffenheit & Prozessbetriebsfälle (Gasseite)
Referenzgas (Erdgas H, DVGW G 260-konform): 92,5 % CH₄, 4,0 % C₂H₆, 1,0 % C₃H₈, 0,3 % n-C₄H₁₀, 1,2 % N₂, 1,0 % CO₂ $\implies M = 17{,}434\text{ g/mol}$, $\rho_n = 0{,}7799\text{ kg/Nm}^3$, $d = 0{,}6032$, $H_{s,n} = 11{,}396\text{ kWh/Nm}^3$, $W_{s,n} = 14{,}674\text{ kWh/Nm}^3$.

| Betriebsfall | $p_1$ [bar(ü)] | $T_1$ [°C] | $\dot{m}$ [kg/s] | $\dot{V}_n$ [Nm³/h] | $T_{2,\text{ungeh.}}$ [°C] | $T_{\text{vor}}$ [°C] | $T_2$ [°C] | $\dot{Q}_{\text{net}}$ [kW] | $\dot{V}_{\text{WW,net}}$ [m³/h] | Regler-Auslast. $K_{G,\text{eff}}$ |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| **Fall A (Max. Heizleistung)** | 60,0 | 0,0 | 15,0 | 69.240 | $-17{,}14$ | **19,53** | 5,00 | **784,2** | 37,23 | 37,9 % |
| **Fall B (Max. Volumenstrom)** | 40,0 | 15,0 | 15,0 | 69.240 | $+10{,}04$ | 15,00 | 10,04 | 0,0 | 0,00 | **69,7 %** |
| **Fall C (Teillast / Turndown)** | 60,0 | 15,0 | 5,0 | 23.080 | $-0{,}08$ | 19,53 | 5,00 | 59,6 | 2,83 | **12,6 %** |
| **Fall N (Nominalbetrieb)** | 50,0 | 8,0 | 10,0 | 46.160 | $-2{,}58$ | 14,99 | 5,00 | 177,7 | 8,44 | 31,0 % |

- **Auslegung Gasvorwärmer `W-101/201`:** Aus Fall A mit +15 % Auslegungszuschlag ergibt sich $\dot{Q}_{\text{des}} = 901{,}8\text{ kW} \implies$ **Spezifikation $\dot{Q}_{\text{spec}} = 910\text{ kW}$** je Schiene ($\dot{V}_{\text{WW,des}} = 43{,}20\text{ m}^3\text{/h}$, $m_{\text{WW,des}} = 12{,}19\text{ kg/s}$). Gewählte Geometrie: 160 Rohre $20 \times 2{,}0\text{ mm}$ (1.4571, $L = 2.600\text{ mm}$), Mantel DN 450 ($457{,}2 \times 12{,}5\text{ mm}$ P355NL1, $L_{\text{ges}} = 3.200\text{ mm}$), $A_{\text{inst}} = 26{,}14\text{ m}^2$ vs. $A_{\text{req}} = 19{,}81\text{ m}^2$ (**+32 % Verschmutzungs- und Leistungsreserve**).
- **Warmwasser-Hydraulik & Regelventil:** Gesamtdruckverlust auf dem Skid bei $43{,}2\text{ m}^3\text{/h}$ beträgt $\Delta p_{\text{skid}} = 1{,}30\text{ bar} \implies$ bauseitig erforderlicher Mindestdifferenzdruck an `TI-03`/`TI-04`: **$\Delta p_{\min} \ge 1{,}50\text{ bar}$**. WW-Regelventil `TCV-301/401` (`Samson Typ 3241 DN 65 PN 40`, $K_{vs} = 63\text{ m}^3\text{/h}$, gleichprozentig, Fail-Open) arbeitet mit optimaler Ventilautorität **$a = 0{,}37$**.

### 2.2 Druckstaffelung, Rohrleitungsauslegung & Schallschutz
- **Druckstufen & Flanschwahrheit:** Hochdruckseite (`G100-CS`, `W100-CS`): $MOP_u = 60\text{ bar(ü)}$, $DP_u = 63\text{ bar(ü)}$, **PN 100** ($STP_u = 90{,}0\text{ bar}$). *Wichtig:* PN 63 ist bei $100\,^\circ\text{C}$ nach DIN EN 1092-1 (P250GH: $58{,}5 < 60\text{ bar}$) unzulässig! Niederdruckseite (`G40-CS`): $DP_d = 40\text{ bar}$, **PN 40** ($STP_d = 57{,}2\text{ bar}$). Der **Spec Break PN 100 | PN 40** liegt exakt am Austritt des Inline-Schalldämpfers `S-101/201`.
- **Sicherheitskette DVGW G 491:** Arbeitsregler A $30{,}0\text{ bar}$ / B $29{,}2\text{ bar}$ $<$ Monitor `PCV-101M/201M` $31{,}5\text{ bar}$ $<$ SBV `PSV-101/201` $32{,}5\text{ bar}$ $<$ Gas-SAV `SDV-101/201` OPSO **$34{,}0\text{ bar(ü)}$** (max. Ansprechdruck bei AG 2,5: $34{,}85\text{ bar} < MIP_d = 35{,}2\text{ bar}$ bei $MOP_d = 32\text{ bar}$ bzw. $\ll 39{,}6\text{ bar}$ bei $MOP_d = 36\text{ bar}$).
- **Nennweiten & Strömungsgeschwindigkeiten (alle Wanddicken nach DIN EN 13480-3 nachgewiesen):**
  - Gas HD Eingang & Schienen: **DN 200** ($219{,}1 \times 8{,}0\text{ mm}$ P355NL1, $v_{\max} = 14{,}11 \le 20\text{ m/s}$)
  - Gas Reglerstrecke (kurz): **DN 100** ($114{,}3 \times 6{,}3\text{ mm}$ P355NL1, $v_{\max} = 56{,}26 \le 70\text{ m/s}$)
  - Gas ND Schienen: **DN 200** ($219{,}1 \times 6{,}3\text{ mm}$ P355NL1, $v_{\max} = 18{,}07 \le 20\text{ m/s}$)
  - Gas ND Ausgangssammler: **DN 250** ($273{,}0 \times 6{,}3\text{ mm}$ P355NL1, $v_{\max} = 11{,}36 \le 20\text{ m/s}$)
  - Warmwasser Schienen / Hauptsammler: **DN 80** ($v_{\max} = 2{,}45 \le 2{,}5\text{ m/s}$) / **DN 100** ($v_{\max} = 1{,}33 \le 2{,}0\text{ m/s}$)
- **Gasdruckregler-Auslegung:** Kombination `HON 711` SAV DN 100 + `HON 512` Monitor DN 100 ($K_G = 8.800$) + `HON 512` Arbeitsregler Low-Noise DN 100/200 ($K_G = 7.500$, $K_{G,\text{eff}} = 5.708$). Alle 4 Betriebsfälle liegen mit $12{,}6\text{–}69{,}7\,\%$ Auslastung (Stellverhältnis 5,55:1) im optimalen Regelbereich ohne Pendelneigung.
- **Schallabschätzung (DIN EN 60534-8-3 / TA Lärm):** Im ungünstigsten Fall A liegt der ungedämmte Schalldruckpegel bei $93{,}8\text{ dB(A)}$ @ 1 m. Durch das dreistufige Schallschutzpaket (**-12 dB** Low-Noise-Reglerkäfig, **-10 dB** Inline-Schalldämpfer `S-101/201`, **-8 dB** 50 mm Akustikdämmung Gas ND = **-30 dB gesamt**) wird der Pegel auf **$63{,}8\text{ dB(A)}$ @ 1 m** (Arbeitsplatzgrenzwert $80\text{ dB(A)}$ sicher eingehalten) und **$36{,}3\text{ dB(A)}$ @ 50 m** (TA Lärm Mischgebiet nachts $45\text{ dB(A)}$ bzw. allgemeines Wohngebiet $40\text{ dB(A)}$ sicher eingehalten) abgesenkt.

### 2.3 Gewichte, Fundamentlasten & Transport (Rinchnach)
- **Anlagengewichte (bottom-up aus Excel-MTO abgeglichen):** **$19.292\text{ kg}$ trocken** | **$19.992\text{ kg}$ Betrieb ($196{,}1\text{ kN}$)** | **$21.452\text{ kg}$ Hydrotest ($210{,}4\text{ kN}$)**.
- **Transportmodule:** Skid A **$8.559\text{ kg}$**, Skid B **$8.468\text{ kg}$**, Loseliefer-Spools **$2.265\text{ kg}$** $\implies$ 2 Standard-Sattelzüge, je 4 Hebeösen mit WLL $\ge 3{,}5\text{ t}$.
- **Standortlasten & Bodenpressung:** Schneelast Zone 3 ($s_k = 2{,}81\text{ kN/m}^2$, gesamt $191{,}3\text{ kN}$ auf Fundament), Wind Zone 1 ($q_p = 0{,}65\text{ kN/m}^2$, $F_w = 9{,}9\text{ kN}$), Betonfundament $43{,}4\text{ m}^3$ C30/37 ($1.085\text{ kN}$) $\implies$ charakteristische Bodenpressung **$17{,}3\text{ kN/m}^2 \ll 150\text{ kN/m}^2$** (16 × Schwerlastanker M20 A4-70).

---

## 3. Vollständiges Dokumentenregister (Kernumfang + Ergänzte Angebotsunterlagen)

| Ordner / Dokument | Datei(en) | Inhalt & Verwendungszweck | Status |
| :--- | :--- | :--- | :-: |
| **01 Auslegung** | `01_auslegung/regelwerksrecherche.md`<br>`01_auslegung/rahmendaten.md`<br>`01_auslegung/calc_01..04_*.py`, `run_all_calcs.py`<br>`01_auslegung/design_data.json` | Aktuelle Normenrecherche (2026), Auslegungsbasis & Annahmenregister, reproduzierbare Python-Realgas-/Festigkeits-/Schall-/Lastrechnungen (11/11 Checks PASS), Single-Source-of-Truth JSON | Final |
| **02 Fließbild** | `02_fliessbild/ri_fliessbild.dwg`<br>`02_fliessbild/ri_fliessbild.pdf` (+ `.dxf`, `gen_pid.py`) | Normgerechtes R&I-Fließbild (DIN EN ISO 10628-2 / 7200) mit 2×100 % Gas & WW 90/70 °C, W-SAV, Battery Limit Gegenflansch, Legende & Schnittstellen | Final |
| **03 Komponenten** | `03_komponenten/komponentenrecherche.md`<br>`03_komponenten/datenblaetter/DS-01..DS-05_*.md` | Marktrecherche realer Hauptkomponenten (HEAT, Honeywell RMG, Samson, LESER, Böhmer, RMA, E+H, WIKA) + 5 strukturierte Komponentendatenblätter | Final |
| **04 CAD 3D** | `04_cad_3d/gdra_skid.step`, `.glb`, `.sc`<br>`04_cad_3d/build_gdra_skid.ts`<br>`04_cad_3d/views/{iso,iso_sw,top,front,side_west}.png` | Vollparametrisches 3D-B-rep-Skidmodell (63 Körper, **0 Kollisionen verifiziert**), Centerline 800 mm, Fundament, W-SAV, 5 gerenderte Ansichten | Final |
| **05 2D-Layout** | `05_zeichnungen_2d/draufsicht.dwg`<br>`05_zeichnungen_2d/draufsicht.pdf` (+ `.dxf`, `gen_draufsicht.py`) | Bemaßter 2D-Aufstellungsplan (Draufsicht 1:25 + Längsschnitt Süd 1:40) inkl. Fundament, Modul-Trennfuge, Wartungs-/ATEX-Zonen & Gewichte | Final |
| **06 Isometrie** | `06_isometrie/isometrie_strang_a.dwg`<br>`06_isometrie/isometrie_strang_a.pdf` (+ `.dxf`, `gen_isometrie.py`) | Normgerechte Rohrisometrie Strang A (DIN EN ISO 6412-2) mit Nordpfeil, Höhenkoten, Maßen, 18 Schweißnaht-IDs und Stückliste (MTO) | Final |
| **07 Listen (Excel)** | `07_listen/armaturen_geraeteliste.xlsx` (+ `gen_excel.py`) | 6-blättrige Kalkulations-Arbeitsmappe (*Übersicht*, *Geräte*, *Armaturen*, *Instrumentierung*, *Rohrleitungen*, *Skid_Stahlbau*), live-verknüpfte Formeln (**0 Fehlerzellen**) | Final |
| **08 Bericht** | `08_bericht/projektbericht.md` | Vorliegender zusammenfassender Basic-Engineering-Projektbericht, Offene-Punkte-Liste & QS-Nachweis | Final |
| **09 Angebotsunterlagen** *(ergänzt)* | `09_angebotsunterlagen/lieferabgrenzungsmatrix.md`<br>`09_angebotsunterlagen/rohrklassen_werkstoffe.md`<br>`09_angebotsunterlagen/emsr_steuerungskonzept.md`<br>`09_angebotsunterlagen/pruefung_fat_doku.md`<br>`09_angebotsunterlagen/fundament_transport.md` | **Anlagenbauer-Paket für risikofreie Kalkulation:** AG/AN-Matrix & Tie-in-Liste `TI-01`–`TI-08`, Rohrklassen/C4/Dämmung, EMSR/W-SAV/E/A-Liste, ITP/PED/FAT-Plan, Fundament-/Transport-/Kranplan | Final |

---

## 4. Offene Punkte, Annahmen & Aufgaben für das Detail Engineering (AN / AG)

Gemäß `spec.md` § 3.1 ist die Planungstiefe bewusst auf das **Basic Engineering** begrenzt. Folgende Punkte sind im Zuge der Angebotsklärung bzw. im nachfolgenden **Detail Engineering des Auftragnehmers** final zu klären und nachzuweisen:

| Nr. | Thema / Offener Punkt | Getroffene Basic-Engineering-Annahme | Klärung durch | Phase |
| :-: | :--- | :--- | :-: | :--- |
| **OP-01** | **Tatsächliche Gasbeschaffenheit & Kondensatgehalt** | Referenz-Erdgas H nach DVGW G 260 (92,5 % CH₄), trockenes Ferngas | AG | Angebotsklärung |
| **OP-02** | **Auslegungsdruck Abgangsnetz ($MOP_d$)** | $MOP_d \ge 32\text{ bar(ü)}$ (empfohlen $36\text{ bar(ü)}$, PN 40); SAV OPSO $34{,}0\text{ bar}$ | AG | Angebotsklärung |
| **OP-03** | **Externe WW-Hydraulik & Glykol-Freigabe** | Wasser/MEG 60/40 Gew.-%, bauseitig $\Delta p \ge 1{,}50\text{ bar}$ an `TI-03`/`TI-04` bei $43{,}2\text{ m}^3\text{/h}$ | AG | Angebotsklärung |
| **OP-04** | **Baugrundgutachten & zulässige Bodenpressung** | Tragfähiger Untergrund $\sigma_{\text{zul}} \ge 150\text{ kN/m}^2$ (vorh. nur $17{,}3\text{ kN/m}^2$) | AG | Vor Bauausführung |
| **OP-05** | **Schallimmissionsort / Abstand Wohnbebauung** | $\ge 50\text{ m}$ zu Wohn-/Mischgebiet ($36{,}3\text{ dB(A)}$ @ 50 m); sonst Option Schallhaube | AG | Genehmigung |
| **OP-06** | **Stellantrieb `TCV-301/401` (Elektrisch vs. Pneumatisch)** | Empfohlen: Ex-elektrischer Antrieb mit Feder-Fail-Open (kein bauseitiges Druckluftnetz) | AG / AN | Angebotsklärung |
| **OP-07** | **Flanschnorm-Harmonisierung Reglerstrecke** | EN 1092-1 PN 100 durchgängig bzw. Übergang auf ASME Class 600 direkt an HON 512/711 | AN | Detail Engineering |
| **OP-08** | **Finale Rohrstatik (CAESAR II / ROHR2) & Skid-Stahlbaustatik** | Wanddicken nach EN 13480-3 nachgewiesen; finale Flexibilitäts-, Auflager- & Dübelstatik durch AN | AN | Detail Engineering |
| **OP-09** | **Werkstattzeichnungen, Schweißnahtdetail & PED-Vorprüfung** | Nicht Teil des Basic Engineering; vollständige Fertigungsunterlagen + Benannte Stelle durch AN | AN | Detail Engineering |
| **OP-10** | **Schaltschrank / SPS-Liefergrenze & Kranbeistellung** | Standardmäßig bauseits (AG); als klare Optionen 1 & 2 im AN-Angebot separat auszuweisen | AG / AN | Vergabe |

---

## 5. Ergebnis der internen Qualitäts- und Konsistenzprüfung (QA Audit)

Alle erstellten Gewerke wurden einer durchgängigen technischen und visuellen Selbstprüfung unterzogen:
1. **Reproduzierbare Berechnungen (11/11 Checks PASS):** Sämtliche thermodynamischen, hydraulischen, festigkeitstechnischen, akustischen und statischen Nachweise laufen fehlerfrei über `01_auslegung/run_all_calcs.py` und speisen die zentrale Datendatei `01_auslegung/design_data.json`.
2. **3D-CAD Kollisionsfreiheit (0 Interferenzen):** Das parametrische 3D-B-rep-Modell (`04_cad_3d/gdra_skid.step`) wurde mit dem SolidCraft-Kollisionsprüfer über alle **63 Festkörper** vollständig geprüft (`checked_bodies: 63`, `interference_count: 0`, `unchecked_count: 0`, `truncated: false`). Alle 5 Ansichten (`iso`, `iso_sw`, `top`, `front`, `side_west`) wurden gerendert und visuell abgenommen.
3. **2D-CAD Zeichnungen (visuell geprüft):** Das R&I-Fließbild (`02_fliessbild/ri_fliessbild.pdf`), der 2D-Aufstellungsplan (`05_zeichnungen_2d/draufsicht.pdf`) und die Rohrisometrie Strang A (`06_isometrie/isometrie_strang_a.pdf`) wurden als normgerechte `.dwg`- und `.pdf`-Dateien exportiert und visuell auf Maßhaltigkeit, Schriftfeld, Lesbarkeit und Überlappungsfreiheit geprüft und nachgebessert.
4. **Excel-Kalkulationsmappe (0 Fehlerzellen):** Alle 6 Blätter von `07_listen/armaturen_geraeteliste.xlsx` wurden mittels Live-Rechenkern (GridCraft) neu berechnet, auf Fehlerzellen (`#REF!`, `#NAME?`, `#VALUE!`, `#DIV/0!`) geprüft (Ergebnis: **0 Fehler**), mit gespeicherten Ergebniswerten archiviert und blattweise visuell kontrolliert.
5. **100 % Zahlen- & Tag-Konsistenz:** Sämtliche Schlüsselgrößen (Tag-Nummern `F-101` bis `TI-08`, Centerline $+800\text{ mm}$, Leistung $910\text{ kW}$, Druckstufen PN 100 / PN 40 / PN 16, W-SAV $6{,}0\text{ bar}$, Trocken-/Betriebs-/Hydrotestmassen $19.292 / 19.992 / 21.452\text{ kg}$, Modulgewichte $8.559 / 8.468\text{ kg}$, Betonvolumen $43{,}4\text{ m}^3$ und Bodenpressung $17{,}3\text{ kN/m}^2$) stimmen über alle 9 Ordner exakt überein.
