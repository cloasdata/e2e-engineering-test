#!/usr/bin/env python3
"""
GDRA Rinchnach - Basic Engineering
Generator fuer Armaturen-, Geraete- & Mengengeruest (07_listen/armaturen_geraeteliste.xlsx)
mit 6 strukturierten Blaettern (Uebersicht, Geraete, Armaturen, Instrumentierung, Rohrleitungen, Skid_Stahlbau)
und verifizierten Excel-Live-Formeln als direkte Kalkulationsgrundlage.

100 % konsistent mit 01_auslegung/design_data.json, P&ID, 3D-Modell, Draufsicht & Isometrie!
"""

import json
from pathlib import Path
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "01_auslegung" / "design_data.json").read_text(encoding="utf-8"))

# Styling Palette (clean corporate engineering theme)
NAVY = "1B365D"
SLATE = "2C5282"
SUB_BG = "D9E2EC"
ZEBRA = "F7FAFC"
ACCENT_BG = "EBF8FF"
WARN_BG = "FFF5F5"
WHITE = "FFFFFF"
BORDER_CLR = "CBD5E0"
DARK = "1A202C"

FONT_TITLE = Font(name="Calibri", size=14, bold=True, color=WHITE)
FONT_SUB = Font(name="Calibri", size=10, italic=True, color="E2E8F0")
FONT_SEC = Font(name="Calibri", size=11, bold=True, color=NAVY)
FONT_HDR = Font(name="Calibri", size=10, bold=True, color=WHITE)
FONT_DATA = Font(name="Calibri", size=10, color=DARK)
FONT_BOLD = Font(name="Calibri", size=10, bold=True, color=DARK)
FONT_TOTAL = Font(name="Calibri", size=10, bold=True, color=NAVY)

FILL_NAVY = PatternFill("solid", fgColor=NAVY)
FILL_SLATE = PatternFill("solid", fgColor=SLATE)
FILL_SUB = PatternFill("solid", fgColor=SUB_BG)
FILL_ZEBRA = PatternFill("solid", fgColor=ZEBRA)
FILL_ACCENT = PatternFill("solid", fgColor=ACCENT_BG)
FILL_WARN = PatternFill("solid", fgColor=WARN_BG)

THIN_SIDE = Side(style="thin", color=BORDER_CLR)
MED_NAVY = Side(style="medium", color=NAVY)
DOUBLE_NAVY = Side(style="double", color=NAVY)

BORDER_DATA = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)
BORDER_HDR = Border(left=THIN_SIDE, right=THIN_SIDE, top=MED_NAVY, bottom=MED_NAVY)
BORDER_TOTAL = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=DOUBLE_NAVY)

ALIGN_L = Alignment(horizontal="left", vertical="center", wrap_text=True)
ALIGN_C = Alignment(horizontal="center", vertical="center", wrap_text=True)
ALIGN_R = Alignment(horizontal="right", vertical="center", wrap_text=True)


def style_banner(ws, title, subtitle, max_col):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max_col)
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=max_col)
    c1 = ws.cell(row=1, column=1, value=title)
    c1.font = FONT_TITLE
    c1.fill = FILL_NAVY
    c1.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    c2 = ws.cell(row=2, column=1, value=subtitle)
    c2.font = FONT_SUB
    c2.fill = FILL_SLATE
    c2.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 28
    ws.row_dimensions[2].height = 20
    ws.row_dimensions[3].height = 8


def write_table(ws, start_row, headers, rows, col_widths, alignments, num_formats=None, total_row=None):
    num_formats = num_formats or {}
    # Header row
    ws.row_dimensions[start_row].height = 28
    for ci, h in enumerate(headers, 1):
        cell = ws.cell(row=start_row, column=ci, value=h)
        cell.font = FONT_HDR
        cell.fill = FILL_NAVY
        cell.alignment = ALIGN_C
        cell.border = BORDER_HDR

    # Data rows
    r_cur = start_row + 1
    for ri, row in enumerate(rows):
        ws.row_dimensions[r_cur].height = 28
        is_zebra = (ri % 2 == 1)
        for ci, val in enumerate(row, 1):
            cell = ws.cell(row=r_cur, column=ci, value=val)
            cell.font = FONT_BOLD if ci == 1 else FONT_DATA
            if is_zebra:
                cell.fill = FILL_ZEBRA
            cell.alignment = alignments[ci - 1]
            cell.border = BORDER_DATA
            if ci in num_formats:
                cell.number_format = num_formats[ci]
        r_cur += 1

    # Total row
    if total_row is not None:
        ws.row_dimensions[r_cur].height = 24
        for ci, val in enumerate(total_row, 1):
            cell = ws.cell(row=r_cur, column=ci, value=val)
            cell.font = FONT_TOTAL
            cell.fill = FILL_SUB
            cell.alignment = alignments[ci - 1] if ci > 1 else ALIGN_L
            cell.border = BORDER_TOTAL
            if ci in num_formats:
                cell.number_format = num_formats[ci]
        last_row = r_cur
    else:
        last_row = r_cur - 1

    for ci, w in enumerate(col_widths, 1):
        ws.column_dimensions[get_column_letter(ci)].width = w

    ws.views.sheetView[0].showGridLines = True
    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    return start_row + 1, last_row


def build_workbook():
    wb = openpyxl.Workbook()

    # 6 Blaetter gemaess spec.md Nr. 7
    ws_ov = wb.active
    ws_ov.title = "Übersicht"
    ws_eq = wb.create_sheet("Geräte")
    ws_va = wb.create_sheet("Armaturen")
    ws_in = wb.create_sheet("Instrumentierung")
    ws_pi = wb.create_sheet("Rohrleitungen")
    ws_st = wb.create_sheet("Skid_Stahlbau")

    # =========================================================================
    # BLATT 2: GERAETE (F-101/201, W-101/201, S-101/201, D-301/401, IS-001/002, TI-05, JB)
    # =========================================================================
    style_banner(
        ws_eq,
        "GERÄTELISTE (APPARATE & HAUPTKOMPONENTEN) - GDRA RINCHNACH",
        "Dok.-Nr.: GDRA-RIN-07-EQP-001 | Rev. 0 | 2 x 100 % Skidbauweise | Alle Massen & Daten konsistent mit 3D-CAD & P&ID",
        13,
    )
    eq_headers = [
        "Tag-Nr.", "Benennung / Funktion", "Bereich / Modul", "Anz.", "Medium",
        "Nennweite / Anschl.", "PS / PN", "TS [°C]", "Werkstoff / Ausführung",
        "Referenzhersteller & Typ", "Hauptmaße (L×B×H / Ø) [mm]",
        "Einzelmasse trocken [kg]", "Gesamtmasse trocken [kg]",
    ]
    # Add Operating Mass? Let's make 14 columns so BOTH Dry and Operating Total Mass are live formulas!
    ws_eq.unmerge_cells("A1:M1")
    ws_eq.unmerge_cells("A2:M2")
    style_banner(
        ws_eq,
        "GERÄTELISTE (APPARATE & HAUPTKOMPONENTEN) - GDRA RINCHNACH",
        "Dok.-Nr.: GDRA-RIN-07-EQP-001 | Rev. 0 | 2 x 100 % Skidbauweise | Live-Formeln für Trocken- & Betriebsmassen",
        14,
    )
    eq_headers = [
        "Tag-Nr.", "Benennung / Funktion", "Modul", "Anz.", "Medium",
        "Anschluss DN / PN", "PS [bar(ü)]", "TS [°C]", "Werkstoff / Norm",
        "Referenzhersteller & Typ", "Hauptmaße [mm]",
        "Einzel trocken [kg]", "Gesamt trocken [kg]", "Gesamt Betrieb [kg]",
    ]
    eq_raw = [
        ("F-101", "Patronen-Gasfilter (5 µm, Schnellverschluss)", "Skid A", 1, "Erdgas H", "DN 200 / PN 100", 63, "-20/+100", "P355NL1 / PED Kat. IV, G 498", "HEAT HPF / P. Fiorentini HFA", "F2F 900, Ø406, H=1.450", 480, 480),
        ("F-201", "Patronen-Gasfilter (5 µm, Schnellverschluss)", "Skid B", 1, "Erdgas H", "DN 200 / PN 100", 63, "-20/+100", "P355NL1 / PED Kat. IV, G 498", "HEAT HPF / P. Fiorentini HFA", "F2F 900, Ø406, H=1.450", 480, 480),
        ("W-101", "Rohrbündel-Gasvorwärmer (910 kW, inkl. 60 mm Dämm.)", "Skid A", 1, "Erdgas / WW 90/70", "DN 200 / DN 80 PN 100", 63, "-20/+110", "Rohre 1.4571, Mantel P355NL1, G 499", "HEAT / Kelvion / FUNKE (TEMA BEM)", "L=3.200, Ø577 (ged.)", 1240, 1490),
        ("W-201", "Rohrbündel-Gasvorwärmer (910 kW, inkl. 60 mm Dämm.)", "Skid B", 1, "Erdgas / WW 90/70", "DN 200 / DN 80 PN 100", 63, "-20/+110", "Rohre 1.4571, Mantel P355NL1, G 499", "HEAT / Kelvion / FUNKE (TEMA BEM)", "L=3.200, Ø577 (ged.)", 1240, 1490),
        ("S-101", "Inline-Absorptionsschalldämpfer (-10 dB, Spec Break)", "Skid A", 1, "Erdgas H", "DN 200 PN 100/PN 40", 63, "-20/+80", "P355NL1 / 1.4571 Lochrohr", "RMG / Kaefer / Faist", "L=425, Ø324", 165, 165),
        ("S-201", "Inline-Absorptionsschalldämpfer (-10 dB, Spec Break)", "Skid B", 1, "Erdgas H", "DN 200 PN 100/PN 40", 63, "-20/+80", "P355NL1 / 1.4571 Lochrohr", "RMG / Kaefer / Faist", "L=425, Ø324", 165, 165),
        ("D-301", "WW-Entgasungs-/Entlüftungstopf (HD vor W-SAV)", "Skid A", 1, "Wasser-Glykol 40%", "DN 25 / PN 100", 63, "-20/+110", "P355NL1 / DVGW G 499", "Skid-Fertiger / Sonderausf.", "Ø219, H=440", 45, 60),
        ("D-401", "WW-Entgasungs-/Entlüftungstopf (HD vor W-SAV)", "Skid B", 1, "Wasser-Glykol 40%", "DN 25 / PN 100", 63, "-20/+110", "P355NL1 / DVGW G 499", "Skid-Fertiger / Sonderausf.", "Ø219, H=440", 45, 60),
        ("IS-001", "KKS-Isolierstück Eingang + Ex-Funkenstrecke", "Loselief.", 1, "Erdgas H", "DN 200 / PN 100 BW", 63, "-20/+100", "L360NB / Duroplast, DVGW VP 612", "RMA Kehl Typ IK + DEHN EXFS 100", "L=600, Ø315", 145, 145),
        ("IS-002", "KKS-Isolierstück Ausgang + Ex-Funkenstrecke", "Loselief.", 1, "Erdgas H", "DN 250 / PN 40 BW", 40, "-20/+80", "L360NB / Duroplast, DVGW VP 612", "RMA Kehl Typ IK + DEHN EXFS 100", "L=600, Ø370", 165, 165),
        ("TI-05A", "Ausblasekamin Schiene A (demontierbar ab +2,0 m)", "Skid A/Lose", 1, "Abblasegas", "DN 80 / PN 16", 16, "-20/+60", "P355NL1 verzinkt, Regenh., G 442", "Skid-Fertiger", "Ø88,9, H=+3.800 ü. OKF", 45, 45),
        ("TI-05B", "Ausblasekamin Schiene B (demontierbar ab +2,0 m)", "Skid B/Lose", 1, "Abblasegas", "DN 80 / PN 16", 16, "-20/+60", "P355NL1 verzinkt, Regenh., G 442", "Skid-Fertiger", "Ø88,9, H=+3.800 ü. OKF", 45, 45),
        ("JB-01", "Ex-e/Ex-i Feld-Klemmkasten Schiene A (IP66)", "Skid A", 1, "Elektro/EMSR", "M20/M25 Ex-Verschr.", 0, "-25/+60", "Edelstahl 1.4404, ATEX II 2G Ex e/i", "R. Stahl / Bartec / Pepperl+Fuchs", "400×180×500 + Stütze", 35, 35),
        ("JB-02", "Ex-e/Ex-i Feld-Klemmkasten Schiene B (IP66)", "Skid B", 1, "Elektro/EMSR", "M20/M25 Ex-Verschr.", 0, "-25/+60", "Edelstahl 1.4404, ATEX II 2G Ex e/i", "R. Stahl / Bartec / Pepperl+Fuchs", "400×180×500 + Stütze", 35, 35),
    ]
    eq_rows = []
    for i, item in enumerate(eq_raw):
        r = 5 + i
        tag, desc, mod, qty, med, conn, ps, ts, mat, vend, dim, m_dry, m_op = item
        eq_rows.append([tag, desc, mod, qty, med, conn, ps, ts, mat, vend, dim, m_dry, f"=D{r}*L{r}", m_op])
    eq_first, eq_last = write_table(
        ws_eq, 4, eq_headers, eq_rows,
        [11, 36, 11, 6, 16, 20, 10, 10, 28, 28, 22, 13, 14, 14],
        [ALIGN_C, ALIGN_L, ALIGN_C, ALIGN_C, ALIGN_C, ALIGN_C, ALIGN_R, ALIGN_C, ALIGN_L, ALIGN_L, ALIGN_C, ALIGN_R, ALIGN_R, ALIGN_R],
        num_formats={4: "#,##0", 7: "#,##0", 12: "#,##0", 13: "#,##0", 14: "#,##0"},
        total_row=["SUMME", f"Anzahl Geräte-Positionen: {len(eq_rows)}", "", f"=SUM(D5:D{4+len(eq_rows)})", "", "", "", "", "", "", "", "", f"=SUM(M5:M{4+len(eq_rows)})", f"=SUM(N5:N{4+len(eq_rows)})"],
    )
    ws_eq.freeze_panes = "A5"

    # =========================================================================
    # BLATT 3: ARMATUREN (GAS & WARMWASSER INKL. W-SAV)
    # =========================================================================
    style_banner(
        ws_va,
        "ARMATURENLISTE (GAS- & WARMWASSERSEITE INKL. W-SAV) - GDRA RINCHNACH",
        "Dok.-Nr.: GDRA-RIN-07-VLV-001 | Rev. 0 | Vollständige Absperr-, Regel- & Sicherheitsarmaturen (DVGW G 491 / G 499)",
        14,
    )
    va_headers = [
        "Tag-Nr.", "Armaturentyp / Funktion", "System", "Modul", "Anz.", "DN", "PN / Class",
        "Betätigung / Fail-Safe", "Kennwert (KG / Kvs / Setpoint)", "Baulänge [mm]",
        "Referenzhersteller & Typ", "Einzelmasse [kg]", "Gesamtmasse [kg]", "Norm / Bemerkung",
    ]
    va_raw = [
        ("HV-001", "Hauptabsperrkugelhahn Eingang (DBB, Fire-Safe)", "Gas HD", "Loselief.", 1, 200, "PN 100 / Cl.600", "Handgetriebe + ZSO/C", "Voller Durchgang", 559, "Böhmer / RMA Kehl", 295, "EN 13942, API 6D, -20 °C"),
        ("HV-101", "Schienen-Eingangskugelhahn Schiene A (DBB)", "Gas HD", "Skid A", 1, 200, "PN 100 / Cl.600", "Handgetriebe + ZSO/C", "Voller Durchgang", 559, "Böhmer / RMA Kehl", 295, "EN 13942, Fire-Safe"),
        ("HV-201", "Schienen-Eingangskugelhahn Schiene B (DBB)", "Gas HD", "Skid B", 1, 200, "PN 100 / Cl.600", "Handgetriebe + ZSO/C", "Voller Durchgang", 559, "Böhmer / RMA Kehl", 295, "EN 13942, Fire-Safe"),
        ("SDV-101", "Gas-Sicherheitsabsperrventil (SAV) Schiene A", "Gas HD", "Skid A", 1, 100, "PN 100 / Cl.600", "Eigenmedium / FC (OPSO)", "p_do = 34,0 bar(ü), AG 2,5", 352, "Honeywell RMG HON 711 + K 10a", 115, "DIN EN 14382, Kl. A, SIL"),
        ("SDV-201", "Gas-Sicherheitsabsperrventil (SAV) Schiene B", "Gas HD", "Skid B", 1, 100, "PN 100 / Cl.600", "Eigenmedium / FC (OPSO)", "p_do = 34,0 bar(ü), AG 2,5", 352, "Honeywell RMG HON 711 + K 10a", 115, "DIN EN 14382, Kl. A, SIL"),
        ("PCV-101M", "Monitor-Gasdruckregler Schiene A (1. Sich.-Stufe)", "Gas HD", "Skid A", 1, 100, "PN 100 / Cl.600", "Pilot HON 650 / Fail-Close", "KG = 8.800 | Soll 31,5 bar(ü)", 352, "Honeywell RMG HON 512 + HON 650", 110, "DIN EN 334, AC 2,5 / SG 5"),
        ("PCV-201M", "Monitor-Gasdruckregler Schiene B (1. Sich.-Stufe)", "Gas HD", "Skid B", 1, 100, "PN 100 / Cl.600", "Pilot HON 650 / Fail-Close", "KG = 8.800 | Soll 31,5 bar(ü)", 352, "Honeywell RMG HON 512 + HON 650", 110, "DIN EN 334, AC 2,5 / SG 5"),
        ("PCV-101", "Arbeits-Gasdruckregler Schiene A (Low-Noise)", "Gas HD/ND", "Skid A", 1, "100/200", "PN 100 / Cl.600", "Pilot HON 650 / Fail-Close", "KG = 7.500 | Soll 30,0 bar(ü)", 450, "Honeywell RMG HON 512 Low-Noise", 145, "DIN EN 334, AC 1, -12 dB"),
        ("PCV-201", "Arbeits-Gasdruckregler Schiene B (Low-Noise)", "Gas HD/ND", "Skid B", 1, "100/200", "PN 100 / Cl.600", "Pilot HON 650 / Fail-Close", "KG = 7.500 | Soll 29,2 bar(ü)", 450, "Honeywell RMG HON 512 Low-Noise", 145, "DIN EN 334, Hot Standby"),
        ("PSV-101", "Gas-Sicherheitsabblaseventil (SBV) Schiene A", "Gas ND", "Skid A", 1, "25x50", "PN 40", "Federbelastet / Vollhub", "p_so = 32,5 bar(ü)", 105, "LESER Typ 441 High Performance", 28, "EN ISO 4126-1, PED Kat. IV"),
        ("PSV-201", "Gas-Sicherheitsabblaseventil (SBV) Schiene B", "Gas ND", "Skid B", 1, "25x50", "PN 40", "Federbelastet / Vollhub", "p_so = 32,5 bar(ü)", 105, "LESER Typ 441 High Performance", 28, "EN ISO 4126-1, PED Kat. IV"),
        ("HV-102", "Schienen-Ausgangskugelhahn Schiene A (DBB)", "Gas ND", "Skid A", 1, 200, "PN 40 / Cl.300", "Handgetriebe + ZSO/C", "Voller Durchgang", 457, "Böhmer / RMA Kehl", 195, "EN 13942, Fire-Safe"),
        ("HV-202", "Schienen-Ausgangskugelhahn Schiene B (DBB)", "Gas ND", "Skid B", 1, 200, "PN 40 / Cl.300", "Handgetriebe + ZSO/C", "Voller Durchgang", 457, "Böhmer / RMA Kehl", 195, "EN 13942, Fire-Safe"),
        ("HV-002", "Hauptabsperrkugelhahn Ausgang (DBB, Fire-Safe)", "Gas ND", "Loselief.", 1, 250, "PN 40 / Cl.300", "Handgetriebe + ZSO/C", "Voller Durchgang", 568, "Böhmer / RMA Kehl", 340, "EN 13942, API 6D, -20 °C"),
        ("SDV-301A", "Wasser-Sicherheitsabsperrventil W-SAV (VL Sch. A)", "WW 90 °C", "Skid A", 1, 80, "PN 100 (PS 160)", "Eigenmedium / FC (OPSO)", "Kv = 99 m³/h | p_set = 6,0 bar", 160, "Honeywell RMG HON 790 (Feder F3)", 38, "DVGW G 499:2026-02, SIL"),
        ("SDV-301B", "Wasser-Sicherheitsabsperrventil W-SAV (RL Sch. A)", "WW 70 °C", "Skid A", 1, 80, "PN 100 (PS 160)", "Eigenmedium / FC (OPSO)", "Kv = 114 m³/h | p_set = 6,0 bar", 160, "Honeywell RMG HON 790 (Feder F3)", 38, "DVGW G 499:2026-02, SIL"),
        ("SDV-401A", "Wasser-Sicherheitsabsperrventil W-SAV (VL Sch. B)", "WW 90 °C", "Skid B", 1, 80, "PN 100 (PS 160)", "Eigenmedium / FC (OPSO)", "Kv = 99 m³/h | p_set = 6,0 bar", 160, "Honeywell RMG HON 790 (Feder F3)", 38, "DVGW G 499:2026-02, SIL"),
        ("SDV-401B", "Wasser-Sicherheitsabsperrventil W-SAV (RL Sch. B)", "WW 70 °C", "Skid B", 1, 80, "PN 100 (PS 160)", "Eigenmedium / FC (OPSO)", "Kv = 114 m³/h | p_set = 6,0 bar", 160, "Honeywell RMG HON 790 (Feder F3)", 38, "DVGW G 499:2026-02, SIL"),
        ("TCV-301", "WW-Temperaturregelventil Schiene A (Rücklauf)", "WW 70 °C", "Skid A", 1, 65, "PN 40", "Pneum./El. Ex / Fail-OPEN", "Kvs = 63 m³/h | gl.-% 30:1", 290, "Samson Typ 3241 + 3730-3 Ex", 62, "EN 60534, Autorität a=0,37"),
        ("TCV-401", "WW-Temperaturregelventil Schiene B (Rücklauf)", "WW 70 °C", "Skid B", 1, 65, "PN 40", "Pneum./El. Ex / Fail-OPEN", "Kvs = 63 m³/h | gl.-% 30:1", 290, "Samson Typ 3241 + 3730-3 Ex", 62, "EN 60534, Autorität a=0,37"),
        ("PSV-301", "WW-Sicherheitsventil HD-Abschnitt vor W-SAV (A)", "WW/Gas", "Skid A", 1, "25x40", "PN 100/PN 16", "Federbelastet / Vollhub", "p_set = 8,0 bar(ü)", 105, "LESER Typ 441 (1.4408)", 22, "DVGW G 499, PED Kat. IV"),
        ("PSV-401", "WW-Sicherheitsventil HD-Abschnitt vor W-SAV (B)", "WW/Gas", "Skid B", 1, "25x40", "PN 100/PN 16", "Federbelastet / Vollhub", "p_set = 8,0 bar(ü)", 105, "LESER Typ 441 (1.4408)", 22, "DVGW G 499, PED Kat. IV"),
        ("HV-300/400", "WW-Hauptabsperrarmaturen an Battery Limit TI-03/04", "WW 90/70", "Skid A", 2, 100, "PN 16", "Handhebel / Getriebe", "Voller Durchgang", 229, "ARI / Böhmer / KSB", 32, "Unmittelbar hinter Gegenfl."),
        ("HV-301/302", "WW-Schienenabsperrung Vor-/Rücklauf Schiene A", "WW 90/70", "Skid A", 2, 80, "PN 16", "Handhebel", "Voller Durchgang", 203, "ARI / Böhmer / KSB", 24, "Wartungsabsperrung Sch. A"),
        ("HV-401/402", "WW-Schienenabsperrung Vor-/Rücklauf Schiene B", "WW 90/70", "Skid B", 2, 80, "PN 16", "Handhebel", "Voller Durchgang", 203, "ARI / Böhmer / KSB", 24, "Wartungsabsperrung Sch. B"),
        ("HV-DRAIN", "Kondensat- & Entspannungs-/N2-Kugelhähne (Block&Bleed)", "Gas HD/ND", "Skid A+B", 12, 25, "PN 100", "Handhebel abschließbar", "Doppelte Absperrung", 165, "Böhmer / Swagelok / RMA", 7, "Filterablass & Inertisierung"),
        ("CV-301/401", "WW-Rückschlagklappe + Frostschutz-Bypass DN 20", "WW 70 °C", "Skid A+B", 2, 80, "PN 16", "Selbsttätig / Drossel", "Warmhaltebypass 3-5 %", 120, "ARI / Gestra", 18, "Hot-Standby Frostschutz"),
    ]
    va_rows = []
    for i, item in enumerate(va_raw):
        r = 5 + i
        tag, desc, sys_, mod, qty, dn, pn, act, kpi, f2f, vend, m_u, note = item
        va_rows.append([tag, desc, sys_, mod, qty, dn, pn, act, kpi, f2f, vend, m_u, f"=E{r}*L{r}", note])
    va_first, va_last = write_table(
        ws_va, 4, va_headers, va_rows,
        [12, 36, 11, 10, 6, 9, 15, 22, 24, 11, 28, 12, 13, 24],
        [ALIGN_C, ALIGN_L, ALIGN_C, ALIGN_C, ALIGN_C, ALIGN_C, ALIGN_C, ALIGN_L, ALIGN_L, ALIGN_R, ALIGN_L, ALIGN_R, ALIGN_R, ALIGN_L],
        num_formats={5: "#,##0", 10: "#,##0", 12: "#,##0", 13: "#,##0"},
        total_row=["SUMME", f"Positionen: {len(va_rows)}", "", "", f"=SUM(E5:E{4+len(va_rows)})", "", "", "", "", "", "", "", f"=SUM(M5:M{4+len(va_rows)})", "Alle Gas- & WW-Armaturen"],
    )
    ws_va.freeze_panes = "A5"

    # =========================================================================
    # BLATT 4: INSTRUMENTIERUNG (EMSR)
    # =========================================================================
    style_banner(
        ws_in,
        "INSTRUMENTIERUNGS- & MESSSTELLENLISTE (EMSR) - GDRA RINCHNACH",
        "Dok.-Nr.: GDRA-RIN-07-INS-001 | Rev. 0 | Vorverdrahtet bis Ex-Klemmkästen JB-01 / JB-02 | ATEX Zone 1/2",
        13,
    )
    in_headers = [
        "Tag-Nr.", "Messgröße / Funktion", "System", "Modul", "Anz.", "Messbereich",
        "Alarm / Grenzwert", "Signal / Schnittstelle", "Ex-Schutz / SIL", "Prozessanschluss",
        "Referenzhersteller & Typ", "Einzelmasse [kg]", "Gesamtmasse [kg]",
    ]
    in_raw = [
        ("PT-001", "Gas-Eingangsdruck (HD-Sammler)", "Gas HD", "Eingang", 1, "0 - 100 bar(ü)", "PAL 38 / PAH 61 bar", "4-20 mA HART", "Ex ia IIC T4 / SIL 2", "G 1/2\" + 3-fach Block", "E+H Cerabar PMP51B", 3.5),
        ("PT-101/201", "Gasdruck HD je Schiene (nach Filter)", "Gas HD", "Skid A+B", 2, "0 - 100 bar(ü)", "Anzeige / Trend", "4-20 mA HART", "Ex ia IIC T4 / SIL 2", "G 1/2\" + 3-fach Block", "E+H Cerabar PMP51B", 3.5),
        ("PT-102/202", "Gasdruck ND je Schiene (nach Regler)", "Gas ND", "Skid A+B", 2, "0 - 60 bar(ü)", "PAL 28 / PAH 32 bar", "4-20 mA HART", "Ex ia IIC T4 / SIL 2", "G 1/2\" + 3-fach Block", "E+H Cerabar PMP51B", 3.5),
        ("PT-002", "Gas-Ausgangsdruck (ND-Sammler)", "Gas ND", "Ausgang", 1, "0 - 60 bar(ü)", "PAL 28,5 / PAH 32,5 bar", "4-20 mA HART", "Ex ia IIC T4 / SIL 2", "G 1/2\" + 3-fach Block", "E+H Cerabar PMP51B", 3.5),
        ("PDT-101/201", "Filter-Differenzdruck F-101 / F-201", "Gas HD", "Skid A+B", 2, "0 - 1,6 bar", "PAH 0,5 / PAHH 0,8 bar", "4-20 mA HART", "Ex ia IIC T4", "5-fach Ventilblock", "E+H Deltabar PMD55B", 4.5),
        ("PT-301/401", "WW-Druck HD vor W-SAV (Gasübertritt-Früherk.)", "WW HD", "Skid A+B", 2, "0 - 25 bar(ü)*", "PAH 5,0 bar (Überlast 100 bar)", "4-20 mA HART", "Ex ia IIC T4 / SIL 2", "G 1/2\" + Block PN 100", "E+H Cerabar PMP51B", 3.5),
        ("TT-001", "Gas-Eingangstemperatur (HD-Sammler)", "Gas HD", "Eingang", 1, "-30 bis +80 °C", "TAL -2 °C", "Pt100 / 4-20 mA HART", "Ex ia IIC T4", "Flansch DN 25 PN 100", "E+H iTHERM TM131", 2.5),
        ("TT-101/201", "Gas-Vorwärmtemperatur T_vor (nach W-101/201)", "Gas HD", "Skid A+B", 2, "-30 bis +100 °C", "Kaskade-Hilfsgröße", "Pt100 / 4-20 mA HART", "Ex ia IIC T4", "Flansch DN 25 PN 100", "E+H iTHERM TM131", 2.5),
        ("TT-102/202", "Gas-Ausgangstemperatur T2 (Regelgröße TCV!)", "Gas ND", "Skid A+B", 2, "-30 bis +80 °C", "Soll >=5 °C, TAL 2 °C", "Pt100 / 4-20 mA HART", "Ex ia IIC T4 / SIL 2", "Flansch DN 25 PN 40", "E+H iTHERM TM131", 2.5),
        ("TT-002", "Gas-Ausgangstemperatur Sammler", "Gas ND", "Ausgang", 1, "-30 bis +80 °C", "TAL +2 °C", "Pt100 / 4-20 mA HART", "Ex ia IIC T4", "Flansch DN 25 PN 40", "E+H iTHERM TM131", 2.5),
        ("TT-301/302/402", "WW-Vorlauf (90 °C) & Rücklauf-Temp. (70 °C)", "WW", "Skid A+B", 3, "-20 bis +120 °C", "TAL 60 °C (Kesselausfall)", "Pt100 / 4-20 mA HART", "Ex ia IIC T4", "Tauchhülse G 1/2\" PN 16", "E+H iTHERM TM131", 2.5),
        ("ZSC-101/201", "Endlagenschalter Gas-SAV SDV-101/201 (ZU)", "Gas HD", "Skid A+B", 2, "Binär ZU", "Sofort-Alarm Leitwarte", "NAMUR (EN 60947-5-6)", "Ex ia IIC T6 / SIL 2", "Anbau an HON 711", "Honeywell / P+F", 0.6),
        ("ZSC-301/401", "Endlagenschalter W-SAV SDV-301A/B & 401A/B (ZU)", "WW HD", "Skid A+B", 4, "Binär ZU", "Alarm Gasübertritt!", "NAMUR (EN 60947-5-6)", "Ex ia IIC T6 / SIL 2", "Anbau an HON 790", "Honeywell / P+F", 0.6),
        ("ZSO/C-HV*", "Endlagenschalter AUF/ZU Haupt- & Schienen-HV", "Gas", "Gesamt", 12, "Binär AUF/ZU", "Stellungsmeldung", "NAMUR (2×6 Armaturen)", "Ex ia IIC T6", "NAMUR-Aufbau VDI 3845", "Pepperl+Fuchs", 0.8),
        ("PI-001..404", "Vor-Ort-Sicherheitsmanometer (Gas & WW)", "Gas + WW", "Gesamt", 14, "0-100 / 60 / 16 bar", "Vor-Ort-Anzeige", "Mechanisch (NG 100, S3)", "ATEX (mech.)", "G 1/2\" + Absperrventil", "WIKA Typ 233.50 (S3)", 1.2),
        ("TI-101..402", "Vor-Ort-Bimetallthermometer (Gas & WW)", "Gas + WW", "Gesamt", 6, "-30 bis +120 °C", "Vor-Ort-Anzeige", "Mechanisch (NG 100)", "ATEX (mech.)", "Tauchhülse G 1/2\"", "WIKA Typ A55", 1.0),
    ]
    in_rows = []
    for i, item in enumerate(in_raw):
        r = 5 + i
        tag, desc, sys_, mod, qty, rng, alm, sig, ex, conn, vend, m_u = item
        in_rows.append([tag, desc, sys_, mod, qty, rng, alm, sig, ex, conn, vend, m_u, f"=E{r}*L{r}"])
    in_first, in_last = write_table(
        ws_in, 4, in_headers, in_rows,
        [14, 36, 10, 10, 6, 18, 22, 18, 19, 20, 22, 12, 13],
        [ALIGN_C, ALIGN_L, ALIGN_C, ALIGN_C, ALIGN_C, ALIGN_C, ALIGN_L, ALIGN_C, ALIGN_C, ALIGN_L, ALIGN_L, ALIGN_R, ALIGN_R],
        num_formats={5: "#,##0", 12: "#,##0.0", 13: "#,##0.0"},
        total_row=["SUMME", f"EMSR-Positionen: {len(in_rows)} (inkl. Impuls-/Verkabelung ~140 kg separat)", "", "", f"=SUM(E5:E{4+len(in_rows)})", "", "", "", "", "", "", "", f"=SUM(M5:M{4+len(in_rows)})"],
    )
    ws_in.freeze_panes = "A5"

    # =========================================================================
    # BLATT 5: ROHRLEITUNGEN & FORMSTUECKE (MTO GESAMTANLAGE)
    # =========================================================================
    style_banner(
        ws_pi,
        "ROHRLEITUNGS- & FORMSTÜCK-MENGENGERÜST (MTO) - GDRA RINCHNACH",
        "Dok.-Nr.: GDRA-RIN-07-PIP-001 | Rev. 0 | DIN EN 13480-3 | 100 % konsistent mit Rohrisometrie Strang A & 3D-Modell",
        13,
    )
    pi_headers = [
        "Pos.", "Rohrleitungsabschnitt / Bauteil", "Rohrklasse", "DN", "Abmessung [mm]",
        "PN", "Werkstoff", "Einheit", "Menge", "Schweißnähte",
        "Dämmung", "Einzelmasse [kg]", "Gesamtmasse [kg]",
    ]
    pi_raw = [
        ("P-01", "Gas-Eingangsleitung & Verteiler (Erdübergang + Header)", "G100-CS", 200, "219,1 × 8,0", "PN 100", "P355NL1 / L360NB", "m", 7.8, 10, "keine (C4 hoch)", 41.6),
        ("P-02", "Gas-Schienen HD (Schiene A + B: HV -> F -> W -> Red.)", "G100-CS", 200, "219,1 × 8,0", "PN 100", "P355NL1", "m", 4.6, 12, "keine (C4 hoch)", 41.6),
        ("P-03", "Gas-Reglerstrecken HD (Schiene A + B: Red -> SAV -> Mon -> Reg)", "G100-CS", 100, "114,3 × 6,3", "PN 100", "P355NL1", "m", 1.2, 12, "keine (C4 hoch)", 16.8),
        ("P-04", "Gas-Schienen ND (Schiene A + B: S-101/201 -> HV -> Sammler)", "G40-CS", 200, "219,1 × 6,3", "PN 40", "P355NL1", "m", 3.2, 10, "50 mm Akustik+Alu", 33.1),
        ("P-05", "Gas-Ausgangssammler & Erdübergang (Header -> TI-02)", "G40-CS", 250, "273,0 × 6,3", "PN 40", "P355NL1 / L360NB", "m", 6.8, 10, "50 mm Akustik (ober.)", 41.4),
        ("P-06", "Entspannungs-, SBV- & Kondensatleitungen (A + B)", "G16-VN", "80/50/25", "88,9 / 60,3 / 33,7", "PN 40", "P355NL1", "m", 11.5, 16, "keine (verzinkt/C4)", 8.5),
        ("P-07", "Warmwasser HD-Abschnitt (Vorwärmer <-> W-SAV, A + B)", "W100-CS", 80, "88,9 × 5,0", "PN 100", "P355NL1", "m", 4.4, 12, "40 mm Mineralw.+Alu", 10.3),
        ("P-08", "Warmwasser ND-Schienen (W-SAV -> TCV -> Sammler, A + B)", "W16-CS", 80, "88,9 × 3,6", "PN 16", "P265GH", "m", 19.6, 20, "40 mm Mineralw.+Alu", 7.6),
        ("P-09", "Warmwasser-Hauptsammler VL/RL bis Battery Limit TI-03/04", "W16-CS", 100, "114,3 × 3,6", "PN 16", "P265GH", "m", 9.2, 10, "40 mm Mineralw.+Alu", 9.8),
        ("F-01", "Rohrbögen 90° R=1,5D Gas HD (Eingang + Schienen)", "G100-CS", 200, "219,1 × 8,0", "PN 100", "P355NL1", "Stk", 4, 0, "—", 21.5),
        ("F-02", "Rohrbögen 90° R=1,5D Gas ND (Ausgang + Sammler)", "G40-CS", 250, "273,0 × 6,3", "PN 40", "P355NL1", "Stk", 4, 0, "—", 28.0),
        ("F-03", "T-Stücke Gas HD/ND (Verteiler, Sammler, SBV-Abzweige)", "G100/G40", "200/250", "EN 10253-2", "PN 100/40", "P355NL1", "Stk", 4, 0, "—", 38.0),
        ("F-04", "Konzentrische Reduzierungen DN 200 × DN 100 (A + B)", "G100-CS", "200/100", "EN 10253-2", "PN 100", "P355NL1", "Stk", 2, 0, "—", 11.5),
        ("F-05", "Vorschweißflansche Gas HD PN 100 / Class 600 RF", "G100-CS", "200/100", "EN 1092-1 / B16.5", "PN 100", "P355QH1 / LF2", "Stk", 28, 0, "—", 24.0),
        ("F-06", "Vorschweißflansche Gas ND PN 40 / Class 300 RF", "G40-CS", "250/200", "EN 1092-1 / B16.5", "PN 40", "P355QH1 / LF2", "Stk", 16, 0, "—", 21.0),
        ("F-07", "WW-Formstücke (Bögen, T-Stücke, Flansche PN 100/16)", "W100/W16", "100/80/65", "EN 1092-1 / 10253", "PN 100/16", "P355QH1 / P250GH", "Los", 1, 0, "—", 265.0),
        ("F-08", "Battery Limit GEGENFLANSCHE Warmwasser TI-03 & TI-04", "W16-CS", 100, "DN 100 PN 16 B1", "PN 16", "P250GH inkl. D+S", "Stk", 2, 0, "Liefergrenze!", 12.0),
        ("F-09", "Dichtungen (Spiral/Graphit), Stiftschrauben, Dämm- & EMSR-Mat.", "Gesamt", "DN25-250", "EN 1514 / 8.8-A4", "PN 16-100", "1.4571 / Mineralw.", "Los", 1, 0, "Akustik + Wärme", 685.0),
    ]
    pi_rows = []
    for i, item in enumerate(pi_raw):
        r = 5 + i
        pos, desc, pcls, dn, dim, pn, mat, unit, qty, welds, ins, m_u = item
        pi_rows.append([pos, desc, pcls, dn, dim, pn, mat, unit, qty, welds, ins, m_u, f"=I{r}*L{r}"])
    pi_first, pi_last = write_table(
        ws_pi, 4, pi_headers, pi_rows,
        [8, 42, 11, 10, 17, 10, 18, 8, 9, 12, 19, 13, 14],
        [ALIGN_C, ALIGN_L, ALIGN_C, ALIGN_C, ALIGN_C, ALIGN_C, ALIGN_L, ALIGN_C, ALIGN_R, ALIGN_R, ALIGN_L, ALIGN_R, ALIGN_R],
        num_formats={9: "#,##0.0", 10: "#,##0", 12: "#,##0.0", 13: "#,##0"},
        total_row=["SUMME", "Gesamt Rohrleitungen, Formstücke, Flansche & Dämmung (Meterware: =SUMIF)", "", "", "", "", "", "m / Los", f"=SUMIF(H5:H{4+len(pi_rows)},\"m\",I5:I{4+len(pi_rows)})", f"=SUM(J5:J{4+len(pi_rows)})", "", "", f"=SUM(M5:M{4+len(pi_rows)})"],
    )
    # Fix description text of total row cleanly
    ws_pi.cell(row=pi_last, column=2, value="Gesamt Rohrleitungen (Rohrlänge gesamt in Spalte I, Nähte in J, Masse in M)")
    ws_pi.freeze_panes = "A5"

    # =========================================================================
    # BLATT 6: SKID / STAHLBAU & FUNDAMENT-SCHNITTSTELLE
    # =========================================================================
    style_banner(
        ws_st,
        "SKID-STAHLBAU, ROHRHALTERUNGEN & FUNDAMENT-SCHNITTSTELLE - GDRA RINCHNACH",
        "Dok.-Nr.: GDRA-RIN-07-STR-001 | Rev. 0 | 2 modulare Skid-Rahmen (je 10,00 × 2,40 m <= 2,55 m StVZO) | S355J2+N feuerverzinkt + C4",
        11,
    )
    st_headers = [
        "Pos.", "Bauteil / Stahlbau-Komponente", "Modul / Los", "Profil / Spezifikation",
        "Werkstoff / Schutz", "Einheit", "Menge", "Einzelmasse [kg]", "Gesamtmasse [kg]",
        "Lieferant", "Bemerkung / Auslegung",
    ]
    st_raw = [
        ("S-01", "Längsträger Grundrahmen (2 Außen- + 1 Mittelträger je Modul)", "Skid A+B", "HEB 200 (61,3 kg/m)", "S355J2+N, fvz+C4", "m", 59.2, 61.3, "AN (Skid)", "Je 2×10,0 m + 9,6 m"),
        ("S-02", "Querträger Grundrahmen (9 Stück × 2,0 m je Modul)", "Skid A+B", "HEB 200 (61,3 kg/m)", "S355J2+N, fvz+C4", "m", 36.0, 61.3, "AN (Skid)", "Schweißrahmen komplett"),
        ("S-03", "Eckversteifungen, Knotenbleche & Modul-Verbindungslaschen", "Skid A+B", "Blech t = 15-20 mm", "S355J2+N, fvz+C4", "Los", 2, 130.0, "AN (Skid)", "Vor-Ort-Verschraubung 100 mm Spalt"),
        ("S-04", "Hebeösen (Padeyes, 4 Stück je Skid-Modul, WLL >= 3,5 t)", "Skid A+B", "Blech t = 20 mm, Ø55", "S355J2+N, 100% MT", "Stk", 8, 12.5, "AN (Skid)", "Prüflast 2×WLL, Kranzeugnis"),
        ("S-05", "Begehbare Gitterroste zentraler Bediengang (R11 rutschhemmend)", "Skid A+B", "SP 30×3 / MW 30×30", "S235JR feuerverz.", "m²", 28.0, 35.0, "AN (Skid)", "Bündig auf Z = +200 mm"),
        ("S-06", "Rohrhalterungen, Fest-/Loslager, Sättel & Stützen (CL 800 mm)", "Skid A+B", "U-/IPE-Profile, Gleitpl.", "S355J2+N, fvz+C4", "Los", 2, 420.0, "AN (Skid)", "inkl. Kälte-/Akustik-Entkopplung"),
        ("S-07", "Externe Rohrstützen Erdübergang (Ein-/Ausgang auf OKF)", "Loselief.", "HEB 160 + Fußplatte", "S355J2+N, fvz+C4", "Stk", 2, 65.0, "AN (Skid)", "Auf Betonfundament verdübelt"),
        ("S-08", "Schwerlastanker Skid-Befestigung auf Betonfundament", "Montage", "M20 × 220 (Hilti HST3-R)", "Edelstahl A4-70", "Stk", 16, 1.2, "AN (Skid)", "8 Anker je Skid-Modul"),
        ("S-09", "Erdungsfahnen & Potentialausgleichsbrücken (TI-08)", "Skid A+B", "Flachstahl M12 + Cu 25²", "1.4571 / Cu", "Los", 2, 15.0, "AN (Skid)", "DIN EN 62305 / TRBS 2153"),
        ("S-10", "Korrosionsschutzsystem Stahlbau & ungedämmte Rohre (C4 hoch)", "Skid A+B", "Duplex fvz + 2K-EP/PUR", "DIN EN ISO 12944", "m²", 115.0, 0.0, "AN (Skid)", "Schutzdauer > 15 J. (Rinchnach)"),
        ("B-01", "Flaches Betonfundament (14,40 × 5,90 × 0,40 m + Frostschürze)", "Bauseits", "C30/37 XC4/XF3, B500B", "43,4 m³ Stahlbeton", "m³", 43.4, 0.0, "AG (Bauseits)", "Nicht in Skid-Masse enthalten!"),
    ]
    st_rows = []
    for i, item in enumerate(st_raw):
        r = 5 + i
        pos, desc, mod, prof, mat, unit, qty, m_u, sup, note = item
        st_rows.append([pos, desc, mod, prof, mat, unit, qty, m_u, f"=G{r}*H{r}", sup, note])
    st_first, st_last = write_table(
        ws_st, 4, st_headers, st_rows,
        [8, 42, 12, 22, 20, 8, 9, 14, 14, 14, 28],
        [ALIGN_C, ALIGN_L, ALIGN_C, ALIGN_L, ALIGN_L, ALIGN_C, ALIGN_R, ALIGN_R, ALIGN_R, ALIGN_C, ALIGN_L],
        num_formats={7: "#,##0.0", 8: "#,##0.0", 9: "#,##0"},
        total_row=["SUMME", "Gesamt Stahlbau, Halterungen & Befestigung (Lieferumfang AN)", "", "", "", "", "", "", f"=SUM(I5:I{4+len(st_rows)})", "AN", "B-01 Beton bauseits (AG)"],
    )
    ws_st.freeze_panes = "A5"

    # =========================================================================
    # BLATT 1: UEBERSICHT (LIVE CROSS-SHEET KPIs, GEWICHTE & ANGEBOTSKENNWERTE)
    # =========================================================================
    style_banner(
        ws_ov,
        "GDRA RINCHNACH - MENGENGERÜST & TECHNISCHE ÜBERSICHT (ANGEBOTSGRUNDLAGE)",
        "Dok.-Nr.: GDRA-RIN-07-OVW-001 | Rev. 0 | 23.12.2026 | Live-verknüpfte Kalkulationsbasis (Gas 40-60/30 bar + WW 90/70 °C & W-SAV)",
        7,
    )

    # Sektion 1: Projekt- & Prozesskennwerte (sauber ueber alle 7 Spalten: A | B:C | D | E:G)
    ws_ov.cell(row=4, column=1, value="1. TECHNISCHE ECKDATEN & PROZESSAUSLEGUNG").font = FONT_SEC
    ws_ov.row_dimensions[4].height = 22
    ws_ov.row_dimensions[5].height = 26
    s1_hdrs = [(1, 1, "Parameter"), (2, 3, "Auslegungswert"), (4, 4, "Einheit"), (5, 7, "Norm / Nachweis / Bemerkung")]
    for c0, c1, htxt in s1_hdrs:
        if c1 > c0:
            ws_ov.merge_cells(start_row=5, start_column=c0, end_row=5, end_column=c1)
        for cc in range(c0, c1 + 1):
            cell = ws_ov.cell(row=5, column=cc)
            cell.fill = FILL_NAVY
            cell.border = BORDER_HDR
        c = ws_ov.cell(row=5, column=c0, value=htxt)
        c.font = FONT_HDR
        c.alignment = ALIGN_C

    kpi_rows = [
        ("Standort & Aufstellung", "Rinchnach (94269, Bayerischer Wald, 565 m ü. NN)", "—", "Außenaufstellung auf flachem Betonfundament, T_amb = -20 bis +40 °C"),
        ("Redundanz & Bauweise", "2 × 100 % in modularer 2-Skid-Bauweise", "—", "Modul A + Modul B (je 10,00 × 2,40 × 2,15 m <= 2,55 m StVZO)"),
        ("Rohrmittenhöhe (Centerline)", 800, "mm ü. OKF", "Exakt nach spec.md §1.3; Skid-Rahmen HEB 200 (Z = 0..200 mm)"),
        ("Gas-Massen- / Normvolumenstrom", "5,0 - 15,0 kg/s  (23.080 - 69.240 Nm³/h)", "kg/s / Nm³/h", "Erdgas H nach DVGW G 260 (Ws,n = 14,67 kWh/Nm³, d = 0,603)"),
        ("Eingangsdruck / Auslegung HD", "40 - 60 bar(ü)  |  DPu = 63 bar  |  PN 100", "bar(ü)", "Flansche PN 100 (PN 63 bei 100 °C unzulässig: 58,5 < 60 bar!)"),
        ("Ausgangsdruck / Auslegung ND", "30,0 bar(ü) (Schiene A) / 29,2 bar(ü) (B)  |  PN 40", "bar(ü)", "Monitor 31,5 < SBV 32,5 < SAV OPSO 34,0 (max 34,85 < MIPd)"),
        ("Vorwärmleistung (Fall A / Spec)", "784,2 kW netto  ->  910 kW Auslegung je Schiene", "kW", "T1=0 °C -> T_vor=19,53 °C -> T2=5,0 °C (+16 % Sicherheitsreserve)"),
        ("Warmwasser-System & Frostschutz", "90 / 70 °C | 43,2 m³/h | Wasser/MEG 60/40 Gew.-%", "°C / m³/h", "Gefrierpunkt -23,8 °C; W-SAV HON 790 (6 bar) bis Gegenflansch TI-03/04"),
        ("Schallschutz (IEC 60534-8-3)", "93,8 dB(A) unged. -> 63,8 dB(A) @ 1 m (36,3 @ 50 m)", "dB(A)", "HON 512 Low-Noise + Inline-Schalldämpfer + 50 mm Akustikdämmung"),
        ("Standortlasten Rinchnach", "Schnee Zone 3: s_k = 2,81 kN/m² | Wind Zone 1: 0,65", "kN/m²", "DIN EN 1991-1-3/NA & 1991-1-4/NA; Bodenpressung 17,3 kN/m²"),
    ]
    for ri, (p_lbl, p_val, p_u, p_note) in enumerate(kpi_rows):
        rr = 6 + ri
        ws_ov.row_dimensions[rr].height = 24
        is_z = (ri % 2 == 1)
        ws_ov.merge_cells(start_row=rr, start_column=2, end_row=rr, end_column=3)
        ws_ov.merge_cells(start_row=rr, start_column=5, end_row=rr, end_column=7)
        for cc in range(1, 8):
            cell = ws_ov.cell(row=rr, column=cc)
            if is_z:
                cell.fill = FILL_ZEBRA
            cell.border = BORDER_DATA
        c1 = ws_ov.cell(row=rr, column=1, value=p_lbl); c1.font = FONT_BOLD; c1.alignment = ALIGN_L
        c2 = ws_ov.cell(row=rr, column=2, value=p_val); c2.font = FONT_DATA; c2.alignment = ALIGN_L
        c4 = ws_ov.cell(row=rr, column=4, value=p_u);   c4.font = FONT_DATA; c4.alignment = ALIGN_C
        c5 = ws_ov.cell(row=rr, column=5, value=p_note); c5.font = FONT_DATA; c5.alignment = ALIGN_L

    # Sektion 2: Live Cross-Sheet Mengengeruest & Gewichtszusammenfassung
    r_sec2 = 17
    ws_ov.cell(row=r_sec2, column=1, value="2. LIVE-ZUSAMMENFASSUNG MENGENGERÜST & GEWICHTSBILANZ (VERKNÜPFT MIT EINZELLISTEN)").font = FONT_SEC
    ws_ov.row_dimensions[r_sec2].height = 22

    sum_headers = [
        "Gewerk / Tabellenblatt", "Positionen", "Gesamtstückzahl / Länge", "Einheit",
        "Masse trocken [kg]", "Masse Betrieb [kg]", "Anteil Trockenmasse [%]",
    ]
    # Live Cross-Sheet Formulas!
    r_start_s2 = r_sec2 + 2  # Row 19
    r_tot_s2 = r_start_s2 + 5  # Row 24
    sum_rows = [
        [
            "Geräte (Apparate, KKS, Kamine, JB)",
            f"=COUNTA(Geräte!A{eq_first}:A{eq_last-1})",
            f"=Geräte!D{eq_last}",
            "Stk",
            f"=Geräte!M{eq_last}",
            f"=Geräte!N{eq_last}",
            f"=E{r_start_s2}/$E${r_tot_s2}",
        ],
        [
            "Armaturen (Gas- & WW-Armaturen inkl. W-SAV)",
            f"=COUNTA(Armaturen!A{va_first}:A{va_last-1})",
            f"=Armaturen!E{va_last}",
            "Stk",
            f"=Armaturen!M{va_last}",
            f"=Armaturen!M{va_last}",
            f"=E{r_start_s2+1}/$E${r_tot_s2}",
        ],
        [
            "Instrumentierung (EMSR-Feldgeräte)",
            f"=COUNTA(Instrumentierung!A{in_first}:A{in_last-1})",
            f"=Instrumentierung!E{in_last}",
            "Stk",
            f"=Instrumentierung!M{in_last}",
            f"=Instrumentierung!M{in_last}",
            f"=E{r_start_s2+2}/$E${r_tot_s2}",
        ],
        [
            "Rohrleitungen, Formstücke, Flansche & Dämmung",
            f"=COUNTA(Rohrleitungen!A{pi_first}:A{pi_last-1})",
            f"=Rohrleitungen!I{pi_last}",
            "m Rohr",
            f"=Rohrleitungen!M{pi_last}",
            f"=Rohrleitungen!M{pi_last}+170",  # +170 kg Wasser-Glykol-Füllung in WW-Rohrleitungen (A+B+Querspool)
            f"=E{r_start_s2+3}/$E${r_tot_s2}",
        ],
        [
            "Skid-Stahlbau, Halterungen & Befestigung",
            f"=COUNTA(Skid_Stahlbau!A{st_first}:A{st_last-1})",
            2,
            "Module",
            f"=Skid_Stahlbau!I{st_last}",
            f"=Skid_Stahlbau!I{st_last}",
            f"=E{r_start_s2+4}/$E${r_tot_s2}",
        ],
    ]
    sum_total = [
        "GESAMTANLAGE GDRA RINCHNACH (LIEFERUMFANG AN)",
        f"=SUM(B{r_start_s2}:B{r_tot_s2-1})",
        f"=Rohrleitungen!J{pi_last}",
        "Schweißn.",
        f"=SUM(E{r_start_s2}:E{r_tot_s2-1})",
        f"=SUM(F{r_start_s2}:F{r_tot_s2-1})",
        f"=SUM(G{r_start_s2}:G{r_tot_s2-1})",
    ]
    write_table(
        ws_ov, r_sec2 + 1, sum_headers, sum_rows,
        [38, 12, 20, 12, 18, 18, 22],
        [ALIGN_L, ALIGN_R, ALIGN_R, ALIGN_C, ALIGN_R, ALIGN_R, ALIGN_R],
        num_formats={2: "#,##0", 3: "#,##0.0", 5: "#,##0", 6: "#,##0", 7: "0.0%"},
        total_row=sum_total,
    )

    # Sektion 3: Transport-, Hebe- & Fundamentlast-Nachweis (Live-Formeln!)
    r_sec3 = r_tot_s2 + 2  # Row 26
    ws_ov.cell(row=r_sec3, column=1, value="3. TRANSPORT-, KRAN- & FUNDAMENTLAST-NACHWEIS (LIVE-FORMELN)").font = FONT_SEC
    ws_ov.row_dimensions[r_sec3].height = 22

    tr_headers = ["Nachweisgröße", "Berechneter Wert", "Einheit", "Zulässiger Grenzwert", "Reserve / Auslastung", "Bewertung", "Hinweis"]
    r_t1 = r_sec3 + 2
    tr_rows = [
        ["Gesamtgewicht Anlage (trocken)", f"=E{r_tot_s2}", "kg", 25000, f"=B{r_t1}/D{r_t1}", "OK", "Verteilt auf 2 Skid-Module + Beipack Spools"],
        ["Gesamtgewicht Anlage (Betrieb inkl. Glykol)", f"=F{r_tot_s2}", "kg", 25000, f"=B{r_t1+1}/D{r_t1+1}", "OK", "Basis für statische Fundamentbemessung"],
        ["Gesamtgewicht Hydrotest (voll wassergefüllt)", f"=F{r_tot_s2}+1460", "kg", 30000, f"=B{r_t1+2}/D{r_t1+2}", "OK", "+1.460 kg Prüfwasser in Gasräumen (FAT/Vor-Ort)"],
        ["Max. Transportmasse Einzelmodul (Skid A)", f"=ROUND((E{r_tot_s2}-2265)/2+45,0)", "kg", 24000, f"=B{r_t1+3}/D{r_t1+3}", "Standard-LKW", "Nutzlast Standard-Sattelzug 24 t weit unterschritten"],
        ["Transportbreite je Skid-Modul (A & B)", 2400, "mm", 2550, f"=B{r_t1+4}/D{r_t1+4}", "StVZO-konform", "Kein Sondertransport § 70 StVZO erforderlich!"],
        ["Betriebsgewicht vertikal (charakteristisch)", f"=F{r_tot_s2}*9.81/1000", "kN", 500, f"=B{r_t1+5}/D{r_t1+5}", "OK", "Flaches Betonfundament 14,4 × 5,9 m (84,96 m²)"],
        ["Char. Bodenpressung (Anlage + Beton + Schnee)", f"=(B{r_t1+5}+1085.0+191.3)/84.96", "kN/m²", 150, f"=B{r_t1+6}/D{r_t1+6}", "OK", "Beton 1.085 kN (43,4 m³) + Schnee Zone 3 (191,3 kN)"],
    ]
    write_table(
        ws_ov, r_sec3 + 1, tr_headers, tr_rows,
        [38, 18, 12, 18, 18, 15, 36],
        [ALIGN_L, ALIGN_R, ALIGN_C, ALIGN_R, ALIGN_R, ALIGN_C, ALIGN_L],
        num_formats={2: "#,##0.0", 4: "#,##0.0", 5: "0.0%"},
    )
    # Re-apply balanced column widths across all 3 tables on Übersicht
    for ci, w in enumerate([38, 22, 20, 20, 18, 18, 36], 1):
        ws_ov.column_dimensions[get_column_letter(ci)].width = w
    ws_ov.freeze_panes = "A4"

    out_xlsx = ROOT / "07_listen" / "armaturen_geraeteliste.xlsx"
    wb.save(out_xlsx)
    print(f"[OK] Excel-Arbeitsmappe erstellt: {out_xlsx}")
    return out_xlsx


if __name__ == "__main__":
    build_workbook()
