# EMSR-, Sicherheits- & Steuerungskonzept (I&C Philosophy)

**Projekt:** Gasdruckregelanlage (GDRA) Rinchnach in Skidbauweise (2 × 100 %)  
**Dokument-Nr.:** GDRA-RIN-09-ICA-001 | **Revision:** 0 | **Datum:** 23.12.2026  
**Maßgebliche Regelwerke:** DVGW G 491:2022-07, DVGW G 499:2026-02, DVGW G 442:2015-11, DIN EN 12186:2026-02, ATEX 2014/34/EU, TRGS 720, DIN EN 61511

---

## 1. Automatisierungs- und Sicherheitsphilosophie

Die GDRA Rinchnach ist für einen **unbemannten, vollautomatischen 24/7-Dauerbetrieb** mit Fernüberwachung über die übergeordnete Netzleitwarte (SCADA) ausgelegt. Grundprinzip der Gasdruckregelung nach DVGW G 491 ist die **strikt hilfsenergieunabhängige (eigenmediumgesteuerte) Ausführung** aller sicherheitsrelevanten Druckregel- und Absperrfunktionen:
- **Gasdruckregelung & Überdruckabsicherung:** Erfolgt vollständig autonom über die pilotgesteuerten Arbeits- und Monitor-Regler (`HON 512`), das eigenmediumbetätigte Gas-SAV (`HON 711`) und das federbelastete SBV (`LESER 441`). Ein Ausfall der elektrischen Energieversorgung (230/400 V AC oder 24 V DC) beeinträchtigt die Gasversorgung und die Druckabsicherung **nicht**.
- **Wasserseitige Druckabsicherung (W-SAV):** Erfolgt ebenfalls vollständig autonom und hilfsenergieunabhängig durch die 4 eigenmediumbetätigten Wasser-SAV (`HON 790`, $p_{\text{set}} = 6{,}0\text{ bar(ü)}$) in Vor- und Rücklauf beider Vorwärmer.
- **Vorwärm-Temperaturregelung ($T_2 \ge 5\,^\circ\text{C}$):** Erfolgt elektrisch/elektronisch geregelt über die WW-Regelventile `TCV-301/401` mit **Fail-Open-Sicherheitsstellung** (bei Strom-/Signalfehler öffnet das Ventil vollständig, sodass eine Vereisung der Gasstrecke sicher ausgeschlossen ist!).

---

## 2. Druckstaffelung & 2 × 100 % Hot-Standby-Umschaltung

Die beiden identischen 100 %-Schienen (Schiene A = Betriebsschiene, Schiene B = heiße Reserveschiene / Hot Standby) arbeiten über eine **passive Druckstaffelung** ohne elektrische Umschaltautomatik:

| Sicherheits- / Regelstufe | Schiene A (Betrieb) | Schiene B (Hot Standby) | Funktion & Reaktion |
| :--- | :-: | :-: | :--- |
| **Arbeitsregler (`PCV-101` / `PCV-201`)** | **$30{,}0\text{ bar(ü)}$** | **$29{,}2\text{ bar(ü)}$** | Schiene A trägt 100 % Last; Schiene B steht unter Vordruck warmhaltend geschlossen. Bei Ausfall/SAV-Schluss von Schiene A sinkt $p_2$ auf $29{,}2\text{ bar(ü)}$ $\rightarrow$ Schiene B übernimmt verzögerungsfrei 100 % Last! |
| **Monitor-Regler (`PCV-101M` / `PCV-201M`)** | **$31{,}5\text{ bar(ü)}$** | **$31{,}5\text{ bar(ü)}$** | Im Normalbetrieb voll geöffnet (geringer $\Delta p$). Übernimmt bei Durchgehen des Arbeitsreglers automatisch die Druckregelung auf $31{,}5\text{ bar(ü)}$ (**1. Sicherheitsstufe**). |
| **Sicherheitsabblaseventil SBV (`PSV-101` / `PSV-201`)** | **$32{,}5\text{ bar(ü)}$** | **$32{,}5\text{ bar(ü)}$** | Fängt thermische Druckanstiege und Kleinstleckagen bei Nullabnahme ab (bläst über Ausblasekamin `TI-05` auf $+3{,}80\text{ m}$ ab), verhindert Fehlauslösungen des SAV. |
| **Gas-SAV OPSO (`SDV-101` / `SDV-201`)** | **$34{,}0\text{ bar(ü)}$** | **$34{,}0\text{ bar(ü)}$** | **2. unabhängige Sicherheitsstufe** (AG 2,5 $\rightarrow p_{\max} = 34{,}85 < MIP_d = 35{,}2\text{ bar}$). Schließt innerhalb $< 1\text{ s}$ irreversibel; Wiederöffnung nur manuell nach Störungsbeseitigung vor Ort! Endschalter `ZSC-101/201` meldet sofort an Leitwarte. |

*Betriebswechsel:* Zur gleichmäßigen Beanspruchung der Schienen (z. B. quartalsweise) können die Sollwerte der Piloten `HON 650` vor Ort einfach getauscht werden (Schiene B $\rightarrow 30{,}0\text{ bar}$, Schiene A $\rightarrow 29{,}2\text{ bar}$).

---

## 3. Vorwärm-Temperaturregelung & Winter-/Frostschutzkonzept

### 3.1 Kaskadenregelung auf $T_2 \ge 5{,}0\,^\circ\text{C}$
Jede Schiene besitzt einen eigenen Regelkreis (Software-PID in bauseitiger SPS bzw. optionalem Skid-Steuerschrank):
- **Führungsgröße (Master-Regler):** Gas-Ausgangstemperatur nach Druckreduzierung (`TT-102` für Schiene A, `TT-202` für Schiene B), Sollwert **$T_{2,\text{soll}} = +5{,}5\,^\circ\text{C}$** (inkl. $0{,}5\text{ K}$ Sicherheitszuschlag über Mindestwert $5{,}0\,^\circ\text{C}$; Alarm `TAL` bei $+2{,}0\,^\circ\text{C}$).
- **Hilfsregelgröße (Slave-Regler / Störgrößenaufschaltung):** Gas-Vorwärmtemperatur unmittelbar hinter dem Vorwärmer (`TT-101` / `TT-201`). Da sich bei Lastsprüngen oder $p_1$-Änderungen die Joule-Thomson-Abkühlung (bis $14{,}5\text{ K}$ in Fall A) schnell ändert, verhindert die Kaskadenführung über `TT-101`/`TT-201` ein Überschwingen und kompensiert die Totzeit des Rohrbündelwärmetauschers (~20–40 s).
- **Stellglied:** `TCV-301` (Schiene A) bzw. `TCV-401` (Schiene B), Samson Typ 3241 DN 65 PN 40 ($K_{vs} = 63\text{ m}^3\text{/h}$, gleichprozentig, im WW-Rücklauf angeordnet, Ventilautorität $a = 0{,}37$).
- **Fail-Safe-Verhalten:** **Fail-Open** (Federkraft-Rückstellung öffnet `TCV` bei Stromausfall oder Signalbruch $< 3{,}6\text{ mA}$). Bei Ausfall des externen Wärmeerzeugers (`TT-301` Vorlauf $< 60\,^\circ\text{C}$ oder `TT-102` $< 2\,^\circ\text{C}$) erfolgt ein priorisierter Sammelalarm an die Leitwarte.

### 3.2 Frostschutz- und Warmhaltekonzept (Rinchnach $-20\,^\circ\text{C}$)
1. **Primärer Frostschutz (Medium):** Befüllung des gesamten Warmwasserkreislaufs mit **Wasser / Monoethylenglykol 60/40 Gew.-%** (Gefrierpunkt $-23{,}8\,^\circ\text{C}$, korrosionsinhibiert).
2. **Hot-Standby-Warmhaltung der Reserveschiene:** Die im Hot Standby befindliche Schiene (z. B. Schiene B) darf im Winter weder einfrieren noch bei plötzlicher Lastübernahme einen Kälteschock erfahren. Deshalb ist parallel zu `TCV-301/401` ein gedrosselter **Frostschutz-/Warmhaltebypass DN 20** (3–5 % Nenndurchfluss, ca. $1{,}5\text{ m}^3\text{/h}$) bzw. eine konfigurierbare Mindestöffnung (`min_stroke = 5 %` bei $T_{\text{amb}} < +5\,^\circ\text{C}$) vorgesehen, welche den Mantelraum des Standby-Vorwärmers permanent auf ca. $40\text{–}60\,^\circ\text{C}$ warmhält.
3. **Vermeidung von Kessel-Rücklaufanhebungsproblemen:** Bei Sommerbetrieb (Fall B: $T_1 = 15\,^\circ\text{C}$, $p_1 = 40\text{ bar} \implies T_{2,\text{unheated}} = 10{,}0\,^\circ\text{C} > 5\,^\circ\text{C}$) schließt `TCV-301/401` vollständig; eine überströmende Mindestzirkulation außerhalb des Skids liegt in Verantwortung des externen Wärmeerzeugers (AG).

---

## 4. Wasserseitige Sicherheitskette (W-SAV nach DVGW G 499:2026-02)

Bei einem Rohrbündelbruch in `W-101` oder `W-201` dringt Erdgas mit bis zu $60\text{ bar(ü)}$ in den $3{,}5\text{ bar}$-Warmwassermantel ein. Das dreistufige Schutzkonzept schützt die externe PN 16-Warmwasseranlage zuverlässig:

1. **Stufe 1 – Früherkennung (EMSR):** Drucktransmitter `PT-301` (Schiene A) bzw. `PT-401` (Schiene B) im HD-Warmwasserabschnitt (Messbereich $0\text{–}25\text{ bar}$, berstsicher/überlastfest bis $100\text{ bar}$) löst bei **$p_{\text{WW}} \ge 5{,}0\text{ bar(ü)}$** (`PAH`) eine **Sofort-Störmeldung „Gasübertritt Verdacht Schiene A/B“** an die Leitwarte aus. *Optionale Erweiterung:* Ansteuerung eines Ex-Magnetventils an der Impulsleitung des Gas-SAV (`SDV-101/201`), um die betroffene Gasschiene bei Gasübertritt automatisch abzusperren.
2. **Stufe 2 – Autonome Absperrung (W-SAV):** Steigt der Druck weiter auf **$6{,}0\text{ bar(ü)}$**, schließen beide **Wasser-SAVs** der betroffenen Schiene (`SDV-301A` im Vorlauf UND `SDV-301B` im Rücklauf; Honeywell RMG `HON 790`, $PS = 160\text{ bar}$) vollständig eigenmediumbetätigt innerhalb von Sekundenbruchteilen. Die Rückmeldung erfolgt über induktive NAMUR-Endschalter `ZSC-301A/B` bzw. `ZSC-401A/B` direkt an die Leitwarte.
3. **Stufe 3 – Druckentlastung & Entgasung:** Der eingeschlossene HD-Abschnitt (Vorwärmer-Mantel + Rohre `W100-CS` bis W-SAV) ist voll gasdruckfest für $DP = 63\text{ bar}$ (PN 100) ausgelegt. Ergänzend begrenzt das federbelastete Sicherheitsventil `PSV-301`/`PSV-401` ($p_{\text{set}} = 8{,}0\text{ bar(ü)}$) am Entgasungstopf `D-301`/`D-401` den Druck und führt austretendes Gas-/Wasser-Gemisch sicher über die Abblaseleitung zum Kamin `TI-05` ab.

---

## 5. Signal- & E/A-Mengengerüst an den Klemmkästen `JB-01` / `JB-02`

Sämtliche Feldgeräte auf dem Skid werden vom AN werksseitig bis auf die Edelstahl-Klemmkästen `JB-01` (Schiene A + gemeinsame Eingangs-/Ausgangssignale) und `JB-02` (Schiene B) vorverdrahtet.

| Signalkategorie | Signalart / Ex-Schutz | Anzahl Signale | Zugehörige Messstellen (Tag-Nr.) |
| :--- | :--- | :-: | :--- |
| **Analogeingänge (AI) – Druck** | 4–20 mA HART, **Ex ia IIC T4** | **10** | `PT-001`, `PT-101`, `PT-201`, `PT-102`, `PT-202`, `PT-002`, `PDT-101`, `PDT-201`, `PT-301`, `PT-401` |
| **Analogeingänge (AI) – Temperatur** | Pt100 / 4–20 mA HART, **Ex ia IIC T4** | **9** | `TT-001`, `TT-101`, `TT-201`, `TT-102`, `TT-202`, `TT-002`, `TT-301` (WW VL), `TT-302` (WW RL A), `TT-402` (WW RL B) |
| **Analogausgänge (AO) – Regelung** | 4–20 mA HART, **Ex ia IIC T4** | **2** | Stellungsregler `TCV-301` (Schiene A), `TCV-401` (Schiene B) |
| **Digitaleingänge (DI) – Sicherheit (SAV & W-SAV)** | NAMUR (EN 60947-5-6), **Ex ia IIC T6** | **6** | `ZSC-101`, `ZSC-201` (Gas-SAV ZU), `ZSC-301A`, `ZSC-301B`, `ZSC-401A`, `ZSC-401B` (W-SAV ZU) |
| **Digitaleingänge (DI) – Handarmaturen** | NAMUR, **Ex ia IIC T6** | **12** | Endschalter AUF/ZU für `HV-001`, `HV-101`, `HV-201`, `HV-102`, `HV-202`, `HV-002` (je 2 Kontakte) |
| **Leistungs-/Hilfsenergie (optional Antrieb `TCV`)** | 24 V DC / 230 V AC, **Ex d / Ex e** | **2** | Elektrische Fail-Open-Antriebe `TCV-301` & `TCV-401` (ca. $2 \times 150\text{ W}$), falls nicht pneumatisch |
| **Reserveklemmen & Verdrahtung** | Ex-i & Ex-e getrennt | **+20 %** | Mindestens 8 freie Klemmenpaare je Klemmkasten inkl. Trennwand Ex-i / Ex-e |
| **GESAMT E/A-PUNKTE** | | **41 E/A** | **Zzgl. 20 Vor-Ort-Anzeigen (14 × PI, 6 × TI mechanisch ohne Verdrahtung)** |

### 5.1 Energiebedarf & USV (Bauseitige Bereitstellung)
- **Steuerspannung & Instrumentierung:** 24 V DC (aus bauseitiger 230 V AC-Einspeisung mit 24 V DC-USV, Autonomiezeit $\ge 4\text{ h}$ für Messwertübertragung & Alarmierung bei Netzausfall).
- **Gesamtanschlussleistung Skid (EMSR + 2 × TCV-Antrieb + ggf. Begleitheizung/Beleuchtung):** $< 1{,}5\text{ kVA}$ (230 V AC, 1-phasig, 16 A).

---

## 6. Konzeptionelle ATEX-Zoneneinteilung (DVGW G 442 / TRGS 720)

Durch die **Außenaufstellung** (natürliche Dauerbelüftung) werden die Explosionsschutzbereiche im Vergleich zu geschlossenen Stationsgebäuden drastisch minimiert:
- **Ex-Zone 1:** Kugelförmiger Bereich $R = 3{,}0\text{ m}$ um die Mündungen der beiden Ausblasekamine `TI-05A` und `TI-05B` ($Z = +3{,}80\text{ m}$ ü. OKF) sowie $R = 1{,}0\text{ m}$ um die manuellen Kondensatablassstellen `TI-06A/B` an `F-101/201` (während des Ablassvorgangs).
- **Ex-Zone 2:** Bereich $R = 2{,}0\text{ m}$ um alle lösbaren gasführenden Flanschverbindungen, Regler-Atmungsöffnungen und Armaturenstopfbuchsen (umschließt das gesamte Skid-Volumen bis $1{,}0\text{ m}$ über Anlagenteile).
- **Anforderung an Betriebsmittel:** Aus Gründen der Vereinheitlichung und Erhöhung der Sicherheitsmarge werden **sämtliche elektrischen Betriebsmittel auf dem Skid mindestens für Zone 1 (Gerätekategorie 2G, Explosionsgruppe IIC, Temperaturklasse T4, Schutzart $\ge\text{IP66}$, $-25\,^\circ\text{C}$ bis $+60\,^\circ\text{C}$)** spezifiziert.
- **Erdung & Blitzschutz:** Alle metallischen Anlagenteile, Flansche (wo erforderlich über Potentialausgleichsbrücken), Gitterroste und Apparate sind niederohmig ($< 10\,\Omega$, Ziel $< 1\,\Omega$) mit dem Skid-Rahmen und über die 4 Erdungsfahnen `TI-08` mit dem bauseitigen Fundamenterder verbunden. Die KKS-Isolierstücke `IS-001/002` sind mit Ex-Trennfunkenstrecken (`DEHN EXFS 100`) gegen Überspannung/Blitzeinschlag aus der Fernleitung geschützt.
