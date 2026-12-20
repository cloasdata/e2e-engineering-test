"""
Generator fuer normgerechtes R&I-Fliessbild (P&ID) nach DIN EN ISO 10628-2
Gasdruckregelanlage (GDRA) Rinchnach 2 x 100 %
Format: ISO A2 Querformat (1684 x 1190 pt = 594 x 420 mm)
Wird anschliessend in VectorCraft geladen, geprueft und als SVG/PDF/PNG/VectorCraft exportiert.
"""

import os
from xml.sax.saxutils import escape

W, H = 1684, 1190  # A2 landscape in pt (72 dpi -> 594 x 420 mm)

elems = []

def add(s):
    elems.append(s)

def line(x1, y1, x2, y2, stroke="#111111", sw=1.5, dash=None, marker_end=None):
    da = f' stroke-dasharray="{dash}"' if dash else ""
    me = f' marker-end="url(#{marker_end})"' if marker_end else ""
    add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{sw}"{da}{me} stroke-linecap="round"/>')

def polyline(pts, stroke="#111111", sw=1.5, dash=None, fill="none", marker_end=None):
    pstr = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    da = f' stroke-dasharray="{dash}"' if dash else ""
    me = f' marker-end="url(#{marker_end})"' if marker_end else ""
    add(f'<polyline points="{pstr}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{da}{me} stroke-linejoin="round" stroke-linecap="round"/>')

def rect(x, y, w, h, fill="none", stroke="#111111", sw=1.2, rx=0, dash=None):
    da = f' stroke-dasharray="{dash}"' if dash else ""
    r = f' rx="{rx}"' if rx else ""
    add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{r}{da}/>')

def circle(cx, cy, r, fill="#ffffff", stroke="#111111", sw=1.3, dash=None):
    da = f' stroke-dasharray="{dash}"' if dash else ""
    add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{da}/>')

def polygon(pts, fill="#ffffff", stroke="#111111", sw=1.3):
    pstr = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    add(f'<polygon points="{pstr}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>')

def text(x, y, s, size=10, weight="normal", anchor="start", fill="#111111", family="Arial, Helvetica, sans-serif"):
    add(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{fill}">{escape(str(s))}</text>')

# ---------------------------------------------------------------------------
# ISO 10628-2 Symbole
# ---------------------------------------------------------------------------
def draw_flange_pair(x, y, vertical=True, size=9, stroke="#111111"):
    if vertical:
        line(x - 2.5, y - size, x - 2.5, y + size, stroke, 1.4)
        line(x + 2.5, y - size, x + 2.5, y + size, stroke, 1.4)
    else:
        line(x - size, y - 2.5, x + size, y - 2.5, stroke, 1.4)
        line(x - size, y + 2.5, x + size, y + 2.5, stroke, 1.4)

def draw_ball_valve(cx, cy, tag, dn_label="", orient="H", size=14, with_gear=True, stroke="#111111"):
    """ISO 10628-2 Kugelhahn (Bowtie + Kreis in Mitte + Handrad/Getriebe)."""
    if orient == "H":
        polygon([(cx - size, cy - size*0.6), (cx - size, cy + size*0.6), (cx, cy)], "#ffffff", stroke, 1.4)
        polygon([(cx + size, cy - size*0.6), (cx + size, cy + size*0.6), (cx, cy)], "#ffffff", stroke, 1.4)
        circle(cx, cy, size*0.36, "#ffffff", stroke, 1.4)
        # Flansche
        line(cx - size - 3, cy - size*0.7, cx - size - 3, cy + size*0.7, stroke, 1.2)
        line(cx + size + 3, cy - size*0.7, cx + size + 3, cy + size*0.7, stroke, 1.2)
        # Antrieb
        if with_gear:
            line(cx, cy - size*0.36, cx, cy - size*1.35, stroke, 1.2)
            rect(cx - 5, cy - size*1.35 - 5, 10, 7, "#ffffff", stroke, 1.1)
            line(cx - 10, cy - size*1.35 - 5, cx + 10, cy - size*1.35 - 5, stroke, 1.5)
        else:
            line(cx, cy - size*0.36, cx, cy - size*1.1, stroke, 1.2)
            line(cx, cy - size*1.1, cx + 11, cy - size*1.1, stroke, 1.6)
        if tag:
            text(cx, cy - size*1.35 - 11, tag, 9.5, "bold", "middle", "#0d3b66")
        if dn_label:
            text(cx, cy + size*0.6 + 12, dn_label, 8, "normal", "middle", "#444444")
    else:
        polygon([(cx - size*0.6, cy - size), (cx + size*0.6, cy - size), (cx, cy)], "#ffffff", stroke, 1.4)
        polygon([(cx - size*0.6, cy + size), (cx + size*0.6, cy + size), (cx, cy)], "#ffffff", stroke, 1.4)
        circle(cx, cy, size*0.35, "#ffffff", stroke, 1.3)
        line(cx + size*0.35, cy, cx + size*1.15, cy, stroke, 1.2)
        line(cx + size*1.15, cy - 6, cx + size*1.15, cy + 6, stroke, 1.5)
        if tag:
            text(cx + size*1.15 + 6, cy + 3, tag, 8.2, "bold", "start", "#0d3b66")

def draw_insulating_joint(cx, cy, tag, dn_label=""):
    """KKS Monoblock-Isolierstueck (doppelter unterbrochener Strich + Isolierblock)."""
    rect(cx - 16, cy - 11, 32, 22, "#eef5fc", "#0d3b66", 1.5)
    line(cx - 3, cy - 14, cx - 3, cy + 14, "#c1121f", 2.0)
    line(cx + 3, cy - 14, cx + 3, cy + 14, "#c1121f", 2.0)
    text(cx, cy - 18, tag, 9.5, "bold", "middle", "#0d3b66")
    text(cx, cy + 23, f"KKS {dn_label}", 8, "normal", "middle", "#444444")

def draw_cartridge_filter(cx, cy, tag, subtitle=""):
    """ISO 10628-2 Patronenfilter mit Schnellverschluss, gestrichelter Filterpatrone & Ablass."""
    w, h = 54, 84
    # Behaelter
    rect(cx - w/2, cy - h/2, w, h, "#f8fbff", "#111111", 1.8, rx=14)
    # Schnellverschluss oben
    line(cx - w/2 - 5, cy - h/2 + 12, cx + w/2 + 5, cy - h/2 + 12, "#111111", 1.6)
    # Filterpatrone (ISO 10628 gestricheltes Rechteck / Zickzack)
    rect(cx - 14, cy - 22, 28, 44, "#ffffff", "#0d3b66", 1.3, dash="4,3")
    line(cx - 14, cy - 22, cx + 14, cy + 22, "#0d3b66", 1.0, dash="3,3")
    # Flansche links/rechts
    line(cx - w/2 - 3, cy - 10, cx - w/2 - 3, cy + 10, "#111111", 1.5)
    line(cx + w/2 + 3, cy - 10, cx + w/2 + 3, cy + 10, "#111111", 1.5)
    # Beschriftung (sauber links/oberhalb Behaelter, ohne Konflikt mit PDI)
    text(cx, cy - h/2 - 14, tag, 10.0, "bold", "middle", "#0d3b66")
    if subtitle:
        text(cx, cy - h/2 - 4, subtitle, 7.6, "normal", "middle", "#333333")

def draw_preheater(cx, cy, tag, subtitle=""):
    """ISO 10628-2 Indirekter Rohrbündel-Gasvorwaermer mit Wasser-Glykol-Heizkreis."""
    w, h = 128, 72
    # Aeusserer Mantel (Wasserbad / Waermetauscher)
    rect(cx - w/2, cy - h/2, w, h, "#fff7ed", "#9a3412", 1.8, rx=20)
    # Gas-Rohrschlange (Zickzack durch Mantel)
    pts = [
        (cx - w/2, cy),
        (cx - 42, cy),
        (cx - 32, cy - 16),
        (cx - 16, cy + 16),
        (cx, cy - 16),
        (cx + 16, cy + 16),
        (cx + 32, cy - 16),
        (cx + 42, cy),
        (cx + w/2, cy),
    ]
    polyline(pts, "#111111", 2.0)
    # Flansche links/rechts
    line(cx - w/2 - 3, cy - 10, cx - w/2 - 3, cy + 10, "#111111", 1.5)
    line(cx + w/2 + 3, cy - 10, cx + w/2 + 3, cy + 10, "#111111", 1.5)
    # Heizkreis-Symbol unten (indirekter Brenner / Wasser-Glykol 80/60 C)
    rect(cx - 34, cy + h/2 + 12, 68, 22, "#ffedd5", "#c2410c", 1.2, rx=4)
    text(cx, cy + h/2 + 26, "H2O/Glyk. 80/60°C", 7.8, "bold", "middle", "#9a3412")
    line(cx - 18, cy + h/2, cx - 18, cy + h/2 + 12, "#c2410c", 1.3, marker_end="arrow_orange")
    line(cx + 18, cy + h/2 + 12, cx + 18, cy + h/2, "#c2410c", 1.3, marker_end="arrow_orange")
    # Beschriftung
    text(cx, cy - h/2 - 16, tag, 10.5, "bold", "middle", "#9a3412")
    if subtitle:
        text(cx, cy - h/2 - 5, subtitle, 8, "normal", "middle", "#333333")

def draw_ssv(cx, cy, tag, subtitle=""):
    """ISO 10628-2 Sicherheitsabsperrventil SAV (HON 711) mit Membranantrieb & Verriegelung."""
    s = 15
    polygon([(cx - s, cy - s*0.65), (cx - s, cy + s*0.65), (cx, cy)], "#fee2e2", "#991b1b", 1.5)
    polygon([(cx + s, cy - s*0.65), (cx + s, cy + s*0.65), (cx, cy)], "#fee2e2", "#991b1b", 1.5)
    line(cx - s - 3, cy - 10, cx - s - 3, cy + 10, "#111111", 1.4)
    line(cx + s + 3, cy - 10, cx + s + 3, cy + 10, "#111111", 1.4)
    # Antrieb mit "S" (Sicherheitsfunktion)
    line(cx, cy, cx, cy - 22, "#991b1b", 1.5)
    rect(cx - 12, cy - 42, 24, 20, "#fee2e2", "#991b1b", 1.4)
    text(cx, cy - 28.5, "SAV", 8.5, "bold", "middle", "#991b1b")
    text(cx, cy - 58, tag, 9.8, "bold", "middle", "#991b1b")
    if subtitle:
        text(cx, cy - 47, subtitle, 7.6, "normal", "middle", "#555555")

def draw_regulator(cx, cy, tag, subtitle=""):
    """ISO 10628-2 Gasdruckregelgeraet (Membran-Stellventil mit Pilot)."""
    s = 16
    polygon([(cx - s, cy - s*0.65), (cx - s, cy + s*0.65), (cx, cy)], "#dbeafe", "#1e3a8a", 1.5)
    polygon([(cx + s, cy - s*0.65), (cx + s, cy + s*0.65), (cx, cy)], "#dbeafe", "#1e3a8a", 1.5)
    line(cx - s - 3, cy - 10, cx - s - 3, cy + 10, "#111111", 1.4)
    line(cx + s + 3, cy - 10, cx + s + 3, cy + 10, "#111111", 1.4)
    # Membranantrieb (Halbkreis oben)
    line(cx, cy, cx, cy - 22, "#1e3a8a", 1.5)
    add(f'<path d="M {cx-16:.1f} {cy-22:.1f} A 16 14 0 0 1 {cx+16:.1f} {cy-22:.1f} Z" fill="#dbeafe" stroke="#1e3a8a" stroke-width="1.5"/>')
    text(cx, cy - 50, tag, 9.8, "bold", "middle", "#1e3a8a")
    if subtitle:
        text(cx, cy - 39, subtitle, 7.6, "normal", "middle", "#333333")

def draw_reducer(cx, cy, expand=False, label=""):
    """Konzentrische Reduzierung oder Erweiterung (Diffusor)."""
    if not expand:
        polygon([(cx - 12, cy - 9), (cx + 12, cy - 5), (cx + 12, cy + 5), (cx - 12, cy + 9)], "#ffffff", "#111111", 1.4)
    else:
        polygon([(cx - 12, cy - 5), (cx + 14, cy - 10), (cx + 14, cy + 10), (cx - 12, cy + 5)], "#ffffff", "#111111", 1.4)
    if label:
        text(cx, cy + 21, label, 7.5, "normal", "middle", "#444444")

def draw_psv(cx, cy, tag, set_p="33 bar(ü)"):
    """ISO 10628-2 Eck-Sicherheitsabblaseventil SBV (federbelastet)."""
    # Unteres Dreieck (Einlass von unten)
    polygon([(cx - 8, cy + 14), (cx + 8, cy + 14), (cx, cy)], "#fef3c7", "#92400e", 1.4)
    # Rechtes Dreieck (Auslass nach rechts -> abgewinkelt nach oben)
    polygon([(cx + 14, cy - 8), (cx + 14, cy + 8), (cx, cy)], "#fef3c7", "#92400e", 1.4)
    # Feder oben
    polyline([(cx, cy), (cx, cy - 6), (cx - 5, cy - 9), (cx + 5, cy - 13), (cx - 5, cy - 17), (cx, cy - 20), (cx, cy - 24)], "#92400e", 1.2)
    text(cx - 12, cy - 8, tag, 9.0, "bold", "end", "#92400e")
    text(cx - 12, cy + 3, set_p, 7.6, "normal", "end", "#555555")

def draw_instrument(cx, cy, code, num, local=True, extra=""):
    """DIN EN 62424 / ISO 10628 PCE-Stelle (Kreis; Mittellinie bei Leitwarte)."""
    r = 16
    circle(cx, cy, r, "#ffffff", "#111111", 1.3)
    if not local:
        line(cx - r, cy, cx + r, cy, "#111111", 1.0)
    text(cx, cy - 3, code, 8.5, "bold", "middle", "#111111")
    text(cx, cy + 9, num, 7.8, "normal", "middle", "#111111")
    if extra:
        text(cx, cy - r - 4, extra, 7.2, "normal", "middle", "#555555")

# ---------------------------------------------------------------------------
# Zeichnungsrahmen (DIN EN ISO 5457) + Raster
# ---------------------------------------------------------------------------
add(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')
# Aussenrahmen & Zeichenfeld
M_OUT = 20
M_IN = 36
rect(M_OUT, M_OUT, W - 2*M_OUT, H - 2*M_OUT, "none", "#111111", 1.8)
rect(M_IN, M_IN, W - 2*M_IN, H - 2*M_IN, "none", "#111111", 1.2)

# Raster 8 Spalten x 6 Zeilen
cols = 8
rows = 6
cw = (W - 2*M_IN) / cols
rh = (H - 2*M_IN) / rows
for i in range(cols):
    x_mid = M_IN + (i + 0.5) * cw
    text(x_mid, M_OUT + 12, str(i + 1), 9, "bold", "middle", "#333333")
    text(x_mid, H - M_OUT - 4, str(i + 1), 9, "bold", "middle", "#333333")
    if i > 0:
        x_tick = M_IN + i * cw
        line(x_tick, M_OUT, x_tick, M_IN, "#111111", 0.9)
        line(x_tick, H - M_IN, x_tick, H - M_OUT, "#111111", 0.9)

for j in range(rows):
    y_mid = M_IN + (j + 0.5) * rh
    lbl = chr(ord("A") + j)
    text(M_OUT + 8, y_mid + 3, lbl, 9, "bold", "middle", "#333333")
    text(W - M_OUT - 8, y_mid + 3, lbl, 9, "bold", "middle", "#333333")
    if j > 0:
        y_tick = M_IN + j * rh
        line(M_OUT, y_tick, M_IN, y_tick, "#111111", 0.9)
        line(W - M_IN, y_tick, W - M_OUT, y_tick, "#111111", 0.9)

# ---------------------------------------------------------------------------
# Titelbanner oben links & Prozessdatenbox oben rechts
# ---------------------------------------------------------------------------
text(56, 66, "R&I-FLIESSBILD (P&ID) – GASDRUCKREGELANLAGE (GDRA) RINCHNACH (2 × 100 %)", 16, "bold", "start", "#0d3b66")
text(56, 84, "Normen: DIN EN ISO 10628-2 | DVGW G 491 | DIN EN 12186 | DIN EN 13480 | Aufstellung: Außen, Centerline +800 mm OKF, unterirdische Pipeline-Anbindung", 9.5, "normal", "start", "#444444")

# Prozess- und Sicherheitsdatenbox oben rechts
rect(1210, 48, 424, 118, "#f8fafc", "#0d3b66", 1.2, rx=4)
text(1222, 66, "AUSLEGUNGSDATEN & DRUCKSTAFFELUNG (DVGW G 491)", 9.5, "bold", "start", "#0d3b66")
line(1210, 72, 1634, 72, "#cbd5e1", 1.0)
info_lines = [
    "Medium: Erdgas H (DVGW G 260) | m = 5 – 15 kg/s (22.971 – 68.914 Nm³/h)",
    "Eingang (HD): p1 = 40 – 60 bar(ü), T1 = 0 – 15 °C | PS = 70 bar (PN 100 / Cl. 600)",
    "Ausgang (MD): p2 = 30 bar(ü), T2 ≥ 5 °C | PS = 40 bar (PN 40 / Cl. 300)",
    "Vorwärmung: Q_net = 836,3 kW -> Q_Ausl = 1.000 kW / Schiene (T_pre = 20,5 °C)",
    "Druckstaffelung MD: p2 = 30,0 | SBV = 33,0 | SAV_o = 35,0 | SAV_u = 22,0 | PS = 40 bar(ü)",
    "Werkstoff: P355NL1 (EN 10216-3, -40 °C) | Standort: Rinchnach (Bay. Wald)"
]
for idx, ln in enumerate(info_lines):
    text(1222, 87 + idx * 14, ln, 8.2, "normal", "start", "#1e293b")

# ---------------------------------------------------------------------------
# HAUPTPROZESS-LAYOUT
# ---------------------------------------------------------------------------
Y_MAIN = 465
Y_RAIL_A = 305   # Betriebsschiene (100 %)
Y_RAIL_B = 640   # Reserveschiene (100 %)

# Schienen-Rahmen (dezent gestrichelt)
rect(370, 175, 960, 248, "#fbfdff", "#94a3b8", 1.0, rx=6, dash="8,5")
text(384, 193, "SCHIENE A – BETRIEBSSCHIENE (100 % | Y = 1.850 mm | CL +800 mm)", 9.5, "bold", "start", "#0d3b66")

rect(370, 505, 960, 248, "#fbfdff", "#94a3b8", 1.0, rx=6, dash="8,5")
text(384, 523, "SCHIENE B – RESERVESCHIENE (100 % | Y = 4.650 mm | CL +800 mm)", 9.5, "bold", "start", "#0d3b66")

# --- EINGANG (WEST, unterirdisch -> oberirdisch) ---
# Erdlinie links
line(134, 425, 134, 510, "#78350f", 1.8, dash="6,3")
text(134, 524, "Erdübergang", 8, "bold", "middle", "#78350f")
text(134, 535, "Z = -1,2 -> +0,8 m", 7.3, "normal", "middle", "#78350f")

# Eingangspipeline HD (dicke Linie 3.2 pt, blau-schwarz)
line(52, Y_MAIN, 152, Y_MAIN, "#0d3b66", 3.2, marker_end="arrow_main")
text(52, Y_MAIN - 28, "EINGANG PIPELINE", 8.5, "bold", "start", "#0d3b66")
text(52, Y_MAIN - 16, "40–60 bar(ü), 0–15 °C", 7.6, "normal", "start", "#333333")
text(52, Y_MAIN + 18, "NG-100-DN200", 7.6, "bold", "start", "#0d3b66")
text(52, Y_MAIN + 28, "PN 100 / Cl. 600", 7.2, "normal", "start", "#444444")

# KKS Isolierstueck IJ-101
draw_insulating_joint(174, Y_MAIN, "IJ-101", "DN 200")
line(190, Y_MAIN, 250, Y_MAIN, "#0d3b66", 3.2)

# Eingangsinstrumentierung PT-101, PI-101, TT-101
line(212, Y_MAIN, 212, Y_MAIN - 52, "#111111", 1.1)
draw_instrument(212, Y_MAIN - 68, "PT", "101", local=False, extra="0–100 bar")
line(234, Y_MAIN, 234, Y_MAIN + 48, "#111111", 1.1)
draw_instrument(234, Y_MAIN + 64, "PI", "101", local=True)
line(212, Y_MAIN - 25, 252, Y_MAIN - 25, "#111111", 1.0)
line(252, Y_MAIN - 25, 252, Y_MAIN - 52, "#111111", 1.0)
draw_instrument(252, Y_MAIN - 68, "TT", "101", local=False, extra="-40..100°C")

# Eingangs-Hauptkugelhahn XV-101
draw_ball_valve(278, Y_MAIN, "XV-101", "DN 200 PN 100", "H", 15, True, "#0d3b66")
line(296, Y_MAIN, 344, Y_MAIN, "#0d3b66", 3.2, marker_end="arrow_main")

# Eingangssammler H-101 (vertikale Sammelleitung DN 200)
line(348, Y_RAIL_A, 348, Y_RAIL_B, "#0d3b66", 4.2)
text(342, Y_MAIN - 36, "H-101", 9.5, "bold", "end", "#0d3b66")
text(342, Y_MAIN - 24, "DN 200", 7.8, "normal", "end", "#444444")

# --- ZWEI IDENTISCHE 100 %-SCHIENEN (A und B) ---
for suffix, y in [("A", Y_RAIL_A), ("B", Y_RAIL_B)]:
    # Leitung Sammler -> XV-102
    line(348, y, 405, y, "#0d3b66", 2.8)
    draw_ball_valve(422, y, f"XV-102{suffix}", "DN 200", "H", 14, True, "#0d3b66")

    # XV-102 -> Filter F-101
    line(439, y, 507, y, "#0d3b66", 2.8, marker_end="arrow_main")
    text(473, y - 8, f"NG-101{suffix}-DN200", 7.4, "normal", "middle", "#0d3b66")
    draw_cartridge_filter(538, y, f"F-101{suffix}", "Patronenfilter 5 µm, DN 200")

    # Differenzdruck PDI-101 ueber Filter (hoch genug fuer sauberen Abstand zu F-101 Label)
    polyline([(494, y), (494, y - 84), (522, y - 84)], "#111111", 1.0)
    polyline([(582, y), (582, y - 84), (554, y - 84)], "#111111", 1.0)
    draw_instrument(538, y - 84, "PDI", f"101{suffix}", local=True, extra="Δp ≤ 0,5 bar")

    # Kondensatablass XV-105 unter Filter
    line(538, y + 42, 538, y + 64, "#111111", 1.4)
    draw_ball_valve(538, y + 74, f"XV-105{suffix} (DN 50 Ablass)", "", "V", 10, False, "#111111")
    line(538, y + 84, 538, y + 98, "#111111", 1.4, marker_end="arrow_small")

    # HD-Entspannung XV-106 zwischen Filter und Vorwaermer
    line(606, y, 606, y - 28, "#059669", 1.4)
    draw_ball_valve(606, y - 40, "", "", "V", 9, False, "#059669")
    text(622, y - 43, f"XV-106{suffix}", 8.2, "bold", "start", "#059669")
    text(622, y - 33, "Vent DN 50", 7.2, "normal", "start", "#059669")
    line(606, y - 50, 606, y - 82, "#059669", 1.4, marker_end="arrow_green")
    text(606, y - 88, "Ausblaseleitung (HD)", 7.2, "normal", "middle", "#059669")

    # Filter -> Vorwaermer E-101
    line(568, y, 668, y, "#0d3b66", 2.8, marker_end="arrow_main")
    draw_preheater(736, y, f"E-101{suffix}", "Gasvorwärmer 1.000 kW, PN 100")

    # Temperaturmessung / Regelung TT-102 nach Vorwaermer
    line(826, y, 826, y - 48, "#111111", 1.1)
    draw_instrument(826, y - 64, "TT", f"102{suffix}", local=False, extra="T_pre ≈ 20,5 °C")
    # Signal gestrichelt zur Vorwaermer-Regelung
    polyline([(810, y - 64), (776, y - 64), (776, y - 36)], "#c2410c", 1.0, dash="4,3")

    # Vorwaermer -> SAV SSV-101
    line(803, y, 875, y, "#0d3b66", 2.8, marker_end="arrow_main")
    draw_ssv(894, y, f"SSV-101{suffix}", "HON 711 | 35/22 bar")

    # SAV -> Reduzierung DN200/150 -> Druckregler PCV-101 -> Diffusor DN150/250
    line(912, y, 936, y, "#0d3b66", 2.8)
    draw_reducer(948, y, expand=False, label="200/150")
    line(960, y, 982, y, "#0d3b66", 2.6)
    draw_regulator(1002, y, f"PCV-101{suffix}", "HON 512 | p2=30 bar")
    line(1022, y, 1044, y, "#1d4ed8", 2.8)
    draw_reducer(1056, y, expand=True, label="150/250")

    # MD-Leitung nach Diffusor (blau, DN 250 PN 40)
    line(1070, y, 1222, y, "#1d4ed8", 2.8, marker_end="arrow_md")
    text(1148, y + 14, f"NG-201{suffix}-DN250-PN40", 7.4, "normal", "middle", "#1d4ed8")

    # Steuer-/Impulsleitungen (gestrichelt) von MD-Seite zu PCV & SSV
    polyline([(1112, y), (1112, y + 54), (1002, y + 54), (1002, y + 14)], "#1e3a8a", 1.0, dash="4,3")
    polyline([(1112, y + 54), (894, y + 54), (894, y + 14)], "#991b1b", 1.0, dash="4,3")
    text(952, y + 64, "Impulsleitung (SAV / Regler)", 7.2, "normal", "middle", "#475569")

    # SBV PSV-101 auf Abzweig nach Regler
    line(1134, y, 1134, y - 34, "#92400e", 1.6)
    draw_psv(1134, y - 48, f"PSV-101{suffix}", "33 bar(ü) DN50/80")
    polyline([(1148, y - 48), (1166, y - 48), (1166, y - 82)], "#059669", 1.6, marker_end="arrow_green")
    text(1166, y - 87, "Über Dach (Z=+3,2 m)", 7.2, "normal", "middle", "#059669")

    # Lokales Manometer PI-102 + MD-Entspannung XV-107
    line(1196, y, 1196, y + 36, "#111111", 1.1)
    draw_instrument(1196, y + 52, "PI", f"102{suffix}", local=True)
    line(1196, y, 1196, y - 28, "#059669", 1.3)
    draw_ball_valve(1196, y - 40, "", "", "V", 9, False, "#059669")
    text(1184, y - 43, f"XV-107{suffix}", 8.0, "bold", "end", "#059669")
    text(1184, y - 33, "DN 50", 7.0, "normal", "end", "#059669")
    line(1196, y - 50, 1196, y - 72, "#059669", 1.3, marker_end="arrow_green")

    # Ausgangs-Schienenkugelhahn XV-103
    draw_ball_valve(1262, y, f"XV-103{suffix}", "DN 250 PN 40", "H", 14, True, "#1d4ed8")
    line(1279, y, 1344, y, "#1d4ed8", 2.8)

# --- AUSGANGSSAMMLER H-102 & AUSGANG (OST, oberirdisch -> unterirdisch) ---
line(1348, Y_RAIL_A, 1348, Y_RAIL_B, "#1d4ed8", 4.2)
text(1355, Y_MAIN - 36, "H-102", 9.5, "bold", "start", "#1d4ed8")
text(1355, Y_MAIN - 24, "DN 250", 7.8, "normal", "start", "#444444")

line(1348, Y_MAIN, 1396, Y_MAIN, "#1d4ed8", 3.2, marker_end="arrow_md")
draw_ball_valve(1418, Y_MAIN, "XV-104", "DN 250 PN 40", "H", 15, True, "#1d4ed8")
line(1436, Y_MAIN, 1510, Y_MAIN, "#1d4ed8", 3.2)

# Ausgangsinstrumentierung PT-102, TT-103, PI-103
line(1462, Y_MAIN, 1462, Y_MAIN - 52, "#111111", 1.1)
draw_instrument(1462, Y_MAIN - 68, "PT", "102", local=False, extra="0–40 bar")
line(1494, Y_MAIN, 1494, Y_MAIN - 52, "#111111", 1.1)
draw_instrument(1494, Y_MAIN - 68, "TT", "103", local=False, extra="T2 ≥ 5 °C")
line(1478, Y_MAIN, 1478, Y_MAIN + 48, "#111111", 1.1)
draw_instrument(1478, Y_MAIN + 64, "PI", "103", local=True)

# KKS Isolierstueck IJ-102
draw_insulating_joint(1522, Y_MAIN, "IJ-102", "DN 250")
line(1538, Y_MAIN, 1632, Y_MAIN, "#1d4ed8", 3.2, marker_end="arrow_md")

# Erdlinie rechts
line(1558, 425, 1558, 510, "#78350f", 1.8, dash="6,3")
text(1558, 524, "Erdübergang", 8, "bold", "middle", "#78350f")
text(1558, 535, "Z = +0,8 -> -1,2 m", 7.3, "normal", "middle", "#78350f")

text(1636, Y_MAIN - 28, "AUSGANG PIPELINE", 8.5, "bold", "end", "#1d4ed8")
text(1636, Y_MAIN - 16, "30 bar(ü), ≥ 5 °C", 7.6, "normal", "end", "#333333")
text(1636, Y_MAIN + 18, "NG-200-DN250", 7.6, "bold", "end", "#1d4ed8")
text(1636, Y_MAIN + 28, "PN 40 / Cl. 300", 7.2, "normal", "end", "#444444")

# ---------------------------------------------------------------------------
# LEGENDE nach DIN EN ISO 10628-2 (unten links)
# ---------------------------------------------------------------------------
LX, LY, LW, LH = 54, 790, 990, 344
rect(LX, LY, LW, LH, "#fcfdff", "#111111", 1.3)
rect(LX, LY, LW, 26, "#0d3b66", "#111111", 1.0)
text(LX + 12, LY + 17, "LEGENDE / SYMBOLVERZEICHNIS (NACH DIN EN ISO 10628-2 & DIN EN 62424)", 10, "bold", "start", "#ffffff")

# Spalte 1: Rohrleitungen
c1 = LX + 18
text(c1, LY + 48, "ROHRLEITUNGEN & SIGNALE", 9, "bold", "start", "#0d3b66")
line(c1, LY + 68, c1 + 65, LY + 68, "#0d3b66", 3.2, marker_end="arrow_main")
text(c1 + 78, LY + 72, "Hauptleitung HD (40–60 bar(ü), DN 200, PN 100)", 8.5)
line(c1, LY + 96, c1 + 65, LY + 96, "#1d4ed8", 3.2, marker_end="arrow_md")
text(c1 + 78, LY + 100, "Hauptleitung MD (30 bar(ü), DN 250, PN 40)", 8.5)
line(c1, LY + 124, c1 + 65, LY + 124, "#059669", 1.6, marker_end="arrow_green")
text(c1 + 78, LY + 128, "Entspannungs- / Abblaseleitung (DN 50 / DN 80)", 8.5)
line(c1, LY + 152, c1 + 65, LY + 152, "#1e3a8a", 1.2, dash="4,3")
text(c1 + 78, LY + 156, "Impuls- / Steuer- / Regelleitung", 8.5)
line(c1, LY + 180, c1 + 65, LY + 180, "#78350f", 1.8, dash="6,3")
text(c1 + 78, LY + 184, "Erdübergang (unterirdische Pipeline-Anbindung)", 8.5)
line(c1, LY + 208, c1 + 65, LY + 208, "#c2410c", 1.5, marker_end="arrow_orange")
text(c1 + 78, LY + 212, "Heizmedium Wasser-Glykol (80 / 60 °C)", 8.5)

# Instrumentierung in Spalte 1 unten
draw_instrument(c1 + 20, LY + 256, "PI", "xxx", local=True)
text(c1 + 52, LY + 259, "Messstelle vor Ort (Manometer / Δp)", 8.5)
draw_instrument(c1 + 20, LY + 302, "PT", "xxx", local=False)
text(c1 + 52, LY + 305, "Transmitter mit Fernanzeige / Leitwarte (ATEX)", 8.5)

# Spalte 2: Armaturen
c2 = LX + 375
line(c2 - 15, LY + 26, c2 - 15, LY + LH, "#cbd5e1", 1.0)
text(c2, LY + 48, "ARMATUREN & SICHERHEITSEINRICHTUNGEN", 9, "bold", "start", "#0d3b66")

draw_ball_valve(c2 + 28, LY + 85, "", "", "H", 12, True, "#0d3b66")
text(c2 + 62, LY + 88, "Absperrkugelhahn mit Handgetriebe (XV)", 8.5)

draw_ssv(c2 + 28, LY + 154, "", "")
text(c2 + 62, LY + 148, "Sicherheitsabsperrventil SAV (SSV)", 8.5)
text(c2 + 62, LY + 160, "Ansprechdruck 35,0 / 22,0 bar(ü)", 7.8, "normal", "start", "#555555")

draw_regulator(c2 + 28, LY + 224, "", "")
text(c2 + 62, LY + 218, "Gasdruckregelgerät mit Pilot (PCV)", 8.5)
text(c2 + 62, LY + 230, "Ausgangssollwert 30,0 bar(ü)", 7.8, "normal", "start", "#555555")

draw_psv(c2 + 28, LY + 294, "", "")
text(c2 + 62, LY + 290, "Sicherheitsabblaseventil SBV (PSV)", 8.5)
text(c2 + 62, LY + 302, "Ansprechdruck 33,0 bar(ü)", 7.8, "normal", "start", "#555555")

# Spalte 3: Apparate & Einbauten
c3 = LX + 688
line(c3 - 15, LY + 26, c3 - 15, LY + LH, "#cbd5e1", 1.0)
text(c3, LY + 48, "APPARATE & ROHRLEITUNGSEINBAUTEN", 9, "bold", "start", "#0d3b66")

# Mini Patronenfilter
rect(c3 + 12, LY + 68, 30, 44, "#f8fbff", "#111111", 1.4, rx=8)
rect(c3 + 19, LY + 78, 16, 24, "#ffffff", "#0d3b66", 1.0, dash="3,2")
text(c3 + 56, LY + 88, "Patronenfilter (F-101A/B)", 8.5)
text(c3 + 56, LY + 100, "5 µm, Schnellverschluss", 7.8, "normal", "start", "#555555")

# Mini Vorwaermer
rect(c3 + 5, LY + 136, 46, 30, "#fff7ed", "#9a3412", 1.4, rx=8)
polyline([(c3+5, LY+151), (c3+18, LY+143), (c3+28, LY+159), (c3+38, LY+143), (c3+51, LY+151)], "#111111", 1.3)
text(c3 + 56, LY + 148, "Gasvorwärmer (E-101A/B)", 8.5)
text(c3 + 56, LY + 160, "Indirekt 1.000 kW", 7.8, "normal", "start", "#555555")

# Mini KKS Isolierstueck
rect(c3 + 14, LY + 196, 28, 18, "#eef5fc", "#0d3b66", 1.3)
line(c3 + 26, LY + 193, c3 + 26, LY + 217, "#c1121f", 1.8)
line(c3 + 30, LY + 193, c3 + 30, LY + 217, "#c1121f", 1.8)
text(c3 + 56, LY + 204, "KKS-Isolierstück (IJ-101/102)", 8.5)
text(c3 + 56, LY + 216, "Monoblock, 5 kV Prüfspg.", 7.8, "normal", "start", "#555555")

# Mini Reduzierung
draw_reducer(c3 + 28, LY + 256, False, "")
text(c3 + 56, LY + 259, "Konzentr. Reduzierung / Diffusor", 8.5)

# Hinweise
text(c3, LY + 296, "Kennzeichnung (Tagging):", 8.5, "bold", "start", "#0d3b66")
text(c3, LY + 310, "A = Betriebsschiene | B = Reserve", 8.0, "normal", "start", "#333333")
text(c3, LY + 324, "Alle Armaturen ATEX-konform", 8.0, "normal", "start", "#333333")

# ---------------------------------------------------------------------------
# SCHRIFTFELD nach DIN EN ISO 7200 (unten rechts)
# ---------------------------------------------------------------------------
TX, TY, TW, TH = 1070, 938, 578, 196
rect(TX, TY, TW, TH, "#ffffff", "#111111", 1.8)
# Unterteilungen
line(TX, TY + 48, TX + TW, TY + 48, "#111111", 1.2)
line(TX, TY + 116, TX + TW, TY + 116, "#111111", 1.2)
line(TX, TY + 156, TX + TW, TY + 156, "#111111", 1.2)
line(TX + 210, TY, TX + 210, TY + 48, "#111111", 1.0)
line(TX + 390, TY, TX + 390, TY + TH, "#111111", 1.2)
line(TX + 485, TY + 116, TX + 485, TY + TH, "#111111", 1.0)
line(TX + 140, TY + 116, TX + 140, TY + TH, "#111111", 1.0)
line(TX + 265, TY + 116, TX + 265, TY + TH, "#111111", 1.0)

# Zeile 1: Firma / Standort / Dokumentart
text(TX + 10, TY + 16, "Eigentümer / Planungsbüro:", 7.5, "normal", "start", "#555555")
text(TX + 10, TY + 35, "Bavaria Gas Engineering GmbH", 11.5, "bold", "start", "#0d3b66")
text(TX + 220, TY + 16, "Standort / Projekt:", 7.5, "normal", "start", "#555555")
text(TX + 220, TY + 35, "Rinchnach (Bayern)", 10.5, "bold", "start", "#111111")
text(TX + 400, TY + 16, "Dokumentart:", 7.5, "normal", "start", "#555555")
text(TX + 400, TY + 35, "R&I-Fließbild (P&ID)", 10.5, "bold", "start", "#111111")

# Zeile 2: Titel & Zeichnungsnummer
text(TX + 10, TY + 64, "Benennung:", 7.5, "normal", "start", "#555555")
text(TX + 10, TY + 84, "Gasdruckregelanlage (GDRA) 2 × 100 %", 12.5, "bold", "start", "#111111")
text(TX + 10, TY + 102, "Filtrierung, Vorwärmung, Druckreduzierung (40–60 -> 30 bar(ü))", 9.0, "normal", "start", "#333333")

text(TX + 400, TY + 64, "Zeichnungsnummer:", 7.5, "normal", "start", "#555555")
text(TX + 400, TY + 88, "GDRA-PID-001", 13.5, "bold", "start", "#0d3b66")
text(TX + 400, TY + 106, "Projekt-Nr.: BGE-2026-GDRA-01", 8.0, "normal", "start", "#444444")

# Zeile 3: Ersteller / Geprueft / Norm / Blatt / Rev
text(TX + 10, TY + 130, "Erstellt:", 7.2, "normal", "start", "#555555")
text(TX + 10, TY + 146, "AI-Eng / 20.12.2026", 8.8, "bold", "start", "#111111")
text(TX + 150, TY + 130, "Geprüft:", 7.2, "normal", "start", "#555555")
text(TX + 150, TY + 146, "Erstlauf QS", 8.8, "normal", "start", "#111111")
text(TX + 275, TY + 130, "Regelwerk:", 7.2, "normal", "start", "#555555")
text(TX + 275, TY + 146, "DIN EN ISO 10628-2", 8.8, "bold", "start", "#111111")
text(TX + 400, TY + 130, "Maßstab:", 7.2, "normal", "start", "#555555")
text(TX + 400, TY + 146, "o. M.", 9.5, "bold", "start", "#111111")
text(TX + 495, TY + 130, "Revision:", 7.2, "normal", "start", "#555555")
text(TX + 495, TY + 146, "Rev. A", 9.5, "bold", "start", "#0d3b66")

# Zeile 4: Format / Status / Blatt
text(TX + 10, TY + 170, "Blattformat:", 7.2, "normal", "start", "#555555")
text(TX + 10, TY + 186, "DIN A2 Quer", 8.8, "bold", "start", "#111111")
text(TX + 150, TY + 170, "Status:", 7.2, "normal", "start", "#555555")
text(TX + 150, TY + 186, "Basic Engineering", 8.8, "normal", "start", "#111111")
text(TX + 275, TY + 170, "Normen:", 7.2, "normal", "start", "#555555")
text(TX + 275, TY + 186, "DVGW G 491 / EN 13480", 8.2, "normal", "start", "#111111")
text(TX + 400, TY + 170, "Sprache:", 7.2, "normal", "start", "#555555")
text(TX + 400, TY + 186, "DE", 8.8, "normal", "start", "#111111")
text(TX + 495, TY + 170, "Blatt:", 7.2, "normal", "start", "#555555")
text(TX + 495, TY + 186, "1 / 1", 9.5, "bold", "start", "#111111")

# ---------------------------------------------------------------------------
# Revisionstabelle ueber Schriftfeld
# ---------------------------------------------------------------------------
rect(TX, TY - 148, TW, 134, "#f8fafc", "#111111", 1.2)
text(TX + 10, TY - 130, "ANMERKUNGEN & BETRIEBSHINWEISE", 9, "bold", "start", "#0d3b66")
line(TX, TY - 122, TX + TW, TY - 122, "#cbd5e1", 1.0)
notes = [
    "1. Auslegung 2 × 100 %: Schiene A (Betrieb) und Schiene B (Reserve) sind jeweils voll redundant.",
    "2. Umschaltung erfolgt stoßfrei über leicht versetzten Sollwert oder manuell über XV-102/XV-103.",
    "3. Alle Entspannungs- (XV-106/107) und SBV-Abblaseleitungen (PSV-101A/B) führen über Z = +3,2 m.",
    "4. KKS-Isolierstücke IJ-101/IJ-102 trennen die oberirdische GDRA galvanisch von der Erdpipeline.",
    "5. Rohrmittenhöhe (Centerline) aller Hauptprozessleitungen = +800 mm über OK Fundament.",
    "6. Alle elektrischen Betriebsmittel in ATEX Zone 1/2 (Ex ia / Ex d, Temperaturklasse T3/T4).",
]
for idx, n in enumerate(notes):
    text(TX + 10, TY - 105 + idx * 16.5, n, 8.2, "normal", "start", "#1e293b")

# ---------------------------------------------------------------------------
# SVG zusammensetzen
# ---------------------------------------------------------------------------
svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{W}pt" height="{H}pt" viewBox="0 0 {W} {H}">
  <defs>
    <marker id="arrow_main" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="#0d3b66"/>
    </marker>
    <marker id="arrow_md" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="#1d4ed8"/>
    </marker>
    <marker id="arrow_green" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="#059669"/>
    </marker>
    <marker id="arrow_orange" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="#c2410c"/>
    </marker>
    <marker id="arrow_small" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">
      <path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="#111111"/>
    </marker>
  </defs>
  {"".join(elems)}
</svg>
'''

os.makedirs("02_fliessbild", exist_ok=True)
out_svg = "02_fliessbild/ri_fliessbild_source.svg"
with open(out_svg, "w", encoding="utf-8") as f:
    f.write(svg)
print(f"Wrote {out_svg} ({len(svg)} bytes)")
