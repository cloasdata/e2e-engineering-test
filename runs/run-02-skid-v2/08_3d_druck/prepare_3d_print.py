"""
Erzeugt ein druckoptimiertes 1:50-Skid-Modell aus 01_auslegung/master_data.json
für den FDM-3D-Druck in OrcaSlicer:
  - Maßstab 1:50 -> Grundplatte 210 x 108 mm (passt auf Standard-Druckbett 256x256 mm)
  - Plan auf Z = 0,0 mm (Betonfundament-Sockel auf Bauplatte; Erdübergänge sauber im Sockel eingebettet)
  - Alle Mindestwandstärken / Rohrdurchmesser >= 2,0 mm (Anforderung spec.md: >= 1,8 mm)
  - 100 % wasserdichte, druckbare Geometrie -> 08_3d_druck/gdra_skid_print_1to50.stl
"""

import json
import math
from pathlib import Path
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parent.parent
M = json.loads((ROOT / "01_auslegung" / "master_data.json").read_text(encoding="utf-8"))

S = 1.0 / 50.0   # 1:50 scale: 1000 mm real = 20 mm print
Z_SHIFT = 300.0  # Foundation bottom Z=-300 mm -> print Z=0.0 mm!
MIN_D = 2.2      # Strictly >= 1.8 mm minimum feature thickness (2.2 mm safety margin!)

meshes = []

def sx(x): return (x + 500.0) * S  # X=-500 -> 0
def sy(y): return (y + 2900.0) * S # Y=-2900 -> 0
def sz(z): return (z + Z_SHIFT) * S

def add_box(x_min, x_max, y_min, y_max, z_min, z_max):
    dx = max((x_max - x_min) * S, MIN_D)
    dy = max((y_max - y_min) * S, MIN_D)
    dz = max((z_max - z_min) * S, MIN_D)
    cx = (sx(x_min) + sx(x_max)) / 2.0
    cy = (sy(y_min) + sy(y_max)) / 2.0
    cz = (sz(z_min) + sz(z_max)) / 2.0
    # Ensure bottom never dips below Z=0
    if cz - dz / 2.0 < 0:
        cz = dz / 2.0
    b = trimesh.creation.box(extents=[dx, dy, dz])
    b.apply_translation([cx, cy, cz])
    meshes.append(b)

def add_cyl(p1_real, p2_real, d_real, sections=24):
    p1 = np.array([sx(p1_real[0]), sy(p1_real[1]), sz(p1_real[2])], dtype=float)
    p2 = np.array([sx(p2_real[0]), sy(p2_real[1]), sz(p2_real[2])], dtype=float)
    vec = p2 - p1
    length = np.linalg.norm(vec)
    if length < 1e-4:
        return
    r = max((d_real * S) / 2.0, MIN_D / 2.0)
    c = trimesh.creation.cylinder(radius=r, height=length, sections=sections)
    z_axis = np.array([0.0, 0.0, 1.0])
    direction = vec / length
    rot = trimesh.geometry.align_vectors(z_axis, direction)
    c.apply_transform(rot)
    c.apply_translation((p1 + p2) / 2.0)
    meshes.append(c)

def add_sphere(p_real, d_real):
    r = max((d_real * S) / 2.0, MIN_D / 2.0)
    sp = trimesh.creation.icosphere(subdivisions=2, radius=r)
    sp.apply_translation([sx(p_real[0]), sy(p_real[1]), sz(p_real[2])])
    meshes.append(sp)

# 1. Foundation Plinth (Z=-300..0 -> Print Z=0.0..6.0 mm, extended X=-1150..9950 to hold inlet/outlet underground risers cleanly on Z=0!)
add_box(-1150, 9950, -2900, 2500, -300, 0)

# 2. Modular Skid Frames SKID-01A & SKID-01B (Z=0..200 -> Print Z=6.0..10.0 mm) with visible split groove at Y=0
add_box(0, 8800, -2400, -30, 0, 200)
add_box(0, 8800, 30, 2000, 0, 200)
# 8x Lifting lugs (thickened to >= 2.2 mm for crisp printing)
for skid in M["geometry"]["skids"]:
    for lx, ly in skid["lifting_lugs_xy"]:
        add_box(lx - 90, lx + 90, ly - 55, ly + 55, 180, 380)

CL = 800.0

# 3. Gas Inlet & Outlet Risers (rising out of foundation plinth Z=-50 -> Z=800 -> headers)
add_cyl((-950, 0, -50), (-950, 0, CL), 219.1)
add_sphere((-950, 0, CL), 219.1)
add_cyl((-950, 0, CL), (850, 0, CL), 219.1)
add_cyl((-520, 0, CL), (-280, 0, CL), 310.0)  # IJ-101
add_cyl((100, 0, CL), (450, 0, CL), 330.0)    # XV-101
add_cyl((275, 0, CL), (275, 0, CL + 360), 120.0)
add_cyl((275, 0, CL + 330), (275, 0, CL + 440), 340.0)

# Inlet & Outlet Headers
add_cyl((850, -800, CL), (850, 800, CL), 219.1)
add_sphere((850, -800, CL), 219.1)
add_sphere((850, 800, CL), 219.1)
add_cyl((7900, -800, CL), (7900, 800, CL), 219.1)
add_sphere((7900, -800, CL), 219.1)
add_sphere((7900, 800, CL), 219.1)

add_cyl((7900, 0, CL), (9750, 0, CL), 219.1)
add_sphere((9750, 0, CL), 219.1)
add_cyl((9750, 0, -50), (9750, 0, CL), 219.1)
add_cyl((8200, 0, CL), (8550, 0, CL), 320.0)  # XV-104
add_cyl((8375, 0, CL), (8375, 0, CL + 360), 120.0)
add_cyl((8375, 0, CL + 330), (8375, 0, CL + 440), 340.0)
add_cyl((8980, 0, CL), (9220, 0, CL), 300.0)  # IJ-102

# 4. Both Trains A & B (Y = -800 & +800)
for yt in [-800.0, 800.0]:
    # Main gas runs
    add_cyl((850, yt, CL), (4850, yt, CL), 219.1)
    add_cyl((4850, yt, CL), (6200, yt, CL), 140.0)  # Reinforced >= 2.8 mm print
    add_cyl((6200, yt, CL), (7900, yt, CL), 219.1)
    # Supports down to skid deck Z=180 (self-supporting for FDM print!)
    for sx_pos in [850, 1275, 3150, 4350, 5525, 7275, 7900]:
        add_box(sx_pos - 75, sx_pos + 75, yt - 110, yt + 110, 180, CL - 80)
    # XV-102
    add_cyl((1100, yt, CL), (1450, yt, CL), 330.0)
    add_cyl((1275, yt, CL), (1275, yt, CL + 350), 120.0)
    add_cyl((1275, yt, CL + 320), (1275, yt, CL + 430), 320.0)
    # F-101 Cartridge Filter (pedestal + vertical vessel + TRC lid)
    add_cyl((2100, yt, 180), (2100, yt, 1920), 406.0)
    add_cyl((2100, yt, 1860), (2100, yt, 1980), 480.0)
    # E-101 Gas Preheater
    add_cyl((2850, yt, CL), (4650, yt, CL), 508.0)
    add_cyl((2820, yt, CL), (2940, yt, CL), 580.0)
    add_cyl((4560, yt, CL), (4680, yt, CL), 580.0)
    # SSV-101, PCV-102, PCV-101
    add_cyl((4980, yt, CL), (5280, yt, CL), 220.0)
    add_box(5020, 5220, yt - 90, yt + 90, CL + 60, CL + 310)
    add_cyl((5380, yt, CL), (5680, yt, CL), 230.0)
    add_cyl((5525, yt, CL + 40), (5525, yt, CL + 290), 250.0)
    add_cyl((5770, yt, CL), (6280, yt, CL), 280.0)
    add_cyl((5920, yt, CL + 50), (5920, yt, CL + 330), 290.0)
    # XV-103
    add_cyl((7100, yt, CL), (7450, yt, CL), 320.0)
    add_cyl((7275, yt, CL), (7275, yt, CL + 350), 120.0)
    add_cyl((7275, yt, CL + 320), (7275, yt, CL + 430), 320.0)
    # Vent risers & overhead collector (reinforced D=130 mm -> 2.6 mm print >= 1.8 mm!)
    add_cyl((2650, yt, CL), (2650, yt, 2300), 130.0)
    add_cyl((6650, yt, CL), (6650, yt, 2300), 140.0)
    add_cyl((2650, yt, 2300), (6650, yt, 2300), 130.0)

# Vent Cross Header & Ausblasekamin (reinforced D=160 mm -> 3.2 mm print!)
add_cyl((6650, -800, 2300), (6650, 800, 2300), 140.0)
add_cyl((6650, 0, 2300), (6650, 0, 3800), 160.0)
add_cyl((6650, 0, 3760), (6650, 0, 3920), 240.0)

# 5. Hot-Water Supply (X=3350) & Return (X=4050) + W-SAVs SSV-201/202 + TCV-201A/B
for xw in [3350.0, 4050.0]:
    add_cyl((xw, -2400, 560), (xw, -1600, 560), 140.0)
    add_cyl((xw, -2420, 560), (xw, -2310, 560), 240.0)  # Battery Limit counter-flange
    add_cyl((xw, -2320, 560), (xw, -2140, 560), 230.0)  # W-SAV body
    add_box(xw - 90, xw + 90, -2310, -2150, 620, 880)   # W-SAV trip head
    add_box(xw - 70, xw + 70, -2300, -1900, 180, 520)   # Support plinth
    add_cyl((xw, -1600, 400), (xw, -1600, 560), 140.0)
    add_cyl((xw, -1600, 400), (xw, 800, 400), 140.0)
    add_cyl((xw, -800, 400), (xw, -800, 600), 140.0)
    add_cyl((xw, 800, 400), (xw, 800, 600), 140.0)
# TCV-201A/B domes on supply
for yv in [-1320.0, 280.0]:
    add_cyl((3350, yv, 400), (3350, yv, 760), 130.0)
    add_cyl((3350, yv, 700), (3350, yv, 830), 260.0)

# 6. ATEX Field Cabinet JB-01
add_box(6900, 7700, -2250, -1850, 650, 1600)
add_box(6980, 7100, -2130, -1970, 180, 660)
add_box(7500, 7620, -2130, -1970, 180, 660)

combined = trimesh.util.concatenate(meshes)
# Place bottom strictly on Z=0.0
min_z = combined.bounds[0][2]
combined.apply_translation([0.0, 0.0, -min_z])
# Center XY around (0,0) for clean build plate placement
cx = (combined.bounds[0][0] + combined.bounds[1][0]) / 2.0
cy = (combined.bounds[0][1] + combined.bounds[1][1]) / 2.0
combined.apply_translation([-cx, -cy, 0.0])

out_dir = ROOT / "08_3d_druck"
out_dir.mkdir(exist_ok=True)
stl_path = out_dir / "gdra_skid_print_1to50.stl"
combined.export(stl_path)

ext = combined.extents
print(f"Druckmodell 1:50 erstellt: {stl_path}")
print(f"Abmessungen (mm): L={ext[0]:.1f} x B={ext[1]:.1f} x H={ext[2]:.1f}, Z_min={combined.bounds[0][2]:.4f} mm")
print(f"Dreiecke: {len(combined.faces)}, Dateigröße: {stl_path.stat().st_size / 1024:.1f} KB, min. Strukturstärke >= {MIN_D} mm")
