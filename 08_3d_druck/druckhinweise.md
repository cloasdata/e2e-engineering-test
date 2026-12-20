# 3D-Druck-Aufbereitung & Projekteinstellungen (OrcaSlicer)

**Datei:** [gdra_modell.3mf](file:///c:/projects/AI-Engineering-Test/08_3d_druck/gdra_modell.3mf)  
**Basismodell (CAD):** [gdra_modell_1to60.sc](file:///c:/projects/AI-Engineering-Test/08_3d_druck/gdra_modell_1to60.sc) / [gdra_modell_1to60.stl](file:///c:/projects/AI-Engineering-Test/08_3d_druck/gdra_modell_1to60.stl)  
**Aufbereitungsskript:** [build_printable_model.py](file:///c:/projects/AI-Engineering-Test/08_3d_druck/build_printable_model.py)

---

## 1. Modellmaßstab & Druckgerechte Aufbereitung (DfAM)

Die reale Gasdruckregelanlage besitzt eine Grundfläche von $12{,}000 \times 6{,}500\text{ mm}$ (zzgl. unterirdischer Anbindungen bis $Z = -1{,}200\text{ mm}$ und Ausblaseleitungen bis $Z = +3{,}400\text{ mm}$). Für ein stabiles, direkt druckbares Anschauungsmodell wurde das 3D-CAD-Modell wie folgt aufbereitet:

- **Modellmaßstab:** **1 : 60**
- **Modellabmessungen auf dem Druckbett:** **$200{,}0 \times 108{,}3 \times 64{,}3\text{ mm}$** (passt problemlos auf Standard-Druckbetten wie $256 \times 256\text{ mm}$ Bambu Lab P1S/X1C oder $220 \times 220\text{ mm}$ Prusa/Ender).
- **Flache Druckbettauflage ($Z = 0{,}0\text{ mm}$):** Die unterirdischen Rohrabschnitte unterhalb der Fundamentunterkante (`Z < -400 mm` im 1:1-Modell) wurden entfernt, sodass die Bodenplatte vollflächig und plan auf dem Druckbett aufliegt.
- **Mindestwandstärke / -durchmesser:** Feine Geometrien (Ausblaseleitungen DN 50, Handradwellen, Messstutzen), die im Maßstab 1:60 unter $1{,}0\text{ mm}$ lägen, wurden automatisch auf mindestens **$1{,}8\text{ mm}$** (≥ 4 Wandlinien bei $0{,}4\text{ mm}$-Düse) verstärkt.

---

## 2. Eingebettete OrcaSlicer-Projekteinstellungen (`Metadata/project_settings.config`)

Die `.3mf`-Datei enthält neben der triangulierten SolidCraft-3D-Geometrie (`3D/3dmodel.model`) die vollständigen OrcaSlicer-Projektmetadaten (`Metadata/project_settings.config`, `Metadata/model_settings.config`, `Metadata/slice_info.config`):

| Parameter | Eingestellter Wert | Begründung |
| :--- | :--- | :--- |
| **Druckerprofil** | Bambu Lab P1S (0.4 mm Düse) | Standard-Hochgeschwindigkeits-FDM ($256 \times 256 \times 256\text{ mm}$) |
| **Material / Filament** | Generic PLA (215 °C Düse / 55 °C Bett) | Verzugsfrei für große flache Bodenplatte ($200 \times 108\text{ mm}$) |
| **Schichthöhe** | 0,16 mm (erste Schicht 0,20 mm) | Hohe Detailtreue an Flanschen, Armaturen und Vorwärmern |
| **Wandlinien / Decke / Boden** | 3 Wandlinien, 5 Deck-, 4 Bodenschichten | Hohe Festigkeit der freistehenden Rohre & Kamine |
| **Wandgenerator** | Arachne (`detect_thin_wall = 1`) | Saubere Ausprägung feiner Armaturendetails |
| **Füllung (Infill)** | 15 % Gyroid | Ausgewogenes Verhältnis aus Gewicht, Stabilität und Druckzeit |
| **Stützstruktur** | Baumstützen (`tree(auto)`, `tree_slim`), nur ab Druckbett, ab 30° | Stützt horizontale Rohrstrecken ($Z \approx 20\text{ mm}$) leicht entfernbar ab |
| **Betthaftung** | Außen-Brim (5 mm) | Verhindert Warping an den Ecken der 200-mm-Fundamentplatte |
| **Elefantenfuß-Kompensation** | 0,15 mm | Maßhaltige Unterkante der Grundplatte |

---

## 3. Hinweise zum Druck & Nachbearbeitung

1. **Öffnen in OrcaSlicer:** `gdra_modell.3mf` direkt in OrcaSlicer öffnen → alle Projekteinstellungen werden automatisch geladen (bei anderem Drucker lediglich das Ziel-Druckerprofil auswählen).
2. **Stützstrukturen:** Die schlanken Baumstützen unter den horizontalen Rohrleitungen lassen sich nach dem Abkühlen mit einer Spitzzange sauber entfernen.
3. **Mehrfarb-Option (AMS):** Da alle 191 Einzelkörper aus SolidCraft nach Funktionsgruppen benannt erhalten bleiben, können Rohrleitungen (Gelb), Filter/Regler (Blau), SAV (Rot), Vorwärmer (Silber) und Fundament (Grau) im OrcaSlicer-Objektbaum direkt separaten AMS-Filamenten zugewiesen werden.
