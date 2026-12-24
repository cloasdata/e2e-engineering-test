#!/usr/bin/env python3
"""
GDRA Rinchnach - Basic Engineering
Generator für R&I-Fließbild (P&ID) nach DIN EN ISO 10628-2:2013-04,
DIN EN 62424 (EMSR), DIN EN ISO 5457 (A1) & DIN EN ISO 7200 (Schriftfeld).
Liest alle Auslegungsdaten aus `01_auslegung/design_data.json`.
Erzeugt `02_fliessbild/ri_fliessbild.dxf` (anschließend via CADCraft -> .dwg & .pdf).
"""

import json
import math
from pathlib import Path
from ezdxf.enums import TextEntityAlignment
from cad_common import setup_doc, add_text, add_rect, draw_iso5457_frame_and_titleblock

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "01_auslegung" / "design_data.json").read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# Normgerechte P&ID Symbole nach DIN EN ISO 10628-2
# ---------------------------------------------------------------------------
def draw_flange_pair(msp, x, y, vertical=False, half=4.0, gap=1.4, layer="VALVES"):
    if not vertical:
        msp.add_line((x - gap / 2, y - half), (x - gap / 2, y + half), dxfattribs={"layer": layer})
        msp.add_line((x + gap / 2, y - half), (x + gap / 2, y + half), dxfattribs={"layer": layer})
    else:
        msp.add_line((x - half, y - gap / 2), (x + half, y - gap / 2), dxfattribs={"layer": layer})
        msp.add_line((x - half, y + gap / 2), (x + half, y + gap / 2), dxfattribs={"layer": layer})


def draw_ball_valve(msp, cx, cy, length=16.0, half_h=5.0, vertical=False, layer="VALVES",
                    tag="", sub="", label_above=True, manual_gear=False):
    """Kugelhahn nach DIN EN ISO 10628-2 (zwei Gegendreiecke + Kugelkreis + Handantrieb)."""
    hl = length / 2.0
    if not vertical:
        # Linkes und rechtes Dreieck
        msp.add_lwpolyline([(cx - hl, cy - half_h), (cx - hl, cy + half_h), (cx, cy), (cx - hl, cy - half_h)], dxfattribs={"layer": layer})
        msp.add_lwpolyline([(cx + hl, cy - half_h), (cx + hl, cy + half_h), (cx, cy), (cx + hl, cy - half_h)], dxfattribs={"layer": layer})
        msp.add_circle((cx, cy), radius=2.6, dxfattribs={"layer": layer})
        draw_flange_pair(msp, cx - hl - 1.2, cy, False, half_h + 1.0, 1.2, layer)
        draw_flange_pair(msp, cx + hl + 1.2, cy, False, half_h + 1.0, 1.2, layer)
        # Handantrieb oben
        msp.add_line((cx, cy + 2.6), (cx, cy + 9.0), dxfattribs={"layer": layer})
        msp.add_line((cx - 4.5, cy + 9.0), (cx + 4.5, cy + 9.0), dxfattribs={"layer": layer})
        if manual_gear:
            add_rect(msp, cx - 2.2, cy + 4.8, cx + 2.2, cy + 7.6, layer)
        dy_lbl = 12.2 if label_above else -10.5
        if tag:
            add_text(msp, tag, cx, cy + dy_lbl, 2.7, "TEXT_MAIN", TextEntityAlignment.MIDDLE_CENTER, bold=True)
        if sub:
            add_text(msp, sub, cx, cy + dy_lbl - 3.3, 2.0, "TEXT_SUB", TextEntityAlignment.MIDDLE_CENTER)
    else:
        msp.add_lwpolyline([(cx - half_h, cy - hl), (cx + half_h, cy - hl), (cx, cy), (cx - half_h, cy - hl)], dxfattribs={"layer": layer})
        msp.add_lwpolyline([(cx - half_h, cy + hl), (cx + half_h, cy + hl), (cx, cy), (cx - half_h, cy + hl)], dxfattribs={"layer": layer})
        msp.add_circle((cx, cy), radius=2.4, dxfattribs={"layer": layer})
        # Handgriff links
        msp.add_line((cx - 2.4, cy), (cx - 8.0, cy), dxfattribs={"layer": layer})
        msp.add_line((cx - 8.0, cy - 3.5), (cx - 8.0, cy + 3.5), dxfattribs={"layer": layer})
        if tag:
            add_text(msp, tag, cx + 7.5, cy + 1.5, 2.5, "TEXT_MAIN", TextEntityAlignment.MIDDLE_LEFT, bold=True)
        if sub:
            add_text(msp, sub, cx + 7.5, cy - 1.8, 1.9, "TEXT_SUB", TextEntityAlignment.MIDDLE_LEFT)


def draw_kks_joint(msp, cx, cy, length=16.0, half_h=6.5, tag="", sub=""):
    """KKS-Monoblock-Isolierstück mit Funkenstrecke."""
    hl = length / 2.0
    add_rect(msp, cx - hl, cy - half_h, cx + hl, cy + half_h, "EQUIP")
    # Isolier-Trennsteg in der Mitte (doppelt gestrichen)
    msp.add_line((cx - 1.2, cy - half_h - 2.0), (cx - 1.2, cy + half_h + 2.0), dxfattribs={"layer": "SAFETY"})
    msp.add_line((cx + 1.2, cy - half_h - 2.0), (cx + 1.2, cy + half_h + 2.0), dxfattribs={"layer": "SAFETY"})
    # Blitz-/Funkenstrecken-Symbol oben
    msp.add_lwpolyline([(cx - 4.0, cy + half_h), (cx - 4.0, cy + half_h + 4.5), (cx - 1.0, cy + half_h + 4.5)], dxfattribs={"layer": "EQUIP"})
    msp.add_lwpolyline([(cx + 4.0, cy + half_h), (cx + 4.0, cy + half_h + 4.5), (cx + 1.0, cy + half_h + 4.5)], dxfattribs={"layer": "EQUIP"})
    add_text(msp, tag, cx, cy - half_h - 4.2, 2.7, "TEXT_MAIN", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, sub, cx, cy - half_h - 7.5, 2.0, "TEXT_SUB", TextEntityAlignment.MIDDLE_CENTER)


def draw_cartridge_filter(msp, cx, cy, tag="", sub=""):
    """Patronenfilter nach DIN EN ISO 10628-2 (stehendes Gehäuse + gestrichelte Filterpatrone + Sumpf)."""
    w, h = 24.0, 42.0
    x0, x1 = cx - w / 2, cx + w / 2
    y0, y1 = cy - h / 2, cy + h / 2
    add_rect(msp, x0, y0, x1, y1, "EQUIP")
    # Gewölbter Deckel & Boden
    msp.add_arc((cx, y1), radius=w / 2, start_angle=0, end_angle=180, dxfattribs={"layer": "EQUIP"})
    msp.add_arc((cx, y0), radius=w / 2, start_angle=180, end_angle=360, dxfattribs={"layer": "EQUIP"})
    # Gestrichelte Filterpatrone innen (DIN EN ISO 10628-2)
    msp.add_line((cx, y0 + 8.0), (cx, y1 - 6.0), dxfattribs={"layer": "EQUIP", "linetype": "ISO_DASH"})
    add_rect(msp, cx - 5.5, y0 + 9.0, cx + 5.5, y1 - 7.0, "FRAME_THIN")
    # Flansche links/rechts
    draw_flange_pair(msp, x0 - 2.0, cy, False, 5.5, 1.4, "EQUIP")
    draw_flange_pair(msp, x1 + 2.0, cy, False, 5.5, 1.4, "EQUIP")
    # Beschriftung sauber rechts oberhalb des Filterdeckels (frei von PDIRA-Leitung!)
    add_text(msp, tag, cx + 14.0, y1 + 11.5, 2.9, "TEXT_MAIN", TextEntityAlignment.MIDDLE_LEFT, bold=True)
    add_text(msp, sub, cx + 14.0, y1 + 8.0, 1.9, "TEXT_SUB", TextEntityAlignment.MIDDLE_LEFT)


def draw_shell_tube_preheater(msp, cx, cy, tag="", sub=""):
    """Rohrbündel-Wärmeübertrager nach DIN EN ISO 10628-2 (Gas in Rohren horizontal, WW im Mantel)."""
    w, h = 68.0, 26.0
    x0, x1 = cx - w / 2, cx + w / 2
    y0, y1 = cy - h / 2, cy + h / 2
    # Hauptmantel + Hauben
    add_rect(msp, x0 + 8.0, y0, x1 - 8.0, y1, "EQUIP")
    # Hauben links/rechts (Rohrböden)
    add_rect(msp, x0, y0 + 2.0, x0 + 8.0, y1 - 2.0, "EQUIP")
    add_rect(msp, x1 - 8.0, y0 + 2.0, x1, y1 - 2.0, "EQUIP")
    # Gerades Rohrbündel innen (3 parallele Rohre)
    for dy in [-5.5, 0.0, 5.5]:
        msp.add_line((x0 + 8.0, cy + dy), (x1 - 8.0, cy + dy), dxfattribs={"layer": "GAS_HD"})
    # Umlenkbleche im Mantel (angedeutet)
    for dx in [-14.0, 0.0, 14.0]:
        msp.add_line((cx + dx, y0), (cx + dx, cy + 4.0), dxfattribs={"layer": "FRAME_THIN"})
    # Gas-Flansche links/rechts
    draw_flange_pair(msp, x0 - 2.0, cy, False, 5.5, 1.4, "EQUIP")
    draw_flange_pair(msp, x1 + 2.0, cy, False, 5.5, 1.4, "EQUIP")
    # Gasdruckfester Mantel Hinweis im/über Apparat
    add_text(msp, tag, cx, y1 + 8.5, 3.1, "TEXT_MAIN", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, sub, cx, y1 + 4.8, 2.0, "TEXT_SUB", TextEntityAlignment.MIDDLE_CENTER)
    add_text(msp, "gasdruckfest PS 70 bar", cx, y1 + 1.5, 1.8, "SAFETY", TextEntityAlignment.MIDDLE_CENTER)


def draw_regulator_or_monitor(msp, cx, cy, is_monitor_sav=False, tag="", sub="", setpoint=""):
    """Gasdruckregelgerät (Membranantrieb + Pilot) bzw. Monitor + integriertes SAV nach DIN EN ISO 10628-2."""
    hl, hh = 9.0, 5.5
    layer = "SAFETY" if is_monitor_sav else "VALVES"
    # Durchgangsventil-Körper
    msp.add_lwpolyline([(cx - hl, cy - hh), (cx - hl, cy + hh), (cx, cy), (cx - hl, cy - hh)], dxfattribs={"layer": layer})
    msp.add_lwpolyline([(cx + hl, cy - hh), (cx + hl, cy + hh), (cx, cy), (cx + hl, cy - hh)], dxfattribs={"layer": layer})
    draw_flange_pair(msp, cx - hl - 1.2, cy, False, hh + 1.0, 1.2, layer)
    draw_flange_pair(msp, cx + hl + 1.2, cy, False, hh + 1.0, 1.2, layer)
    # Membranantrieb oben (Halbkreis)
    msp.add_line((cx, cy), (cx, cy + 12.0), dxfattribs={"layer": layer})
    msp.add_line((cx - 7.5, cy + 12.0), (cx + 7.5, cy + 12.0), dxfattribs={"layer": layer})
    msp.add_arc((cx, cy + 12.0), radius=7.5, start_angle=0, end_angle=180, dxfattribs={"layer": layer})
    # Falls Monitor+SAV: integrierter SAV-Auslöser unten (Quadrat mit 'SAV')
    if is_monitor_sav:
        msp.add_line((cx, cy), (cx, cy - 9.0), dxfattribs={"layer": "SAFETY"})
        add_rect(msp, cx - 6.5, cy - 17.0, cx + 6.5, cy - 9.0, "SAFETY")
        add_text(msp, "SAV", cx, cy - 13.0, 2.4, "SAFETY", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    else:
        # Integrierter Schalldämpfer DB/819 (gestrichelter Kasten am Austritt)
        add_rect(msp, cx - 5.0, cy - 10.5, cx + 5.0, cy - 6.5, "FRAME_THIN")
        add_text(msp, "DB/819", cx, cy - 8.5, 1.7, "TEXT_SUB", TextEntityAlignment.MIDDLE_CENTER)

    add_text(msp, tag, cx, cy + 31.5, 2.6, "TEXT_MAIN", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, sub, cx, cy + 28.0, 1.85, "TEXT_SUB", TextEntityAlignment.MIDDLE_CENTER)
    if setpoint:
        add_text(msp, setpoint, cx, cy + 24.5, 1.85, "SAFETY", TextEntityAlignment.MIDDLE_CENTER, bold=True)


def draw_sbv(msp, cx, cy, tag="", setpoint=""):
    """Eck-Sicherheitsabblaseventil (SBV, federbelastet) nach DIN EN ISO 10628-2."""
    # Eintritt von unten, Austritt nach rechts/oben
    msp.add_lwpolyline([(cx - 4.0, cy - 8.0), (cx + 4.0, cy - 8.0), (cx, cy), (cx - 4.0, cy - 8.0)], dxfattribs={"layer": "SAFETY"})
    msp.add_lwpolyline([(cx, cy), (cx + 8.0, cy + 4.0), (cx + 8.0, cy - 4.0), (cx, cy)], dxfattribs={"layer": "SAFETY"})
    # Feder oben
    msp.add_line((cx, cy), (cx, cy + 9.0), dxfattribs={"layer": "SAFETY"})
    msp.add_lwpolyline([(cx - 2.5, cy + 3.0), (cx + 2.5, cy + 4.5), (cx - 2.5, cy + 6.0), (cx + 2.5, cy + 7.5)], dxfattribs={"layer": "SAFETY"})
    add_text(msp, tag, cx - 12.0, cy + 4.0, 2.5, "SAFETY", TextEntityAlignment.MIDDLE_RIGHT, bold=True)
    add_text(msp, setpoint, cx - 12.0, cy + 0.8, 1.9, "SAFETY", TextEntityAlignment.MIDDLE_RIGHT)


def draw_wsav(msp, cx, cy, tag="", setpoint="6,0 barü", vertical=True):
    """Wasser-Sicherheitsabsperrventil (W-SAV SV 422) in Zwischenflansch-Bauweise."""
    hl, hh = 7.0, 4.5
    if vertical:
        msp.add_lwpolyline([(cx - hh, cy - hl), (cx + hh, cy - hl), (cx, cy), (cx - hh, cy - hl)], dxfattribs={"layer": "SAFETY"})
        msp.add_lwpolyline([(cx - hh, cy + hl), (cx + hh, cy + hl), (cx, cy), (cx - hh, cy + hl)], dxfattribs={"layer": "SAFETY"})
        draw_flange_pair(msp, cx, cy - hl - 1.0, True, hh + 1.2, 1.0, "SAFETY")
        draw_flange_pair(msp, cx, cy + hl + 1.0, True, hh + 1.2, 1.0, "SAFETY")
        # Feder-/Pilotantrieb seitlich links
        msp.add_line((cx, cy), (cx - 9.0, cy), dxfattribs={"layer": "SAFETY"})
        add_rect(msp, cx - 18.0, cy - 4.5, cx - 9.0, cy + 4.5, "SAFETY")
        add_text(msp, "W-SAV", cx - 13.5, cy, 1.8, "SAFETY", TextEntityAlignment.MIDDLE_CENTER, bold=True)
        add_text(msp, tag, cx + 6.5, cy + 1.8, 2.4, "SAFETY", TextEntityAlignment.MIDDLE_LEFT, bold=True)
        add_text(msp, f"SV422 {setpoint}", cx + 6.5, cy - 1.6, 1.8, "TEXT_SUB", TextEntityAlignment.MIDDLE_LEFT)


def draw_tcv(msp, cx, cy, tag="", sub="Kvs 100"):
    """Temperaturregelventil (SAMSON Typ 3241 mit Ex-Motorantrieb M)."""
    hl, hh = 8.0, 4.5
    msp.add_lwpolyline([(cx - hl, cy - hh), (cx - hl, cy + hh), (cx, cy), (cx - hl, cy - hh)], dxfattribs={"layer": "VALVES"})
    msp.add_lwpolyline([(cx + hl, cy - hh), (cx + hl, cy + hh), (cx, cy), (cx + hl, cy - hh)], dxfattribs={"layer": "VALVES"})
    draw_flange_pair(msp, cx - hl - 1.0, cy, False, hh + 1.0, 1.0, "VALVES")
    draw_flange_pair(msp, cx + hl + 1.0, cy, False, hh + 1.0, 1.0, "VALVES")
    # Elektrischer Ex-Antrieb (Kreis mit M)
    msp.add_line((cx, cy), (cx, cy + 7.5), dxfattribs={"layer": "VALVES"})
    msp.add_circle((cx, cy + 11.5), radius=4.0, dxfattribs={"layer": "VALVES"})
    add_text(msp, "M", cx, cy + 11.5, 2.5, "VALVES", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "FO", cx + 5.5, cy + 11.5, 1.8, "TEXT_SUB", TextEntityAlignment.MIDDLE_LEFT)
    add_text(msp, tag, cx, cy - 8.5, 2.5, "TEXT_MAIN", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, sub, cx, cy - 11.6, 1.8, "TEXT_SUB", TextEntityAlignment.MIDDLE_CENTER)


def draw_instr_bubble(msp, cx, cy, func: str, tag_num: str, remote: bool = True,
                      connect_to=None, r: float = 5.5):
    """EMSR-Messstelle nach DIN EN 62424 / ISO 14617."""
    msp.add_circle((cx, cy), radius=r, dxfattribs={"layer": "INSTR"})
    if remote:
        msp.add_line((cx - r, cy), (cx + r, cy), dxfattribs={"layer": "INSTR"})
    add_text(msp, func, cx, cy + 2.0, 2.0, "INSTR", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, tag_num, cx, cy - 2.3, 1.8, "INSTR", TextEntityAlignment.MIDDLE_CENTER)
    if connect_to:
        tx, ty = connect_to
        dx, dy = tx - cx, ty - cy
        dist = math.hypot(dx, dy)
        if dist > r:
            sx, sy = cx + dx / dist * r, cy + dy / dist * r
            msp.add_line((sx, sy), (tx, ty), dxfattribs={"layer": "INSTR"})


def draw_arrow(msp, x, y, direction="R", size=3.5, layer="GAS_HD"):
    if direction == "R":
        pts = [(x - size, y + size * 0.55), (x, y), (x - size, y - size * 0.55)]
    elif direction == "L":
        pts = [(x + size, y + size * 0.55), (x, y), (x + size, y - size * 0.55)]
    elif direction == "U":
        pts = [(x - size * 0.55, y - size), (x, y), (x + size * 0.55, y - size)]
    else:
        pts = [(x - size * 0.55, y + size), (x, y), (x + size * 0.55, y + size)]
    msp.add_lwpolyline(pts, dxfattribs={"layer": layer})


def draw_spec_break(msp, x, y, left_cls, right_cls, above=True):
    msp.add_line((x, y - 9.0), (x, y + 9.0), dxfattribs={"layer": "SKID_BORDER"})
    dy = 11.5 if above else -11.5
    add_text(msp, left_cls, x - 2.0, y + dy, 2.0, "SKID_BORDER", TextEntityAlignment.MIDDLE_RIGHT, bold=True)
    add_text(msp, right_cls, x + 2.0, y + dy, 2.0, "SKID_BORDER", TextEntityAlignment.MIDDLE_LEFT, bold=True)


def draw_reducer(msp, x0, x1, y, expand=False, layer="GAS_HD"):
    h_small, h_big = 2.8, 5.2
    hl, hr = (h_small, h_big) if expand else (h_big, h_small)
    msp.add_lwpolyline([(x0, y - hl), (x1, y - hr), (x1, y + hr), (x0, y + hl), (x0, y - hl)], dxfattribs={"layer": layer})


def main():
    doc = setup_doc("A1")
    msp = doc.modelspace()

    # ISO 5457 Rahmen & ISO 7200 Schriftfeld (A1: 841 x 594 mm)
    ix0, iy0, ix1, iy1, tb_x0, tb_y1 = draw_iso5457_frame_and_titleblock(
        msp, "A1",
        doc_no="GDRA-RIN-PID-001",
        title_de="R&I-Fließbild (P&ID) GDRA Rinchnach",
        subtitle_de="2x100% Druckregelung (40-60 -> 30 barü), Gasvorwärmung 90/70 °C & W-SAV",
        doc_type="R&I-Fließbild",
        scale_str="ohne Maßstab",
        norm_ref="DIN EN ISO 10628-2 / 62424",
    )

    # -----------------------------------------------------------------------
    # Layout-Zonen auf A1 (Zeichenfeld X = 20..831, Y = 10..584)
    #   Links (X=25..155): Unterirdischer Gas-Eingang, KKS IJ-101, XV-100, Verteiler V-101
    #   Mitte (X=155..595):
    #     - Oberer Block (Y=355..555): SKID-MODUL A (Betriebsschiene A + WW-Kreis A)
    #     - Unterer Block (Y=125..325): SKID-MODUL B (Reserveschiene B + WW-Kreis B)
    #     - Ganz unten (Y=22..112): Gemeinsame WW-Anbindung & Liefergrenze Gegenflansch BL-WW-VL / BL-WW-RL
    #   Rechts-Mitte (X=595..645): Ausgangssammler V-102, XV-103, IJ-102, BL-GAS-OUT + Ausbläser S-101
    #   Rechte Spalte (X=651..831): Legende, Prozessdaten, Druckstaffelung & ISO 7200 Schriftfeld
    # -----------------------------------------------------------------------
    Y_A = 468.0
    Y_B = 242.0
    Y_MID = 355.0

    # Skid-Begrenzungsrahmen (Strichpunkt, klar beschriftet)
    add_rect(msp, 152.0, 340.0, 592.0, 562.0, "SKID_BORDER")
    add_text(msp, "SKID-MODUL A (Betriebsschiene A | 11,40 x 2,45 m LKW-Standard)", 156.0, 556.0, 3.0, "SKID_BORDER", bold=True)

    add_rect(msp, 152.0, 114.0, 592.0, 330.0, "SKID_BORDER")
    add_text(msp, "SKID-MODUL B (Reserveschiene B | 11,40 x 2,45 m LKW-Standard)", 156.0, 324.0, 3.0, "SKID_BORDER", bold=True)

    # -----------------------------------------------------------------------
    # 1. GAS-EINGANG (Unterirdisch -> Erdübergang -> KKS IJ-101 -> XV-100 -> Verteiler V-101)
    # -----------------------------------------------------------------------
    # Battery Limit Flag BL-GAS-IN
    msp.add_lwpolyline([(26.0, Y_MID - 6.0), (46.0, Y_MID - 6.0), (52.0, Y_MID), (46.0, Y_MID + 6.0), (26.0, Y_MID + 6.0), (26.0, Y_MID - 6.0)], dxfattribs={"layer": "GAS_HD"})
    add_text(msp, "BL-GAS-IN", 37.0, Y_MID, 2.3, "TEXT_MAIN", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "Erdgas H (unterirdisch)", 26.0, Y_MID + 10.5, 2.3, "TEXT_MAIN", bold=True)
    add_text(msp, "40-60 bar(ü) | 0-15 °C", 26.0, Y_MID + 7.2, 2.0, "TEXT_SUB")
    add_text(msp, "5-15 kg/s (max 69.771 Nm³/h)", 26.0, Y_MID - 10.0, 2.0, "TEXT_SUB")
    add_text(msp, "DN 250 / G-CL600 (EL -1,20 m)", 26.0, Y_MID - 13.5, 2.0, "GAS_HD")

    # Leitung bis IJ-101 (X=52..72) mit Erdübergang-Symbol
    msp.add_line((52.0, Y_MID), (72.0, Y_MID), dxfattribs={"layer": "GAS_HD"})
    draw_arrow(msp, 63.0, Y_MID, "R", 3.5, "GAS_HD")
    # Erdübergang-Linie (GOK)
    msp.add_line((66.0, Y_MID - 10.0), (66.0, Y_MID + 10.0), dxfattribs={"layer": "CIVIL", "linetype": "ISO_DASH"})
    add_text(msp, "Erdübergang", 66.0, Y_MID + 13.5, 1.8, "CIVIL", TextEntityAlignment.MIDDLE_CENTER)

    # KKS-Isolierstück IJ-101 (X=80)
    draw_kks_joint(msp, 80.0, Y_MID, 16.0, 6.0, "IJ-101", "DN 250 PN100")
    msp.add_line((88.0, Y_MID), (104.0, Y_MID), dxfattribs={"layer": "GAS_HD"})

    # Hauptabsperrkugelhahn XV-100 (X=114)
    draw_ball_valve(msp, 114.0, Y_MID, 16.0, 5.0, False, "VALVES", "XV-100", "DN 250 Cl.600", True, True)
    msp.add_line((124.0, Y_MID), (144.0, Y_MID), dxfattribs={"layer": "GAS_HD"})

    # Eingangsverteiler V-101 (vertikale Sammelschiene bei X=144 von Y_B bis Y_A)
    msp.add_line((144.0, Y_B), (144.0, Y_A), dxfattribs={"layer": "GAS_HD"})
    add_text(msp, "V-101", 141.0, Y_MID + 26.0, 2.8, "TEXT_MAIN", TextEntityAlignment.MIDDLE_RIGHT, bold=True)
    add_text(msp, "Verteiler DN 250", 141.0, Y_MID + 22.5, 2.0, "TEXT_SUB", TextEntityAlignment.MIDDLE_RIGHT)
    add_text(msp, "L-100-G-250", 141.0, Y_MID + 19.2, 1.8, "GAS_HD", TextEntityAlignment.MIDDLE_RIGHT)

    # Gemeinsame Eingangsmessstellen am Verteiler V-101 (PT-100, PI-100, TT-100)
    draw_instr_bubble(msp, 130.0, 412.0, "PIRCA", "100", True, (144.0, 412.0))
    draw_instr_bubble(msp, 130.0, 396.0, "PI", "100", False, (144.0, 396.0))
    draw_instr_bubble(msp, 130.0, 305.0, "TIRA", "100", True, (144.0, 305.0))

    # -----------------------------------------------------------------------
    # 2. SCHIENE A (Y_A = 468) & SCHIENE B (Y_B = 242) — 2 x 100 % REDUNDANT
    # -----------------------------------------------------------------------
    def draw_train(suffix: str, yt: float, p_set_str: str):
        # 2.1 Zuleitung + Schienen-Eingangskugelhahn XV-101 (X=180)
        msp.add_line((144.0, yt), (170.0, yt), dxfattribs={"layer": "GAS_HD"})
        draw_arrow(msp, 162.0, yt, "R", 3.2, "GAS_HD")
        add_text(msp, f"L-101{suffix}-G-200 / DN200 G-CL600", 180.0, yt + 19.0, 1.9, "GAS_HD", TextEntityAlignment.MIDDLE_CENTER)
        draw_ball_valve(msp, 180.0, yt, 16.0, 4.8, False, "VALVES", f"XV-101{suffix}", "DN 200 Cl.600", False, True)
        msp.add_line((190.0, yt), (218.0, yt), dxfattribs={"layer": "GAS_HD"})

        # 2.2 Patronenfilter F-101 (X=232)
        draw_cartridge_filter(msp, 232.0, yt, f"F-101{suffix}", "HFA/5 DN200 (5 µm)")
        # Differenzdruckmessung PDIT-101 über Filter (oben)
        msp.add_lwpolyline([(212.0, yt), (212.0, yt + 46.0), (226.5, yt + 46.0)], dxfattribs={"layer": "INSTR"})
        msp.add_lwpolyline([(252.0, yt), (252.0, yt + 46.0), (237.5, yt + 46.0)], dxfattribs={"layer": "INSTR"})
        draw_instr_bubble(msp, 232.0, yt + 46.0, "PDIRA", f"101{suffix}", True)
        add_text(msp, "PDAH 0,5 bar", 240.0, yt + 49.5, 1.8, "INSTR")

        # Kondensatablass DBB XV-113 unten am Filter (Text linksseitig -> 100% frei von ZSA 202!)
        msp.add_line((232.0, yt - 33.0), (232.0, yt - 52.0), dxfattribs={"layer": "GAS_HD"})
        draw_ball_valve(msp, 232.0, yt - 44.0, 10.0, 3.2, True, "VALVES", "", "")
        add_text(msp, f"XV-113{suffix}", 221.0, yt - 42.5, 2.3, "TEXT_MAIN", TextEntityAlignment.MIDDLE_RIGHT, bold=True)
        add_text(msp, "DBB DN25 Kond.", 221.0, yt - 46.0, 1.8, "TEXT_SUB", TextEntityAlignment.MIDDLE_RIGHT)
        msp.add_line((229.0, yt - 52.0), (235.0, yt - 52.0), dxfattribs={"layer": "VALVES"})  # Blindkappe

        # Entspannung / Inertisierung HD (XV-111) bei X=264 -> nach oben zur Entspannungs-Sammelleitung
        msp.add_line((246.0, yt), (282.0, yt), dxfattribs={"layer": "GAS_HD"})
        msp.add_line((264.0, yt), (264.0, yt + 34.0), dxfattribs={"layer": "GAS_VENT"})
        draw_ball_valve(msp, 264.0, yt + 18.0, 10.0, 3.2, True, "VALVES", f"XV-111{suffix}", "DN50 Entsp./N2")
        msp.add_line((264.0, yt + 34.0), (506.0, yt + 34.0), dxfattribs={"layer": "GAS_VENT"})

        # 2.3 Rohrbündel-Gasvorwärmer E-101 (X=318, w=68 -> 284..352)
        draw_shell_tube_preheater(msp, 318.0, yt, f"E-101{suffix}", "TEMA BES | 900 kW | 26,1 m²")
        # Manteldrucküberwachung PT-201 am gasdruckfesten Mantel (Rohrbruchüberwachung!)
        draw_instr_bubble(msp, 318.0, yt + 48.0, "PIRA", f"201{suffix}", True, (318.0, yt + 13.0))
        add_text(msp, "PAHH 6,0 barü", 326.0, yt + 50.0, 1.8, "SAFETY")

        # 2.4 Leitung nach Vorwärmer + Reduzierung DN200 -> DN150 (X=354..386) + TT-101
        msp.add_line((354.0, yt), (368.0, yt), dxfattribs={"layer": "GAS_HD"})
        draw_instr_bubble(msp, 362.0, yt + 42.0, "TIRA", f"101{suffix}", True, (362.0, yt))
        draw_reducer(msp, 368.0, 378.0, yt, expand=False, layer="GAS_HD")
        add_text(msp, "DN200/150", 373.0, yt - 9.0, 1.8, "GAS_HD", TextEntityAlignment.MIDDLE_CENTER)
        msp.add_line((378.0, yt), (394.0, yt), dxfattribs={"layer": "GAS_HD"})

        # 2.5 Monitorregler + integriertes SAV: M-PCV-101 / SDV-101 (X=405)
        draw_regulator_or_monitor(msp, 405.0, yt, True, f"M-PCV-101{suffix} / SDV-101{suffix}",
                                  "Reflux 819/M + SB/82 DN150", "Mon 31,5 | SAV 34,0 barü")
        # Endlagenschalter SAV ZS-101
        draw_instr_bubble(msp, 405.0, yt - 33.0, "ZSA", f"101{suffix}", True, (405.0, yt - 17.0))

        # Zwischenstück + Zwischendruck PI-103 (X=416..442)
        msp.add_line((416.0, yt), (442.0, yt), dxfattribs={"layer": "GAS_HD"})
        draw_instr_bubble(msp, 429.0, yt - 24.0, "PI", f"103{suffix}", False, (429.0, yt))

        # 2.6 Arbeitsregler + integrierter Schalldämpfer DB/819: PCV-101 (X=453)
        draw_regulator_or_monitor(msp, 453.0, yt, False, f"PCV-101{suffix}",
                                  "Reflux 819 + DB/819 DN150", p_set_str)

        # 2.7 Spec Break G-CL600 -> G-CL300 (X=468) + Erweiterung DN150 -> DN250 (X=472..482)
        msp.add_line((464.0, yt), (472.0, yt), dxfattribs={"layer": "GAS_HD"})
        draw_spec_break(msp, 468.0, yt, "G-CL600", "G-CL300", above=False)
        draw_reducer(msp, 472.0, 482.0, yt, expand=True, layer="GAS_MD")
        add_text(msp, "DN150/250", 477.0, yt - 16.5, 1.8, "GAS_MD", TextEntityAlignment.MIDDLE_CENTER)

        # 2.8 Ausgangs-Beruhigungsstrecke DN 250 G-CL300 (X=482..546)
        msp.add_line((482.0, yt), (546.0, yt), dxfattribs={"layer": "GAS_MD"})
        draw_arrow(msp, 534.0, yt, "R", 3.2, "GAS_MD")
        add_text(msp, f"L-103{suffix}-G-250 / DN250 G-CL300", 514.0, yt - 6.0, 1.9, "GAS_MD", TextEntityAlignment.MIDDLE_CENTER)

        # Impulsleitungen (gepunktet) von Beruhigungsstrecke zurück zu Monitor/SAV & Arbeitsregler!
        msp.add_lwpolyline([(494.0, yt), (494.0, yt + 14.0), (460.5, yt + 14.0)], dxfattribs={"layer": "IMPULSE"})
        msp.add_lwpolyline([(498.0, yt), (498.0, yt + 29.0), (412.5, yt + 29.0), (412.5, yt + 15.0)], dxfattribs={"layer": "IMPULSE"})
        msp.add_lwpolyline([(492.0, yt), (492.0, yt - 13.0), (411.5, yt - 13.0)], dxfattribs={"layer": "IMPULSE"})

        # SBV PSV-101 (X=506, oben auf Leitung) -> Entspannungssammelleitung
        msp.add_line((506.0, yt), (506.0, yt + 16.0), dxfattribs={"layer": "GAS_VENT"})
        draw_sbv(msp, 506.0, yt + 24.0, f"PSV-101{suffix}", "32,8 barü (DN25)")
        msp.add_line((514.0, yt + 24.0), (522.0, yt + 24.0), dxfattribs={"layer": "GAS_VENT"})
        msp.add_line((522.0, yt + 24.0), (522.0, yt + 34.0), dxfattribs={"layer": "GAS_VENT"})
        msp.add_line((506.0, yt + 34.0), (618.0, yt + 34.0), dxfattribs={"layer": "GAS_VENT"})
        # SBV-Ansprechmelder ZS-102
        draw_instr_bubble(msp, 506.0, yt + 48.0, "ZSA", f"102{suffix}", True, (506.0, yt + 33.0))

        # Manuelle Entspannung MD XV-112 (X=528)
        msp.add_line((528.0, yt), (528.0, yt + 34.0), dxfattribs={"layer": "GAS_VENT"})
        draw_ball_valve(msp, 528.0, yt + 16.0, 10.0, 3.0, True, "VALVES", f"XV-112{suffix}", "DN50 Entsp.")

        # Ausgangs-Instrumentierung: PT-102 & TT-102 (Temperaturregelung -> TIC auf TCV-201!)
        draw_instr_bubble(msp, 506.0, yt - 24.0, "PIRA", f"102{suffix}", True, (506.0, yt))
        draw_instr_bubble(msp, 524.0, yt - 24.0, "TIRCA", f"102{suffix}", True, (524.0, yt))
        add_text(msp, "Soll >= 5,0 °C", 524.0, yt - 33.5, 1.9, "INSTR", TextEntityAlignment.MIDDLE_CENTER, bold=True)

        # 2.9 Schienen-Ausgangskugelhahn XV-102 (X=562, Beschriftung unten -> sauber getrennt von XV-112!)
        draw_ball_valve(msp, 562.0, yt, 16.0, 5.0, False, "VALVES", f"XV-102{suffix}", "DN 250 Cl.300", False, True)
        msp.add_line((572.0, yt), (598.0, yt), dxfattribs={"layer": "GAS_MD"})

        # -------------------------------------------------------------------
        # 2.10 WARMWASSER-ANBINDUNG (90/70 °C) MIT W-SAV & TCV JE SCHIENE
        # -------------------------------------------------------------------
        # Vorlauf-Stutzen (heißes Ende, rechts bei X=348) & Rücklauf-Stutzen (kaltes Ende, links bei X=288) -> 60 mm Luft!
        x_vl, x_rl = 348.0, 288.0
        y_hx_bot = yt - 13.0
        y_wsav = yt - 34.0
        y_sb = yt - 47.0
        y_val_ww = yt - 62.0
        y_tcv_line = yt - 82.0

        # Gasdruckfeste Stutzen (WW-CL600, DN 100) bis W-SAV
        msp.add_line((x_vl, y_hx_bot), (x_vl, y_wsav + 8.0), dxfattribs={"layer": "WW_VL"})
        msp.add_line((x_rl, y_hx_bot), (x_rl, y_wsav + 8.0), dxfattribs={"layer": "WW_RL"})
        draw_wsav(msp, x_vl, y_wsav, f"SDV-201{suffix}", "6,0 barü")
        draw_wsav(msp, x_rl, y_wsav, f"SDV-202{suffix}", "6,0 barü")
        # Ex i Endlagenschalter W-SAV (ZS-201 / ZS-202) sauber versetzt
        draw_instr_bubble(msp, x_vl - 22.0, y_wsav - 10.0, "ZSA", f"201{suffix}", True, (x_vl - 18.0, y_wsav - 2.0), r=4.2)
        draw_instr_bubble(msp, x_rl - 22.0, y_wsav - 10.0, "ZSA", f"202{suffix}", True, (x_rl - 18.0, y_wsav - 2.0), r=4.2)
        # W-SAV Entlüftungs-/Entgasungsstutzen (gestrichelt violett)
        msp.add_lwpolyline([(x_vl - 13.5, y_wsav + 4.5), (x_vl - 13.5, y_wsav + 11.0), (x_vl - 22.0, y_wsav + 11.0)], dxfattribs={"layer": "WW_VENT"})
        add_text(msp, "Entg.", x_vl - 23.0, y_wsav + 11.0, 1.6, "WW_VENT", TextEntityAlignment.MIDDLE_RIGHT)

        # Spec Break WW-CL600 -> WW-PN16 direkt nach W-SAV!
        msp.add_line((x_vl - 5.0, y_sb), (x_vl + 5.0, y_sb), dxfattribs={"layer": "SKID_BORDER"})
        msp.add_line((x_rl - 5.0, y_sb), (x_rl + 5.0, y_sb), dxfattribs={"layer": "SKID_BORDER"})
        add_text(msp, "WW-CL600 / WW-PN16", x_vl + 6.5, y_sb, 1.7, "SKID_BORDER", TextEntityAlignment.MIDDLE_LEFT, bold=True)

        # Vorlauf-Zweig PN 16: XV-201 -> nach unten zur VL-Sammelleitung
        msp.add_line((x_vl, y_wsav - 8.0), (x_vl, y_val_ww + 7.0), dxfattribs={"layer": "WW_VL"})
        draw_ball_valve(msp, x_vl, y_val_ww, 12.0, 3.6, True, "WW_VL", f"XV-201{suffix}", "DN100 PN16")
        msp.add_line((x_vl, y_val_ww - 7.0), (x_vl, yt - 108.0), dxfattribs={"layer": "WW_VL"})
        draw_arrow(msp, x_vl, y_val_ww - 16.0, "U", 3.0, "WW_VL")

        # Rücklauf-Zweig PN 16: XV-202 -> horizontal über TCV-201 -> zur RL-Sammelleitung
        msp.add_line((x_rl, y_wsav - 8.0), (x_rl, y_val_ww + 7.0), dxfattribs={"layer": "WW_RL"})
        draw_ball_valve(msp, x_rl, y_val_ww, 12.0, 3.6, True, "WW_RL", f"XV-202{suffix}", "DN100 PN16")
        msp.add_lwpolyline([(x_rl, y_val_ww - 7.0), (x_rl, y_tcv_line), (308.0, y_tcv_line)], dxfattribs={"layer": "WW_RL"})
        draw_tcv(msp, 318.0, y_tcv_line, f"TCV-201{suffix}", "SAMSON 3241 DN100")
        msp.add_lwpolyline([(328.0, y_tcv_line), (366.0, y_tcv_line), (366.0, yt - 116.0)], dxfattribs={"layer": "WW_RL"})
        draw_arrow(msp, 354.0, y_tcv_line, "R", 3.0, "WW_RL")

        # Regel-Wirklinie (gestrichelt EMSR) von TT-102 (Gas-Austritt >= 5 °C) zurück zu TCV-201!
        y_sig = yt - 101.0
        msp.add_lwpolyline([(524.0, yt - 29.5), (524.0, y_sig), (318.0, y_sig), (318.0, y_tcv_line - 15.0)], dxfattribs={"layer": "SIGNAL"})
        add_text(msp, f"TIC-102{suffix} (4-20 mA, T2 >= 5 °C)", 435.0, y_sig + 2.2, 1.9, "INSTR", TextEntityAlignment.MIDDLE_CENTER)

    draw_train("A", Y_A, "30,0 barü (Betrieb)")
    draw_train("B", Y_B, "29,5 barü (Standby)")

    # -----------------------------------------------------------------------
    # 3. GEMEINSAME WARMWASSER-SAMMELLEITUNGEN & LIEFERGRENZE GEGENFLANSCH (BL-WW-VL / RL)
    # -----------------------------------------------------------------------
    # Sauberer vertikaler Korridor bei X=372 (VL) & X=380 (RL) — 100% FREI zwischen E-101 (352) und M-PCV (394)!
    msp.add_lwpolyline([(348.0, Y_A - 108.0), (372.0, Y_A - 108.0), (372.0, 78.0)], dxfattribs={"layer": "WW_VL"})
    msp.add_lwpolyline([(348.0, Y_B - 108.0), (372.0, Y_B - 108.0)], dxfattribs={"layer": "WW_VL"})
    msp.add_lwpolyline([(366.0, Y_A - 116.0), (380.0, Y_A - 116.0), (380.0, 52.0)], dxfattribs={"layer": "WW_RL"})
    msp.add_lwpolyline([(366.0, Y_B - 116.0), (380.0, Y_B - 116.0)], dxfattribs={"layer": "WW_RL"})
    add_text(msp, "Überkopf-WW-Brücke", 384.0, 335.0, 2.0, "SKID_BORDER", TextEntityAlignment.MIDDLE_LEFT, bold=True)

    # Hauptleitungen WW nach links zur Liefergrenze Gegenflansch (X=160..380)
    msp.add_line((210.0, 78.0), (372.0, 78.0), dxfattribs={"layer": "WW_VL"})
    draw_arrow(msp, 295.0, 78.0, "R", 3.5, "WW_VL")
    add_text(msp, "WW-Vorlauf (VL) 90 °C | MEG 42 Gew.-% | 43,0 m³/h | DN 100 PN 16", 295.0, 82.5, 2.2, "WW_VL", TextEntityAlignment.MIDDLE_CENTER, bold=True)

    msp.add_line((210.0, 52.0), (380.0, 52.0), dxfattribs={"layer": "WW_RL"})
    draw_arrow(msp, 295.0, 52.0, "L", 3.5, "WW_RL")
    add_text(msp, "WW-Rücklauf (RL) 70 °C | dp_Skid = 0,69 bar | DN 100 PN 16", 295.0, 45.5, 2.2, "WW_RL", TextEntityAlignment.MIDDLE_CENTER, bold=True)

    # Hauptabsperrventile WW an Skid-Grenze (XV-200VL / XV-200RL bei X=198)
    draw_ball_valve(msp, 198.0, 78.0, 14.0, 4.2, False, "WW_VL", "XV-200VL", "DN100 PN16", True)
    draw_ball_valve(msp, 198.0, 52.0, 14.0, 4.2, False, "WW_RL", "XV-200RL", "DN100 PN16", False)

    # WW-Schnittstellen-Instrumentierung (TT-200VL/RL, PI-200VL/RL)
    draw_instr_bubble(msp, 240.0, 96.0, "TIRA", "200VL", True, (240.0, 78.0), r=5.0)
    draw_instr_bubble(msp, 256.0, 96.0, "PI", "200VL", False, (256.0, 78.0), r=5.0)
    draw_instr_bubble(msp, 240.0, 31.0, "TIRA", "200RL", True, (240.0, 52.0), r=5.0)
    draw_instr_bubble(msp, 256.0, 31.0, "PI", "200RL", False, (256.0, 52.0), r=5.0)

    # LIEFERGRENZE WARMWASSER GEGENFLANSCH (X=152 vertikale gestrichelte Grenze + Gegenflansche)
    msp.add_line((152.0, 24.0), (152.0, 108.0), dxfattribs={"layer": "SAFETY", "linetype": "ISO_DASHDOT"})
    add_text(msp, "LIEFERGRENZE (BATTERY LIMIT) WARMWASSER", 152.0, 104.0, 2.4, "SAFETY", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    msp.add_line((122.0, 78.0), (188.0, 78.0), dxfattribs={"layer": "WW_VL"})
    msp.add_line((122.0, 52.0), (188.0, 52.0), dxfattribs={"layer": "WW_RL"})
    draw_flange_pair(msp, 152.0, 78.0, False, 6.0, 2.0, "SAFETY")
    draw_flange_pair(msp, 152.0, 52.0, False, 6.0, 2.0, "SAFETY")

    # BL-Flags WW links
    add_rect(msp, 32.0, 71.0, 122.0, 85.0, "WW_VL")
    add_text(msp, "BL-WW-VL (Gegenflansch)", 77.0, 80.5, 2.3, "WW_VL", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "DN 100 PN 16 (EN 1092-1) | 90 °C", 77.0, 74.8, 1.9, "TEXT_SUB", TextEntityAlignment.MIDDLE_CENTER)

    add_rect(msp, 32.0, 45.0, 122.0, 59.0, "WW_RL")
    add_text(msp, "BL-WW-RL (Gegenflansch)", 77.0, 54.5, 2.3, "WW_RL", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "DN 100 PN 16 (EN 1092-1) | 70 °C", 77.0, 48.8, 1.9, "TEXT_SUB", TextEntityAlignment.MIDDLE_CENTER)
    add_text(msp, "Externe Wärmeerzeugung (bauseits AG)", 77.0, 35.0, 2.1, "TEXT_SUB", TextEntityAlignment.MIDDLE_CENTER)
    add_text(msp, "Frostschutz: MEG 42 Gew.-% (-26 °C)", 77.0, 30.5, 2.0, "TEXT_SUB", TextEntityAlignment.MIDDLE_CENTER)

    # -----------------------------------------------------------------------
    # 4. GAS-AUSGANG (Sammler V-102 -> XV-103 -> KKS IJ-102 -> BL-GAS-OUT) & AUSBLÄSER S-101
    # -----------------------------------------------------------------------
    # Ausgangssammler V-102 bei X=598 von Y_B bis Y_A
    msp.add_line((598.0, Y_B), (598.0, Y_A), dxfattribs={"layer": "GAS_MD"})
    add_text(msp, "V-102", 595.0, Y_MID + 26.0, 2.8, "TEXT_MAIN", TextEntityAlignment.MIDDLE_RIGHT, bold=True)
    add_text(msp, "Sammler DN 250", 595.0, Y_MID + 22.5, 2.0, "TEXT_SUB", TextEntityAlignment.MIDDLE_RIGHT)
    add_text(msp, "L-104-G-250", 595.0, Y_MID + 19.2, 1.8, "GAS_MD", TextEntityAlignment.MIDDLE_RIGHT)

    # Ausgangsmessstellen am Sammler (PT-103, PI-104)
    draw_instr_bubble(msp, 612.0, 410.0, "PIRCA", "103", True, (598.0, 410.0))
    draw_instr_bubble(msp, 612.0, 394.0, "PI", "104", False, (598.0, 394.0))

    # Hauptabsperrung XV-103 & KKS IJ-102 & BL-GAS-OUT (rechts neben Sammler V-102, X=598..645 -> abwärts zu Y=195? Nein, horizontal sauber nach rechts bei Y=355!)
    # Check: Legende startet bei X=651 -> wir haben X=598..651 = 53 mm? Zu eng für XV-103 + IJ-102!
    # VIEL BESSER: Ziehe Gas-Ausgang aus V-102 (X=598, Y=355) nach UNTEN-RECHTS in den freien Bereich Y=82..100, X=450..640!
    # ODER noch eleganter: setze V-102 bei X=585 und die Legende ab X=695? Wait: Schriftfeld ist 180 mm breit (X = 831 - 180 = 651)!
    # Aha! Der Bereich ÜBER dem Schriftfeld hat X = 651..831 (180 mm breit), und wir brauchen die Legende dort (Y = 64..584)!
    # Prüfen wir X=598..648: da ist 50 mm Platz, während der Bereich Y=42..106 unter Skid B (X=410..645) komplett FREI ist!
    # Lassen wir Gas-Ausgang von V-102 (X=598, Y=355) erst kurz rechts (X=625) dann nach unten zu Y=78, dann rechts -> NEIN, nach links ist gegen Gasfluss!
    # SCHAU MAL: Zwischen X=580 und X=645 sind 65 mm -> vertikal anordnen (Abgang nach unten über XV-103 und IJ-102 direkt in den Boden = REALISTISCH wie im 3D-Modell beim Erdübergang!!)!
    # JA!! IM 3D-MODELL GEHT DER AUSGANG AUCH NACH UNTEN INS ERDREICH!
    msp.add_lwpolyline([(598.0, Y_MID), (626.0, Y_MID), (626.0, 290.0)], dxfattribs={"layer": "GAS_MD"})
    draw_arrow(msp, 626.0, 325.0, "D", 3.5, "GAS_MD")
    draw_ball_valve(msp, 626.0, 275.0, 16.0, 4.8, True, "VALVES", "XV-103", "DN250 Cl300")
    msp.add_line((626.0, 265.0), (626.0, 240.0), dxfattribs={"layer": "GAS_MD"})
    # KKS-Isolierstück IJ-102 vertikal (Y=228)
    add_rect(msp, 620.0, 218.0, 632.0, 238.0, "EQUIP")
    msp.add_line((618.0, 226.8), (634.0, 226.8), dxfattribs={"layer": "SAFETY"})
    msp.add_line((618.0, 229.2), (634.0, 229.2), dxfattribs={"layer": "SAFETY"})
    add_text(msp, "IJ-102", 635.0, 230.0, 2.5, "TEXT_MAIN", TextEntityAlignment.MIDDLE_LEFT, bold=True)
    add_text(msp, "DN250 PN70", 635.0, 226.5, 1.8, "TEXT_SUB", TextEntityAlignment.MIDDLE_LEFT)
    # Erdübergang & BL-GAS-OUT (Y=185)
    msp.add_line((626.0, 218.0), (626.0, 196.0), dxfattribs={"layer": "GAS_MD"})
    msp.add_line((614.0, 206.0), (638.0, 206.0), dxfattribs={"layer": "CIVIL", "linetype": "ISO_DASH"})
    add_text(msp, "Erdübergang", 638.0, 209.5, 1.8, "CIVIL", TextEntityAlignment.MIDDLE_RIGHT)
    # BL-GAS-OUT Box unten bei X=602..648, Y=168..196
    add_rect(msp, 598.0, 164.0, 648.0, 196.0, "GAS_MD")
    add_text(msp, "BL-GAS-OUT", 623.0, 189.0, 2.5, "TEXT_MAIN", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "Erdgas H (unterird.)", 623.0, 184.0, 1.9, "TEXT_SUB", TextEntityAlignment.MIDDLE_CENTER)
    add_text(msp, "p2 = 30 bar(ü)", 623.0, 179.5, 2.0, "GAS_MD", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "T2 >= 5,0 °C", 623.0, 175.0, 2.0, "GAS_MD", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "DN 250 / G-CL300", 623.0, 169.5, 1.8, "TEXT_SUB", TextEntityAlignment.MIDDLE_CENTER)

    # Ausbläser-Sammelleitung & Kamin S-101 (X=618, von Y_B+34 bis Y=568)
    msp.add_line((618.0, Y_B + 34.0), (618.0, 566.0), dxfattribs={"layer": "GAS_VENT"})
    draw_arrow(msp, 618.0, 566.0, "U", 4.0, "GAS_VENT")
    add_text(msp, "S-101 AUSBLÄSER", 618.0, 575.0, 2.6, "SAFETY", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "DN 80 | OK +4,50 m ü. OKF", 618.0, 571.0, 1.9, "TEXT_SUB", TextEntityAlignment.MIDDLE_CENTER)
    add_text(msp, "ATEX Z1 (R=1m)", 621.0, 558.0, 1.75, "ATEX_Z1", TextEntityAlignment.MIDDLE_LEFT)

    # -----------------------------------------------------------------------
    # 5. RECHTE INFORMATIONS- & LEGENDENSPALTE (X = 651..831, Y = 64..584)
    # -----------------------------------------------------------------------
    lx0, lx1 = 651.0, 831.0
    add_rect(msp, lx0, 64.0, lx1, 584.0, "FRAME")

    # Block 5.1: LEGENDE DER SYMBOLE (Y = 395..584)
    add_rect(msp, lx0, 395.0, lx1, 584.0, "FRAME_THIN")
    add_text(msp, "LEGENDE (DIN EN ISO 10628-2 / DIN EN 62424)", lx0 + 4.0, 576.0, 3.0, "TEXT_MAIN", bold=True)
    msp.add_line((lx0, 572.0), (lx1, 572.0), dxfattribs={"layer": "FRAME_THIN"})

    # Linienarten-Legende
    line_items = [
        ("GAS_HD", "Erdgas H Hochdruck (40-60 barü, G-CL600)"),
        ("GAS_MD", "Erdgas H Mitteldruck (30 barü, G-CL300)"),
        ("GAS_VENT", "Entspannungs- / SBV-Ausblaseleitung (DN 50/80)"),
        ("WW_VL", "Warmwasser Vorlauf 90 °C (MEG 42 Gew.-%)"),
        ("WW_RL", "Warmwasser Rücklauf 70 °C (MEG 42 Gew.-%)"),
        ("WW_VENT", "W-SAV Entlüftungs- / Entgasungsleitung (DN 25)"),
        ("SIGNAL", "EMSR-Wirklinie / 4-20 mA Regelsignal"),
        ("IMPULSE", "Regler- / SAV-Impulsleitung (Ø10x1 mm)"),
        ("SKID_BORDER", "Skid-Modulgrenze / Rohrklassengrenze (Spec Break)"),
    ]
    ly = 564.0
    for lyr, desc in line_items:
        msp.add_line((lx0 + 5.0, ly), (lx0 + 26.0, ly), dxfattribs={"layer": lyr})
        add_text(msp, desc, lx0 + 30.0, ly, 2.2, "TEXT_MAIN", TextEntityAlignment.MIDDLE_LEFT)
        ly -= 8.2

    # Symbol-Miniaturen (Y=400..486)
    msp.add_line((lx0, 488.0), (lx1, 488.0), dxfattribs={"layer": "FRAME_THIN"})
    sym_rows = [
        ("XV", "Kugelhahn (vollverschweißt, Fire Safe)"),
        ("F", "Patronenfilter (5 µm, Kondensatsumpf)"),
        ("E", "Rohrbündel-Gasvorwärmer (gasdruckfest)"),
        ("M-PCV", "Monitorregler + integriertes SAV (EN 334/14382)"),
        ("PCV", "Arbeits-Gasdruckregler + Schalldämpfer DB/819"),
        ("PSV", "Sicherheitsabblaseventil SBV (Schleichgas)"),
        ("W-SAV", "Wasser-SAV SV 422 (Rohrbündelschutz G 499)"),
        ("TCV", "Temperaturregelventil (Ex-Antrieb, Fail-Open)"),
        ("IJ", "KKS-Monoblock-Isolierstück + Funkenstrecke"),
    ]
    sy = 481.0
    for code, desc in sym_rows:
        add_rect(msp, lx0 + 5.0, sy - 3.0, lx0 + 24.0, sy + 3.0, "EQUIP")
        add_text(msp, code, lx0 + 14.5, sy, 2.1, "TEXT_MAIN", TextEntityAlignment.MIDDLE_CENTER, bold=True)
        add_text(msp, desc, lx0 + 28.0, sy, 2.1, "TEXT_MAIN", TextEntityAlignment.MIDDLE_LEFT)
        sy -= 9.3

    # Block 5.2: PROZESS- & AUSLEGUNGSDATEN (Y = 230..395)
    add_rect(msp, lx0, 230.0, lx1, 395.0, "FRAME_THIN")
    add_text(msp, "PROZESS- & AUSLEGUNGSDATEN (SINGLE SOURCE)", lx0 + 4.0, 387.0, 2.9, "TEXT_MAIN", bold=True)
    msp.add_line((lx0, 383.0), (lx1, 383.0), dxfattribs={"layer": "FRAME_THIN"})

    proc_lines = [
        "Medium Gas: Erdgas H nach DVGW G 260 (Hs,n = 11,26 kWh/Nm³)",
        "Eingangsdruck p1: 40 - 60 bar(ü) | MOPu = 60 | DPu = 70 bar(ü)",
        "Ausgangsdruck p2: 30,0 bar(ü) konst. | MOPd = 35 | DPd = 40 bar(ü)",
        "Massenstrom: 5 - 15 kg/s (23.257 - 69.771 Nm³/h) | 2 x 100 %",
        "Eingangstemp. T1: 0 - 15 °C | Ausgangstemp. T2: >= 5,0 °C",
        "Max. JT-Abkühlung (Fall A unbeheizt): -16,81 °C -> Vorwärmung!",
        "Heizleistung Netto (Fall A): 771,3 kW | Auslegung: 900 kW",
        "Wärmeträger: Wasser / MEG 42 Gew.-% (Gefrierpunkt -26,0 °C)",
        "WW-Temp. / Durchsatz: 90 / 70 °C | 12,15 kg/s (43,0 m³/h)",
        "WW-Druckverlust Skid (gesamt): 0,69 bar (empf. dp >= 0,95 bar)",
        "Regler: Reflux 819 DN150 Cl.600 (Cg,eff=11.990, Hub 14-48 %)",
        "Schall IEC 60534-8-3 (Fall A): 109 -> 94 (DB819) -> 79 dB(A) isol.",
        "Standort: Rinchnach (565 m ü. NN, -20 °C, Schnee Z3, Wind Z1)",
        "Skid-Bauweise: 2 Module à 11,40 x 2,45 m (CL Gas = 800 mm OKF)",
    ]
    py = 376.0
    for pl in proc_lines:
        add_text(msp, pl, lx0 + 4.0, py, 2.05, "TEXT_MAIN")
        py -= 10.2

    # Block 5.3: DRUCKSTAFFELUNG & SICHERHEITSKETTE (DVGW G 491 / G 499) (Y = 64..230)
    add_text(msp, "SICHERHEITSKETTE & DRUCKSTAFFELUNG (DVGW G 491/G 499)", lx0 + 4.0, 222.0, 2.7, "SAFETY", bold=True)
    msp.add_line((lx0, 218.0), (lx1, 218.0), dxfattribs={"layer": "FRAME_THIN"})

    saf_lines = [
        ("p_ds,B (Standby-Regler PCV-101B):", "29,5 bar(ü)"),
        ("p_ds,A (Betriebs-Regler PCV-101A):", "30,0 bar(ü)"),
        ("p_ds,Mon (Monitor M-PCV-101A/B):", "31,5 bar(ü) [AC 2,5]"),
        ("p_so (Schleichgas-SBV PSV-101A/B):", "32,8 bar(ü) [4.838 Nm³/h]"),
        ("p_dso (SAV obere Absch. SDV-101A/B):", "34,0 bar(ü) [AG 2,5]"),
        ("p_dsu (SAV untere Absch. SDV-101A/B):", "22,0 bar(ü)"),
        ("MOP_d / MIP_d / DP_d Ausgang:", "35,0 / 38,5 / 40,0 bar(ü)"),
        ("W-SAV Ansprechdruck (SDV-201/202):", "6,0 bar(ü) [Heizkr. 3 barü]"),
        ("Vorwärmer-Mantel (gasdruckfest):", "PS = 70 bar(ü) [Cl.600]"),
        ("EMSR / ATEX-Ausführung Feldgeräte:", "Ex ia IIC T4 / Ex db eb"),
        ("DGRL / PED 2014/68/EU Einstufung:", "Behälter/SAV Kat. IV, Rohr III"),
    ]
    sfy = 211.0
    for k, v in saf_lines:
        add_text(msp, k, lx0 + 4.0, sfy, 2.0, "TEXT_MAIN")
        add_text(msp, v, lx1 - 4.0, sfy, 2.0, "SAFETY", TextEntityAlignment.RIGHT, bold=True)
        sfy -= 10.8

    # Hinweisbox ganz unten links im rechten Block (Y=68..90)
    msp.add_line((lx0, 92.0), (lx1, 92.0), dxfattribs={"layer": "FRAME_THIN"})
    add_text(msp, "HINWEISE FÜR ANGEBOTSERSTELLUNG:", lx0 + 4.0, 86.0, 2.1, "TEXT_MAIN", bold=True)
    add_text(msp, "1. Keine eichfähige Gasmengenmessung erforderlich.", lx0 + 4.0, 80.5, 1.9, "TEXT_SUB")
    add_text(msp, "2. Alle Gas-Schienen einzeln absperr-, entspann- & inertisierbar.", lx0 + 4.0, 75.5, 1.9, "TEXT_SUB")
    add_text(msp, "3. Liefergrenze WW: Gegenflansch PN 16 nach W-SAV an Skid-Kante.", lx0 + 4.0, 70.5, 1.9, "TEXT_SUB")

    out_dir = ROOT / "02_fliessbild"
    out_dir.mkdir(parents=True, exist_ok=True)
    dxf_path = out_dir / "ri_fliessbild.dxf"
    doc.saveas(dxf_path)
    print(f"R&I-Fließbild DXF erstellt: {dxf_path} ({len(list(msp))} Entities)")


if __name__ == "__main__":
    main()
