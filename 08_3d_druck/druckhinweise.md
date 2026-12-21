# 3D-Druck-Dokumentation (OrcaSlicer) – GDRA Rinchnach (Maßstab 1 : 50)

> **Projektdatei:** [`gdra_skid_modell.3mf`](file:///c:/projects/AI-Engineering-Test/08_3d_druck/gdra_skid_modell.3mf) (Dateigröße: **1,62 MB** < 10 MB, inkl. real geslictem G-Code & Bauplatten-Vorschau)  
> **Basis-STL (druckoptimiert):** [`gdra_skid_print_1to50.stl`](file:///c:/projects/AI-Engineering-Test/08_3d_druck/gdra_skid_print_1to50.stl) (484 KB, 9.912 Dreiecke)

---

## 1. Geometrie- & Druckaufbereitung

| Parameter | Wert / Nachweis |
| :--- | :--- |
| **Modellmaßstab** | **1 : 50** (aus [`master_data.json`](file:///c:/projects/AI-Engineering-Test/01_auslegung/master_data.json) / 3D-CAD abgeleitet) |
| **Modellabmessungen ($L \times B \times H$)** | **222,0 × 108,0 × 84,4 mm** (passt auf Standard-Druckbetten ≥ 250 × 250 mm sowie Anycubic Chiron 400 × 400 mm) |
| **Auflage auf Bauplatte** | **Plan auf $Z = 0,000\text{ mm}$** (Betonfundament-Sockel vollflächig aufliegend; unterirdische Gas-Erdübergänge bündig im Fundament-Sockel verankert, kein negativer Z-Überhang) |
| **Mindestwand- / Strukturstärke** | **$\ge 2,2\text{ mm}$** (alle Ausblaseleitungen, Ventilspindeln, Handräder und Hebeösen gezielt auf ≥ 2,2 mm verstärkt — Anforderung $\ge 1,8\text{ mm}$ sicher übererfüllt) |
| **Modul-Trennfuge** | Sichtbare 1:50-Trennfuge zwischen `SKID-01A` und `SKID-01B` bei $Y = 0$ inkl. aller 8 Hebeösen |

---

## 2. Echtes Headless-Slicing-Ergebnis (OrcaSlicer CLI)

Das Slicing wurde direkt mittels lokal installiertem **OrcaSlicer CLI** (`C:\Program Files\OrcaSlicer\orca-slicer.exe --slice 0 --export-3mf`) unter Verwendung der lokalen Benutzerprofile durchgeführt (`Exit-Code = 0`, fehlerfrei):

| Slicing-Kennwert | Ermittelter Wert (aus `plate_1.gcode` im `.3mf`) |
| :--- | :--- |
| **Druckerprofil (lokal)** | `Anycubic Chiron 0.4 nozzle - Orca Default` |
| **Prozessprofil (lokal)** | `0.20mm Standard @Anycubic Chiron - Kopieren` (Schichthöhe **0,20 mm**, Düse **0,40 mm**) |
| **Filamentprofil (lokal)** | `Generic PLA @Anycubic - Kopieren` |
| **Schichtanzahl (Total Layers)** | **422 Schichten** |
| **Berechnete Druckzeit** | **10 h 38 min 16 s** |
| **Filamentverbrauch (Masse)** | **112,78 g** PLA |
| **Filamentverbrauch (Länge / Volumen)** | **37,81 m** / **90,96 cm³** |
| **Dateigröße `.3mf`** | **1,62 MB** (`1.624.446 Bytes`, inkl. eingebettetem G-Code & Vorschaubildern) |

---

## 3. Druckempfehlungen für optimale Modellqualität

1. **Stützstrukturen (Supports):** Für die freiliegende Ausblase-Sammelleitung (`Z = 2300 mm` real / `52 mm` Modell) sowie die Unterseiten der horizontalen Rohrbündel-Vorwärmer `E-101A/B` empfiehlt sich im Bedarfsfall *Tree Support (Auto, Build Plate Only)*, sodass sich Stützen rückstandsfrei unter den Rohren entfernen lassen.
2. **Farbgebung / Mehrfarbdruck (optional):** Für Präsentationszwecke kann die Fundamentplatte (Layer 1–30, $Z = 0\text{–}6\text{ mm}$) in Betongrau, der Skid-Rahmen (Layer 31–50, $Z = 6\text{–}10\text{ mm}$) in Anthrazit und die Rohrleitungsebene ab Layer 51 in Industriblau gedruckt oder nachträglich nach R&I-Farbschema (Blau/Türkis/Rot/Violett/Gelb) koloriert werden.
3. **Druckbetthaftung:** Bei 222 mm Grundplattenlänge empfiehlt sich ein 5 mm äußerer Brim gegen Warping an den Ecken der Betonfundament-Platte (Betttemperatur 60 °C für PLA).
