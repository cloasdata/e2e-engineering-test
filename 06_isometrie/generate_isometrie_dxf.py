"""
Erzeugt eine normgerechte Rohrisometrie nach DIN EN ISO 6412-2 für Prozessstrang Schiene A
(100-G-200-G63 -> 101A-G-200-G63 -> 102A-G-100-G63 -> 103A-G-200-G40 -> 104-G-200-G40)
inkl. Nordpfeil, Höhenkoten, Maßen, Schweißnähten, Stückliste (MTO) und Schriftfeld (DIN EN ISO 7200).
Format: ISO A3 quer (420 x 297 mm).
Ausgabe: 06_isometrie/isometrie_strang_a.dxf (wird anschließend in CADCraft als .dwg und .pdf gespeichert & geprüft).
"""

import json
import math
from pathlib import Path
import ezdxf
from ezdxf.enums import TextEntityAlignment

ROOT = Path(__file__).resolve().parent.parent
M = json.loads((ROOT / "01_auslegung" / "master_data.json").read_text(encoding="utf-8"))

doc = ezdxf.new("R2018", setup=True)
msp = doc.modelspace()

SW, SH = 420.0, 297.0  # ISO A3 landscape

# Layers
for name, (col, lt, lw) in {
    "BORDER":   (7, "CONTINUOUS", 50),
    "TITLE":    (7, "CONTINUOUS", 25),
    "PIPE_HD":  (5, "CONTINUOUS", 50),
    "PIPE_MD":  (4, "CONTINUOUS", 50),
    "VENT":     (30, "DASHED", 30),
    "FITTINGS": (7, "CONTINUOUS", 30),
    "WELDS":    (1, "CONTINUOUS", 25),
    "DIMS":     (7, "CONTINUOUS", 18),
    "TAGS":     (7, "CONTINUOUS", 20),
    "MTO":      (7, "CONTINUOUS", 20),
}.items():
    if name not in doc.layers:
        doc.layers.add(name, color=col, linetype=lt, lineweight=lw)

# True 30-degree Isometric Projection:
# +X (East / Flow) -> down-right (-30 deg), +Y (North) -> up-right (+30 deg), +Z (Up) -> vertical up (+90 deg)
COS30 = math.cos(math.radians(30.0))
SIN30 = 0.5

# Schematic-isometric projection (readable proportions while annotating exact real mm lengths from master_data.json!)
ISO_OX, ISO_OY = 62.0, 198.0
SX = 0.0168  # X scale (fits comfortably in x=50..265)
SY = 0.052   # Y scale (generous separation between Y=0 headers and Y=-800 Train A!)
SZ = 0.0155  # Z scale (keeps EL -1200 well above bottom notes box y=64!)

def iso(x_mm: float, y_mm: float, z_mm: float):
    # Shift X by +950 so inlet riser is near x=0
    xr = (x_mm + 950.0) * SX
    yr = y_mm * SY
    zr = z_mm * SZ
    u = ISO_OX + (xr + yr) * COS30
    v = ISO_OY + (-xr + yr) * SIN30 + zr
    return (u, v)

def draw_rect(x1, y1, x2, y2, layer):
    msp.add_lwpolyline([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], close=True, dxfattribs={"layer": layer})

def txt(x, y, s, h=2.1, layer="TAGS", align=TextEntityAlignment.MIDDLE_CENTER, rot=0.0):
    t = msp.add_text(s, dxfattribs={"height": h, "layer": layer, "rotation": rot})
    t.set_placement((x, y), align=align)

def flange_mark(p1, p2, layer="FITTINGS", size=3.4):
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L * size, dx / L * size
    msp.add_line((p1[0] - nx, p1[1] - ny), (p1[0] + nx, p1[1] + ny), dxfattribs={"layer": layer})

def weld_dot(p, label, field=False, dx=0, dy=4.2):
    if field:
        # Field weld: hollow diamond + flag (DIN EN ISO 6412-2)
        s = 1.6
        msp.add_lwpolyline([(p[0], p[1]+s), (p[0]+s, p[1]), (p[0], p[1]-s), (p[0]-s, p[1])], close=True, dxfattribs={"layer": "WELDS"})
    else:
        # Shop weld: solid dot (circle + inner dot)
        msp.add_circle(p, 1.1, dxfattribs={"layer": "WELDS"})
        msp.add_circle(p, 0.5, dxfattribs={"layer": "WELDS"})
    txt(p[0] + dx, p[1] + dy, label, 1.7, "WELDS")

def iso_valve(p_start, p_end, tag, sub="", layer="FITTINGS", flip_lbl=1):
    # Bowtie valve along pipe segment p_start -> p_end
    mx, my = (p_start[0] + p_end[0]) / 2, (p_start[1] + p_end[1]) / 2
    dx, dy = p_end[0] - p_start[0], p_end[1] - p_start[1]
    L = math.hypot(dx, dy) or 1.0
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    h = 3.2
    flange_mark(p_start, p_end, layer, 3.6)
    flange_mark(p_end, p_start, layer, 3.6)
    p1 = (p_start[0] + nx * h, p_start[1] + ny * h)
    p2 = (p_start[0] - nx * h, p_start[1] - ny * h)
    p3 = (p_end[0] + nx * h, p_end[1] + ny * h)
    p4 = (p_end[0] - nx * h, p_end[1] - ny * h)
    msp.add_lwpolyline([p1, p2, p3, p4, p1], dxfattribs={"layer": layer})
    # Vertical stem + handle
    msp.add_line((mx, my), (mx, my + 5.5), dxfattribs={"layer": layer})
    msp.add_line((mx - 2.5, my + 5.5), (mx + 2.5, my + 5.5), dxfattribs={"layer": layer})
    txt(mx, my + (9.5 if flip_lbl > 0 else -8.5), tag, 2.0, "TAGS")
    if sub:
        txt(mx, my + (12.2 if flip_lbl > 0 else -11.2), sub, 1.6, "TAGS")

def iso_dim(p1, p2, offset_vec, label):
    q1 = (p1[0] + offset_vec[0], p1[1] + offset_vec[1])
    q2 = (p2[0] + offset_vec[0], p2[1] + offset_vec[1])
    msp.add_line(p1, q1, dxfattribs={"layer": "DIMS"})
    msp.add_line(p2, q2, dxfattribs={"layer": "DIMS"})
    msp.add_line(q1, q2, dxfattribs={"layer": "DIMS"})
    ang = math.degrees(math.atan2(q2[1] - q1[1], q2[0] - q1[0]))
    if ang > 90 or ang < -90:
        ang += 180
    mx, my = (q1[0] + q2[0]) / 2, (q1[1] + q2[1]) / 2
    txt(mx, my + 2.0, label, 1.8, "DIMS", rot=ang)

# ==============================================================================
# 1. SHEET FRAME (ISO A3: 420 x 297 mm)
# ==============================================================================
draw_rect(0, 0, SW, SH, "BORDER")
draw_rect(8, 8, SW - 8, SH - 8, "BORDER")
txt(148, SH - 14, "ROHRISOMETRIE (DIN EN ISO 6412-2) – PROZESSSTRANG SCHIENE A (ERDGAS H)", 3.2, "TITLE")
txt(148, SH - 19, "Leitungen: 100-G-200-G63 / 101A-G-200-G63 / 102A-G-100-G63 / 103A-G-200-G40 / 104-G-200-G40 | Werkstoff: P355NL1", 2.0, "TITLE")

# Isometric North Arrow (top-left, +Y direction = +30 deg!)
nx, ny = 24.0, 266.0
msp.add_circle((nx, ny), 8.5, dxfattribs={"layer": "BORDER"})
p_n = (nx + 7.5 * COS30, ny + 7.5 * SIN30)
p_s = (nx - 6.0 * COS30, ny - 6.0 * SIN30)
msp.add_line(p_s, p_n, dxfattribs={"layer": "BORDER"})
msp.add_lwpolyline([
    (p_n[0] - 2.6, p_n[1] - 0.3), p_n, (p_n[0] - 1.2, p_n[1] - 2.5)
], dxfattribs={"layer": "BORDER"})
txt(p_n[0] + 3.2, p_n[1] + 2.0, "N", 3.6, "BORDER")
# Compact axis triad below North arrow
ax0 = (24.0, 242.0)
msp.add_line(ax0, (ax0[0], ax0[1] + 10), dxfattribs={"layer": "DIMS"})
msp.add_line(ax0, (ax0[0] + 10 * COS30, ax0[1] - 10 * SIN30), dxfattribs={"layer": "DIMS"})
msp.add_line(ax0, (ax0[0] + 10 * COS30, ax0[1] + 10 * SIN30), dxfattribs={"layer": "DIMS"})
txt(ax0[0], ax0[1] + 12.2, "+Z (Höhe)", 1.6, "DIMS")
txt(ax0[0] + 11.5, ax0[1] - 6.5, "+X (Ost/Fluss)", 1.6, "DIMS", TextEntityAlignment.MIDDLE_LEFT)
txt(ax0[0] + 11.5, ax0[1] + 5.5, "+Y (Nord)", 1.6, "DIMS", TextEntityAlignment.MIDDLE_LEFT)

# ==============================================================================
# 2. PIPING CENTERLINE PATH FOR TRAIN A (EXACT COORDS FROM master_data.json)
# ==============================================================================
# Key 3D waypoints (x, y, z) in mm
P_UG_IN   = (-1400, 0, -1200)
P_RISER_B = (-950,  0, -1200)
P_RISER_T = (-950,  0, 800)
P_IN_HDR  = (850,   0, 800)
P_TR_A0   = (850,   -800, 800)
P_RED_0   = (4750,  -800, 800)
P_RED_1   = (4950,  -800, 800)
P_PCV_END = (6300,  -800, 800)
P_TR_A1   = (7900,  -800, 800)
P_OUT_HDR = (7900,  0, 800)
P_DROP_T  = (9750,  0, 800)
P_DROP_B  = (9750,  0, -1200)
P_UG_OUT  = (10200, 0, -1200)

# Draw HD piping segments (DN 200 PN 63 & DN 100 PN 63)
msp.add_lwpolyline([iso(*P_UG_IN), iso(*P_RISER_B), iso(*P_RISER_T), iso(*P_IN_HDR), iso(*P_TR_A0), iso(*P_PCV_END)], dxfattribs={"layer": "PIPE_HD"})
# Draw MD piping segments (DN 200 PN 40)
msp.add_lwpolyline([iso(*P_PCV_END), iso(*P_TR_A1), iso(*P_OUT_HDR), iso(*P_DROP_T), iso(*P_DROP_B), iso(*P_UG_OUT)], dxfattribs={"layer": "PIPE_MD"})

# Tee continuation stubs toward Train B (dashed indication)
msp.add_line(iso(*P_IN_HDR), iso(850, 350, 800), dxfattribs={"layer": "PIPE_HD", "linetype": "DASHED"})
txt(iso(850, 420, 800)[0], iso(850, 420, 800)[1] + 2.5, "zu Schiene B (DN200 PN63)", 1.7, "PIPE_HD", TextEntityAlignment.MIDDLE_LEFT)
msp.add_line(iso(*P_OUT_HDR), iso(7900, 350, 800), dxfattribs={"layer": "PIPE_MD", "linetype": "DASHED"})
txt(iso(7900, 420, 800)[0], iso(7900, 420, 800)[1] + 2.5, "von Schiene B (DN200 PN40)", 1.7, "PIPE_MD", TextEntityAlignment.MIDDLE_LEFT)

# Vent branches on Train A: XV-105A (X=2650) & PSV-101A (X=6650) up to Z=2300 -> Stack Z=3800
msp.add_lwpolyline([iso(2650, -800, 800), iso(2650, -800, 2300), iso(6650, -800, 2300)], dxfattribs={"layer": "VENT"})
msp.add_lwpolyline([iso(6650, -800, 800), iso(6650, -800, 2300), iso(6650, 0, 2300), iso(6650, 0, 3800)], dxfattribs={"layer": "VENT"})
txt(iso(2650, -800, 1600)[0] - 2.0, iso(2650, -800, 1600)[1], "XV-105A (DN50)", 1.8, "VENT", TextEntityAlignment.MIDDLE_RIGHT)
txt(iso(6650, -800, 1550)[0] + 2.5, iso(6650, -800, 1550)[1], "PSV-101A (SBV 33,5 bar)", 1.9, "VENT", TextEntityAlignment.MIDDLE_LEFT)
txt(iso(6650, 0, 3800)[0] + 2.0, iso(6650, 0, 3800)[1] + 3.5, "AUSBLASEKAMIN EL +3800", 1.9, "VENT", TextEntityAlignment.MIDDLE_LEFT)

# ==============================================================================
# 3. INLINE COMPONENTS, VALVES, FILTER, PREHEATER & REDUCER
# ==============================================================================
# IJ-101 & XV-101 on inlet
iso_valve(iso(-700, 0, 800), iso(-100, 0, 800), "IJ-101", "KKS DN200", "FITTINGS", 1)
iso_valve(iso(50, 0, 800), iso(500, 0, 800), "XV-101", "DN200 PN63", "FITTINGS", -1)
# XV-102A on Train A
iso_valve(iso(1050, -800, 800), iso(1500, -800, 800), "XV-102A", "DN200", "FITTINGS", -1)
# F-101A Vertical Cartridge Filter envelope
pf_bot, pf_top = iso(2100, -800, 320), iso(2100, -800, 1950)
draw_rect(pf_bot[0] - 4.0, pf_bot[1], pf_top[0] + 4.0, pf_top[1], "PIPE_HD")
flange_mark(iso(1650, -800, 800), iso(2100, -800, 800), "FITTINGS", 3.8)
flange_mark(iso(2550, -800, 800), iso(2100, -800, 800), "FITTINGS", 3.8)
txt(pf_top[0], pf_top[1] + 4.5, "F-101A (HFA-200)", 2.1, "TAGS")
# E-101A Shell-and-tube Gas Preheater (tilted box along iso-X)
pe1, pe2 = iso(2850, -800, 800), iso(4650, -800, 800)
msp.add_lwpolyline([
    (pe1[0], pe1[1] + 5.5), (pe2[0], pe2[1] + 5.5),
    (pe2[0], pe2[1] - 5.5), (pe1[0], pe1[1] - 5.5)
], close=True, dxfattribs={"layer": "PIPE_HD"})
flange_mark(iso(2750, -800, 800), pe1, "FITTINGS", 3.8)
flange_mark(iso(4750, -800, 800), pe2, "FITTINGS", 3.8)
txt((pe1[0] + pe2[0]) / 2, (pe1[1] + pe2[1]) / 2 + 10.0, "E-101A (Rohrbündel-GVW 950 kW)", 2.1, "TAGS", rot=-30.0)
# Concentric Reducer DN200 -> DN100 (4750..4950)
pr1, pr2 = iso(4750, -800, 800), iso(4950, -800, 800)
msp.add_lwpolyline([(pr1[0], pr1[1]+3.5), (pr2[0], pr2[1]+1.8), (pr2[0], pr2[1]-1.8), (pr1[0], pr1[1]-3.5)], close=True, dxfattribs={"layer": "FITTINGS"})
# SSV-101A, PCV-102A, PCV-101A
iso_valve(iso(4950, -800, 800), iso(5300, -800, 800), "SSV-101A", "SAV DN100", "FITTINGS", 1)
iso_valve(iso(5350, -800, 800), iso(5700, -800, 800), "PCV-102A", "Mon. DN100", "FITTINGS", -1)
iso_valve(iso(5750, -800, 800), iso(6300, -800, 800), "PCV-101A", "HON512+S1", "FITTINGS", 1)
# XV-103A
iso_valve(iso(7050, -800, 800), iso(7500, -800, 800), "XV-103A", "DN200 PN40", "FITTINGS", -1)
# XV-104 & IJ-102 on outlet
iso_valve(iso(8150, 0, 800), iso(8600, 0, 800), "XV-104", "DN200 PN40", "FITTINGS", 1)
iso_valve(iso(8750, 0, 800), iso(9450, 0, 800), "IJ-102", "KKS DN200", "FITTINGS", -1)

# ==============================================================================
# 4. ELEVATION CALLOUTS (HÖHENKOTEN), WELDS & ISOMETRIC DIMENSIONS
# ==============================================================================
txt(iso(*P_UG_IN)[0] - 2.0, iso(*P_UG_IN)[1] - 4.5, "BL-GAS-IN (EL -1200)", 1.9, "WELDS", TextEntityAlignment.MIDDLE_LEFT)
txt(iso(*P_RISER_T)[0] - 3.0, iso(*P_RISER_T)[1] + 5.5, "EL +800 (CL)", 2.0, "DIMS", TextEntityAlignment.MIDDLE_RIGHT)
txt(iso(-950, 0, 0)[0] - 4.0, iso(-950, 0, 0)[1], "OKF EL ±0", 1.8, "DIMS", TextEntityAlignment.MIDDLE_RIGHT)
txt(iso(*P_UG_OUT)[0] + 2.0, iso(*P_UG_OUT)[1] - 4.5, "BL-GAS-OUT (EL -1200)", 1.9, "WELDS", TextEntityAlignment.MIDDLE_RIGHT)
txt(iso(6650, -800, 2300)[0] - 3.0, iso(6650, -800, 2300)[1] + 3.0, "EL +2300", 1.8, "DIMS", TextEntityAlignment.MIDDLE_RIGHT)

# Shop welds (W1..W10) & Field welds (FW1..FW4) per DIN EN ISO 6412-2
weld_dot(iso(-950, 0, -1200), "FW1", True, -5, 0)
weld_dot(iso(-950, 0, 800),   "W1",  False, -4, 4)
weld_dot(iso(850, 0, 800),    "FW2", True, 4, 4)   # Skid split header weld/flange
weld_dot(iso(850, -800, 800), "W2",  False, -5, -3)
weld_dot(iso(1650, -800, 800),"W3",  False, 0, -4)
weld_dot(iso(2550, -800, 800),"W4",  False, 0, -4)
weld_dot(iso(4750, -800, 800),"W5",  False, 0, -4)
weld_dot(iso(4950, -800, 800),"W6",  False, 0, -4)
weld_dot(iso(6300, -800, 800),"W7",  False, 0, -4)
weld_dot(iso(7900, -800, 800),"W8",  False, 4, -4)
weld_dot(iso(7900, 0, 800),   "FW3", True, 4, 4)
weld_dot(iso(9750, 0, -1200), "FW4", True, 5, 0)

# Isometric segment dimensions (exact mm from master_data.json)
iso_dim(iso(-950, 0, -1200), iso(-950, 0, 800), (-11, 0), "2000")
iso_dim(iso(-950, 0, 800),   iso(850, 0, 800),  (0, 15),  "1800")
iso_dim(iso(850, 0, 800),    iso(850, -800, 800), (-9, -6), "800")
iso_dim(iso(850, -800, 800), iso(2750, -800, 800), (-8, -14), "1900")
iso_dim(iso(2750, -800, 800), iso(4750, -800, 800), (-8, -14), "2000 (E-101A)")
iso_dim(iso(4750, -800, 800), iso(6300, -800, 800), (-8, -14), "1550 (Reglerstr.)")
iso_dim(iso(6300, -800, 800), iso(7900, -800, 800), (-8, -14), "1600")
iso_dim(iso(7900, 0, 800),   iso(9750, 0, 800), (0, 15),  "1850")
iso_dim(iso(9750, 0, -1200), iso(9750, 0, 800), (11, 0),  "2000")

# ==============================================================================
# 5. MATERIAL TAKE-OFF / STÜCKLISTE (MTO) ON RIGHT SIDE (x=282..410, y=68..286)
# ==============================================================================
mx1, my1, mx2, my2 = 282.0, 68.0, 410.0, 286.0
draw_rect(mx1, my1, mx2, my2, "MTO")
txt((mx1 + mx2) / 2, my2 - 5.0, "STÜCKLISTE / MTO (STRANG A – ERDGAS H)", 2.5, "MTO")
msp.add_line((mx1, my2 - 9.0), (mx2, my2 - 9.0), dxfattribs={"layer": "MTO"})

# Columns: Pos | Benennung | DN/PN | Werkst. | Menge
cols = [mx1, 291, 355, 376, 395, mx2]
for cx in cols[1:-1]:
    msp.add_line((cx, my1), (cx, my2 - 9.0), dxfattribs={"layer": "MTO"})
headers = ["Pos", "Benennung / Bauteil", "DN/PN", "Werkst.", "Menge"]
for i, h in enumerate(headers):
    txt((cols[i] + cols[i + 1]) / 2, my2 - 13.0, h, 1.9, "MTO")
msp.add_line((mx1, my2 - 16.5), (mx2, my2 - 16.5), dxfattribs={"layer": "MTO"})

mto_rows = [
    ("01", "Rohr 219,1x8,0 EN 10216-3",       "200/63", "P355NL1", "8,3 m"),
    ("02", "Rohr 114,3x5,0 EN 10216-3",       "100/63", "P355NL1", "1,4 m"),
    ("03", "Rohr 219,1x6,3 EN 10216-3",       "200/40", "P355NL1", "6,6 m"),
    ("04", "Rohr 60,3x3,6 Ausblaseleitung",   "50/40",  "P355NL1", "6,8 m"),
    ("05", "Rohrbogen 90° R=1,5D EN 10253",   "200/63", "P355NL1", "4 Stk"),
    ("06", "T-Stück gleich / reduziert",      "200/63", "P355NL1", "4 Stk"),
    ("07", "Reduzierstück konz. 200/100",     "200/100","P355NL1", "1 Stk"),
    ("08", "Vorschweißflansch EN 1092-1 11B", "200/63", "P355NL1", "12 Stk"),
    ("09", "Vorschweißflansch EN 1092-1 11B", "100/63", "P355NL1", "6 Stk"),
    ("10", "Vorschweißflansch EN 1092-1 11B", "200/40", "P355NL1", "8 Stk"),
    ("11", "KKS-Isolierstück RMA Typ IK",     "200/63", "L360/Ep", "2 Stk"),
    ("12", "Kugelhahn Böhmer XV-101/102A..",  "200/63", "P355NL1", "4 Stk"),
    ("13", "Patronenfilter F-101A (HFA-200)", "200/63", "P355NL1", "1 Stk"),
    ("14", "Gasvorwärmer E-101A (950 kW)",    "200/63", "P355NL1", "1 Stk"),
    ("15", "SAV HON 711 + Mon./Reg. HON 512", "100/200","G20Mn5",  "3 Stk"),
    ("16", "SBV LESER 441 (33,5 bar) + XV105","50/40",  "GP240GH", "2 Stk"),
    ("17", "Spiraldichtungen + Bolzen A4-70", "Div.",   "1.4571",  "13 Satz"),
]
for idx, (pos, desc, dnpn, mat, qty) in enumerate(mto_rows):
    ry = my2 - 21.5 - idx * 11.4
    msp.add_line((mx1, ry - 5.5), (mx2, ry - 5.5), dxfattribs={"layer": "MTO"})
    txt((cols[0] + cols[1]) / 2, ry, pos, 1.7, "MTO")
    txt(cols[1] + 1.5, ry, desc, 1.65, "MTO", TextEntityAlignment.MIDDLE_LEFT)
    txt((cols[2] + cols[3]) / 2, ry, dnpn, 1.65, "MTO")
    txt((cols[3] + cols[4]) / 2, ry, mat, 1.65, "MTO")
    txt((cols[4] + cols[5]) / 2, ry, qty, 1.65, "MTO")

# Weld legend bottom-left
draw_rect(12, 12, 274, 52, "TITLE")
txt(16, 46, "SCHWEISSNAHT-, PRÜF- & ISOMETRIEHINWEISE (DIN EN ISO 6412-2 / DIN EN 13480-5)", 2.1, "TITLE", TextEntityAlignment.MIDDLE_LEFT)
msp.add_line((12, 42), (274, 42), dxfattribs={"layer": "TITLE"})
txt(16, 35, "• Werkstatt-Schweißnaht (W1–W8): 100 % ZfP (RT/UT) nach DIN EN 13480-5 (DGRL Kat. III, z = 1,0)", 1.85, "TITLE", TextEntityAlignment.MIDDLE_LEFT)
txt(16, 28, "• Baustellen-Schweißnaht / Kopplung (FW1–FW4): Einbindung Erdübergang & Modul-Trennlinie Y=0", 1.85, "TITLE", TextEntityAlignment.MIDDLE_LEFT)
txt(16, 21, "• Druckprüfung: HD-Abschnitt PN 63 STP = 90,1 bar (Wasser) | MD-Abschnitt PN 40 STP = 57,2 bar", 1.85, "TITLE", TextEntityAlignment.MIDDLE_LEFT)
txt(16, 15, "• Alle Höhenkoten (EL) in mm bezogen auf OK Fundament (OKF = ±0,000); Prozessstrang CL = +800 mm", 1.85, "TITLE", TextEntityAlignment.MIDDLE_LEFT)

# DIN EN ISO 7200 Title Block (bottom-right: x=282..410, y=12..64)
tx1, ty1, tx2, ty2 = 282.0, 12.0, 410.0, 64.0
draw_rect(tx1, ty1, tx2, ty2, "BORDER")
msp.add_line((tx1, 48), (tx2, 48), dxfattribs={"layer": "TITLE"})
msp.add_line((tx1, 30), (tx2, 30), dxfattribs={"layer": "TITLE"})
msp.add_line((346, ty1), (346, 30), dxfattribs={"layer": "TITLE"})
txt(tx1 + 2.5, 59, "Bayerwald Gasnetz GmbH | AlpenGas Anlagenbau GmbH", 1.9, "TITLE", TextEntityAlignment.MIDDLE_LEFT)
txt(tx1 + 2.5, 52, "GDRA Rinchnach – Rohrisometrie Strang A (DIN EN ISO 6412-2)", 2.1, "TITLE", TextEntityAlignment.MIDDLE_LEFT)
txt(tx1 + 2.5, 42, "Projekt: GDRA-RIN-2026-01 | Erdgas H (PN 63 / PN 40)", 1.9, "TITLE", TextEntityAlignment.MIDDLE_LEFT)
txt(tx1 + 2.5, 34, "Auslegungsdruck: 63 / 40 bar(ü) | Norm: DVGW G 491 / EN 13480", 1.8, "TITLE", TextEntityAlignment.MIDDLE_LEFT)
txt(tx1 + 2.5, 24, "ZEICHN.-NR.: GDRA-ISO-101A", 2.0, "PIPE_HD", TextEntityAlignment.MIDDLE_LEFT)
txt(tx1 + 2.5, 16, "FORMAT: ISO A3 | o.M. (Iso)", 1.8, "TITLE", TextEntityAlignment.MIDDLE_LEFT)
txt(348.5, 24, "DATUM: 2026-12-21 | REV. A", 1.9, "TITLE", TextEntityAlignment.MIDDLE_LEFT)
txt(348.5, 16, "BLATT 1 / 1 | GEPRÜFT: QA", 1.8, "TITLE", TextEntityAlignment.MIDDLE_LEFT)

out_dir = ROOT / "06_isometrie"
out_dir.mkdir(exist_ok=True)
out_dxf = out_dir / "isometrie_strang_a.dxf"
doc.saveas(out_dxf)
print(f"Rohrisometrie DXF erstellt: {out_dxf}")
