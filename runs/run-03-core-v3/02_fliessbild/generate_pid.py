#!/usr/bin/env python3
"""
Generate DIN EN ISO 10628-2 P&ID (R&I-Fliessbild) SVG for GDRA Skid Rinchnach
strictly from 01_auslegung/master_data.json (SSOT).
Format: DIN EN ISO 5457 A2 Landscape (1684 x 1190 pt) with DIN EN ISO 7200 Title Block.
"""

import json
import html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MASTER = json.loads((ROOT / "01_auslegung" / "master_data.json").read_text(encoding="utf-8"))

W, H = 1684, 1190

# Color palette (clean engineering CAD/P&ID colors)
C_BG = "#FFFFFF"
C_BORDER = "#111827"
C_GAS_HD = "#0B3D91"     # High-pressure gas (40-60 bar, PN 100) - deep navy blue
C_GAS_MD = "#0E7490"     # Medium-pressure gas (30 bar, PN 40) - teal blue
C_VENT = "#6B7280"       # Vent / blowdown / degassing - slate gray
C_WW_VL = "#B91C1C"      # Warm water supply 90 C - crimson red
C_WW_RL = "#1D4ED8"      # Warm water return 70 C - cobalt blue
C_SIG = "#374151"        # Instrument / impulse dashed line
C_SKID = "#15803D"       # Skid boundary green
C_BL = "#DC2626"         # Battery limit red
C_TEXT = "#111827"
C_SUB = "#374151"
C_FILL_EQ = "#F8FAFC"


def esc(s: str) -> str:
    return html.escape(str(s), quote=True)


class SVGBuilder:
    def __init__(self, width: int, height: int):
        self.w = width
        self.h = height
        self.els = []

    def add(self, s: str):
        self.els.append(s)

    def rect(self, x, y, w, h, stroke=C_BORDER, sw=1.2, fill="none", dash=None, rx=0):
        da = f' stroke-dasharray="{dash}"' if dash else ""
        rxa = f' rx="{rx}"' if rx else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{da}{rxa}/>')

    def line(self, x1, y1, x2, y2, stroke=C_BORDER, sw=1.5, dash=None, marker_end=None):
        da = f' stroke-dasharray="{dash}"' if dash else ""
        me = f' marker-end="url(#{marker_end})"' if marker_end else ""
        self.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{sw}"{da}{me}/>')

    def polyline(self, pts, stroke=C_BORDER, sw=1.5, fill="none", dash=None, marker_end=None):
        pstr = " ".join(f"{x},{y}" for x, y in pts)
        da = f' stroke-dasharray="{dash}"' if dash else ""
        me = f' marker-end="url(#{marker_end})"' if marker_end else ""
        self.add(f'<polyline points="{pstr}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"{da}{me}/>')

    def path(self, d, stroke=C_BORDER, sw=1.5, fill="none", dash=None):
        da = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{da}/>')

    def circle(self, cx, cy, r, stroke=C_BORDER, sw=1.2, fill=C_BG):
        self.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def polygon(self, pts, stroke=C_BORDER, sw=1.2, fill=C_BG):
        pstr = " ".join(f"{x},{y}" for x, y in pts)
        self.add(f'<polygon points="{pstr}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>')

    def text(self, x, y, txt, size=9, weight="normal", fill=C_TEXT, anchor="start", family="Arial, Helvetica, sans-serif"):
        self.add(
            f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{esc(txt)}</text>'
        )

    # --- DIN EN ISO 10628-2 Symbols ---
    def flow_arrow(self, x, y, direction="right", color=C_GAS_HD):
        if direction == "right":
            pts = [(x - 6, y - 4), (x + 5, y), (x - 6, y + 4)]
        elif direction == "left":
            pts = [(x + 6, y - 4), (x - 5, y), (x + 6, y + 4)]
        elif direction == "up":
            pts = [(x - 4, y + 6), (x, y - 5), (x + 4, y + 6)]
        else:
            pts = [(x - 4, y - 6), (x, y + 5), (x + 4, y - 6)]
        self.polygon(pts, stroke=color, sw=1.0, fill=color)

    def flange_pair(self, x, y, vertical=True, color=C_BORDER, size=9):
        if vertical:
            self.line(x - 2.5, y - size, x - 2.5, y + size, stroke=color, sw=1.5)
            self.line(x + 2.5, y - size, x + 2.5, y + size, stroke=color, sw=1.5)
        else:
            self.line(x - size, y - 2.5, x + size, y - 2.5, stroke=color, sw=1.5)
            self.line(x - size, y + 2.5, x + size, y + 2.5, stroke=color, sw=1.5)

    def ball_valve(self, x, y, tag, sub="", horiz=True, color=C_GAS_HD, gear=False, label_pos="top", scale=1.0):
        s = 12 * scale
        r = 5.0 * scale
        if horiz:
            self.polygon([(x - s, y - s * 0.65), (x - s, y + s * 0.65), (x, y)], stroke=color, sw=1.4, fill=C_BG)
            self.polygon([(x + s, y - s * 0.65), (x + s, y + s * 0.65), (x, y)], stroke=color, sw=1.4, fill=C_BG)
            self.circle(x, y, r, stroke=color, sw=1.4, fill=C_BG)
            # Stem & actuator
            self.line(x, y - r, x, y - r - 11 * scale, stroke=color, sw=1.2)
            if gear:
                self.rect(x - 6, y - r - 16 * scale, 12, 8, stroke=color, sw=1.1, fill=C_BG)
                self.text(x, y - r - 10 * scale, "M", size=6, weight="bold", anchor="middle", fill=color)
            else:
                self.line(x - 7 * scale, y - r - 11 * scale, x + 7 * scale, y - r - 11 * scale, stroke=color, sw=1.5)
        else:
            self.polygon([(x - s * 0.65, y - s), (x + s * 0.65, y - s), (x, y)], stroke=color, sw=1.4, fill=C_BG)
            self.polygon([(x - s * 0.65, y + s), (x + s * 0.65, y + s), (x, y)], stroke=color, sw=1.4, fill=C_BG)
            self.circle(x, y, r, stroke=color, sw=1.4, fill=C_BG)
            self.line(x + r, y, x + r + 10 * scale, y, stroke=color, sw=1.2)
            self.line(x + r + 10 * scale, y - 6 * scale, x + r + 10 * scale, y + 6 * scale, stroke=color, sw=1.4)

        if label_pos == "top":
            self.text(x, y - 28 * scale, tag, size=8.5, weight="bold", anchor="middle", fill=C_TEXT)
            if sub:
                self.text(x, y - 19 * scale, sub, size=6.8, anchor="middle", fill=C_SUB)
        elif label_pos == "bottom":
            self.text(x, y + 21 * scale, tag, size=8.5, weight="bold", anchor="middle", fill=C_TEXT)
            if sub:
                self.text(x, y + 30 * scale, sub, size=6.8, anchor="middle", fill=C_SUB)
        elif label_pos == "right":
            self.text(x + 19 * scale, y - 1, tag, size=8.0, weight="bold", anchor="start", fill=C_TEXT)
            if sub:
                self.text(x + 19 * scale, y + 8, sub, size=6.5, anchor="start", fill=C_SUB)
        elif label_pos == "left":
            self.text(x - 16 * scale, y - 1, tag, size=8.0, weight="bold", anchor="end", fill=C_TEXT)
            if sub:
                self.text(x - 16 * scale, y + 8, sub, size=6.5, anchor="end", fill=C_SUB)

    def kks_joint(self, x, y, tag, sub, color=C_GAS_HD):
        # Monoblock insulating joint symbol (ISO / DVGW)
        self.rect(x - 14, y - 10, 28, 20, stroke=color, sw=1.5, fill=C_FILL_EQ)
        self.line(x - 4, y - 10, x - 4, y + 10, stroke=color, sw=1.4)
        self.line(x + 4, y - 10, x + 4, y + 10, stroke=color, sw=1.4)
        self.rect(x - 4, y - 10, 8, 20, stroke=color, sw=1.0, fill="#FDE047")
        self.text(x, y - 15, tag, size=8.5, weight="bold", anchor="middle")
        self.text(x, y + 22, sub, size=6.8, anchor="middle", fill=C_SUB)

    def cartridge_filter(self, x, y, tag, sub):
        # DIN EN ISO 10628-2 Cartridge filter vessel
        w, h = 44, 62
        self.rect(x - w / 2, y - h / 2, w, h, stroke=C_GAS_HD, sw=1.7, fill=C_FILL_EQ, rx=10)
        # Filter cartridge dashed internal element
        self.line(x, y - h / 2 + 6, x, y + h / 2 - 6, stroke=C_GAS_HD, sw=1.5, dash="4,3")
        self.rect(x - 8, y - 16, 16, 32, stroke=C_GAS_HD, sw=1.0, fill="none", dash="3,2")
        # Quick opening cover line on top
        self.line(x - 16, y - h / 2, x + 16, y - h / 2, stroke=C_GAS_HD, sw=2.4)
        # Flanges
        self.flange_pair(x - w / 2 - 4, y, True, C_GAS_HD, 8)
        self.flange_pair(x + w / 2 + 4, y, True, C_GAS_HD, 8)
        # Label
        self.text(x, y + h / 2 + 12, tag, size=9.0, weight="bold", anchor="middle")
        self.text(x, y + h / 2 + 22, sub, size=7.0, anchor="middle", fill=C_SUB)

    def preheater(self, x, y, tag, sub):
        # DIN EN ISO 10628-2 Shell-and-tube heat exchanger (TEMA BEM)
        w, h = 112, 46
        self.rect(x - w / 2, y - h / 2, w, h, stroke=C_GAS_HD, sw=1.8, fill=C_FILL_EQ, rx=14)
        # Tubesheets
        self.line(x - w / 2 + 16, y - h / 2, x - w / 2 + 16, y + h / 2, stroke=C_GAS_HD, sw=1.5)
        self.line(x + w / 2 - 16, y - h / 2, x + w / 2 - 16, y + h / 2, stroke=C_GAS_HD, sw=1.5)
        # Internal gas tubes (horizontal lines)
        for dy in (-10, 0, 10):
            self.line(x - w / 2 + 16, y + dy, x + w / 2 - 16, y + dy, stroke=C_GAS_HD, sw=1.1)
        # Zigzag heat transfer symbol / baffle lines
        for dx in (-22, 0, 22):
            self.line(x + dx, y - h / 2 + 2, x + dx, y + 6, stroke=C_WW_VL, sw=0.9, dash="2,2")
        # Gas flanges
        self.flange_pair(x - w / 2 - 4, y, True, C_GAS_HD, 8)
        self.flange_pair(x + w / 2 + 4, y, True, C_GAS_HD, 8)
        # WW nozzles on bottom of shell (VL at x-28, RL at x+28)
        self.flange_pair(x - 28, y + h / 2 + 4, False, C_WW_VL, 6)
        self.flange_pair(x + 28, y + h / 2 + 4, False, C_WW_RL, 6)
        # Labels above
        self.text(x, y - h / 2 - 14, tag, size=9.2, weight="bold", anchor="middle")
        self.text(x, y - h / 2 - 4, sub, size=7.0, anchor="middle", fill=C_SUB)

    def sav_valve(self, x, y, tag, sub):
        # DIN EN ISO 10628-2 / DVGW G 491 Safety Shut-Off Valve (SAV)
        s = 13
        self.polygon([(x - s, y - 9), (x - s, y + 9), (x, y)], stroke=C_GAS_HD, sw=1.5, fill=C_BG)
        self.polygon([(x + s, y - 9), (x + s, y + 9), (x, y)], stroke=C_GAS_HD, sw=1.5, fill=C_BG)
        self.line(x, y, x, y - 22, stroke=C_GAS_HD, sw=1.4)
        # Spring-diaphragm trip actuator box
        self.rect(x - 11, y - 34, 22, 12, stroke=C_GAS_HD, sw=1.4, fill="#FEF3C7")
        self.text(x, y - 25.5, "SAV", size=7.0, weight="bold", anchor="middle", fill="#92400E")
        self.flange_pair(x - s - 3, y, True, C_GAS_HD, 7)
        self.flange_pair(x + s + 3, y, True, C_GAS_HD, 7)
        self.text(x, y + 21, tag, size=8.5, weight="bold", anchor="middle")
        self.text(x, y + 30, sub, size=6.8, anchor="middle", fill=C_SUB)

    def gas_regulator(self, x, y, tag, sub, role="GDR"):
        # DIN EN ISO 10628-2 / DIN EN 334 Self-operated Gas Pressure Regulator / Monitor
        s = 13
        self.polygon([(x - s, y - 9), (x - s, y + 9), (x, y)], stroke=C_GAS_HD, sw=1.5, fill=C_BG)
        self.polygon([(x + s, y - 9), (x + s, y + 9), (x, y)], stroke=C_GAS_HD, sw=1.5, fill=C_BG)
        self.line(x, y, x, y - 20, stroke=C_GAS_HD, sw=1.4)
        # Diaphragm dome
        self.path(f"M {x - 13} {y - 20} A 13 11 0 0 1 {x + 13} {y - 20} Z", stroke=C_GAS_HD, sw=1.4, fill="#E0F2FE")
        self.text(x, y - 22.5, role, size=6.2, weight="bold", anchor="middle", fill=C_GAS_HD)
        self.flange_pair(x - s - 3, y, True, C_GAS_HD, 7)
        self.flange_pair(x + s + 3, y, True, C_GAS_HD, 7)
        self.text(x, y + 21, tag, size=8.5, weight="bold", anchor="middle")
        self.text(x, y + 30, sub, size=6.8, anchor="middle", fill=C_SUB)

    def relief_valve(self, x, y, tag, sub, color=C_GAS_MD, label_side="left"):
        # Angle safety relief valve (SBV / PSV) inlet bottom, outlet right/up
        self.polygon([(x - 7, y + 11), (x + 7, y + 11), (x, y)], stroke=color, sw=1.4, fill=C_BG)
        self.polygon([(x + 11, y - 7), (x + 11, y + 7), (x, y)], stroke=color, sw=1.4, fill=C_BG)
        # Spring symbol on top
        self.polyline([(x, y), (x, y - 5), (x - 4, y - 8), (x + 4, y - 11), (x - 4, y - 14), (x, y - 17), (x, y - 20)], stroke=color, sw=1.2)
        if label_side == "right":
            self.text(x + 15, y - 4, tag, size=8.0, weight="bold", anchor="start")
            self.text(x + 15, y + 6, sub, size=6.5, anchor="start", fill=C_SUB)
        else:
            self.text(x - 10, y - 4, tag, size=8.0, weight="bold", anchor="end")
            self.text(x - 10, y + 6, sub, size=6.5, anchor="end", fill=C_SUB)

    def wsav_valve(self, x, y, tag, sub, color=C_WW_VL):
        # Wafer Water Safety Shut-Off Valve (W-SAV HON 790) between flanges
        s = 12
        self.flange_pair(x - s - 2, y, True, color, 9)
        self.flange_pair(x + s + 2, y, True, color, 9)
        self.polygon([(x - s, y - 8), (x - s, y + 8), (x, y)], stroke=color, sw=1.5, fill=C_BG)
        self.polygon([(x + s, y - 8), (x + s, y + 8), (x, y)], stroke=color, sw=1.5, fill=C_BG)
        self.line(x, y, x, y - 18, stroke=color, sw=1.4)
        self.rect(x - 15, y - 30, 30, 12, stroke=color, sw=1.5, fill="#FEE2E2")
        self.text(x, y - 21.5, "W-SAV", size=6.8, weight="bold", anchor="middle", fill="#991B1B")
        self.text(x, y + 19, tag, size=8.2, weight="bold", anchor="middle")
        self.text(x, y + 28, sub, size=6.5, anchor="middle", fill=C_SUB)

    def control_valve(self, x, y, tag, sub, horiz=True, color=C_WW_RL, label_pos="right"):
        # Pneumatic diaphragm control valve (SAMSON 3241-7, Fail-Open)
        s = 11
        if horiz:
            self.polygon([(x - s, y - 7), (x - s, y + 7), (x, y)], stroke=color, sw=1.4, fill=C_BG)
            self.polygon([(x + s, y - 7), (x + s, y + 7), (x, y)], stroke=color, sw=1.4, fill=C_BG)
            self.line(x, y, x, y - 17, stroke=color, sw=1.3)
            self.path(f"M {x - 11} {y - 17} A 11 9 0 0 1 {x + 11} {y - 17} Z", stroke=color, sw=1.3, fill="#DBEAFE")
            self.text(x, y - 19, "FO", size=6.0, weight="bold", anchor="middle", fill=color)
        else:
            self.polygon([(x - 7, y - s), (x + 7, y - s), (x, y)], stroke=color, sw=1.4, fill=C_BG)
            self.polygon([(x - 7, y + s), (x + 7, y + s), (x, y)], stroke=color, sw=1.4, fill=C_BG)
            self.line(x, y, x + 17, y, stroke=color, sw=1.3)
            self.path(f"M {x + 17} {y - 11} A 9 11 0 0 1 {x + 17} {y + 11} Z", stroke=color, sw=1.3, fill="#DBEAFE")
            self.text(x + 21, y + 2, "FO", size=5.5, weight="bold", anchor="middle", fill=color)

        if label_pos == "bottom":
            self.text(x, y + 18, tag, size=8.0, weight="bold", anchor="middle")
            self.text(x, y + 27, sub, size=6.5, anchor="middle", fill=C_SUB)
        elif label_pos == "right":
            self.text(x + 30, y - 2, tag, size=8.0, weight="bold", anchor="start")
            self.text(x + 30, y + 7, sub, size=6.5, anchor="start", fill=C_SUB)

    def instrument(self, x, y, tag, tap_x=None, tap_y=None, remote=True, sub="", sub_pos="top"):
        # DIN EN ISO 10628-2 / IEC 62424 Instrument circle (field vs control room line)
        if tap_x is not None and tap_y is not None:
            self.line(tap_x, tap_y, x, y, stroke=C_SIG, sw=1.0)
        r = 14
        self.circle(x, y, r, stroke=C_SIG, sw=1.2, fill=C_BG)
        if remote:
            self.line(x - r, y, x + r, y, stroke=C_SIG, sw=0.9)
        parts = tag.split("-", 1)
        code = parts[0]
        num = parts[1] if len(parts) > 1 else ""
        self.text(x, y - 2.5, code, size=7.2, weight="bold", anchor="middle")
        self.text(x, y + 8.5, num, size=6.8, anchor="middle")
        if sub:
            if sub_pos == "bottom":
                self.text(x, y + r + 9, sub, size=6.2, anchor="middle", fill=C_SUB)
            elif sub_pos == "right":
                self.text(x + r + 3, y + 3, sub, size=6.2, anchor="start", fill=C_SUB)
            else:
                self.text(x, y - r - 3, sub, size=6.2, anchor="middle", fill=C_SUB)

    def reducer(self, x, y, l=22, h1=10, h2=6, color=C_GAS_HD):
        self.polygon(
            [(x - l / 2, y - h1), (x + l / 2, y - h2), (x + l / 2, y + h2), (x - l / 2, y + h1)],
            stroke=color, sw=1.4, fill=C_BG,
        )

    def render(self) -> str:
        defs = """<defs>
  <marker id="arr_sig" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto">
    <path d="M 0 1 L 7 4 L 0 7 z" fill="#374151"/>
  </marker>
  <marker id="arr_vent" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto">
    <path d="M 0 1 L 7 4 L 0 7 z" fill="#6B7280"/>
  </marker>
</defs>"""
        body = "\n".join(self.els)
        return (
            f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
            f'viewBox="0 0 {self.w} {self.h}">\n'
            f'{defs}\n'
            f'<rect x="0" y="0" width="{self.w}" height="{self.h}" fill="{C_BG}"/>\n'
            f'{body}\n'
            f'</svg>\n'
        )


def draw_frame_iso5457(svg: SVGBuilder):
    # Outer trim border & inner drawing frame (DIN EN ISO 5457 A2 Landscape)
    svg.rect(14, 14, W - 28, H - 28, stroke=C_BORDER, sw=0.8)
    svg.rect(50, 28, W - 78, H - 56, stroke=C_BORDER, sw=1.8)
    # Zone markings 1..12 top/bottom, A..H left/right
    cols = 12
    dx = (W - 78) / cols
    for i in range(cols):
        cx = 50 + (i + 0.5) * dx
        svg.text(cx, 24, str(i + 1), size=7.5, anchor="middle", fill=C_SUB)
        svg.text(cx, H - 18, str(i + 1), size=7.5, anchor="middle", fill=C_SUB)
        if i > 0:
            x = 50 + i * dx
            svg.line(x, 14, x, 28, stroke=C_BORDER, sw=0.7)
            svg.line(x, H - 28, x, H - 14, stroke=C_BORDER, sw=0.7)
    rows = 8
    dy = (H - 56) / rows
    for j, ch in enumerate("ABCDEFGH"):
        cy = 28 + (j + 0.5) * dy + 3
        svg.text(32, cy, ch, size=7.5, anchor="middle", fill=C_SUB)
        svg.text(W - 21, cy, ch, size=7.5, anchor="middle", fill=C_SUB)
        if j > 0:
            y = 28 + j * dy
            svg.line(14, y, 50, y, stroke=C_BORDER, sw=0.7)
            svg.line(W - 28, y, W - 14, y, stroke=C_BORDER, sw=0.7)

    # Top title banner inside drawing area
    svg.text(
        850, 50,
        "R&I-FLIESSBILD (P&ID) – GASDRUCKREGELANLAGE (GDRA) 2×100 % IN SKIDBAUWEISE – STANDORT RINCHNACH",
        size=13.5, weight="bold", anchor="middle", fill=C_TEXT,
    )
    svg.text(
        850, 63,
        "Erdgas H (DVGW G 260): 40–60 bar(ü) → 30 bar(ü) | 5–15 kg/s | T2 ≥ 5 °C | Warmwasser-Vorwärmung 90/70 °C (44 % MPG) mit W-SAV (DVGW G 499)",
        size=8.5, anchor="middle", fill=C_SUB,
    )


def draw_train(svg: SVGBuilder, y: int, suffix: str, vent_y: int, role_label: str):
    # Train header label positioned cleanly above the vent line (no overlap with PDT or HV-103!)
    svg.text(305, vent_y - 16, f"SCHIENE {suffix} ({role_label}) – 100 % KAPAZITÄT (15 kg/s)", size=9.0, weight="bold", fill=C_GAS_HD)
    svg.text(575, y - 9, f"L-101{suffix}-DN200-PN100", size=6.8, weight="bold", anchor="middle", fill=C_GAS_HD)
    svg.text(1380, y - 24, f"L-102{suffix}-DN250-PN40", size=6.8, weight="bold", anchor="middle", fill=C_GAS_MD)

    # Main HD pipe from header (x=295) to Reducer (x=915)
    svg.line(295, y, 915, y, stroke=C_GAS_HD, sw=3.0)
    # DN 100 regulator spool (x=915..1135)
    svg.line(915, y, 1135, y, stroke=C_GAS_HD, sw=2.4)
    # Main MD pipe from Expander (x=1135) to outlet header (x=1435)
    svg.line(1135, y, 1435, y, stroke=C_GAS_MD, sw=3.2)

    # Flow arrows
    svg.flow_arrow(320, y, "right", C_GAS_HD)
    svg.flow_arrow(580, y, "right", C_GAS_HD)
    svg.flow_arrow(780, y, "right", C_GAS_HD)
    svg.flow_arrow(1170, y, "right", C_GAS_MD)
    svg.flow_arrow(1414, y, "right", C_GAS_MD)

    # Vent header above train (L-103A/B-DN50-PN40)
    svg.line(420, vent_y, 1345, vent_y, stroke=C_VENT, sw=1.6)
    svg.line(1345, vent_y, 1345, vent_y - 22, stroke=C_VENT, sw=1.6, marker_end="arr_vent")
    svg.text(1338, vent_y - 12, "ÜBER DACH / ATM (EX ZONE 1)", size=6.8, weight="bold", anchor="end", fill=C_VENT)
    svg.text(850, vent_y - 5, f"L-103{suffix}-DN50-PN40 (Abblase- & Entspannungsleitung Schiene {suffix})", size=7.1, fill=C_VENT, anchor="middle")

    # 1. Inlet isolation ball valve HV-101A/B
    svg.ball_valve(360, y, f"HV-101{suffix}", "DN200 PN100", horiz=True, color=C_GAS_HD, gear=True, label_pos="bottom")

    # 2. HD Vent/Purge branch HV-103A/B (label on left to clear PDT-101)
    svg.line(420, y, 420, vent_y, stroke=C_VENT, sw=1.3)
    svg.ball_valve(420, y - 55, f"HV-103{suffix}", "DN25 PN100", horiz=False, color=C_VENT, label_pos="left", scale=0.72)

    # 3. Cartridge Filter F-101A/B + PDT-101A/B + Drain HV-104A/B
    svg.cartridge_filter(500, y, f"F-101{suffix}", "HFA-200 | 5 µm | PN100")
    svg.polyline([(468, y), (468, y - 58), (486, y - 58)], stroke=C_SIG, sw=1.0)
    svg.polyline([(532, y), (532, y - 58), (514, y - 58)], stroke=C_SIG, sw=1.0)
    svg.instrument(500, y - 58, f"PDT-101{suffix}", remote=True, sub="Δp≤1,0 bar")
    svg.line(500, y + 31, 500, y + 84, stroke=C_VENT, sw=1.3)
    svg.ball_valve(500, y + 66, f"HV-104{suffix}", "DN25 Ablass", horiz=False, color=C_VENT, label_pos="right", scale=0.7)
    svg.text(500, y + 94, "Kondensat (geschlossen)", size=6.5, anchor="middle", fill=C_SUB)

    # 4. Gas Preheater E-101A/B + TT-101A/B
    svg.preheater(675, y, f"E-101{suffix}", "Funke TPL-G499 | 900 kW | 20,1 m²")
    svg.instrument(770, y - 54, f"TT-101{suffix}", tap_x=770, tap_y=y, remote=True, sub="T1b≈19,5°C")

    # 5. SAV XV-101A/B (HON 711 DN 200)
    svg.sav_valve(840, y, f"XV-101{suffix}", "HON 711 | pso=36,5 bar")

    # 6. Concentric Reducer DN 200 -> DN 100
    svg.reducer(915, y, l=24, h1=10, h2=6, color=C_GAS_HD)
    svg.text(915, y + 20, "200×100", size=6.5, anchor="middle", fill=C_SUB)

    # 7. Monitor Regulator PCV-102A/B (HON 512 DN 100)
    svg.gas_regulator(975, y, f"PCV-102{suffix}", "HON 512 | 32,5 bar", role="MON")

    # 8. Active Regulator PCV-101A/B (HON 512 DN 100)
    svg.gas_regulator(1070, y, f"PCV-101{suffix}", "HON 512 | 30,0 bar", role="GDR")

    # 9. Concentric Expander DN 100 -> DN 250 + Rating Spec Break PN 100 | PN 40
    svg.reducer(1135, y, l=24, h1=6, h2=11, color=C_GAS_MD)
    svg.text(1135, y + 21, "100×250", size=6.5, anchor="middle", fill=C_SUB)
    svg.line(1120, y - 16, 1120, y + 16, stroke=C_BL, sw=1.3, dash="3,2")
    svg.text(1120, y - 19, "PN100|PN40", size=6.2, weight="bold", anchor="middle", fill=C_BL)

    # Impulse sensing lines (dashed)
    svg.polyline([(1185, y), (1185, y - 82), (840, y - 82), (840, y - 34)], stroke=C_SIG, sw=0.95, dash="4,3", marker_end="arr_sig")
    svg.polyline([(1200, y), (1200, y - 70), (975, y - 70), (975, y - 31)], stroke=C_SIG, sw=0.95, dash="4,3", marker_end="arr_sig")
    svg.polyline([(1215, y), (1215, y - 58), (1070, y - 58), (1070, y - 31)], stroke=C_SIG, sw=0.95, dash="4,3", marker_end="arr_sig")

    # 10. Downstream Temperature Control TIC-101A/B (sub text below bubble!)
    svg.instrument(1172, y + 48, f"TIC-101{suffix}", tap_x=1172, tap_y=y, remote=True, sub="T2≥5°C", sub_pos="bottom")

    # 11. Leckgas-SBV PSV-101A/B (LESER 441 DN 25/40, 34.0 bar)
    svg.line(1255, y, 1255, y - 34, stroke=C_GAS_MD, sw=1.5)
    svg.relief_valve(1255, y - 45, f"PSV-101{suffix}", "34,0 bar", color=C_GAS_MD)
    svg.polyline([(1266, y - 45), (1285, y - 45), (1285, vent_y)], stroke=C_VENT, sw=1.4)

    # 12. ND Vent/Purge HV-105A/B + Local Gauge PI-101A/B
    svg.line(1322, y, 1322, vent_y, stroke=C_VENT, sw=1.3)
    svg.ball_valve(1322, y - 55, f"HV-105{suffix}", "DN25 PN40", horiz=False, color=C_VENT, label_pos="right", scale=0.72)
    svg.instrument(1292, y + 48, f"PI-101{suffix}", tap_x=1292, tap_y=y, remote=False)

    # 13. Outlet isolation ball valve HV-102A/B
    svg.ball_valve(1380, y, f"HV-102{suffix}", "DN250 PN40", horiz=True, color=C_GAS_MD, gear=True, label_pos="bottom")


def draw_pid():
    svg = SVGBuilder(W, H)
    draw_frame_iso5457(svg)

    # --- Skid Boundary & Module Split ---
    svg.rect(225, 72, 1235, 816, stroke=C_SKID, sw=1.8, fill="none", dash="10,5")
    svg.text(235, 86, "SKID-GRENZE (WERKSSEITIG VORGEFERTIGT: MODUL SK-01A + MODUL SK-01B | CL 800 mm ÜBER OKF)", size=8.5, weight="bold", fill=C_SKID)
    # Horizontal split seam between Skid Module A and Skid Module B
    svg.line(225, 444, 1460, 444, stroke=C_SKID, sw=1.1, dash="6,6")
    svg.text(850, 440, "MODUL-TRENNFUGE Y = 0 (SK-01A: 11,5×2,4 m | SK-01B: 11,5×2,4 m – LKW-STANDARDTRANSPORT ≤ 2,55 m)", size=7.5, weight="bold", anchor="middle", fill=C_SKID)

    # --- Gas Inlet Underground Tie-In & Manifold (Left) ---
    svg.line(68, 444, 295, 444, stroke=C_GAS_HD, sw=3.2)
    svg.flow_arrow(85, 444, "right", C_GAS_HD)
    svg.text(68, 376, "ERDGAS H EINGANG", size=8.5, weight="bold", fill=C_GAS_HD)
    svg.text(68, 388, "40–60 bar(ü) | 0–15 °C", size=7.2, fill=C_SUB)
    svg.text(68, 399, "5–15 kg/s | Z=-1,0 m", size=7.2, fill=C_SUB)
    svg.text(135, 488, "L-100-DN200-PN100", size=7.2, weight="bold", anchor="middle", fill=C_GAS_HD)

    # Ground transition (Erduebergang) left
    svg.line(156, 418, 156, 472, stroke="#92400E", sw=1.6, dash="4,2")
    svg.text(156, 502, "ERDÜBERGANG", size=6.5, weight="bold", anchor="middle", fill="#92400E")
    svg.kks_joint(115, 444, "IJ-101", "KKS DN200", C_GAS_HD)
    svg.ball_valve(192, 444, "HV-100", "DN200 PN100", horiz=True, color=C_GAS_HD, gear=True, label_pos="bottom")

    # Inlet header instrumentation
    svg.instrument(248, 388, "PI-100", tap_x=248, tap_y=444, remote=False)
    svg.instrument(276, 352, "PT-100", tap_x=276, tap_y=444, remote=True)
    svg.instrument(262, 504, "TT-100", tap_x=262, tap_y=444, remote=True)

    # Inlet vertical manifold connecting Train A (y=240) and Train B (y=600)
    svg.line(295, 240, 295, 600, stroke=C_GAS_HD, sw=3.2)

    # --- Train A (y=240) & Train B (y=600) ---
    draw_train(svg, y=240, suffix="A", vent_y=120, role_label="BETRIEBSSCHIENE")
    draw_train(svg, y=600, suffix="B", vent_y=480, role_label="RESERVESCHIENE")

    # --- Gas Outlet Manifold & Underground Tie-In (Right) ---
    svg.line(1435, 240, 1435, 600, stroke=C_GAS_MD, sw=3.2)
    svg.line(1435, 444, 1642, 444, stroke=C_GAS_MD, sw=3.2)
    svg.flow_arrow(1635, 444, "right", C_GAS_MD)
    svg.text(1642, 376, "ERDGAS H AUSGANG", size=8.5, weight="bold", anchor="end", fill=C_GAS_MD)
    svg.text(1642, 388, "30,0 bar(ü) | T2 ≥ 5 °C", size=7.2, anchor="end", fill=C_SUB)
    svg.text(1642, 399, "MOPd=40 bar | Z=-1,0 m", size=7.2, anchor="end", fill=C_SUB)
    svg.text(1545, 488, "L-199-DN250-PN40", size=7.2, weight="bold", anchor="middle", fill=C_GAS_MD)

    # Outlet header instrumentation
    svg.instrument(1476, 388, "PI-199", tap_x=1476, tap_y=444, remote=False)
    svg.instrument(1454, 350, "PT-199", tap_x=1454, tap_y=444, remote=True)
    svg.instrument(1465, 504, "TT-199", tap_x=1465, tap_y=444, remote=True)

    svg.ball_valve(1522, 444, "HV-199", "DN250 PN40", horiz=True, color=C_GAS_MD, gear=True, label_pos="bottom")
    svg.line(1560, 418, 1560, 472, stroke="#92400E", sw=1.6, dash="4,2")
    svg.text(1560, 502, "ERDÜBERGANG", size=6.5, weight="bold", anchor="middle", fill="#92400E")
    svg.kks_joint(1598, 444, "IJ-102", "KKS DN250", C_GAS_MD)

    # --- Warm Water System (90/70 C, 44% MPG) + W-SAV + Battery Limit (Lower Band y=740..885) ---
    y_vl = 768
    y_rl = 852

    # Battery Limit Vertical Line on right edge of Skid (x=1460)
    svg.line(1460, 725, 1460, 890, stroke=C_BL, sw=2.4, dash="6,3")
    svg.text(1466, 736, "LIEFERGRENZE WARMWASSER (BATTERY LIMIT)", size=7.8, weight="bold", fill=C_BL)
    svg.text(1466, 747, "Gegenflansche nach W-SAV (DVGW G 499)", size=6.8, fill=C_BL)

    # External Warm Water stub lines outside Battery Limit (x=1460..1635)
    svg.line(1460, y_vl, 1635, y_vl, stroke=C_WW_VL, sw=2.4, dash="6,3")
    svg.flow_arrow(1535, y_vl, "left", C_WW_VL)
    svg.text(1635, y_vl - 7, "WW VORLAUF 90 °C (bauseits)", size=7.6, weight="bold", anchor="end", fill=C_WW_VL)
    svg.text(1635, y_vl + 11, "44 % MPG | 42,5 m³/h | 900 kW", size=6.8, anchor="end", fill=C_SUB)

    svg.line(1460, y_rl, 1635, y_rl, stroke=C_WW_RL, sw=2.4, dash="6,3")
    svg.flow_arrow(1535, y_rl, "right", C_WW_RL)
    svg.text(1635, y_rl - 7, "WW RÜCKLAUF 70 °C (bauseits)", size=7.6, weight="bold", anchor="end", fill=C_WW_RL)
    svg.text(1635, y_rl + 11, "ΔT = 20 K | Δp_Skid ≈ 0,66 bar", size=6.8, anchor="end", fill=C_SUB)

    # Counter-flanges BL-WW-VL & BL-WW-RL at x=1460 (labels cleanly to the right of Battery Limit!)
    svg.flange_pair(1460, y_vl, True, C_BL, 10)
    svg.text(1467, y_vl + 18, "BL-WW-VL", size=7.4, weight="bold", anchor="start", fill=C_BL)
    svg.flange_pair(1460, y_rl, True, C_BL, 10)
    svg.text(1467, y_rl + 20, "BL-WW-RL", size=7.4, weight="bold", anchor="start", fill=C_BL)

    # Main WW Headers inside Skid
    svg.line(608, y_vl, 1460, y_vl, stroke=C_WW_VL, sw=2.5)
    svg.line(570, y_rl, 1460, y_rl, stroke=C_WW_RL, sw=2.5)
    svg.text(850, y_vl - 7, "L-201-DN100-PN40 (Warmwasser Vorlauf 90 °C, 44 % MPG)", size=7.3, weight="bold", anchor="middle", fill=C_WW_VL)
    svg.text(850, y_rl + 13, "L-202-DN100-PN40 (Warmwasser Rücklauf 70 °C, 44 % MPG)", size=7.3, weight="bold", anchor="middle", fill=C_WW_RL)
    svg.flow_arrow(1100, y_vl, "left", C_WW_VL)
    svg.flow_arrow(1100, y_rl, "right", C_WW_RL)

    # W-SAV-201 (VL) & W-SAV-202 (RL) immediately upstream of Battery Limit
    svg.wsav_valve(1392, y_vl, "W-SAV-201", "HON 790 | 6 bar", C_WW_VL)
    svg.wsav_valve(1392, y_rl, "W-SAV-202", "HON 790 | 6 bar", C_WW_RL)

    # Pressure monitoring & gauges for W-SAV (PT-201/202 SIL2, PI-201/202)
    svg.instrument(1325, y_vl - 36, "PT-201", tap_x=1325, tap_y=y_vl, remote=True, sub="SIL2")
    svg.instrument(1278, y_vl - 36, "PI-201", tap_x=1278, tap_y=y_vl, remote=False)
    svg.instrument(1325, y_rl - 36, "PT-202", tap_x=1325, tap_y=y_rl, remote=True, sub="SIL2", sub_pos="right")
    svg.instrument(1278, y_rl - 36, "PI-202", tap_x=1278, tap_y=y_rl, remote=False)

    # Main WW Isolation Valves HV-201 / HV-202 + Temp Transmitters TT-201 / TT-202
    svg.ball_valve(1212, y_vl, "HV-201", "DN100 PN40", horiz=True, color=C_WW_VL, label_pos="top", scale=0.80)
    svg.ball_valve(1212, y_rl, "HV-202", "DN100 PN40", horiz=True, color=C_WW_RL, label_pos="bottom", scale=0.80)
    svg.instrument(1148, y_vl - 36, "TT-201", tap_x=1148, tap_y=y_vl, remote=True, sub="90°C")
    svg.instrument(1148, y_rl - 36, "TT-202", tap_x=1148, tap_y=y_rl, remote=True, sub="70°C", sub_pos="right")

    # DVGW G 499 Degasser D-201 + Automatic Vent AV-201 + Safety Valve PSV-201 on RL line
    dx_d = 1020
    svg.rect(dx_d - 28, y_rl - 46, 56, 34, stroke=C_WW_RL, sw=1.6, fill=C_FILL_EQ, rx=8)
    svg.line(dx_d, y_rl, dx_d, y_rl - 12, stroke=C_WW_RL, sw=1.8)
    svg.text(dx_d, y_rl - 27, "D-201", size=8.0, weight="bold", anchor="middle", fill=C_TEXT)
    svg.text(dx_d, y_rl - 17, "Entgaser", size=6.2, anchor="middle", fill=C_SUB)
    # AV-201 Mankenberg EB 1.12 above left of D-201
    svg.line(dx_d - 16, y_rl - 46, dx_d - 16, y_rl - 118, stroke=C_VENT, sw=1.4)
    svg.rect(dx_d - 32, y_rl - 134, 32, 16, stroke=C_VENT, sw=1.3, fill=C_BG, rx=3)
    svg.text(dx_d - 16, y_rl - 123.5, "AV-201", size=6.4, weight="bold", anchor="middle")
    # PSV-201 LESER 441 (10 bar) above right of D-201 (label on right, clear of AV-201!)
    svg.line(dx_d + 16, y_rl - 46, dx_d + 16, y_rl - 108, stroke=C_WW_RL, sw=1.4)
    svg.relief_valve(dx_d + 16, y_rl - 119, "PSV-201", "10 bar", color=C_WW_RL, label_side="right")
    # Vent pipe L-203-DN50-PN40 from AV-201 & PSV-201 to safe atmosphere
    svg.polyline([(dx_d - 16, y_rl - 134), (dx_d - 16, y_rl - 152), (dx_d + 72, y_rl - 152), (dx_d + 72, y_rl - 172)], stroke=C_VENT, sw=1.5, marker_end="arr_vent")
    svg.polyline([(dx_d + 27, y_rl - 119), (dx_d + 46, y_rl - 119), (dx_d + 46, y_rl - 152)], stroke=C_VENT, sw=1.4)
    svg.text(dx_d + 78, y_rl - 161, "L-203-DN50-PN40 → ATM (G 499)", size=6.8, weight="bold", fill=C_VENT)

    # --- Warm Water Connections to E-101B (y=600, shell bottom y=623) ---
    svg.line(647, y_vl, 647, 627, stroke=C_WW_VL, sw=2.2)
    svg.flow_arrow(647, 738, "up", C_WW_VL)
    svg.ball_valve(647, 698, "HV-203B", "DN100", horiz=False, color=C_WW_VL, label_pos="left", scale=0.78)
    svg.polyline([(703, 627), (703, 718), (845, 718), (845, y_rl)], stroke=C_WW_RL, sw=2.2)
    svg.flow_arrow(703, 665, "down", C_WW_RL)
    svg.ball_valve(703, 686, "HV-204B", "DN100", horiz=False, color=C_WW_RL, label_pos="right", scale=0.78)
    svg.control_valve(795, 718, "TCV-201B", "SAMSON 3241-7", horiz=True, color=C_WW_RL, label_pos="bottom")
    svg.polyline([(1172, 662), (1172, 688), (795, 688), (795, 701)], stroke=C_SIG, sw=1.0, dash="3,3", marker_end="arr_sig")

    # --- Warm Water Connections to E-101A (y=240, shell bottom y=263) ---
    svg.polyline([(608, y_vl), (608, 355), (647, 355), (647, 267)], stroke=C_WW_VL, sw=2.2)
    svg.flow_arrow(608, 405, "up", C_WW_VL)
    svg.ball_valve(647, 318, "HV-203A", "DN100", horiz=False, color=C_WW_VL, label_pos="left", scale=0.78)
    svg.polyline([(703, 267), (703, 382), (822, 382), (822, 426), (570, 426), (570, y_rl)], stroke=C_WW_RL, sw=2.2)
    svg.flow_arrow(570, 520, "down", C_WW_RL)
    svg.ball_valve(703, 318, "HV-204A", "DN100", horiz=False, color=C_WW_RL, label_pos="right", scale=0.78)
    svg.control_valve(762, 382, "TCV-201A", "SAMSON 3241-7", horiz=True, color=C_WW_RL, label_pos="bottom")
    svg.polyline([(1172, 302), (1172, 342), (762, 342), (762, 365)], stroke=C_SIG, sw=1.0, dash="3,3", marker_end="arr_sig")

    # --- Bottom Information Panels (y=900..1152) ---
    # Panel 1: Legende (DIN EN ISO 10628-2)
    svg.rect(60, 902, 490, 248, stroke=C_BORDER, sw=1.2, fill="#FAFAFA")
    svg.rect(60, 902, 490, 22, stroke=C_BORDER, sw=1.2, fill="#E2E8F0")
    svg.text(305, 917, "LEGENDE & SYMBOLE (DIN EN ISO 10628-2)", size=9.0, weight="bold", anchor="middle")

    # Mini symbols in legend
    svg.ball_valve(95, 948, "", "", horiz=True, color=C_GAS_HD, gear=True, scale=0.68)
    svg.text(122, 951, "Kugelhahn (Volldurchgang, Schneckengetriebe)", size=7.5)
    svg.sav_valve(95, 995, "", "")
    svg.text(122, 990, "SAV – Sicherheitsabsperrventil (HON 711)", size=7.5)
    svg.gas_regulator(95, 1044, "", "", role="GDR")
    svg.text(122, 1039, "Gas-Druckregelgerät / Monitor (HON 512)", size=7.5)
    svg.wsav_valve(95, 1094, "", "", color=C_WW_VL)
    svg.text(122, 1090, "W-SAV – Wasser-SAV (HON 790, DVGW G 499)", size=7.5)
    svg.control_valve(95, 1134, "", "", horiz=True, color=C_WW_RL, label_pos="none")
    svg.text(122, 1137, "Temperaturregelventil pneum. Fail-Open (SAMSON)", size=7.5)

    # Right column of legend: Line types & instruments
    lx = 335
    svg.line(lx, 945, lx + 35, 945, stroke=C_GAS_HD, sw=3.0)
    svg.text(lx + 42, 948, "Erdgas H HD (40–60 bar, PN 100)", size=7.5)
    svg.line(lx, 965, lx + 35, 965, stroke=C_GAS_MD, sw=3.0)
    svg.text(lx + 42, 968, "Erdgas H MD (30 bar, PN 40)", size=7.5)
    svg.line(lx, 985, lx + 35, 985, stroke=C_WW_VL, sw=2.5)
    svg.text(lx + 42, 988, "Warmwasser Vorlauf 90 °C (44% MPG)", size=7.5)
    svg.line(lx, 1005, lx + 35, 1005, stroke=C_WW_RL, sw=2.5)
    svg.text(lx + 42, 1008, "Warmwasser Rücklauf 70 °C (44% MPG)", size=7.5)
    svg.line(lx, 1025, lx + 35, 1025, stroke=C_VENT, sw=1.8)
    svg.text(lx + 42, 1028, "Entspannungs- / Abblase- / Entgasungsleitung", size=7.5)
    svg.line(lx, 1045, lx + 35, 1045, stroke=C_SIG, sw=1.1, dash="4,3")
    svg.text(lx + 42, 1048, "Impuls- / Steuer- / MSR-Signalleitung", size=7.5)
    svg.line(lx, 1065, lx + 35, 1065, stroke=C_SKID, sw=1.8, dash="8,4")
    svg.text(lx + 42, 1068, "Skid-Grenze / Modul-Trennfuge", size=7.5)
    svg.line(lx, 1085, lx + 35, 1085, stroke=C_BL, sw=2.2, dash="5,3")
    svg.text(lx + 42, 1088, "Liefergrenze (Battery Limit Gegenflansch)", size=7.5)
    svg.instrument(lx + 17, 1118, "PT-100", remote=True)
    svg.text(lx + 42, 1115, "Feldgerät mit Fernübertragung (4–20 mA, Ex ia)", size=7.5)
    svg.text(lx + 42, 1127, "ohne Querstrich = Vor-Ort-Anzeige (Manometer)", size=7.0, fill=C_SUB)

    # Panel 2: Prozessdaten & Druckstaffelung
    svg.rect(562, 902, 385, 248, stroke=C_BORDER, sw=1.2, fill="#FAFAFA")
    svg.rect(562, 902, 385, 22, stroke=C_BORDER, sw=1.2, fill="#E2E8F0")
    svg.text(754, 917, "PROZESSDATEN & DRUCKSTAFFELUNG (DVGW G 491 / G 499)", size=8.8, weight="bold", anchor="middle")
    lines_p2 = [
        ("Medium Gasseite:", "Erdgas H (DVGW G 260), Hs=11,51 kWh/Nm³, d=0,61"),
        ("Fall A (Max. Heizl.):", "60→30 bar(ü) | 0 °C | 15 kg/s | Q_net=791,3 kW (Des. 900 kW)"),
        ("Fall B (Max. Vol.):", "40→30 bar(ü) | 15 °C | 15 kg/s | v_max=14,26 m/s (≤20 m/s)"),
        ("Fall C (Teillast):", "60→30 bar(ü) | 15 °C | 5 kg/s | Reglerhub 11,5 % | Q=61,9 kW"),
        ("Fall N (Nominal):", "50→30 bar(ü) | 8 °C | 10 kg/s | T2=5,0 °C | Q=180,7 kW"),
        ("Wärmeträger (WW):", "44 % MPG/Wasser (-24,6 °C Frostschutz), 90/70 °C, 42,5 m³/h"),
        ("Auslegungsdruck HD:", "DPu=70 bar(ü), MOPu=63 bar(ü), PN 100 / Class 600, P355NL1"),
        ("Auslegungsdruck MD:", "DPd=MOPd=40 bar(ü), MIPd=44 bar(ü), PN 40, P355NL1"),
        ("Druckstaffelung G491:", "GDR 30,0 < MON 32,5 < SBV 34,0 < SAV 36,5 ≤ MOPd 40,0 bar"),
        ("W-SAV Absicherung:", "HON 790 DN100 (VL & RL, p_ausl=6,0 bar) + D-201/AV-201/PSV-201"),
        ("Schall (IEC 60534):", "81,7 dB(A) @ 1 m (Low-Noise HON 512 + 80 mm Isolierung)"),
    ]
    yy = 940
    for k, v in lines_p2:
        svg.text(570, yy, k, size=7.2, weight="bold", fill=C_TEXT)
        svg.text(682, yy, v, size=7.1, fill=C_SUB)
        yy += 18.5

    # Panel 3: Technische Hinweise, Standort, ATEX & Skid
    svg.rect(959, 902, 290, 248, stroke=C_BORDER, sw=1.2, fill="#FAFAFA")
    svg.rect(959, 902, 290, 22, stroke=C_BORDER, sw=1.2, fill="#E2E8F0")
    svg.text(1104, 917, "STANDORT, SKIDBAUWEISE & ATEX-HINWEISE", size=8.8, weight="bold", anchor="middle")
    notes = [
        "1. Standort: Rinchnach (565 m ü. NN, Bayerischer Wald),",
        "   Außenaufstellung -20/+35 °C, Schneezone 3 (2,81 kN/m²).",
        "2. Modulare 2-Skid-Bauweise (SK-01A / SK-01B, je 11,5×2,4 m),",
        "   Standard-LKW-transportfähig (≤2,55 m) ohne Sondertransp.",
        "3. Aufstellung auf flachem Betonfundament (12,5×5,8×0,4 m),",
        "   Rohrmittenhöhe (Centerline) exakt 800 mm über OKF.",
        "4. Redundanz 2×100 %: Schienen A & B einzeln absperr-,",
        "   entspann- und inertisierbar (HV-103/105A/B).",
        "5. KKS-Trennung am Erdübergang über Monoblock-Isolier-",
        "   stücke IJ-101 (DN200) & IJ-102 (DN250) mit Trennfunkenstr.",
        "6. ATEX 2014/34/EU (IIA/T1): Zone 1 um Ausblasemündungen",
        "   (r=1 m), Zone 2 um Flansche/Armaturen; Feldgeräte Ex ia.",
        "7. Liefergrenze WW: Gegenflansche BL-WW-VL & BL-WW-RL",
        "   (DN100 PN40) unmittelbar nach W-SAV-201 / W-SAV-202.",
    ]
    yy = 940
    for ln in notes:
        svg.text(967, yy, ln, size=7.1, fill=C_TEXT)
        yy += 14.8

    # Panel 4: DIN EN ISO 7200 Schriftfeld (Title Block)
    tx, ty, tw, th = 1261, 902, 391, 248
    svg.rect(tx, ty, tw, th, stroke=C_BORDER, sw=1.8, fill=C_BG)
    svg.line(tx, ty + 48, tx + tw, ty + 48, stroke=C_BORDER, sw=1.2)
    svg.line(tx, ty + 112, tx + tw, ty + 112, stroke=C_BORDER, sw=1.2)
    svg.line(tx, ty + 160, tx + tw, ty + 160, stroke=C_BORDER, sw=1.2)
    svg.line(tx, ty + 204, tx + tw, ty + 204, stroke=C_BORDER, sw=1.2)
    svg.line(tx + 195, ty + 160, tx + 195, ty + th, stroke=C_BORDER, sw=1.0)
    svg.line(tx + 295, ty + 160, tx + 295, ty + th, stroke=C_BORDER, sw=1.0)

    # Company header
    svg.text(tx + 10, ty + 18, "Eigentümer / Planer (DIN EN ISO 7200):", size=6.5, fill=C_SUB)
    svg.text(tx + 10, ty + 37, "Bavaria GasTech Engineering GmbH, Regen", size=11.0, weight="bold", fill=C_GAS_HD)
    # Title
    svg.text(tx + 10, ty + 62, "Benennung / Titel:", size=6.5, fill=C_SUB)
    svg.text(tx + 10, ty + 80, "R&I-Fließbild (P&ID) – GDRA 2×100 % Skid", size=11.5, weight="bold")
    svg.text(tx + 10, ty + 97, "Standort Rinchnach | Erdgas H 40–60/30 bar | WW 90/70 °C", size=8.5, fill=C_SUB)
    # Standards & doc type
    svg.text(tx + 10, ty + 126, "Dokumentenart & Maßgebliche Normen:", size=6.5, fill=C_SUB)
    svg.text(tx + 10, ty + 143, "Rohrleitungs- und Instrumentenfließschema nach DIN EN ISO 10628-2", size=8.0, weight="bold")
    svg.text(tx + 10, ty + 154, "DVGW G 491:2022-07 | DVGW G 499:2026-02 | DIN EN 12186 | ISO 5457 / 7200", size=6.8, fill=C_SUB)
    # Metadata grid
    svg.text(tx + 10, ty + 174, "Dokumenten-Nr.:", size=6.5, fill=C_SUB)
    svg.text(tx + 10, ty + 192, "BGT-GDRA-RIN-2026-001-PID", size=8.8, weight="bold")
    svg.text(tx + 203, ty + 174, "Ausgabedatum:", size=6.5, fill=C_SUB)
    svg.text(tx + 203, ty + 192, "2026-12-22", size=8.8, weight="bold")
    svg.text(tx + 303, ty + 174, "Revision:", size=6.5, fill=C_SUB)
    svg.text(tx + 303, ty + 192, "Rev. A", size=9.5, weight="bold")

    svg.text(tx + 10, ty + 218, "Erstellt / Geprüft (SSOT):", size=6.5, fill=C_SUB)
    svg.text(tx + 10, ty + 236, "Core-Benchmark v3.0 / VectorCraft", size=8.0, weight="bold")
    svg.text(tx + 203, ty + 218, "Maßstab / Format:", size=6.5, fill=C_SUB)
    svg.text(tx + 203, ty + 236, "o. M. / DIN A2", size=8.5, weight="bold")
    svg.text(tx + 303, ty + 218, "Blatt:", size=6.5, fill=C_SUB)
    svg.text(tx + 303, ty + 236, "1 / 1", size=9.0, weight="bold")

    out_svg = Path(__file__).resolve().parent / "ri_fliessbild.svg"
    out_svg.write_text(svg.render(), encoding="utf-8")
    print(f"Generated {out_svg} ({out_svg.stat().st_size} bytes)")


if __name__ == "__main__":
    draw_pid()
