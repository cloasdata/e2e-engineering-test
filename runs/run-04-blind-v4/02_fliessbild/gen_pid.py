#!/usr/bin/env python3
"""
GDRA Rinchnach - Basic Engineering
Generator fuer normgerechtes R&I-Fliessbild (P&ID) nach DIN EN ISO 10628-2:2013-04,
Zeichnungsformat A1 Querformat (841 x 594 mm) nach DIN EN ISO 5457:2017-10,
Schriftfeld nach DIN EN ISO 7200:2004-05.

Liest alle Prozessdaten und Parameter aus 01_auslegung/design_data.json (Single Source of Truth).
"""

import json
import math
from pathlib import Path
import ezdxf
from ezdxf.enums import TextEntityAlignment

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "01_auslegung" / "design_data.json").read_text(encoding="utf-8"))

# A1 Querformat (mm)
W, H = 841.0, 594.0
M_L, M_R, M_T, M_B = 20.0, 10.0, 10.0, 10.0  # DIN EN ISO 5457 Raender


def setup_doc():
    doc = ezdxf.new("R2010", setup=True)
    doc.units = ezdxf.units.MM
    msp = doc.modelspace()

    # Standard-Textstil (saubere serifenlose ISO-Schrift)
    if "ISO_TXT" not in doc.styles:
        doc.styles.add("ISO_TXT", font="arial.ttf")

    # Layer-Struktur mit Farben (gut lesbar auf hellem Papier-PDF und dunklem CAD-Canvas)
    layers = [
        ("BORDER", 7, 50, "CONTINUOUS"),        # Rahmen & Schriftfeld (schwarz auf weiss)
        ("GRID", 8, 18, "CONTINUOUS"),          # Koordinatennetz
        ("GAS_HP", 30, 50, "CONTINUOUS"),       # Gas HD PN 100 (dunkelorange/gelb-braun)
        ("GAS_LP", 140, 50, "CONTINUOUS"),      # Gas ND PN 40 (tiefblau-gruen)
        ("GAS_VENT", 40, 25, "DASHED"),         # Abblase-/Entspannungs-/Inertisierungsleitung
        ("WW_VL", 1, 35, "CONTINUOUS"),         # Warmwasser Vorlauf 90 C (rot)
        ("WW_RL", 5, 35, "CONTINUOUS"),         # Warmwasser Ruecklauf 70 C (blau)
        ("EQUIP", 7, 35, "CONTINUOUS"),         # Apparate & Armaturen (schwarz)
        ("SAFETY", 1, 35, "CONTINUOUS"),        # Sicherheitseinrichtungen (SAV, SBV, W-SAV)
        ("INSTR", 3, 20, "CONTINUOUS"),         # Messtechnik / EMSR-Kreise (dunkelgruen)
        ("SIGNAL", 3, 15, "DASHED"),            # Elektrische/pneumatische Signallinien
        ("BOUNDARY", 6, 30, "DASHDOT"),         # Skid- & Liefergrenzen (Battery Limit)
        ("TEXT", 7, 18, "CONTINUOUS"),          # Beschriftungen
        ("TITLE", 7, 25, "CONTINUOUS"),         # Ueberschriften
    ]
    for name, color, lw, lt in layers:
        if name not in doc.layers:
            doc.layers.add(name, color=color, lineweight=lw, linetype=lt)
        else:
            lyr = doc.layers.get(name)
            lyr.color = color
            lyr.dxf.lineweight = lw
            lyr.dxf.linetype = lt
    # Exakte True-Colors fuer hohe Kontrastlesbarkeit auf weissem Papier-PDF:
    doc.layers.get("GAS_HP").rgb = (180, 115, 0)
    doc.layers.get("GAS_LP").rgb = (0, 110, 120)
    doc.layers.get("GAS_VENT").rgb = (140, 85, 0)
    doc.layers.get("WW_VL").rgb = (195, 25, 25)
    doc.layers.get("WW_RL").rgb = (20, 85, 185)
    doc.layers.get("SAFETY").rgb = (190, 20, 20)
    doc.layers.get("INSTR").rgb = (15, 115, 55)
    doc.layers.get("SIGNAL").rgb = (25, 125, 65)
    doc.layers.get("BOUNDARY").rgb = (145, 20, 145)
    return doc, msp


def txt(msp, s, x, y, h=2.8, layer="TEXT", align=TextEntityAlignment.MIDDLE_CENTER, rot=0.0):
    t = msp.add_text(s, dxfattribs={"layer": layer, "style": "ISO_TXT", "height": h, "rotation": rot})
    t.set_placement((x, y), align=align)
    return t


def rect(msp, x0, y0, x1, y1, layer="BORDER"):
    msp.add_lwpolyline([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], dxfattribs={"layer": layer})


def draw_frame_and_titleblock(msp, doc_no, title_de, subtitle_de, scale_str="o. M."):
    # Aussenblatt A1 (841 x 594)
    rect(msp, 0, 0, W, H, "GRID")
    # Zeichenfeld-Innenrahmen (DIN EN ISO 5457)
    x0, y0, x1, y1 = M_L, M_B, W - M_R, H - M_T
    rect(msp, x0, y0, x1, y1, "BORDER")
    # Koordinatennetz (8 Spalten 1-8, 6 Zeilen A-F)
    rect(msp, x0 - 5, y0, x0, y1, "GRID")
    rect(msp, x0, y1, x1, y1 + 5, "GRID")
    cols = 8
    rows = 6
    cw = (x1 - x0) / cols
    rh = (y1 - y0) / rows
    for i in range(cols):
        cx = x0 + (i + 0.5) * cw
        txt(msp, str(i + 1), cx, y1 + 2.5, h=2.5, layer="GRID")
        if i > 0:
            lx = x0 + i * cw
            msp.add_line((lx, y1), (lx, y1 + 5), dxfattribs={"layer": "GRID"})
            msp.add_line((lx, y0), (lx, y0 + 3), dxfattribs={"layer": "GRID"})
    for j in range(rows):
        cy = y1 - (j + 0.5) * rh
        txt(msp, chr(65 + j), x0 - 2.5, cy, h=2.5, layer="GRID")
        if j > 0:
            ly = y1 - j * rh
            msp.add_line((x0 - 5, ly), (x0, ly), dxfattribs={"layer": "GRID"})
            msp.add_line((x1 - 3, ly), (x1, ly), dxfattribs={"layer": "GRID"})

    # Schriftfeld DIN EN ISO 7200 unten rechts (180 x 54 mm)
    tx0, ty0, tx1, ty1 = x1 - 180.0, y0, x1, y0 + 54.0
    rect(msp, tx0, ty0, tx1, ty1, "BORDER")
    # Horizontale Unterteilungen
    for dy in [12, 24, 38]:
        msp.add_line((tx0, ty0 + dy), (tx1, ty0 + dy), dxfattribs={"layer": "BORDER"})
    # Vertikale Unterteilungen
    msp.add_line((tx0 + 60, ty0), (tx0 + 60, ty0 + 24), dxfattribs={"layer": "BORDER"})
    msp.add_line((tx0 + 120, ty0), (tx0 + 120, ty0 + 24), dxfattribs={"layer": "BORDER"})
    msp.add_line((tx0 + 135, ty0 + 24), (tx0 + 135, ty0 + 38), dxfattribs={"layer": "BORDER"})

    txt(msp, "PROJEKT: GASDRUCKREGELANLAGE (GDRA) RINCHNACH - SKIDBAUWEISE", tx0 + 3, ty0 + 49, h=3.0, layer="TITLE", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "Standort: Rinchnach (94269, Bayern, 565 m ue. NN)  |  2 x 100 % Redundanz", tx0 + 3, ty0 + 42.5, h=2.2, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)

    txt(msp, title_de, tx0 + 3, ty0 + 33.5, h=3.2, layer="TITLE", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, subtitle_de, tx0 + 3, ty0 + 27.5, h=1.95, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "Massstab:", tx0 + 138, ty0 + 34.5, h=2.0, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, scale_str, tx0 + 157.5, ty0 + 28.5, h=3.0, layer="TITLE")

    txt(msp, "Erstellt: Basic Engineering", tx0 + 3, ty0 + 20.5, h=2.0, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "Datum: 23.12.2026", tx0 + 3, ty0 + 15.0, h=2.1, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "Normen: ISO 10628-2 / 7200", tx0 + 63, ty0 + 20.5, h=2.0, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "DVGW G 491 / G 499 / EN 12186", tx0 + 63, ty0 + 15.0, h=2.0, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "Format: A1 (841 x 594)", tx0 + 123, ty0 + 20.5, h=2.0, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "Blatt: 1 / 1", tx0 + 123, ty0 + 15.0, h=2.1, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)

    txt(msp, "Dokument-Nr.:", tx0 + 3, ty0 + 8.5, h=1.9, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, doc_no, tx0 + 3, ty0 + 3.5, h=2.6, layer="TITLE", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "Phase: Angebotsgrundlage", tx0 + 63, ty0 + 6.0, h=2.3, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "Rev.: 0", tx0 + 150, ty0 + 6.0, h=3.0, layer="TITLE")


# =============================================================================
# NORMGERECHTE SYMBOLE NACH DIN EN ISO 10628-2
# =============================================================================
def sym_flange(msp, x, y, vertical=True, layer="EQUIP", sz=4.5):
    if vertical:
        msp.add_line((x, y - sz), (x, y + sz), dxfattribs={"layer": layer})
    else:
        msp.add_line((x - sz, y), (x + sz, y), dxfattribs={"layer": layer})


def sym_flange_pair(msp, x, y, vertical=True, layer="EQUIP", sz=5.0, gap=1.8):
    if vertical:
        msp.add_line((x - gap / 2, y - sz), (x - gap / 2, y + sz), dxfattribs={"layer": layer})
        msp.add_line((x + gap / 2, y - sz), (x + gap / 2, y + sz), dxfattribs={"layer": layer})
    else:
        msp.add_line((x - sz, y - gap / 2), (x + sz, y - gap / 2), dxfattribs={"layer": layer})
        msp.add_line((x - sz, y + gap / 2), (x + sz, y + gap / 2), dxfattribs={"layer": layer})


def sym_ball_valve(msp, x, y, tag="", sub="", layer="EQUIP", sz=7.0, vertical=False, label_side="left"):
    """Kugelhahn nach ISO 10628-2 (Bowtie + zentrierter Kreis + Handrad)."""
    if not vertical:
        msp.add_lwpolyline([(x - sz, y - sz * 0.65), (x - sz, y + sz * 0.65), (x + sz, y - sz * 0.65), (x + sz, y + sz * 0.65), (x - sz, y - sz * 0.65)], dxfattribs={"layer": layer})
        msp.add_circle((x, y), sz * 0.36, dxfattribs={"layer": layer})
        msp.add_line((x, y + sz * 0.36), (x, y + sz * 1.15), dxfattribs={"layer": layer})
        msp.add_line((x - sz * 0.55, y + sz * 1.15), (x + sz * 0.55, y + sz * 1.15), dxfattribs={"layer": layer})
        sym_flange(msp, x - sz - 1.5, y, True, layer)
        sym_flange(msp, x + sz + 1.5, y, True, layer)
        if tag:
            txt(msp, tag, x, y + sz * 1.65, h=2.4, layer="TITLE")
        if sub:
            txt(msp, sub, x, y - sz * 1.25, h=1.9, layer="TEXT")
    else:
        msp.add_lwpolyline([(x - sz * 0.65, y - sz), (x + sz * 0.65, y - sz), (x - sz * 0.65, y + sz), (x + sz * 0.65, y + sz), (x - sz * 0.65, y - sz)], dxfattribs={"layer": layer})
        msp.add_circle((x, y), sz * 0.36, dxfattribs={"layer": layer})
        s = -1 if label_side == "left" else 1
        msp.add_line((x + s * sz * 0.36, y), (x + s * sz * 1.15, y), dxfattribs={"layer": layer})
        msp.add_line((x + s * sz * 1.15, y - sz * 0.5), (x + s * sz * 1.15, y + sz * 0.5), dxfattribs={"layer": layer})
        if tag:
            al = TextEntityAlignment.MIDDLE_RIGHT if label_side == "left" else TextEntityAlignment.MIDDLE_LEFT
            txt(msp, tag, x + s * (sz * 1.55), y, h=2.1, layer="TITLE", align=al)


def sym_kks_joint(msp, x, y, tag="", sub=""):
    """KKS-Isolierstueck nach DVGW / ISO 10628-2 (Doppelflansch mit Isolierspalt + Trennfunkenstrecke)."""
    msp.add_line((x - 4, y - 6), (x - 4, y + 6), dxfattribs={"layer": "EQUIP"})
    msp.add_line((x + 4, y - 6), (x + 4, y + 6), dxfattribs={"layer": "EQUIP"})
    rect(msp, x - 2.2, y - 5.5, x + 2.2, y + 5.5, "BOUNDARY")
    # Trennfunkenstrecke oben gebrueckt
    msp.add_lwpolyline([(x - 4, y + 6), (x - 4, y + 10), (x - 1, y + 10)], dxfattribs={"layer": "INSTR"})
    msp.add_lwpolyline([(x + 4, y + 6), (x + 4, y + 10), (x + 1, y + 10)], dxfattribs={"layer": "INSTR"})
    msp.add_line((x - 1, y + 8.5), (x - 1, y + 11.5), dxfattribs={"layer": "INSTR"})
    msp.add_line((x + 1, y + 8.5), (x + 1, y + 11.5), dxfattribs={"layer": "INSTR"})
    if tag:
        txt(msp, tag, x, y + 14.5, h=2.5, layer="TITLE")
    if sub:
        txt(msp, sub, x, y - 9.0, h=2.0, layer="TEXT")


def sym_filter(msp, x, y, tag="", sub=""):
    """Patronen-Gasfilter nach ISO 10628-2 (Behaelter mit gestrichelter Filterpatrone)."""
    w, h = 16.0, 26.0
    rect(msp, x - w / 2, y - h / 2, x + w / 2, y + h / 2, "EQUIP")
    # Deckel-Halbkreis / Schnellverschluss oben
    msp.add_arc((x, y + h / 2), w / 2, 0, 180, dxfattribs={"layer": "EQUIP"})
    msp.add_arc((x, y - h / 2), w / 2, 180, 360, dxfattribs={"layer": "EQUIP"})
    # Gestrichelte Filterpatrone innen (ISO 10628-2)
    msp.add_line((x, y - h / 2 + 2), (x, y + h / 2 - 2), dxfattribs={"layer": "GAS_VENT"})
    msp.add_line((x - 4, y - h / 2 + 4), (x - 4, y + h / 2 - 4), dxfattribs={"layer": "GAS_VENT"})
    msp.add_line((x + 4, y - h / 2 + 4), (x + 4, y + h / 2 - 4), dxfattribs={"layer": "GAS_VENT"})
    sym_flange(msp, x - w / 2 - 2, y, True, "EQUIP")
    sym_flange(msp, x + w / 2 + 2, y, True, "EQUIP")
    if tag:
        txt(msp, tag, x, y + h / 2 + 12.0, h=2.8, layer="TITLE")
    if sub:
        txt(msp, sub, x, y - h / 2 - 11.5, h=2.0, layer="TEXT")


def sym_preheater(msp, x, y, tag="", sub=""):
    """Rohrbuendel-Gasvorwaermer nach ISO 10628-2 (liegender Mantel + Zickzack-Rohrbuendel)."""
    w, h = 52.0, 22.0
    rect(msp, x - w / 2, y - h / 2, x + w / 2, y + h / 2, "EQUIP")
    # Hauben links/rechts (Gas-Rohrseite)
    msp.add_arc((x - w / 2, y), h / 2, 90, 270, dxfattribs={"layer": "EQUIP"})
    msp.add_arc((x + w / 2, y), h / 2, 270, 90, dxfattribs={"layer": "EQUIP"})
    # Rohrboeden
    msp.add_line((x - w / 2 + 4, y - h / 2), (x - w / 2 + 4, y + h / 2), dxfattribs={"layer": "EQUIP"})
    msp.add_line((x + w / 2 - 4, y - h / 2), (x + w / 2 - 4, y + h / 2), dxfattribs={"layer": "EQUIP"})
    # Horizontale Waermetauscherrohre innen
    for dy in [-6, 0, 6]:
        msp.add_line((x - w / 2 + 4, y + dy), (x + w / 2 - 4, y + dy), dxfattribs={"layer": "GAS_HP"})
    # Flansche Gas
    sym_flange(msp, x - w / 2 - h / 2 - 1.5, y, True, "EQUIP")
    sym_flange(msp, x + w / 2 + h / 2 + 1.5, y, True, "EQUIP")
    if tag:
        txt(msp, tag, x, y + h / 2 + 5.0, h=2.8, layer="TITLE")
    if sub:
        txt(msp, sub, x, y + h / 2 + 1.8, h=1.9, layer="TEXT")


def sym_sav(msp, x, y, tag="", sub="", layer="SAFETY", sz=7.0):
    """Sicherheitsabsperrventil (SAV / W-SAV) nach ISO 10628-2 (Bowtie + Sicherheits-Membranantrieb + S)."""
    msp.add_lwpolyline([(x - sz, y - sz * 0.65), (x - sz, y + sz * 0.65), (x + sz, y - sz * 0.65), (x + sz, y + sz * 0.65), (x - sz, y - sz * 0.65)], dxfattribs={"layer": layer})
    msp.add_line((x, y), (x, y + sz * 1.25), dxfattribs={"layer": layer})
    # Halbkreis-Membranantrieb oben
    msp.add_arc((x, y + sz * 1.25), sz * 0.75, 0, 180, dxfattribs={"layer": layer})
    msp.add_line((x - sz * 0.75, y + sz * 1.25), (x + sz * 0.75, y + sz * 1.25), dxfattribs={"layer": layer})
    txt(msp, "S", x, y + sz * 1.60, h=2.2, layer=layer)
    sym_flange(msp, x - sz - 1.5, y, True, layer)
    sym_flange(msp, x + sz + 1.5, y, True, layer)
    if tag:
        txt(msp, tag, x, y + sz * 2.55, h=2.5, layer=layer)
    if sub:
        txt(msp, sub, x, y - sz * 1.35, h=1.9, layer="TEXT")


def sym_regulator(msp, x, y, tag="", sub="", sz=7.5, expanded=False):
    """Gasdruckregelgeraet (Eigenmedium-gesteuert) nach ISO 10628-2."""
    h_l = sz * 0.65
    h_r = sz * 0.90 if expanded else sz * 0.65
    msp.add_lwpolyline([(x - sz, y - h_l), (x - sz, y + h_l), (x + sz, y - h_r), (x + sz, y + h_r), (x - sz, y - h_l)], dxfattribs={"layer": "EQUIP"})
    msp.add_line((x, y), (x, y + sz * 1.25), dxfattribs={"layer": "EQUIP"})
    # Membranantrieb (Halbkreis)
    msp.add_arc((x, y + sz * 1.25), sz * 0.80, 0, 180, dxfattribs={"layer": "EQUIP"})
    msp.add_line((x - sz * 0.80, y + sz * 1.25), (x + sz * 0.80, y + sz * 1.25), dxfattribs={"layer": "EQUIP"})
    sym_flange(msp, x - sz - 1.5, y, True, "EQUIP")
    sym_flange(msp, x + sz + 1.5, y, True, "EQUIP")
    if tag:
        txt(msp, tag, x, y + sz * 2.65, h=2.5, layer="TITLE")
    if sub:
        txt(msp, sub, x, y - sz * 1.45, h=1.9, layer="TEXT")


def sym_control_valve(msp, x, y, tag="", sub="", sz=6.0):
    """Stellventil / Temperaturregelventil (TCV) mit Membranantrieb (Fail-Safe AUF / FO)."""
    msp.add_lwpolyline([(x - sz, y - sz * 0.65), (x - sz, y + sz * 0.65), (x + sz, y - sz * 0.65), (x + sz, y + sz * 0.65), (x - sz, y - sz * 0.65)], dxfattribs={"layer": "EQUIP"})
    msp.add_line((x, y), (x, y + sz * 1.2), dxfattribs={"layer": "EQUIP"})
    msp.add_arc((x, y + sz * 1.2), sz * 0.75, 0, 180, dxfattribs={"layer": "EQUIP"})
    msp.add_line((x - sz * 0.75, y + sz * 1.2), (x + sz * 0.75, y + sz * 1.2), dxfattribs={"layer": "EQUIP"})
    # Pfeil nach oben fuer Fail-Open (FO)
    txt(msp, "FO", x + sz * 1.0, y + sz * 1.3, h=1.8, layer="INSTR", align=TextEntityAlignment.MIDDLE_LEFT)
    if tag:
        txt(msp, tag, x, y - sz * 1.35, h=2.2, layer="TITLE")
    if sub:
        txt(msp, sub, x, y - sz * 1.95, h=1.8, layer="TEXT")


def sym_psv(msp, x, y, tag="", sub="", sz=5.5):
    """Eck-Sicherheitsabblaseventil (SBV / PSV) nach ISO 10628-2 (Eintritt unten, Austritt rechts/oben)."""
    # Unteres Dreieck
    msp.add_lwpolyline([(x - sz * 0.6, y - sz), (x + sz * 0.6, y - sz), (x, y), (x - sz * 0.6, y - sz)], dxfattribs={"layer": "SAFETY"})
    # Rechtes Dreieck
    msp.add_lwpolyline([(x, y), (x + sz, y - sz * 0.6), (x + sz, y + sz * 0.6), (x, y)], dxfattribs={"layer": "SAFETY"})
    # Feder oben
    msp.add_line((x, y), (x, y + sz * 1.3), dxfattribs={"layer": "SAFETY"})
    msp.add_lwpolyline([(x - 2, y + 2), (x + 2, y + 3.5), (x - 2, y + 5), (x + 2, y + 6.5)], dxfattribs={"layer": "SAFETY"})
    if tag:
        txt(msp, tag, x - sz * 0.9, y + sz * 0.6, h=2.2, layer="SAFETY", align=TextEntityAlignment.MIDDLE_RIGHT)
    if sub:
        txt(msp, sub, x - sz * 0.9, y - sz * 0.2, h=1.8, layer="TEXT", align=TextEntityAlignment.MIDDLE_RIGHT)


def sym_silencer(msp, x, y, tag="", sub=""):
    """Inline-Schalldaempfer nach ISO 10628-2."""
    w, h = 16.0, 10.0
    rect(msp, x - w / 2, y - h / 2, x + w / 2, y + h / 2, "EQUIP")
    # Schraege Daempfungslinien
    msp.add_line((x - 4, y - h / 2), (x - 4, y + h / 2), dxfattribs={"layer": "GRID"})
    msp.add_line((x + 4, y - h / 2), (x + 4, y + h / 2), dxfattribs={"layer": "GRID"})
    msp.add_line((x - 4, y - 2), (x + 4, y + 2), dxfattribs={"layer": "GRID"})
    msp.add_line((x - 4, y + 2), (x + 4, y - 2), dxfattribs={"layer": "GRID"})
    sym_flange(msp, x - w / 2 - 1.5, y, True, "EQUIP")
    sym_flange(msp, x + w / 2 + 1.5, y, True, "EQUIP")
    if tag:
        txt(msp, tag, x, y + h / 2 + 4.5, h=2.4, layer="TITLE")
    if sub:
        txt(msp, sub, x, y - h / 2 - 4.0, h=1.8, layer="TEXT")


def sym_reducer(msp, x, y, w=8.0, h1=5.0, h2=3.0, layer="GAS_HP"):
    msp.add_lwpolyline([(x - w / 2, y - h1), (x - w / 2, y + h1), (x + w / 2, y + h2), (x + w / 2, y - h2), (x - w / 2, y - h1)], dxfattribs={"layer": layer})


def sym_instr(msp, x, y, code, num, px=None, py=None, plc=False, r=5.2):
    """EMSR-Kreis nach DIN EN 62424 / ISO 10628-2 (Kreis = Vor-Ort, Kreis+Strich = Leitwarte/SPS)."""
    msp.add_circle((x, y), r, dxfattribs={"layer": "INSTR"})
    if plc:
        msp.add_line((x - r, y), (x + r, y), dxfattribs={"layer": "INSTR"})
    txt(msp, code, x, y + 1.8, h=2.1, layer="INSTR")
    txt(msp, num, x, y - 2.0, h=1.9, layer="INSTR")
    if px is not None and py is not None:
        # Anschlusslinie zum Prozesspunkt (senkrecht/abgewinkelt)
        if abs(x - px) < 0.5 or abs(y - py) < 0.5:
            dx = px - x
            dy = py - y
            L = math.hypot(dx, dy)
            if L > r:
                msp.add_line((x + dx * r / L, y + dy * r / L), (px, py), dxfattribs={"layer": "INSTR"})
        else:
            msp.add_line((x, y - r if py < y else y + r), (x, py), dxfattribs={"layer": "INSTR"})
            msp.add_line((x, py), (px, py), dxfattribs={"layer": "INSTR"})


def flow_arrow(msp, x, y, dx=1, dy=0, layer="GAS_HP", sz=3.2):
    """Gefuellter / offener Stroemungspfeil."""
    if dx != 0:
        s = 1 if dx > 0 else -1
        msp.add_lwpolyline([(x - s * sz, y - sz * 0.55), (x + s * sz, y), (x - s * sz, y + sz * 0.55), (x - s * sz, y - sz * 0.55)], dxfattribs={"layer": layer})
    else:
        s = 1 if dy > 0 else -1
        msp.add_lwpolyline([(x - sz * 0.55, y - s * sz), (x, y + s * sz), (x + sz * 0.55, y - s * sz), (x - sz * 0.55, y - s * sz)], dxfattribs={"layer": layer})


def draw_gas_train(msp, y_gas, train_id, num_prefix, ww_prefix, reg_setpoint_str, is_duty=True):
    """Zeichnet eine vollstaendige 100%-Gasschiene + zugehoerigen Warmwasser-Heizkreis inkl. W-SAV & TCV."""
    # Y-Offsets fuer Warmwasser-Kreislauf der Schiene (groessere Abstaende -> 0 Textueberlappung!)
    y_ww_vl = y_gas - 44.0   # WW-Vorlauf 90 C
    y_ww_rl = y_gas - 74.0   # WW-Ruecklauf 70 C

    # Schienen-Titelbanner
    role = "BETRIEBSSCHIENE (100 %, Duty)" if is_duty else "RESERVESCHIENE (100 %, Hot Standby)"
    txt(msp, f"SCHIENE {train_id} - {role}  |  Sollwert {reg_setpoint_str}", 190, y_gas + 45, h=3.2, layer="TITLE", align=TextEntityAlignment.MIDDLE_LEFT)

    x_hv1 = 195.0
    x_flt = 250.0
    x_hx  = 345.0
    x_red = 412.0
    x_sav = 450.0
    x_mon = 505.0
    x_reg = 562.0
    x_sil = 608.0
    x_sbv = 638.0
    x_hv2 = 668.0

    # --- GASLEITUNG HD (PN 100, Rohrklasse G100-CS) ---
    msp.add_line((165, y_gas), (x_hv1 - 8.5, y_gas), dxfattribs={"layer": "GAS_HP"})
    sym_ball_valve(msp, x_hv1, y_gas, f"HV-{num_prefix}01", "DN 200 PN 100", "EQUIP")
    msp.add_line((x_hv1 + 8.5, y_gas), (x_flt - 10.0, y_gas), dxfattribs={"layer": "GAS_HP"})
    flow_arrow(msp, 222, y_gas, 1, 0, "GAS_HP")

    # Patronenfilter
    sym_filter(msp, x_flt, y_gas, f"F-{num_prefix}01", "DN 200 PN 100 | 5 um")
    sym_instr(msp, x_flt, y_gas + 31, "PDT", f"{num_prefix}01", plc=True)
    msp.add_lwpolyline([(x_flt - 14, y_gas), (x_flt - 14, y_gas + 31), (x_flt - 5.2, y_gas + 31)], dxfattribs={"layer": "INSTR"})
    msp.add_lwpolyline([(x_flt + 14, y_gas), (x_flt + 14, y_gas + 31), (x_flt + 5.2, y_gas + 31)], dxfattribs={"layer": "INSTR"})
    txt(msp, "PAH 0,5 bar", x_flt + 18, y_gas + 31, h=1.8, layer="INSTR", align=TextEntityAlignment.MIDDLE_LEFT)
    # Kondensatablass unten am Filter (Block & Bleed DN 25 -> TI-06)
    msp.add_line((x_flt, y_gas - 21), (x_flt, y_gas - 31), dxfattribs={"layer": "GAS_HP"})
    msp.add_line((x_flt, y_gas - 31), (x_flt + 15, y_gas - 31), dxfattribs={"layer": "GAS_HP"})
    txt(msp, f"Kondensat DN 25 (TI-06{train_id})", x_flt + 17, y_gas - 31, h=1.7, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)

    # Leitung Filter -> Vorwaermer + PT
    msp.add_line((x_flt + 10.0, y_gas), (x_hx - 38.5, y_gas), dxfattribs={"layer": "GAS_HP"})
    txt(msp, "200-G100-CS", 285, y_gas + 3.2, h=1.8, layer="GAS_HP")
    sym_instr(msp, 286, y_gas + 22, "PT", f"{num_prefix}01", px=286, py=y_gas, plc=True)

    # Rohrbündel-Gasvorwaermer W-101 / W-201
    sym_preheater(msp, x_hx, y_gas, f"W-{num_prefix}01", "910 kW | PN 100 beidseitig | DVGW G 499")

    # HD-Wasserschutz OBEN auf Vorwaermer-Mantel (Entgaser D-301/401 + WW-PSV 8 bar + PT 5 bar -> 0 Ueberlappung!)
    x_deg = x_hx + 16.0
    msp.add_line((x_deg, y_gas + 11), (x_deg, y_gas + 21), dxfattribs={"layer": "WW_VL"})
    rect(msp, x_deg - 4.5, y_gas + 21, x_deg + 4.5, y_gas + 29, "EQUIP")
    txt(msp, f"D-{ww_prefix}01", x_deg, y_gas + 25, h=1.7, layer="TITLE")
    txt(msp, f"Entgaser + PSV-{ww_prefix}01 (8 bar)", x_deg + 7, y_gas + 27, h=1.7, layer="SAFETY", align=TextEntityAlignment.MIDDLE_LEFT)
    sym_instr(msp, x_deg - 24, y_gas + 25, "PT", f"{ww_prefix}01", px=x_deg - 10, py=y_gas + 11, plc=True, r=4.3)
    txt(msp, "PAH 5 bar", x_deg - 24, y_gas + 32, h=1.6, layer="INSTR")

    # Leitung Vorwaermer -> Reduzierung -> SAV + TT vor Regler
    msp.add_line((x_hx + 38.5, y_gas), (x_red - 4, y_gas), dxfattribs={"layer": "GAS_HP"})
    sym_instr(msp, 396, y_gas + 17, "TT", f"{num_prefix}01", px=396, py=y_gas, plc=True, r=4.5)
    txt(msp, "T_vor", 396, y_gas + 24, h=1.7, layer="INSTR")
    sym_reducer(msp, x_red, y_gas, w=8.0, h1=4.5, h2=2.8, layer="GAS_HP")
    txt(msp, "200/100", x_red, y_gas - 7.5, h=1.8, layer="TEXT")
    msp.add_line((x_red + 4, y_gas), (x_sav - 8.5, y_gas), dxfattribs={"layer": "GAS_HP"})
    txt(msp, "100-G100-CS", 431, y_gas + 3.0, h=1.7, layer="GAS_HP")

    # SAV SDV-101 / SDV-201
    sym_sav(msp, x_sav, y_gas, f"SDV-{num_prefix}01 (SAV)", "HON 711 DN100 | p_do=34,0 bar")
    sym_instr(msp, x_sav, y_gas + 31, "ZSC", f"{num_prefix}01", px=x_sav, py=y_gas + 15.5, plc=True, r=4.5)
    msp.add_line((x_sav + 8.5, y_gas), (x_mon - 9.0, y_gas), dxfattribs={"layer": "GAS_HP"})

    # Monitor-Regler PCV-101M / 201M
    sym_regulator(msp, x_mon, y_gas, f"PCV-{num_prefix}01M", "Monitor HON 512 | 31,5 bar")
    msp.add_line((x_mon + 9.0, y_gas), (x_reg - 9.0, y_gas), dxfattribs={"layer": "GAS_HP"})

    # Arbeitsregler PCV-101 / 201 (Low-Noise erweitert DN 100/200)
    sym_regulator(msp, x_reg, y_gas, f"PCV-{num_prefix}01", f"HON 512 DN100/200 | {reg_setpoint_str}", expanded=True)
    msp.add_line((x_reg + 9.0, y_gas), (x_sil - 9.5, y_gas), dxfattribs={"layer": "GAS_HP"})

    # Inline-Schalldaempfer S-101/201 + SPEC BREAK PN 100 -> PN 40
    sym_silencer(msp, x_sil, y_gas, f"S-{num_prefix}01", "Schalld. -10 dB")
    msp.add_line((x_sil + 10.5, y_gas - 12), (x_sil + 10.5, y_gas + 12), dxfattribs={"layer": "BOUNDARY"})
    txt(msp, "PN100|PN40", x_sil + 10.5, y_gas - 15.0, h=1.7, layer="BOUNDARY")

    # --- GASLEITUNG ND (PN 40, Rohrklasse G40-CS + 50 mm Akustikdaemmung) ---
    msp.add_line((x_sil + 9.5, y_gas), (x_hv2 - 8.5, y_gas), dxfattribs={"layer": "GAS_LP"})
    txt(msp, "200-G40-CS (ged.)", 644, y_gas - 4.5, h=1.7, layer="GAS_LP")

    # Messleitungen (Impulsleitungen) sauber unterhalb ohne Ueberkreuzung der Armaturen
    x_imp = 626.0
    msp.add_lwpolyline([(x_imp, y_gas), (x_imp, y_gas - 21), (x_sav, y_gas - 21), (x_sav, y_gas - 5.5)], dxfattribs={"layer": "SIGNAL"})
    msp.add_line((x_mon, y_gas - 21), (x_mon, y_gas - 5.5), dxfattribs={"layer": "SIGNAL"})
    msp.add_line((x_reg, y_gas - 21), (x_reg, y_gas - 6.0), dxfattribs={"layer": "SIGNAL"})
    txt(msp, "Mess-/Impulsleitungen (p2)", 534, y_gas - 24.0, h=1.8, layer="SIGNAL")

    # SBV PSV-101 / 201 + Ausblasekamin TI-05
    msp.add_line((x_sbv, y_gas), (x_sbv, y_gas + 15.5), dxfattribs={"layer": "GAS_VENT"})
    sym_psv(msp, x_sbv, y_gas + 21, f"PSV-{num_prefix}01 (SBV)", "32,5 bar")
    msp.add_lwpolyline([(x_sbv + 5.5, y_gas + 21), (x_sbv + 18, y_gas + 21), (x_sbv + 18, y_gas + 36)], dxfattribs={"layer": "GAS_VENT"})
    flow_arrow(msp, x_sbv + 18, y_gas + 34, 0, 1, "GAS_VENT", sz=2.5)
    txt(msp, f"Ausblasekamin TI-05{train_id} (+3,8 m)", x_sbv + 20, y_gas + 35, h=1.8, layer="GAS_VENT", align=TextEntityAlignment.MIDDLE_LEFT)

    # ND-Instrumentierung PT, TT
    sym_instr(msp, 694, y_gas + 22, "PT", f"{num_prefix}02", px=694, py=y_gas, plc=True, r=4.8)
    sym_instr(msp, 711, y_gas + 22, "TT", f"{num_prefix}02", px=711, py=y_gas, plc=True, r=4.8)
    txt(msp, "T2 >= 5 C", 711, y_gas + 29.5, h=1.8, layer="INSTR")

    # Schienen-Ausgangskugelhahn HV-102 / 202
    sym_ball_valve(msp, x_hv2, y_gas, f"HV-{num_prefix}02", "DN 200 PN 40", "EQUIP")
    msp.add_line((x_hv2 + 8.5, y_gas), (725, y_gas), dxfattribs={"layer": "GAS_LP"})
    flow_arrow(msp, 684, y_gas, 1, 0, "GAS_LP")

    # Entspannungs- & Inertisierungsstutzen
    msp.add_line((218, y_gas), (218, y_gas + 14), dxfattribs={"layer": "GAS_VENT"})
    txt(msp, "N2 / Entsp. DN25", 218, y_gas + 16.5, h=1.7, layer="GAS_VENT")

    # --- WARMWASSERKREISLAUF 90 / 70 C JE SCHIENE (SAUBER ENTZERRT, 0 UEBERLAPPUNG) ---
    x_ww_hv = 212.0
    x_wsav_v = 344.0
    x_wsav_r = 324.0
    x_tcv = 266.0

    # Vorlauf 90 C (rot): Sammler x=139 -> HV-301/401 (x=212) -> W-SAV VL (x=344) -> hoch zu Vorwaermer (x=368)
    msp.add_line((139, y_ww_vl), (x_ww_hv - 6.5, y_ww_vl), dxfattribs={"layer": "WW_VL"})
    sym_ball_valve(msp, x_ww_hv, y_ww_vl, f"HV-{ww_prefix}01", "DN80 PN16", "WW_VL", sz=5.0)
    msp.add_line((x_ww_hv + 6.5, y_ww_vl), (x_wsav_v - 7.5, y_ww_vl), dxfattribs={"layer": "WW_VL"})
    flow_arrow(msp, 282, y_ww_vl, 1, 0, "WW_VL", sz=2.5)
    txt(msp, "WW-VL 90 C (80-W16-CS)", 282, y_ww_vl + 4.2, h=1.8, layer="WW_VL")

    sym_sav(msp, x_wsav_v, y_ww_vl, f"SDV-{ww_prefix}01A (W-SAV)", "HON 790 DN80 | 6 bar", "SAFETY", sz=5.5)
    msp.add_line((x_wsav_v + 8.5, y_ww_vl - 7), (x_wsav_v + 8.5, y_ww_vl + 7), dxfattribs={"layer": "BOUNDARY"})
    txt(msp, "PN16|PN100", x_wsav_v + 12, y_ww_vl - 5.5, h=1.6, layer="BOUNDARY", align=TextEntityAlignment.MIDDLE_LEFT)
    msp.add_lwpolyline([(x_wsav_v + 7.5, y_ww_vl), (368, y_ww_vl), (368, y_gas - 11)], dxfattribs={"layer": "WW_VL"})
    sym_flange(msp, 368, y_gas - 12.5, False, "EQUIP", sz=3.5)

    # Ruecklauf 70 C (blau): Vorwaermer RL (x=344, y_gas-11) -> runter auf y_ww_rl -> W-SAV RL (x=324) -> TCV (x=266) -> HV (x=212) -> Sammler (x=148)
    # Achtung: Vorwaermer-Abgang bei x=322? Noch besser: Vorwaermer RL bei x=322 -> senkrecht runter bis y_ww_rl -> nach links durch W-SAV RL bei x=304 (keine Kreuzung mit SDV-301A!)
    msp.add_lwpolyline([(322, y_gas - 11), (322, y_ww_rl), (311.5, y_ww_rl)], dxfattribs={"layer": "WW_RL"})
    sym_flange(msp, 322, y_gas - 12.5, False, "EQUIP", sz=3.5)
    # Spec Break PN100|PN16 rechts neben W-SAV RL
    msp.add_line((312, y_ww_rl - 7), (312, y_ww_rl + 7), dxfattribs={"layer": "BOUNDARY"})
    sym_sav(msp, 304, y_ww_rl, f"SDV-{ww_prefix}01B (W-SAV)", "HON 790 DN80 | 6 bar", "SAFETY", sz=5.5)
    msp.add_line((296.5, y_ww_rl), (x_tcv + 6.0, y_ww_rl), dxfattribs={"layer": "WW_RL"})
    sym_control_valve(msp, x_tcv, y_ww_rl, f"TCV-{ww_prefix}01", "DN65 Kvs63")
    msp.add_line((x_tcv - 6.0, y_ww_rl), (x_ww_hv + 6.5, y_ww_rl), dxfattribs={"layer": "WW_RL"})
    sym_ball_valve(msp, x_ww_hv, y_ww_rl, f"HV-{ww_prefix}02", "DN80 PN16", "WW_RL", sz=5.0)
    msp.add_line((x_ww_hv - 6.5, y_ww_rl), (150, y_ww_rl), dxfattribs={"layer": "WW_RL"})
    flow_arrow(msp, 180, y_ww_rl, -1, 0, "WW_RL", sz=2.5)
    txt(msp, "WW-RL 70 C (80-W16-CS)", 180, y_ww_rl - 5.0, h=1.8, layer="WW_RL")

    # Kaskaden-Regelsignal TT-102/202 -> TCV-301/401
    msp.add_lwpolyline([(711, y_gas + 26.8), (711, y_gas + 39), (470, y_gas + 39)], dxfattribs={"layer": "SIGNAL"})
    txt(msp, f"Kaskade TIC -> TCV-{ww_prefix}01 (Soll T2 >= 5 C)", 565, y_gas + 41.5, h=1.8, layer="SIGNAL")
    msp.add_lwpolyline([(x_tcv, y_ww_rl + 11.5), (x_tcv, y_ww_rl + 16), (x_tcv + 14, y_ww_rl + 16)], dxfattribs={"layer": "SIGNAL"})
    txt(msp, f"TIC von TT-{num_prefix}02", x_tcv + 15.5, y_ww_rl + 16, h=1.6, layer="SIGNAL", align=TextEntityAlignment.MIDDLE_LEFT)


def build_pid():
    doc, msp = setup_doc()
    draw_frame_and_titleblock(
        msp,
        doc_no="GDRA-RIN-02-PID-001",
        title_de="R&I-FLIESSBILD (P&ID) - GDRA RINCHNACH",
        subtitle_de="2 x 100 % GDRA 40-60/30 bar(ue) | WW 90/70 C & W-SAV",
        scale_str="ohne Massstab",
    )

    # Titelzeile oben links
    txt(msp, "GASDRUCKREGELANLAGE (GDRA) RINCHNACH - R&I-FLIESSBILD (DIN EN ISO 10628-2)", 30, 573, h=4.5, layer="TITLE", align=TextEntityAlignment.MIDDLE_LEFT)
    txt(msp, "Medium: Erdgas H (DVGW G 260) | 5-15 kg/s (23.080-69.240 Nm3/h) | p1=40-60 bar(ue), T1=0-15 C -> p2=30 bar(ue), T2>=5 C | WW 90/70 C (40 % MEG)", 30, 566, h=2.5, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)

    # =========================================================================
    # SKID-GRENZE (BATTERY LIMIT) - MAGENTA STRich-PUNKT-RAHMEN
    # =========================================================================
    rect(msp, 155, 118, 725, 550, "BOUNDARY")
    txt(msp, "SKID-GRENZE / LIEFERUMFANG SKID-MODULE A & B (VORGEFERTIGT, 2 x 2,40 m BREITE)", 440, 554, h=2.7, layer="BOUNDARY")
    # Trennlinie zwischen Modul A (unten) und Modul B (oben)
    msp.add_line((155, 342), (725, 342), dxfattribs={"layer": "BOUNDARY"})
    txt(msp, "MODUL-TRENNFUGE (Schiene B oben / Schiene A unten - Flanschverbindung Vor-Ort)", 440, 345, h=2.0, layer="BOUNDARY")

    # =========================================================================
    # EINGANGSSEITE (LINKS: TI-01 UNTERIRDISCH -> IS-001 -> HV-001 -> VERTEILER)
    # =========================================================================
    y_mid = 342.0
    y_B = 472.0  # Schiene B (oben)
    y_A = 248.0  # Schiene A (unten)

    # Tie-in TI-01 Fahne
    rect(msp, 28, y_mid - 7, 66, y_mid + 7, "GAS_HP")
    txt(msp, "TI-01 GAS EIN", 47, y_mid + 2.5, h=2.4, layer="TITLE")
    txt(msp, "DN 200 PN 100", 47, y_mid - 2.8, h=1.9, layer="TEXT")
    txt(msp, "Unterirdisch -1,2 m", 47, y_mid - 10.5, h=1.8, layer="TEXT")
    txt(msp, "40-60 bar(ue) | 0-15 C", 47, y_mid - 14.0, h=1.8, layer="TEXT")
    msp.add_line((66, y_mid), (84, y_mid), dxfattribs={"layer": "GAS_HP"})
    flow_arrow(msp, 75, y_mid, 1, 0, "GAS_HP")
    # Erdreich-Symbol
    msp.add_line((78, y_mid - 12), (78, y_mid + 12), dxfattribs={"layer": "GRID"})
    txt(msp, "Erduebergang", 78, y_mid + 15, h=1.7, layer="GRID")

    # KKS IS-001
    sym_kks_joint(msp, 92, y_mid, "IS-001", "KKS DN200")
    msp.add_line((96, y_mid), (114, y_mid), dxfattribs={"layer": "GAS_HP"})

    # Haupt-Eingangskugelhahn HV-001
    sym_ball_valve(msp, 124, y_mid, "HV-001", "DN 200 PN 100")
    msp.add_line((132.5, y_mid), (165, y_mid), dxfattribs={"layer": "GAS_HP"})
    # Eingangs-PT & TT
    sym_instr(msp, 108, y_mid + 26, "PT", "001", px=108, py=y_mid, plc=True)
    sym_instr(msp, 144, y_mid + 26, "TT", "001", px=144, py=y_mid, plc=True)

    # Eingangs-Verteilerbalken (x=165 von y_A bis y_B)
    msp.add_line((165, y_A), (165, y_B), dxfattribs={"layer": "GAS_HP"})
    sym_flange_pair(msp, 165, y_mid, vertical=False, layer="EQUIP", sz=4.5)

    # =========================================================================
    # SCHIENE B (OBEN) & SCHIENE A (UNTEN) - 2 x 100 % REDUNDANT
    # =========================================================================
    draw_gas_train(msp, y_B, "B", "2", "4", "29,2 bar(ue)", is_duty=False)
    draw_gas_train(msp, y_A, "A", "1", "3", "30,0 bar(ue)", is_duty=True)

    # =========================================================================
    # AUSGANGSSEITE (RECHTS: SAMMLER -> HV-002 -> IS-002 -> TI-02 UNTERIRDISCH)
    # =========================================================================
    msp.add_line((725, y_A), (725, y_B), dxfattribs={"layer": "GAS_LP"})
    sym_flange_pair(msp, 725, y_mid, vertical=False, layer="EQUIP", sz=4.5)
    msp.add_line((725, y_mid), (748, y_mid), dxfattribs={"layer": "GAS_LP"})
    sym_instr(msp, 738, y_mid + 26, "PT", "002", px=738, py=y_mid, plc=True)
    sym_instr(msp, 738, y_mid - 26, "TT", "002", px=738, py=y_mid, plc=True)

    # Haupt-Ausgangskugelhahn HV-002
    sym_ball_valve(msp, 758, y_mid, "HV-002", "DN 250 PN 40")
    msp.add_line((766.5, y_mid), (781, y_mid), dxfattribs={"layer": "GAS_LP"})

    # KKS IS-002
    sym_kks_joint(msp, 787, y_mid, "IS-002", "KKS DN250")
    msp.add_line((791, y_mid), (806, y_mid), dxfattribs={"layer": "GAS_LP"})
    flow_arrow(msp, 799, y_mid, 1, 0, "GAS_LP")

    # Tie-in TI-02 Fahne
    rect(msp, 806, y_mid - 11, 829, y_mid + 11, "GAS_LP")
    txt(msp, "TI-02", 817.5, y_mid + 6, h=2.4, layer="TITLE")
    txt(msp, "GAS AUS", 817.5, y_mid + 1.5, h=2.0, layer="TITLE")
    txt(msp, "DN 250", 817.5, y_mid - 3.0, h=1.8, layer="TEXT")
    txt(msp, "30 bar(ue)", 817.5, y_mid - 7.0, h=1.8, layer="TEXT")
    txt(msp, "T2 >= 5 C | -1,2 m", 812, y_mid - 15.5, h=1.7, layer="TEXT")

    # =========================================================================
    # WARMWASSER-HAUPTSAMMLER & LIEFERGRENZE GEGENFLANSCH (TI-03 / TI-04)
    # =========================================================================
    msp.add_line((139, 138), (139, y_B - 44), dxfattribs={"layer": "WW_VL"})
    msp.add_line((150, 148), (150, y_B - 74), dxfattribs={"layer": "WW_RL"})

    msp.add_line((139, 138), (139, 102), dxfattribs={"layer": "WW_VL"})
    sym_flange_pair(msp, 139, 118, vertical=False, layer="BOUNDARY", sz=5.5, gap=2.2)
    flow_arrow(msp, 139, 110, 0, 1, "WW_VL", sz=2.5)
    sym_ball_valve(msp, 139, 132, "HV-300", "", "WW_VL", sz=4.2, vertical=True, label_side="left")

    msp.add_line((150, 148), (150, 102), dxfattribs={"layer": "WW_RL"})
    sym_flange_pair(msp, 150, 118, vertical=False, layer="BOUNDARY", sz=5.5, gap=2.2)
    flow_arrow(msp, 150, 110, 0, -1, "WW_RL", sz=2.5)
    sym_ball_valve(msp, 150, 146, "HV-400", "", "WW_RL", sz=4.2, vertical=True, label_side="right")

    # Hervorhebung LIEFERGRENZE WARMWASSER
    rect(msp, 28, 74, 185, 102, "BOUNDARY")
    txt(msp, "LIEFERGRENZE (BATTERY LIMIT) WARMWASSER", 106.5, 97.5, h=2.5, layer="BOUNDARY")
    txt(msp, "TI-03 Vorlauf 90 C  |  TI-04 Ruecklauf 70 C (DN 100 PN 16)", 106.5, 91.5, h=2.1, layer="TITLE")
    txt(msp, "Gegenflansch nach wasserseitiger Druckabsicherung (W-SAV)", 106.5, 85.8, h=2.0, layer="TEXT")
    txt(msp, "Medium: Wasser/Glykol 40 Gew.-% (-23,8 C) | max. 43,2 m3/h | dp >= 1,5 bar", 106.5, 80.0, h=1.9, layer="TEXT")

    # =========================================================================
    # LEGENDE, PROZESSDATEN-TABELLE & SICHERHEITSHINWEISE (UNTEN LINKS/MITTE)
    # =========================================================================
    # 1) Legende (x = 195..450, y = 16..106)
    rect(msp, 195, 16, 450, 106, "BORDER")
    msp.add_line((195, 97), (450, 97), dxfattribs={"layer": "BORDER"})
    txt(msp, "LEGENDE & SYMBOLE (DIN EN ISO 10628-2)", 322.5, 101.5, h=2.7, layer="TITLE")

    # Symbol-Eintraege links in Legende
    leg_items_l = [
        ("GAS_HP", "Erdgas H Hochdruck (40-60 bar, PN 100, G100-CS)"),
        ("GAS_LP", "Erdgas H Niederdruck (30 bar, PN 40, G40-CS)"),
        ("GAS_VENT", "Entspannung / SBV-Abblasung / N2-Inertisierung"),
        ("WW_VL", "Warmwasser-Vorlauf 90 C (Wasser/MEG 40 %)"),
        ("WW_RL", "Warmwasser-Ruecklauf 70 C (Wasser/MEG 40 %)"),
        ("SIGNAL", "EMSR-Wirk-/Impulsleitung (4-20 mA HART / pneum.)"),
        ("BOUNDARY", "Skid- / Liefergrenze (Battery Limit) & Spec Break"),
    ]
    for i, (lyr, desc) in enumerate(leg_items_l):
        yl = 91.0 - i * 10.5
        msp.add_line((202, yl), (222, yl), dxfattribs={"layer": lyr})
        txt(msp, desc, 226, yl, h=2.0, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)

    # Symbol-Kuerzel rechts in Legende
    leg_items_r = [
        ("HV", "Absperrkugelhahn (DBB, Fire-Safe)"),
        ("SDV", "Sicherheitsabsperrventil (Gas-SAV / W-SAV)"),
        ("PCV", "Gasdruckregelgeraet / Monitor (HON 512)"),
        ("PSV", "Sicherheitsabblaseventil (SBV / WW-PSV)"),
        ("TCV", "WW-Temperaturregelventil (Fail-Open)"),
        ("F / W / S", "Patronenfilter / Vorwaermer / Schalldaempfer"),
        ("IS / D", "KKS-Isolierstueck / WW-Entgasungstopf"),
    ]
    for i, (code, desc) in enumerate(leg_items_r):
        yl = 91.0 - i * 10.5
        txt(msp, code, 355, yl, h=2.1, layer="TITLE", align=TextEntityAlignment.MIDDLE_LEFT)
        txt(msp, desc, 373, yl, h=1.9, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)

    # 2) Auslegungs- & Druckstaffelungsbox (x = 456..645, y = 16..106)
    rect(msp, 456, 16, 645, 106, "BORDER")
    msp.add_line((456, 97), (645, 97), dxfattribs={"layer": "BORDER"})
    txt(msp, "DRUCKSTAFFELUNG & AUSLEGUNGSDATEN (DVGW G 491 / G 499)", 550.5, 101.5, h=2.4, layer="TITLE")
    notes = [
        "Auslegung Gas HD: MOPu=60 bar | DPu=63 bar | PN 100 | TS=-20/+100 C",
        "Auslegung Gas ND: p2=30 bar | DPd=40 bar | PN 40 | TS=-20/+80 C",
        "Druckstaffelung: Regler B 29,2 < Regler A 30,0 < Monitor 31,5 bar",
        "Absicherung: SBV 32,5 < SAV OPSO 34,0 bar (max 34,85 < MIPd)",
        "Vorwaermung: Q_net=784 kW (Fall A) | Q_spec=910 kW je Schiene",
        "W-SAV (HON 790): Ansprechdruck 6,0 bar | WW-PSV: 8,0 bar",
        "ATEX: Zone 2 um Flansche/Armaturen; Zone 1 an Ausblaseoeffnungen",
        "Schall: HON 512 Low-Noise + S-101/201 + 50 mm Daemmung <= 64 dB(A)@1m",
    ]
    for i, line in enumerate(notes):
        txt(msp, line, 461, 91.5 - i * 9.5, h=1.95, layer="TEXT", align=TextEntityAlignment.MIDDLE_LEFT)

    out_dxf = ROOT / "02_fliessbild" / "ri_fliessbild.dxf"
    doc.saveas(out_dxf)
    print(f"[OK] DXF erstellt: {out_dxf}")
    return out_dxf


if __name__ == "__main__":
    build_pid()
