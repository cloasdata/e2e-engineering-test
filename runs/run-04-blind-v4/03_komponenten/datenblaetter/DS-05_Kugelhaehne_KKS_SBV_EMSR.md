# Anfragedatenblatt (RFQ): Kugelhähne, KKS-Isolierstücke, Gas-SBV & Feldinstrumentierung

## 1. Absperrkugelhähne (Gasseite) & KKS-Isolierstücke

| Tag-Nr. | Bauteil | Anz. | DN / PN | Baulänge [mm] | Masse [kg] | Technische Anforderungen & Referenzfabrikat |
| :--- | :--- | :-: | :---: | :-: | :-: | :--- |
| `HV-001`, `HV-101`, `HV-201` | HD-Absperrkugelhahn | 3 | DN 200 / PN 100 *(Cl. 600)* | 559 | 295 | **Böhmer** / **RMA Kehl**, voller Durchgang, doppelt gelagert (Trunnion), DBB, Fire-Safe ISO 10497, kaltzäh $-20\,^\circ\text{C}$, Schneckengetriebe mit Handrad, Endlagen AUF/ZU (Ex ia), TA Luft |
| `HV-102`, `HV-202` | ND-Absperrkugelhahn Schiene | 2 | DN 200 / PN 40 *(Cl. 300)* | 457 | 195 | **Böhmer** / **RMA Kehl**, voller Durchgang, Trunnion, DBB, Fire-Safe, kaltzäh $-20\,^\circ\text{C}$, Handgetriebe, Endlagen AUF/ZU (Ex ia) |
| `HV-002` | ND-Hauptabsperrkugelhahn | 1 | DN 250 / PN 40 *(Cl. 300)* | 568 | 340 | **Böhmer** / **RMA Kehl**, voller Durchgang, Trunnion, DBB, Fire-Safe, kaltzäh $-20\,^\circ\text{C}$, Handgetriebe, Endlagen AUF/ZU (Ex ia) |
| `IS-001` | KKS-Isolierstück Eingang | 1 | DN 200 / PN 100 | 600 | 145 | **RMA Kehl Typ IK** (BW 219,1×8,0 mm, L360NB/P355NL1), oberirdisch am Erdübergang, Durchschlag $\ge 5\text{ kV}$, inkl. Ex-Trennfunkenstrecke **DEHN EXFS 100** |
| `IS-002` | KKS-Isolierstück Ausgang | 1 | DN 250 / PN 40 | 600 | 165 | **RMA Kehl Typ IK** (BW 273,0×6,3 mm, L360NB/P355NL1), oberirdisch am Erdübergang, inkl. Ex-Trennfunkenstrecke **DEHN EXFS 100** |
| `PSV-101`, `PSV-201` | Gas-Sicherheitsabblaseventil (SBV) | 2 | DN 25×50 / PN 40 | 105×110 | 28 | **LESER Typ 441**, Ansprechdruck **$p_{so} = 32{,}5\text{ bar(ü)}$**, Vollhub, gasdichte Haube, TÜV-Abnahme nach AD 2000 A2 / ISO 4126-1 |

## 2. Feldinstrumentierung (Gas- & Warmwasserseite)

| Instrumenten-Typ | Tags | Anz. | Messbereich | Signal / Ex-Schutz | Referenzfabrikat |
| :--- | :--- | :-: | :--- | :--- | :--- |
| **Drucktransmitter (Gas HD/ND)** | `PT-001`, `PT-101`, `PT-201`, `PT-102`, `PT-202`, `PT-002` | 6 | 0–100 bar(ü) *(HD)* / 0–60 bar(ü) *(ND)* | 4–20 mA HART, Ex ia IIC T4, SIL 2, 3-fach-Ventilblock | **Endress+Hauser Cerabar PMP51B** |
| **Drucktransmitter (WW vor W-SAV)** | `PT-301`, `PT-401` | 2 | 0–25 bar(ü) *(Überlastfest 100 bar!)* | 4–20 mA HART, Ex ia IIC T4, Alarm bei $p > 5{,}0\text{ bar(ü)}$ | **Endress+Hauser Cerabar PMP51B** |
| **Differenzdrucktransmitter (Filter)** | `PDT-101`, `PDT-201` | 2 | 0–1,6 bar | 4–20 mA HART, Ex ia IIC T4, 5-fach-Ventilblock, Alarm 0,5 bar | **Endress+Hauser Deltabar PMD55B** |
| **Temperaturtransmitter (Gas & WW)** | `TT-001`, `TT-101`, `TT-201`, `TT-102`, `TT-202`, `TT-002`, `TT-301`, `TT-302`, `TT-402` | 9 | $-30\text{ bis }+120\,^\circ\text{C}$ | Pt100 Kl. A + 4–20 mA HART, Ex ia IIC T4, Flansch-Tauchhülse | **Endress+Hauser iTHERM TM131 / TMT72** |
| **Vor-Ort-Manometer** | `PI-001`, `PI-101`, `PI-201`, `PI-102`, `PI-202`, `PI-002`, `PI-301..304`, `PI-401..404` | 14 | 0–100 / 0–60 / 0–16 bar | NG 100, Sicherheitsausführung S3 (EN 837-1), glyzeringefüllt, Absperrventil | **WIKA Typ 233.50** |
| **Vor-Ort-Thermometer** | `TI-101`, `TI-201`, `TI-301`, `TI-302`, `TI-401`, `TI-402` | 6 | $-30\text{ bis }+120\,^\circ\text{C}$ | NG 100, Bimetall CrNi 1.4571, Tauchhülse, EN 13190 Kl. 1 | **WIKA Typ A55** |
| **Endlagenschalter (SAV, W-SAV, HV)** | `ZSC-101/201`, `ZSC-301A/B`, `ZSC-401A/B`, `ZSO/C-HV*` | 18 | Binär NAMUR (EN 60947-5-6) | Ex ia IIC T6, IP67, $-25\text{ bis }+70\,^\circ\text{C}$ | **Pepperl+Fuchs** / **Honeywell RMG** |
