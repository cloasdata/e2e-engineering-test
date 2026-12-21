"""
Erzeugt das druckgerechte 1:60-Tischmodell (DfAM) fuer OrcaSlicer aus dem
3D-CAD-Konstruktionsskript (04_cad_3d/gdra_solidcraft_script.json):
- Massstab 1:60 (Fundament 200,0 x 108,3 x 8,0 mm -> passt auf jedes Standard-Druckbett >= 220x220 mm)
- Flache Auflage exakt auf Z = 0,0 mm (unterirdische Rohrleitungen unter OKF entfernt / buendig im Sockel)
- Mindestdurchmesser/-wandstaerken >= 1,8 mm fuer zuverlaessigen FDM-Druck (0,4 mm Duese)
- Anschliessender Export ueber SolidCraft als 3MF-Mesh + Verpackung als vollstaendiges OrcaSlicer-Projekt (.3mf)
  inkl. eingebetteter Projekteinstellungen (Metadata/project_settings.config & model_settings.config).
"""

import json
import os
import subprocess
import zipfile
import xml.etree.ElementTree as ET

SCALE = 1.0 / 60.0
MIN_DIM_MM = 1.8  # Mindestdurchmesser / -dicke am 1:60 Modell (4 Wandlinien bei 0,4 mm Duese)
Z_SHIFT_MM = 400.0  # Fundament war Z = -400..0 -> nach Shift Z = 0..400 (im 1:60: 0..6.67 mm)

with open("04_cad_3d/gdra_solidcraft_script.json", "r", encoding="utf-8") as f:
    src = json.load(f)

print_cmds = []
skipped = []

for step in src["commands"]:
    cmd = step["command"]
    p = dict(step["params"])
    bname = p.get("body_name", "")

    # Unterirdische Rohrleitungen unterhalb des Fundaments entfernen (flache Druckbettauflage Z=0!)
    if any(k in bname for k in ("_UG", "Riser_Low", "Drop_Low")):
        skipped.append(bname)
        continue

    if cmd == "solid.box":
        c = p["corner"]
        x, y, z = c[0] * SCALE, c[1] * SCALE, (c[2] + Z_SHIFT_MM) * SCALE
        l = max(p["length"] * SCALE, MIN_DIM_MM)
        w = max(p["width"] * SCALE, MIN_DIM_MM)
        h = max(p["height"] * SCALE, MIN_DIM_MM)
        if z < 0.0:
            h = max(h + z, MIN_DIM_MM)
            z = 0.0
        p["corner"] = [round(x, 3), round(y, 3), round(z, 3)]
        p["length"], p["width"], p["height"] = round(l, 3), round(w, 3), round(h, 3)
        print_cmds.append({"command": cmd, "params": p})

    elif cmd == "solid.cylinder":
        b = p["base"]
        axis = p.get("axis", "Z")
        x, y, z = b[0] * SCALE, b[1] * SCALE, (b[2] + Z_SHIFT_MM) * SCALE
        d = max(p["diameter"] * SCALE, MIN_DIM_MM)
        h = max(p["height"] * SCALE, MIN_DIM_MM)
        # Falls Zylinder in Z unter 0 startet (z.B. IJ-101/102 bei Z=-200 -> +200 -> 3.33 mm > 0, ok!)
        if axis == "Z" and z < 0.0:
            h = max(h + z, MIN_DIM_MM)
            z = 0.0
        p["base"] = [round(x, 3), round(y, 3), round(z, 3)]
        p["diameter"] = round(d, 3)
        p["height"] = round(h, 3)
        print_cmds.append({"command": cmd, "params": p})

    elif cmd == "solid.cone":
        b = p["base"]
        x, y, z = b[0] * SCALE, b[1] * SCALE, (b[2] + Z_SHIFT_MM) * SCALE
        p["base"] = [round(x, 3), round(y, 3), round(z, 3)]
        p["diameter"] = round(max(p["diameter"] * SCALE, MIN_DIM_MM), 3)
        p["top_diameter"] = round(max(p["top_diameter"] * SCALE, 0.8), 3)
        p["height"] = round(max(p["height"] * SCALE, 1.0), 3)
        print_cmds.append({"command": cmd, "params": p})

    elif cmd == "solid.sphere":
        c = p["center"]
        x, y, z = c[0] * SCALE, c[1] * SCALE, (c[2] + Z_SHIFT_MM) * SCALE
        p["center"] = [round(x, 3), round(y, 3), round(z, 3)]
        p["diameter"] = round(max(p["diameter"] * SCALE, MIN_DIM_MM), 3)
        print_cmds.append({"command": cmd, "params": p})

    elif cmd == "appearance.assign":
        bodies = [b for b in p["bodies"] if b not in skipped]
        if bodies:
            p["bodies"] = bodies
            print_cmds.append({"command": cmd, "params": p})

os.makedirs("08_3d_druck", exist_ok=True)
script_3d = "08_3d_druck/gdra_modell_1to60_script.json"
with open(script_3d, "w", encoding="utf-8") as f:
    json.dump({"commands": print_cmds}, f, indent=2)

print(f"Wrote {script_3d}: {len(print_cmds)} commands (skipped underground: {skipped})")

# SolidCraft ausfuehren -> kompaktes, druckbares 3MF-Basismodell + STL
raw_3mf = "08_3d_druck/gdra_modell_raw.3mf"
raw_stl = "08_3d_druck/gdra_modell_1to60.stl"
sc_file = "08_3d_druck/gdra_modell_1to60.sc"

subprocess.run([
    r"C:\Program Files\SolidCraft\solidcraft-cli.exe",
    "run", script_3d,
    "--save", sc_file,
    "--out", raw_3mf,
    "--out", raw_stl,
    "--chord", "0.12",
    "--flat-faces", "compact",
    "--curved-faces", "chord",
    "--validation", "off",
    "--quiet",
], check=True)

# ---------------------------------------------------------------------------
# OrcaSlicer-Projektdatei (.3mf) mit vollstaendigen Projekteinstellungen erzeugen
# ---------------------------------------------------------------------------
# OrcaSlicer liest Standard-3MF-Geometrie + Metadata/project_settings.config (JSON),
# Metadata/model_settings.config (XML) und Metadata/plate_1.json.
project_settings = {
    "from": "project",
    "name": "GDRA_Rinchnach_1to60_OrcaSlicer",
    "printer_model": "Bambu Lab P1S",
    "printer_settings_id": "Bambu Lab P1S 0.4 nozzle",
    "nozzle_diameter": ["0.4"],
    "printable_area": ["0x0", "256x0", "256x256", "0x256"],
    "printable_height": "256",
    "filament_settings_id": ["Generic PLA"],
    "filament_type": ["PLA"],
    "filament_colour": ["#D9D9D9"],
    "nozzle_temperature": ["215"],
    "nozzle_temperature_initial_layer": ["220"],
    "hot_plate_temp": ["55"],
    "hot_plate_temp_initial_layer": ["55"],
    "print_settings_id": "0.16mm Optimal @BBL X1C",
    "layer_height": "0.16",
    "initial_layer_print_height": "0.2",
    "wall_loops": "3",
    "top_shell_layers": "5",
    "bottom_shell_layers": "4",
    "sparse_infill_density": "15%",
    "sparse_infill_pattern": "gyroid",
    "enable_support": "1",
    "support_type": "tree(auto)",
    "support_style": "tree_slim",
    "support_threshold_angle": "30",
    "support_on_build_plate_only": "1",
    "support_top_z_distance": "0.2",
    "brim_type": "outer_only",
    "brim_width": "5",
    "seam_position": "aligned",
    "outer_wall_speed": "120",
    "inner_wall_speed": "200",
    "sparse_infill_speed": "220",
    "detect_thin_wall": "1",
    "wall_generator": "arachne",
    "arachne_minimum_wall_width": "85%",
    "elefant_foot_compensation": "0.15",
}

model_settings_xml = '''<?xml version="1.0" encoding="UTF-8"?>
<config>
  <object id="1">
    <metadata key="name" value="GDRA_Rinchnach_1zu60"/>
    <metadata key="extruder" value="1"/>
    <metadata key="wall_loops" value="3"/>
    <metadata key="sparse_infill_density" value="15%"/>
    <metadata key="enable_support" value="1"/>
    <metadata key="support_type" value="tree(auto)"/>
  </object>
  <plate>
    <metadata key="plater_id" value="1"/>
    <metadata key="plater_name" value="GDRA Rinchnach 1:60 (200x108 mm)"/>
    <metadata key="locked" value="false"/>
    <model_instance>
      <metadata key="object_id" value="1"/>
      <metadata key="instance_id" value="0"/>
      <metadata key="identify_id" value="1"/>
    </model_instance>
  </plate>
</config>
'''

slice_info_xml = '''<?xml version="1.0" encoding="UTF-8"?>
<config>
  <header>
    <header_item key="X-BBL-Client-Type" value="slicer"/>
    <header_item key="X-BBL-Client-Version" value="2.2.0"/>
  </header>
</config>
'''

final_3mf = "08_3d_druck/gdra_modell.3mf"
with zipfile.ZipFile(raw_3mf, "r") as zin, zipfile.ZipFile(final_3mf, "w", zipfile.ZIP_DEFLATED) as zout:
    for item in zin.infolist():
        data = zin.read(item.filename)
        # Inhalt uebernehmen (SolidCraft 3D/3dmodel.model, [Content_Types].xml, _rels/.rels)
        zout.writestr(item, data)
    zout.writestr("Metadata/project_settings.config", json.dumps(project_settings, indent=4))
    zout.writestr("Metadata/model_settings.config", model_settings_xml)
    zout.writestr("Metadata/slice_info.config", slice_info_xml)

# Temporaeres raw_3mf entfernen
os.remove(raw_3mf)
print(f"Created OrcaSlicer project {final_3mf} ({os.path.getsize(final_3mf)} bytes)")
