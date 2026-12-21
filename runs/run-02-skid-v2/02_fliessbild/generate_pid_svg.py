"""
Generiert ein normgerechtes R&I-Fließbild (P&ID) nach DIN EN ISO 10628-2,
DIN EN ISO 5457 und DIN EN ISO 7200 aus 01_auslegung/master_data.json.
Ausgabe: 02_fliessbild/ri_fliessbild_src.svg (zur Weiterverarbeitung & Export in VectorCraft).
"""

import json
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
MASTER = json.loads((ROOT / "01_auslegung" / "master_data.json").read_text(encoding="utf-8"))

W, H = 1684, 1190  # A2 landscape in pt (594 x 420 mm)
els = []

def add(s: str):
    els.append(s)

def line(x1, y1, x2, y2, stroke="#1e293b", sw=1.5, dash=None):
    da = f' stroke-dasharray="{dash}"' if dash else ""
    add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{sw}"{da} stroke-linecap="round"/>')

def polyline(pts, stroke="#1e293b", sw=1.5, dash=None, fill="none"):
    pstr = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    da = f' stroke-dasharray="{dash}"' if dash else ""
    add(f'<polyline points="{pstr}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{da} stroke-linejoin="round" stroke-linecap="round"/>')

def rect(x, y, w, h, fill="none", stroke="#1e293b", sw=1.2, dash=None, rx=0):
    da = f' stroke-dasharray="{dash}"' if dash else ""
    rxa = f' rx="{rx}"' if rx else ""
    add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{da}{rxa}/>')

def circle(cx, cy, r, fill="#ffffff", stroke="#1e293b", sw=1.3):
    add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

def text(x, y, txt, size=9.5, fill="#0f172a", anchor="middle", weight="normal"):
    add(f'<text x="{x:.1f}" y="{y:.1f}" font-family="Arial, Helvetica, sans-serif" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{escape(str(txt))}</text>')

def arrow(x, y, direction="right", color="#1e293b", size=6):
    if direction == "right":
        pts = [(x - size, y - size * 0.55), (x, y), (x - size, y + size * 0.55)]
    elif direction == "left":
        pts = [(x + size, y - size * 0.55), (x, y), (x + size, y + size * 0.55)]
    elif direction == "up":
        pts = [(x - size * 0.55, y + size), (x, y), (x + size * 0.55, y + size)]
    else:
        pts = [(x - size * 0.55, y - size), (x, y), (x + size * 0.55, y - size)]
    pstr = " ".join(f"{px:.1f},{py:.1f}" for px, py in pts)
    add(f'<polygon points="{pstr}" fill="{color}"/>')

# Colors (ISO 10628 / Process Engineering standard coding)
C_GAS_HD = "#0b4f8c"   # High-pressure gas 40-60 bar (PN 63)
C_GAS_MD = "#0f766e"   # Regulated gas 30 bar (PN 40)
C_VENT   = "#d97706"   # Vent / Relief / Inerting
C_WW_VL  = "#dc2626"   # Hot Water Supply 90 °C
C_WW_RL  = "#7c3aed"   # Hot Water Return 70 °C
C_CTRL   = "#15803d"   # Control signal (dashed)
C_IMP    = "#64748b"   # Impulse / sensing line
C_BL     = "#be123c"   # Battery Limit

# ==============================================================================
# DIN EN ISO 10628-2 SYMBOLS
# ==============================================================================
def sym_ball_valve(cx, cy, tag, sub="", orient="h", color="#0f172a", scale=1.0):
    s = 13 * scale
    if orient == "h":
        add(f'<polygon points="{cx-s},{cy-s*0.65} {cx-s},{cy+s*0.65} {cx},{cy}" fill="#ffffff" stroke="{color}" stroke-width="1.5"/>')
        add(f'<polygon points="{cx+s},{cy-s*0.65} {cx+s},{cy+s*0.65} {cx},{cy}" fill="#ffffff" stroke="{color}" stroke-width="1.5"/>')
        circle(cx, cy, 4.5 * scale, fill="#ffffff", stroke=color, sw=1.4)
        # Flange ticks
        line(cx - s - 2, cy - s * 0.8, cx - s - 2, cy + s * 0.8, color, 1.5)
        line(cx + s + 2, cy - s * 0.8, cx + s + 2, cy + s * 0.8, color, 1.5)
        # Manual actuator T-handle
        line(cx, cy - 4.5 * scale, cx, cy - 16 * scale, color, 1.3)
        line(cx - 7 * scale, cy - 16 * scale, cx + 7 * scale, cy - 16 * scale, color, 1.8)
        if tag:
            text(cx, cy - 21 * scale, tag, 9, "#0f172a", "middle", "bold")
        if sub:
            text(cx, cy + 19 * scale, sub, 7.5, "#475569", "middle")
    else:
        add(f'<polygon points="{cx-s*0.65},{cy-s} {cx+s*0.65},{cy-s} {cx},{cy}" fill="#ffffff" stroke="{color}" stroke-width="1.5"/>')
        add(f'<polygon points="{cx-s*0.65},{cy+s} {cx+s*0.65},{cy+s} {cx},{cy}" fill="#ffffff" stroke="{color}" stroke-width="1.5"/>')
        circle(cx, cy, 4.5 * scale, fill="#ffffff", stroke=color, sw=1.4)
        line(cx - s * 0.8, cy - s - 2, cx + s * 0.8, cy - s - 2, color, 1.5)
        line(cx - s * 0.8, cy + s + 2, cx + s * 0.8, cy + s + 2, color, 1.5)
        line(cx + 4.5 * scale, cy, cx + 16 * scale, cy, color, 1.3)
        line(cx + 16 * scale, cy - 6 * scale, cx + 16 * scale, cy + 6 * scale, color, 1.8)
        if tag:
            text(cx - 14 * scale, cy + 3, tag, 8.5, "#0f172a", "end", "bold")
        if sub:
            text(cx - 14 * scale, cy + 13, sub, 7.0, "#475569", "end")

def sym_insulating_joint(cx, cy, tag, sub=""):
    # Monolithic KKS insulating joint (double thick flanges with red insulating disc)
    line(cx - 10, cy - 13, cx - 10, cy + 13, "#0f172a", 2.2)
    line(cx + 10, cy - 13, cx + 10, cy + 13, "#0f172a", 2.2)
    rect(cx - 4, cy - 14, 8, 28, fill="#f59e0b", stroke="#b45309", sw=1.2)
    text(cx, cy - 20, tag, 9, "#0f172a", "middle", "bold")
    text(cx, cy + 24, sub, 7.5, "#475569", "middle")

def sym_cartridge_filter(cx, cy, tag, pdit_tag):
    # ISO 10628-2 Cartridge filter vessel
    rect(cx - 22, cy - 34, 44, 68, fill="#f8fafc", stroke=C_GAS_HD, sw=1.8, rx=8)
    # Dashed vertical cartridge element inside
    rect(cx - 10, cy - 22, 20, 44, fill="#e0f2fe", stroke=C_GAS_HD, sw=1.2, dash="4,3")
    line(cx - 22, cy, cx - 10, cy, C_GAS_HD, 1.4)
    line(cx + 10, cy, cx + 22, cy, C_GAS_HD, 1.4)
    # Quick closure top cap
    line(cx - 24, cy - 34, cx + 24, cy - 34, C_GAS_HD, 2.5)
    # Condensate drain bottom
    line(cx, cy + 34, cx, cy + 52, "#475569", 1.2)
    sym_ball_valve(cx, cy + 58, "", "Ablass DN25", orient="v", color="#475569", scale=0.55)
    # Labels
    text(cx, cy - 39, tag, 9.5, "#0f172a", "middle", "bold")
    text(cx, cy - 50, "Patronenfilter 5 µm", 7.2, "#475569", "middle")
    # PDIT instrument above (raised cleanly above filter label)
    line(cx - 30, cy, cx - 30, cy - 80, C_IMP, 1.0)
    line(cx + 30, cy, cx + 30, cy - 80, C_IMP, 1.0)
    line(cx - 30, cy - 80, cx + 30, cy - 80, C_IMP, 1.0)
    sym_instrument(cx, cy - 80, pdit_tag, "")
    text(cx + 18, cy - 77, "0..1 bar", 6.8, "#475569", "start")

def sym_heat_exchanger(cx, cy, tag, duty_txt="950 kW | 30 m²"):
    # ISO 10628-2 Horizontal Shell-and-Tube Gas Preheater
    rect(cx - 56, cy - 24, 112, 48, fill="#fff7ed", stroke="#9a3412", sw=1.8, rx=18)
    # Internal tube bundle coil representation
    polyline([
        (cx - 56, cy), (cx - 40, cy), (cx - 32, cy - 10), (cx - 16, cy + 10),
        (cx, cy - 10), (cx + 16, cy + 10), (cx + 32, cy - 10), (cx + 40, cy), (cx + 56, cy)
    ], stroke=C_GAS_HD, sw=1.8)
    # Hot-water nozzle stubs bottom (left = VL 90°C, right = RL 70°C)
    line(cx - 28, cy + 24, cx - 28, cy + 38, C_WW_VL, 2.0)
    line(cx + 28, cy + 24, cx + 28, cy + 38, C_WW_RL, 2.0)
    text(cx, cy - 31, tag, 10, "#0f172a", "middle", "bold")
    text(cx, cy - 42, f"Rohrbündel-GVW ({duty_txt})", 7.5, "#9a3412", "middle")

def sym_reducer(x1, x2, cy, color=C_GAS_HD):
    add(f'<polygon points="{x1},{cy-10} {x2},{cy-6} {x2},{cy+6} {x1},{cy+10}" fill="#e2e8f0" stroke="{color}" stroke-width="1.5"/>')
    text((x1 + x2) / 2, cy + 20, "200/100", 7, "#475569", "middle")

def sym_regulator_or_sav(cx, cy, tag, sub1, sub2, kind="PCV", color=C_GAS_HD, color_out=None):
    if color_out is None:
        color_out = color
    s = 15
    # Valve body bowtie
    add(f'<polygon points="{cx-s},{cy-9} {cx-s},{cy+9} {cx},{cy}" fill="#ffffff" stroke="{color}" stroke-width="1.6"/>')
    add(f'<polygon points="{cx+s},{cy-9} {cx+s},{cy+9} {cx},{cy}" fill="#ffffff" stroke="{color_out}" stroke-width="1.6"/>')
    line(cx - s - 2, cy - 11, cx - s - 2, cy + 11, color, 1.5)
    line(cx + s + 2, cy - 11, cx + s + 2, cy + 11, color_out, 1.5)
    # Stem + Diaphragm dome (ISO 10628-2 self-acting regulator / SAV)
    line(cx, cy, cx, cy - 18, "#0f172a", 1.5)
    if kind == "SAV":
        # Square/spring trip head for SAV
        rect(cx - 11, cy - 32, 22, 14, fill="#fee2e2", stroke="#b91c1c", sw=1.5)
        text(cx, cy - 22, "SAV", 7.5, "#b91c1c", "middle", "bold")
    elif kind == "WSAV":
        rect(cx - 13, cy - 11, 26, 22, fill="#fee2e2", stroke="#b91c1c", sw=1.8)
        text(cx, cy + 3, "W-SAV", 7, "#b91c1c", "middle", "bold")
    else:
        # Diaphragm half-circle dome
        add(f'<path d="M {cx-12} {cy-18} A 12 12 0 0 1 {cx+12} {cy-18} Z" fill="#dbeafe" stroke="#1d4ed8" stroke-width="1.5"/>')
        if kind == "PCV_S1":
            # Silencer cone symbol on outlet
            add(f'<polygon points="{cx+s+3},{cy-7} {cx+s+22},{cy-12} {cx+s+22},{cy+12} {cx+s+3},{cy+7}" fill="#f1f5f9" stroke="{color_out}" stroke-width="1.3"/>')
            line(cx + s + 9, cy - 8, cx + s + 9, cy + 8, color_out, 1.0, "2,2")
            line(cx + s + 15, cy - 10, cx + s + 15, cy + 10, color_out, 1.0, "2,2")
    if kind != "WSAV":
        text(cx, cy - 37, tag, 9.5, "#0f172a", "middle", "bold")
        text(cx, cy + 20, sub1, 7.5, "#0f172a", "middle")
        if sub2:
            text(cx, cy + 30, sub2, 7.0, "#475569", "middle")

def sym_psv(cx, cy, tag, sub=""):
    # ISO 10628-2 Angle Safety Relief Valve (inlet bottom, outlet right/up)
    add(f'<polygon points="{cx-8},{cy+13} {cx+8},{cy+13} {cx},{cy}" fill="#ffffff" stroke="{C_VENT}" stroke-width="1.5"/>')
    add(f'<polygon points="{cx+13},{cy-8} {cx+13},{cy+8} {cx},{cy}" fill="#ffffff" stroke="{C_VENT}" stroke-width="1.5"/>')
    # Spring on top
    polyline([(cx, cy), (cx, cy - 6), (cx - 4, cy - 9), (cx + 4, cy - 12), (cx - 4, cy - 15), (cx + 4, cy - 18), (cx, cy - 21)], C_VENT, 1.3)
    text(cx - 12, cy - 12, tag, 8.5, "#92400e", "end", "bold")
    if sub:
        text(cx - 12, cy - 2, sub, 7.0, "#92400e", "end")

def sym_tcv(cx, cy, tag, sub=""):
    # Control Valve (Samson 3241) - vertical in supply branch
    s = 12
    add(f'<polygon points="{cx-8},{cy-s} {cx+8},{cy-s} {cx},{cy}" fill="#ffffff" stroke="{C_WW_VL}" stroke-width="1.5"/>')
    add(f'<polygon points="{cx-8},{cy+s} {cx+8},{cy+s} {cx},{cy}" fill="#ffffff" stroke="{C_WW_VL}" stroke-width="1.5"/>')
    line(cx, cy, cx - 18, cy, "#0f172a", 1.3)
    add(f'<path d="M {cx-18} {cy-10} A 10 10 0 0 0 {cx-18} {cy+10} Z" fill="#dcfce7" stroke="{C_CTRL}" stroke-width="1.4"/>')
    text(cx - 32, cy - 2, tag, 8.5, "#0f172a", "end", "bold")
    text(cx - 32, cy + 8, sub, 7.0, "#475569", "end")

def sym_instrument(cx, cy, tag, sub=""):
    # Split letters & number
    parts = tag.split("-", 1)
    circle(cx, cy, 14, fill="#ffffff", stroke="#0f172a", sw=1.3)
    line(cx - 14, cy, cx + 14, cy, "#0f172a", 0.8)  # field/control room line
    text(cx, cy - 3, parts[0], 7.5, "#0f172a", "middle", "bold")
    text(cx, cy + 9, parts[1] if len(parts) > 1 else "", 7.0, "#0f172a", "middle")
    if sub:
        text(cx, cy + 23, sub, 6.8, "#475569", "middle")

# ==============================================================================
# 1. DRAWING SHEET & DIN EN ISO 5457 BORDER
# ==============================================================================
rect(0, 0, W, H, fill="#ffffff", stroke="none")
rect(18, 18, W - 36, H - 36, fill="none", stroke="#0f172a", sw=2.0)
rect(26, 26, W - 52, H - 52, fill="none", stroke="#0f172a", sw=0.9)

# Header banner inside top margin
text(W / 2, 46, "R&I-FLIESSBILD (P&ID) – GASDRUCKREGELANLAGE (GDRA) 2 × 100 % IN SKIDBAUWEISE – STANDORT RINCHNACH", 13.5, "#0f172a", "middle", "bold")
text(W / 2, 61, "Erdgas H (DVGW G 260) | p1 = 40–60 bar(ü) → p2 = 30 bar(ü) | ṁ = 5–15 kg/s | Vorwärmung Warmwasser 90/70 °C inkl. W-SAV | DIN EN ISO 10628-2 / DVGW G 491 & G 499", 9.0, "#334155", "middle")

# ==============================================================================
# 2. SKID MODULE BOUNDARIES (SKID-01B NORTH / SKID-01A SOUTH)
# ==============================================================================
# SKID-01B (Top: Train B)
rect(250, 128, 1230, 292, fill="#f8fafc", stroke="#3b82f6", sw=1.4, dash="10,5", rx=4)
text(262, 144, "SKID-01B (Modul B – Reserveschiene, 8,80 × 2,00 m ≤ 2,55 m StVZO)", 9.5, "#1d4ed8", "start", "bold")

# SKID-01A (Middle + Bottom: Train A + Hot Water / W-SAV + JB-01)
rect(250, 428, 1230, 504, fill="#f8fafc", stroke="#2563eb", sw=1.4, dash="10,5", rx=4)
text(262, 444, "SKID-01A (Modul A – Betriebsschiene + Warmwasser-/W-SAV-Station + ATEX-Feld-Schaltschrank JB-01, 8,80 × 2,40 m ≤ 2,55 m StVZO)", 9.5, "#1d4ed8", "start", "bold")

# Split line callout (with clean white background box)
rect(1185, 415, 290, 15, fill="#ffffff", stroke="none")
text(1470, 426, "Modul-Trennlinie Y = 0 (Schraubkupplung + 4 Flansch-Koppelstellen)", 7.8, "#1d4ed8", "end", "bold")

# ==============================================================================
# 3. COMMON VENT HEADER & STACK (TOP, y = 96)
# ==============================================================================
line(575, 96, 1595, 96, C_VENT, 2.2, "8,4")
arrow(1050, 96, "right", C_VENT)
arrow(1555, 96, "right", C_VENT)
text(900, 88, "105-G-50-G40 | Ausblase- & Entspannungssammelleitung DN 50 PN 40 (P355NL1)", 8.5, "#b45309", "middle", "bold")
# Vent stack symbol at top-right
polyline([(1595, 96), (1595, 68)], C_VENT, 2.5)
arrow(1595, 65, "up", C_VENT, 7)
text(1595, 56, "Ausblasekamin Z=+3,8 m", 8, "#b45309", "middle", "bold")
text(1595, 110, "ATEX Zone 1/2 (DVGW G 442)", 7.2, "#b45309", "middle")

# ==============================================================================
# 4. GAS INLET (LEFT) & OUTLET (RIGHT) UNDERGROUND TIE-INS
# ==============================================================================
Y_MAIN = 424  # Header tie-in midline
# Inlet line
line(45, Y_MAIN, 280, Y_MAIN, C_GAS_HD, 3.0)
arrow(75, Y_MAIN, "right", C_GAS_HD, 7)
# Earth transition symbol (Erdübergang)
line(88, Y_MAIN - 16, 88, Y_MAIN + 16, "#78350f", 2.0)
for dy in [-12, -4, 4, 12]:
    line(88, Y_MAIN + dy, 81, Y_MAIN + dy + 5, "#78350f", 1.2)
text(68, Y_MAIN - 26, "BL-GAS-IN", 9, C_BL, "middle", "bold")
text(68, Y_MAIN + 26, "Erdgas H", 8, C_GAS_HD, "middle", "bold")
text(68, Y_MAIN + 37, "40–60 bar(ü)", 7.5, "#334155", "middle")
text(68, Y_MAIN + 47, "0–15 °C | 5–15 kg/s", 7.5, "#334155", "middle")
text(68, Y_MAIN + 58, "DN 200 PN 63 (u.G.)", 7.5, "#334155", "middle")

sym_insulating_joint(138, Y_MAIN, "IJ-101", "KKS DN200 PN63")
sym_ball_valve(205, Y_MAIN, "XV-101", "DN200 PN63", orient="h", color=C_GAS_HD)
text(170, Y_MAIN - 45, "100-G-200-G63", 8, C_GAS_HD, "middle", "bold")

# Inlet Vertical Header (x = 280, y = 265 .. 575)
line(280, 265, 280, 575, C_GAS_HD, 3.5)
# Skid split flange on header at Y=424
line(271, 424, 289, 424, "#1d4ed8", 2.2)
line(271, 428, 289, 428, "#1d4ed8", 2.2)
# Header instruments PT-101 & TT-101
line(280, 360, 232, 360, C_IMP, 1.0)
sym_instrument(218, 360, "PT-101", "0..100 bar")
line(280, 495, 232, 495, C_IMP, 1.0)
sym_instrument(218, 495, "TT-101", "-30..80 °C")

# Outlet Vertical Header (x = 1455, y = 265 .. 575)
line(1455, 265, 1455, 575, C_GAS_MD, 3.5)
line(1446, 424, 1464, 424, "#1d4ed8", 2.2)
line(1446, 428, 1464, 428, "#1d4ed8", 2.2)
# PT-103 on Outlet Header
line(1455, 495, 1495, 495, C_IMP, 1.0)
sym_instrument(1510, 495, "PT-103", "0..60 bar")

# Outlet line
line(1455, Y_MAIN, 1650, Y_MAIN, C_GAS_MD, 3.0)
arrow(1642, Y_MAIN, "right", C_GAS_MD, 7)
sym_ball_valve(1505, Y_MAIN, "XV-104", "DN200 PN40", orient="h", color=C_GAS_MD)
sym_insulating_joint(1572, Y_MAIN, "IJ-102", "KKS DN200")
# Earth transition right
line(1614, Y_MAIN - 16, 1614, Y_MAIN + 16, "#78350f", 2.0)
for dy in [-12, -4, 4, 12]:
    line(1614, Y_MAIN + dy, 1621, Y_MAIN + dy + 5, "#78350f", 1.2)
text(1624, Y_MAIN - 26, "BL-GAS-OUT", 8.8, C_BL, "middle", "bold")
text(1616, Y_MAIN + 40, "30 bar(ü) | ≥ 5 °C", 7.6, C_GAS_MD, "middle", "bold")
text(1616, Y_MAIN + 51, "DN 200 PN 40 (u.G.)", 7.2, "#334155", "middle")
text(1545, Y_MAIN - 44, "104-G-200-G40", 8, C_GAS_MD, "middle", "bold")

# ==============================================================================
# 5. PARALLEL GAS TRAINS (2 x 100 %: TRAIN B TOP y=265, TRAIN A MID y=575)
# ==============================================================================
def draw_train(tr: str, y: float):
    # Upstream DN 200 PN 63 (x = 280 .. 800)
    line(280, y, 800, y, C_GAS_HD, 2.8)
    arrow(312, y, "right", C_GAS_HD)
    arrow(600, y, "right", C_GAS_HD)
    text(395, y - 38, f"101{tr}-G-200-G63 (DN200 PN63)", 7.5, C_GAS_HD, "middle")

    # Regulator section DN 100 PN 63 (x = 824 .. 1100)
    line(824, y, 1100, y, C_GAS_HD, 2.2)
    text(1035, y - 62, f"102{tr}-G-100-G63 (DN100 PN63)", 7.5, C_GAS_HD, "middle")

    # Downstream DN 200 PN 40 (x = 1135 .. 1455)
    line(1135, y, 1455, y, C_GAS_MD, 2.8)
    arrow(1335, y, "right", C_GAS_MD)
    text(1380, y - 48, f"103{tr}-G-200-G40 (DN200 PN40)", 7.3, C_GAS_MD, "middle")

    # 1. Inlet Ball Valve
    sym_ball_valve(350, y, f"XV-102{tr}", "DN200 PN63", "h", C_GAS_HD)
    # 2. Cartridge Filter
    sym_cartridge_filter(470, y, f"F-101{tr}", f"PDIT-101{tr}")
    # 3. Vent/Inerting Valve XV-105 -> Vent Header
    line(575, y, 575, 96, C_VENT, 1.5, "6,3")
    sym_ball_valve(575, y - 55, f"XV-105{tr}", "Entsp. DN50", "v", C_VENT, 0.72)
    # 4. Shell-and-Tube Gas Preheater E-101
    sym_heat_exchanger(690, y, f"E-101{tr}")
    # TT-103 after HX
    line(772, y, 772, y - 46, C_IMP, 1.0)
    sym_instrument(772, y - 60, f"TT-103{tr}", "")
    text(772, y - 78, "T_pre", 6.8, "#475569", "middle")
    # 5. Reducer DN200 -> DN100
    sym_reducer(800, 824, y, C_GAS_HD)
    # 6. SAV SSV-101 (HON 711)
    sym_regulator_or_sav(880, y, f"SSV-101{tr}", "HON 711 DN100", "pdso 35,0 bar", "SAV", C_GAS_HD)
    # ZSC-101 on SAV (raised cleanly above SSV tag)
    line(880, y - 45, 880, y - 66, C_CTRL, 1.0, "3,2")
    sym_instrument(880, y - 80, f"ZSC-101{tr}", "")
    text(898, y - 77, "SAV Zu", 6.8, "#475569", "start")
    # 7. Monitor Regulator PCV-102 (HON 512)
    sym_regulator_or_sav(985, y, f"PCV-102{tr}", "HON 512 Mon.", "Soll 32,0 bar", "PCV", C_GAS_HD)
    # 8. Active Regulator PCV-101 (HON 512 DN100/200 + S1 Silencer)
    sym_regulator_or_sav(1100, y, f"PCV-101{tr}", "HON 512 + S1", "Soll 30,0 bar", "PCV_S1", C_GAS_HD, C_GAS_MD)
    # Impulse sensing lines from downstream (x=1200) back to PCV-101, PCV-102, SSV-101
    polyline([(1190, y), (1190, y + 48), (880, y + 48), (880, y + 9)], C_IMP, 1.0, "4,3")
    line(985, y + 48, 985, y + 9, C_IMP, 1.0, "4,3")
    line(1100, y + 48, 1100, y + 9, C_IMP, 1.0, "4,3")
    text(1035, y + 58, "Mess-/Impulsleitungen (eigenmediumgesteuert, DVGW G 491)", 7.0, "#475569", "middle")

    # 9. SBV PSV-101 -> Vent Header
    line(1225, y, 1225, y - 55, C_VENT, 1.8)
    sym_psv(1225, y - 68, f"PSV-101{tr}", "33,5 bar DN50/80")
    polyline([(1238, y - 68), (1258, y - 68), (1258, 96)], C_VENT, 1.6, "6,3")

    # 10. Downstream PT-102 & TT-102
    line(1290, y, 1290, y - 48, C_IMP, 1.0)
    sym_instrument(1290, y - 62, f"PT-102{tr}", "")
    text(1290, y - 80, "30 bar", 6.8, "#475569", "middle")
    line(1335, y, 1335, y + 36, C_IMP, 1.0)
    sym_instrument(1335, y + 50, f"TT-102{tr}", "")
    text(1353, y + 53, "T2 ≥ 5 °C", 7.0, "#0f766e", "start", "bold")

    # 11. Train Outlet Ball Valve
    sym_ball_valve(1395, y, f"XV-103{tr}", "DN200 PN40", "h", C_GAS_MD)

draw_train("B", 265)
draw_train("A", 575)

# ==============================================================================
# 6. HOT-WATER PREHEATING SYSTEM (90/70 °C) + W-SAV + BATTERY LIMIT (BOTTOM OF SKID-01A)
# ==============================================================================
# Battery Limit Line (South Edge of SKID-01A, y = 932)
line(250, 932, 1140, 932, C_BL, 2.4, "12,4,3,4")
text(262, 924, "LIEFERGRENZE (BATTERY LIMIT) WARMWASSER – GEGENFLANSCH NACH W-SAV (DN 100 PN 16)", 9.0, C_BL, "start", "bold")

# Supply (VL 90°C) enters at x=560, y=958 -> Counter-flange at y=932 -> W-SAV SSV-201 at y=892 -> XV-201 at y=840 -> Header y=790
X_VL = 560
X_RL = 820
# Counter-flange symbols at y=932
for xf, lbl, col in [(X_VL, "BL-WW-VL (90 °C)", C_WW_VL), (X_RL, "BL-WW-RL (70 °C)", C_WW_RL)]:
    line(xf, 962, xf, 932, col, 2.8)
    line(xf - 12, 930, xf + 12, 930, C_BL, 2.4)
    line(xf - 12, 935, xf + 12, 935, C_BL, 2.4)
    text(xf, 974, lbl, 8.5, C_BL, "middle", "bold")
    text(xf, 985, "Gegenflansch DN100 PN16", 7.2, "#475569", "middle")

arrow(X_VL, 948, "up", C_WW_VL, 6)
arrow(X_RL, 954, "down", C_WW_RL, 6)

# Supply vertical up from BL -> W-SAV SSV-201 -> XV-201 -> Distribution y=768
line(X_VL, 930, X_VL, 768, C_WW_VL, 2.6)
sym_regulator_or_sav(X_VL, 892, "", "", "", "WSAV", C_WW_VL)
text(X_VL - 22, 888, "SSV-201 (W-SAV VL)", 8.5, "#b91c1c", "end", "bold")
text(X_VL - 22, 899, "HON 790 DN100 | PS 160 | pds=8 bar", 7.2, "#991b1b", "end")
sym_ball_valve(X_VL, 832, "XV-201", "DN100 PN16", "v", C_WW_VL, 0.78)
# TT-201 on supply
line(X_VL, 795, X_VL - 40, 795, C_IMP, 1.0)
sym_instrument(X_VL - 54, 795, "TT-201", "90 °C")

# Return vertical down from Distribution y=740 -> XV-202 -> W-SAV SSV-202 -> BL
line(X_RL, 930, X_RL, 740, C_WW_RL, 2.6)
sym_regulator_or_sav(X_RL, 892, "", "", "", "WSAV", C_WW_RL)
text(X_RL + 22, 888, "SSV-202 (W-SAV RL)", 8.5, "#b91c1c", "start", "bold")
text(X_RL + 22, 899, "HON 790 DN100 | PS 160 | pds=8 bar", 7.2, "#991b1b", "start")
sym_ball_valve(X_RL, 832, "XV-202", "DN100 PN16", "v", C_WW_RL, 0.78)
# TT-202 on return
line(X_RL, 795, X_RL + 40, 795, C_IMP, 1.0)
sym_instrument(X_RL + 54, 795, "TT-202", "70 °C")

# Gas-breakthrough protection between HX-side and W-SAVs (PSH-201 + ZSC-201 + PSV-201 degassing to vent!)
line(X_VL, 862, X_RL, 862, C_IMP, 1.1, "4,3")
sym_instrument(648, 862, "PSH-201", "≥ 6,5 bar")
sym_instrument(735, 862, "ZSC-201", "W-SAV Zu")
# Impulse drop lines to SSV-201 & SSV-202
line(600, 862, 600, 892, C_IMP, 1.0, "3,2")
line(600, 892, X_VL + 13, 892, C_IMP, 1.0, "3,2")
line(780, 862, 780, 892, C_IMP, 1.0, "3,2")
line(780, 892, X_RL - 13, 892, C_IMP, 1.0, "3,2")
# Gas-breakthrough relief/degassing PSV-201 routed to vent header
polyline([(690, 862), (690, 818)], C_VENT, 1.6)
sym_psv(690, 805, "PSV-201", "10,0 bar Entgas.")
polyline([(703, 805), (955, 805), (955, 725), (1425, 725), (1425, 96)], C_VENT, 1.3, "5,3")
text(1110, 719, "203-W-25-W63 | Gasübertritts-Entgasungsleitung DN 25 PN 63 → Ausblasekamin", 7.3, "#b45309", "middle")

# Hot-water distribution to E-101A (y=575) and E-101B (y=265)
# Supply VL header (201-W-100-W63)
polyline([(X_VL, 768), (662, 768), (662, 613)], C_WW_VL, 2.4)  # to E-101A VL nozzle (x=662)
sym_tcv(662, 692, "TCV-201A", "Samson 3241 DN100")
# Branch to E-101B (crossing skid split line at y=424 with flange ticks)
polyline([(X_VL, 768), (615, 768), (615, 345), (662, 345), (662, 303)], C_WW_VL, 2.2)
line(607, 424, 623, 424, "#1d4ed8", 2.0)  # Skid split coupling flange
sym_tcv(615, 385, "TCV-201B", "Samson 3241 DN100")
text(430, 758, "201-W-100-W63 (WW-VL 90 °C, Wasser-Glykol 40 %)", 7.8, C_WW_VL, "middle", "bold")

# Return RL header (202-W-100-W63)
polyline([(718, 613), (718, 740), (X_RL, 740)], C_WW_RL, 2.4)  # from E-101A RL nozzle (x=718)
sym_ball_valve(718, 668, "", "", "v", C_WW_RL, 0.72)
text(736, 666, "XV-203A", 8.0, "#0f172a", "start", "bold")
text(736, 676, "DN100", 6.8, "#475569", "start")
# From E-101B RL nozzle (x=718, y=303) -> right to x=755 -> down across skid split y=424 -> join RL header y=740
polyline([(718, 303), (718, 330), (748, 330), (748, 740), (X_RL, 740)], C_WW_RL, 2.2)
line(740, 424, 756, 424, "#1d4ed8", 2.0)  # Skid split coupling flange
sym_ball_valve(748, 382, "", "", "v", C_WW_RL, 0.72)
text(766, 380, "XV-203B", 8.0, "#0f172a", "start", "bold")
text(766, 390, "DN100", 6.8, "#475569", "start")
text(980, 748, "202-W-100-W63 (WW-RL 70 °C, 45,0 m³/h Auslegung)", 7.8, C_WW_RL, "middle", "bold")

# Temperature Control Loop Signal Lines (TT-102A -> TCV-201A, TT-102B -> TCV-201B)
polyline([(1335, 641), (1335, 692), (634, 692)], C_CTRL, 1.2, "5,3")
arrow(642, 692, "left", C_CTRL, 5)
text(1040, 686, "Temperaturregelkreis Schiene A (TT-102A → TCV-201A, Soll T2 ≥ 5 °C)", 7.5, C_CTRL, "middle", "bold")

# Signal line TT-102B -> JB-01 / TCV-201B (routed neatly via y=385 corridor)
polyline([(1335, 331), (1335, 360), (635, 360), (635, 385), (588, 385)], C_CTRL, 1.1, "5,3")
arrow(595, 385, "left", C_CTRL, 5)
text(1040, 354, "Temperaturregelkreis Schiene B (TT-102B → TCV-201B, Soll T2 ≥ 5 °C)", 7.5, C_CTRL, "middle", "bold")

# ATEX Field Cabinet JB-01
rect(1185, 785, 255, 118, fill="#f1f5f9", stroke="#334155", sw=1.8, rx=4)
text(1312, 806, "JB-01 | ATEX-Feld-Schaltschrank", 9.5, "#0f172a", "middle", "bold")
text(1312, 822, "R. STAHL Serie 8150 (Edelstahl IP66)", 8.0, "#334155", "middle")
text(1312, 837, "II 3G Ex ec nC [ia Ga] IIC T4 Gc (Zone 2)", 8.0, "#b45309", "middle", "bold")
text(1312, 853, "• Signalerfassung: PT, TT, PDIT, PSH, ZSC (4–20 mA / NAMUR)", 7.4, "#475569", "middle")
text(1312, 867, "• Temperaturregler TIC (T2 ≥ 5 °C → TCV-201A/B)", 7.4, "#475569", "middle")
text(1312, 881, "• Störmeldung SAV / W-SAV → Fernwirktechnik (RTU)", 7.4, "#475569", "middle")
text(1312, 895, "• Schaltschrankheizung für Rinchnach (−20 °C)", 7.4, "#475569", "middle")

# ==============================================================================
# 7. BOTTOM BAND: LEGEND (ISO 10628-2) + PROCESS SUMMARY + TITLE BLOCK (ISO 7200)
# ==============================================================================
# Legend box (left)
rect(34, 995, 710, 158, fill="#f8fafc", stroke="#334155", sw=1.2)
text(46, 1012, "LEGENDE (DIN EN ISO 10628-2) & MEDIENKODIERUNG", 9.0, "#0f172a", "start", "bold")
line(34, 1018, 744, 1018, "#cbd5e1", 0.9)

# Line types col 1
leg_lines = [
    (C_GAS_HD, 2.8, None,      "Erdgas H – Hochdruck (40–60 bar(ü), PN 63)"),
    (C_GAS_MD, 2.8, None,      "Erdgas H – Geregelter Ausgang (30 bar(ü), PN 40)"),
    (C_WW_VL,  2.5, None,      "Warmwasser Vorlauf (90 °C, Wasser-Glykol 40 %)"),
    (C_WW_RL,  2.5, None,      "Warmwasser Rücklauf (70 °C, Wasser-Glykol 40 %)"),
    (C_VENT,   2.0, "6,3",     "Ausblase- / Entspannungs- / Entgasungsleitung"),
    (C_CTRL,   1.3, "5,3",     "Regel- / Signalleitung (Ex ia, 4–20 mA / NAMUR)"),
    (C_IMP,    1.1, "4,3",     "Eigenmedium-Impuls- / Messleitung (SAV / Regler)"),
    (C_BL,     2.2, "10,3,2,3","Liefergrenze (Battery Limit) / Gegenflansch"),
]
for idx, (col, sw, dsh, lbl) in enumerate(leg_lines):
    col_x = 48 if idx < 4 else 390
    row_y = 1034 + (idx % 4) * 18
    line(col_x, row_y, col_x + 36, row_y, col, sw, dsh)
    text(col_x + 44, row_y + 3, lbl, 8.0, "#1e293b", "start")

# Mini symbols bottom of legend
line(34, 1102, 744, 1102, "#cbd5e1", 0.8)
text(48, 1118, "Abkürzungen:  XV = Absperrkugelhahn   |   F = Patronenfilter   |   E = Rohrbündel-Gasvorwärmer   |   SSV = Sicherheitsabsperrventil (SAV / W-SAV)", 7.6, "#334155", "start")
text(48, 1133, "PCV = Gasdruckregelgerät (102=Monitor, 101=Arbeitsregler)   |   PSV = Sicherheitsabblaseventil (SBV)   |   TCV = Temperaturregelventil   |   IJ = KKS-Isolierstück", 7.6, "#334155", "start")
text(48, 1147, "PT / PDIT / TT / PSH / ZSC = Druck-, Differenzdruck-, Temperatur-, Hochdruckschalter-, Stellungsrückmelder (alle Ex ia IIC T4)   |   CL = 800 mm über OKF", 7.6, "#334155", "start")

# Pressure staging summary box (middle)
rect(754, 995, 316, 158, fill="#f8fafc", stroke="#334155", sw=1.2)
text(764, 1012, "DRUCKSTAFFELUNG (DVGW G 491 / G 499)", 8.8, "#0f172a", "start", "bold")
line(754, 1018, 1070, 1018, "#cbd5e1", 0.9)
staging_rows = [
    ("Eingang p1 / MOP_u:", "40–60 bar(ü) / 63 bar (PN 63)"),
    ("Arbeitsregler PCV-101:", "30,0 bar(ü) (HON 512 + S1)"),
    ("Monitorregler PCV-102:", "32,0 bar(ü) (HON 512)"),
    ("SBV PSV-101A/B:", "33,5 bar(ü) (LESER 441)"),
    ("SAV SSV-101A/B (pdso):", "35,0 bar(ü) ≤ MOP_d 36 bar"),
    ("Ausgang PS_d / MIP_d:", "40,0 bar (PN 40) / 39,6 bar"),
    ("W-SAV SSV-201/202:", "8,0 bar(ü) (HON 790, PS 160)"),
    ("Vorwärmung / Fall A:", "950 kW Nennl. (782,4 kW max)"),
]
for idx, (k, v) in enumerate(staging_rows):
    ry = 1033 + idx * 15.5
    text(764, ry, k, 7.6, "#334155", "start", "bold")
    text(1062, ry, v, 7.6, "#0f172a", "end")

# DIN EN ISO 7200 Title Block (bottom-right)
tx, ty, tw, th = 1080, 995, 570, 158
rect(tx, ty, tw, th, fill="#ffffff", stroke="#0f172a", sw=1.8)
line(tx, ty + 34, tx + tw, ty + 34, "#0f172a", 1.0)
line(tx, ty + 88, tx + tw, ty + 88, "#0f172a", 1.0)
line(tx, ty + 124, tx + tw, ty + 124, "#0f172a", 1.0)
line(tx + 280, ty, tx + 280, ty + 34, "#0f172a", 1.0)
line(tx + 185, ty + 88, tx + 185, ty + th, "#0f172a", 1.0)
line(tx + 380, ty + 88, tx + 380, ty + th, "#0f172a", 1.0)

text(tx + 10, ty + 13, "AUFTRAGGEBER / BETREIBER", 7.0, "#64748b", "start")
text(tx + 10, ty + 27, "Bayerwald Gasnetz GmbH (Rinchnach)", 9.2, "#0f172a", "start", "bold")
text(tx + 290, ty + 13, "PLANER / ANLAGENBAU", 7.0, "#64748b", "start")
text(tx + 290, ty + 27, "AlpenGas Anlagenbau GmbH, München", 9.2, "#0f172a", "start", "bold")

text(tx + 10, ty + 49, "BENENNUNG / PROJEKT", 7.0, "#64748b", "start")
text(tx + 10, ty + 66, "Gasdruckregelanlage (GDRA) 2 × 100 % in Skidbauweise – R&I-Fließbild", 11.0, "#0f172a", "start", "bold")
text(tx + 10, ty + 81, "Standort: Rinchnach (Bay. Wald) | Normen: DVGW G 491/G 499, DIN EN ISO 10628-2", 8.0, "#334155", "start")

text(tx + 10, ty + 101, "PROJEKT-NR.", 6.8, "#64748b", "start")
text(tx + 10, ty + 116, "GDRA-RIN-2026-01", 9.0, "#0f172a", "start", "bold")
text(tx + 195, ty + 101, "ZEICHNUNGS-NR.", 6.8, "#64748b", "start")
text(tx + 195, ty + 116, "GDRA-PID-001", 9.5, "#0b4f8c", "start", "bold")
text(tx + 390, ty + 101, "DATUM / REVISION", 6.8, "#64748b", "start")
text(tx + 390, ty + 116, "2026-12-21  |  Rev. A", 9.0, "#0f172a", "start", "bold")

text(tx + 10, ty + 137, "ERSTELLT / GEPRÜFT", 6.8, "#64748b", "start")
text(tx + 10, ty + 149, "AI-Eng. / QA-Verifiziert", 8.2, "#0f172a", "start")
text(tx + 195, ty + 137, "FORMAT / MASSSTAB", 6.8, "#64748b", "start")
text(tx + 195, ty + 149, "ISO A2  |  o. M. (Schema)", 8.2, "#0f172a", "start")
text(tx + 390, ty + 137, "BLATT / STATUS", 6.8, "#64748b", "start")
text(tx + 390, ty + 149, "Blatt 1 / 1  |  Ausführungsplanung", 8.2, "#0f172a", "start")

svg = (
    f'<?xml version="1.0" encoding="UTF-8"?>\n'
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">\n'
    + "\n".join(els)
    + "\n</svg>\n"
)

out_dir = ROOT / "02_fliessbild"
out_dir.mkdir(exist_ok=True)
src_svg = out_dir / "ri_fliessbild_src.svg"
src_svg.write_text(svg, encoding="utf-8")
print(f"SVG erstellt: {src_svg} ({len(svg)} bytes)")
