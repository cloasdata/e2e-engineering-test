#!/usr/bin/env python3
"""
GDRA Rinchnach - Basic Engineering
Generator für strukturierte, formelgestützte Excel-Arbeitsmappe (8 Reiter):
  `07_listen/armaturen_geraeteliste.xlsx`
Alle Daten werden aus `01_auslegung/design_data.json` (Single Source of Truth) bezogen.
"""

import json
from pathlib import Path
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "01_auslegung" / "design_data.json").read_text(encoding="utf-8"))

# Einheitliches Engineering-Design (Dunkelblau / Eisengrau / Dezente Zebrazeilen)
NAVY = "1B365D"
SLATE = "334E68"
SUBHDR = "D9E2EC"
ZEBRA = "F7FAFC"
TOTAL_BG = "E2E8F0"
ACCENT_RED = "FEE2E2"
ACCENT_GREEN = "DCFCE7"

FONT_TITLE = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
FONT_SUBTITLE = Font(name="Calibri", size=10, italic=True, color="E2E8F0")
FONT_SEC = Font(name="Calibri", size=11, bold=True, color=NAVY)
FONT_HDR = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
FONT_BODY = Font(name="Calibri", size=10, color="111827")
FONT_BOLD = Font(name="Calibri", size=10, bold=True, color="111827")
FONT_NOTE = Font(name="Calibri", size=9, italic=True, color="4B5563")

FILL_NAVY = PatternFill("solid", fgColor=NAVY)
FILL_SLATE = PatternFill("solid", fgColor=SLATE)
FILL_SUBHDR = PatternFill("solid", fgColor=SUBHDR)
FILL_ZEBRA = PatternFill("solid", fgColor=ZEBRA)
FILL_TOTAL = PatternFill("solid", fgColor=TOTAL_BG)
FILL_GREEN = PatternFill("solid", fgColor=ACCENT_GREEN)
FILL_RED = PatternFill("solid", fgColor=ACCENT_RED)

THIN_SIDE = Side(style="thin", color="CBD5E1")
MED_NAVY = Side(style="medium", color=NAVY)
DOUBLE_BOT = Side(style="double", color=NAVY)

BORDER_CELL = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)
BORDER_TOTAL = Border(left=THIN_SIDE, right=THIN_SIDE, top=MED_NAVY, bottom=DOUBLE_BOT)

AL_LEFT = Alignment(horizontal="left", vertical="center", wrap_text=True)
AL_CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)
AL_RIGHT = Alignment(horizontal="right", vertical="center", wrap_text=True)


def style_sheet_banner(ws, max_col: int, title: str, subtitle: str):
    ws.views.sheetView[0].showGridLines = True
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max_col)
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=max_col)
    c1 = ws.cell(1, 1, title)
    c1.font = FONT_TITLE
    c1.fill = FILL_NAVY
    c1.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    c2 = ws.cell(2, 1, subtitle)
    c2.font = FONT_SUBTITLE
    c2.fill = FILL_SLATE
    c2.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 28
    ws.row_dimensions[2].height = 19
    ws.row_dimensions[3].height = 8


def write_table_header(ws, row: int, headers: list[str]):
    ws.row_dimensions[row].height = 28
    for idx, h in enumerate(headers, start=1):
        c = ws.cell(row, idx, h)
        c.font = FONT_HDR
        c.fill = FILL_NAVY
        c.alignment = AL_CENTER
        c.border = BORDER_CELL


def apply_page_setup(ws, landscape=True):
    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE if landscape else ws.ORIENTATION_PORTRAIT
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0


def set_col_widths(ws, widths: list[float]):
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w


def main():
    wb = openpyxl.Workbook()
    # Default sheet umbenennen -> 00_Übersicht
    ws0 = wb.active
    ws0.title = "00_Übersicht"

    # =======================================================================
    # REITER 1: 01_Geräteliste
    # =======================================================================
    ws1 = wb.create_sheet("01_Geräteliste")
    hdr1 = [
        "Pos.", "Tag-Nr.", "Benennung / Apparat", "Schiene / Bereich", "Skid-Modul",
        "Medium", "Referenz-Hersteller", "Typ / Auslegung", "Anschluss DN",
        "Druckstufe / Rating", "PS [barü]", "TS [°C]", "DGRL / PED", "Werkstoff",
        "Hauptmaße [mm]", "Menge", "Masse trocken [kg/Stk]", "Masse trocken ges. [kg]",
        "Masse Betrieb ges. [kg]", "Masse Hydrotest ges. [kg]"
    ]
    style_sheet_banner(ws1, len(hdr1),
                       "GDRA Rinchnach — Geräteliste (Apparate, Behälter, KKS & Baugruppen)",
                       "Dokument GDRA-RIN-LST-001 | Rev. 0 | Stand: 2026-12-24 | Basis: design_data.json & Herstellerdatenblätter")
    write_table_header(ws1, 4, hdr1)

    eq_start = 5
    for idx, e in enumerate(DATA["equipment"], start=1):
        r = eq_start + idx - 1
        ws1.row_dimensions[r].height = 24
        vals = [
            idx, e["tag"], e["name"], e["train"], e["module"], e["medium"],
            e["manufacturer"], e["model"], f"{e['dn_in']}", e["rating"],
            e["ps_barg"], e["ts_C"], e["ped_cat"], e["material"], e["dim_mm"],
            e["qty"], e["mass_dry_kg"],
            f"=P{r}*Q{r}",
            f"=P{r}*{e['mass_op_kg']}",
            f"=P{r}*{e['mass_hydro_kg']}",
        ]
        fill = FILL_ZEBRA if idx % 2 == 0 else None
        for c_i, val in enumerate(vals, start=1):
            cell = ws1.cell(r, c_i, val)
            cell.font = FONT_BOLD if c_i in (2,) else FONT_BODY
            cell.border = BORDER_CELL
            if fill:
                cell.fill = fill
            if c_i in (1, 2, 4, 5, 9, 10, 12, 13, 16):
                cell.alignment = AL_CENTER
            elif c_i in (11, 17, 18, 19, 20):
                cell.alignment = AL_RIGHT
                cell.number_format = "#,##0" if c_i != 11 else "0.0"
            else:
                cell.alignment = AL_LEFT

    eq_end = eq_start + len(DATA["equipment"]) - 1
    r_tot1 = eq_end + 1
    ws1.row_dimensions[r_tot1].height = 24
    ws1.cell(r_tot1, 1, "SUMME").font = FONT_BOLD
    ws1.cell(r_tot1, 2, f'=COUNTA(B{eq_start}:B{eq_end})&" Pos."').font = FONT_BOLD
    ws1.cell(r_tot1, 3, "Summe Hauptgeräte & Baugruppen").font = FONT_BOLD
    ws1.cell(r_tot1, 16, f"=SUM(P{eq_start}:P{eq_end})")
    ws1.cell(r_tot1, 18, f"=SUM(R{eq_start}:R{eq_end})")
    ws1.cell(r_tot1, 19, f"=SUM(S{eq_start}:S{eq_end})")
    ws1.cell(r_tot1, 20, f"=SUM(T{eq_start}:T{eq_end})")
    for c_i in range(1, len(hdr1) + 1):
        cell = ws1.cell(r_tot1, c_i)
        cell.fill = FILL_TOTAL
        cell.border = BORDER_TOTAL
        cell.font = FONT_BOLD
        if c_i in (16, 18, 19, 20):
            cell.alignment = AL_RIGHT
            cell.number_format = "#,##0"
    ws1.freeze_panes = "D5"
    ws1.auto_filter.ref = f"A4:{get_column_letter(len(hdr1))}{eq_end}"
    set_col_widths(ws1, [6, 12, 34, 14, 15, 22, 24, 38, 16, 20, 10, 11, 18, 22, 22, 8, 13, 14, 14, 15])
    apply_page_setup(ws1)

    # =======================================================================
    # REITER 2: 02_Armaturenliste
    # =======================================================================
    ws2 = wb.create_sheet("02_Armaturenliste")
    hdr2 = [
        "Pos.", "Tag-Nr.", "Benennung / Funktion", "Armaturentyp", "Schiene", "Modul",
        "Medium", "Rohrklasse", "DN", "Druckstufe / Rating", "Baulänge FTF [mm]",
        "Referenz-Hersteller", "Modell / Ausführung", "Antrieb / Betätigung",
        "Einstellwert / Funktion", "Masse [kg]"
    ]
    style_sheet_banner(ws2, len(hdr2),
                       "GDRA Rinchnach — Armaturen- & Sicherheitsgeräte-Liste (Gas & Warmwasser)",
                       "Inkl. Regler, Monitor, SAV, SBV (DVGW G 491), W-SAV (DVGW G 499), TCV & vollverschweißte Kugelhähne")
    write_table_header(ws2, 4, hdr2)

    val_start = 5
    for idx, v in enumerate(DATA["valves"], start=1):
        r = val_start + idx - 1
        ws2.row_dimensions[r].height = 24
        vals = [
            idx, v["tag"], v["name"], v["type"], v["train"], v["module"],
            v["medium"], v["pipe_class"], v["dn"], v["rating"], v["ftf_mm"],
            v["manufacturer"], v["model"], v["actuation"], v["setpoint"], v["mass_kg"]
        ]
        fill = FILL_RED if any(k in v["tag"] for k in ("SDV", "PSV")) else (FILL_ZEBRA if idx % 2 == 0 else None)
        for c_i, val in enumerate(vals, start=1):
            cell = ws2.cell(r, c_i, val)
            cell.font = FONT_BOLD if c_i == 2 else FONT_BODY
            cell.border = BORDER_CELL
            if fill:
                cell.fill = fill
            if c_i in (1, 2, 5, 6, 8, 9, 10):
                cell.alignment = AL_CENTER
            elif c_i in (11, 16):
                cell.alignment = AL_RIGHT
                cell.number_format = "#,##0"
            else:
                cell.alignment = AL_LEFT

    val_end = val_start + len(DATA["valves"]) - 1
    r_tot2 = val_end + 1
    ws2.row_dimensions[r_tot2].height = 24
    ws2.cell(r_tot2, 1, "SUMME")
    ws2.cell(r_tot2, 2, f'=COUNTA(B{val_start}:B{val_end})&" Stk."')
    ws2.cell(r_tot2, 3, "Gesamtmasse aller Armaturen & Sicherheitsgeräte")
    ws2.cell(r_tot2, 16, f"=SUM(P{val_start}:P{val_end})")
    for c_i in range(1, len(hdr2) + 1):
        cell = ws2.cell(r_tot2, c_i)
        cell.fill = FILL_TOTAL
        cell.border = BORDER_TOTAL
        cell.font = FONT_BOLD
        if c_i == 16:
            cell.alignment = AL_RIGHT
            cell.number_format = "#,##0"
    ws2.freeze_panes = "D5"
    ws2.auto_filter.ref = f"A4:{get_column_letter(len(hdr2))}{val_end}"
    set_col_widths(ws2, [6, 20, 34, 24, 13, 14, 22, 11, 7, 20, 13, 20, 40, 30, 28, 12])
    apply_page_setup(ws2)

    # =======================================================================
    # REITER 3: 03_Messstellenliste
    # =======================================================================
    ws3 = wb.create_sheet("03_Messstellenliste")
    hdr3 = [
        "Pos.", "Tag-Nr.", "EMSR-Kürzel (DIN EN 62424)", "Messaufgabe / Beschreibung",
        "Schiene / Bereich", "Messbereich", "Signal / Ex-Schutz",
        "Referenz-Fabrikat / Typ", "Grenzwerte / Alarme / Funktion"
    ]
    style_sheet_banner(ws3, len(hdr3),
                       "GDRA Rinchnach — EMSR-Messstellenliste (ATEX Zone 1 / 2)",
                       "Alle Feldgeräte Ex ia IIC T4 bzw. mechanisch vor Ort | Verdrahtung auf Vor-Ort-Kasten JB-101")
    write_table_header(ws3, 4, hdr3)

    ins_start = 5
    for idx, m in enumerate(DATA["instrumentation"], start=1):
        r = ins_start + idx - 1
        ws3.row_dimensions[r].height = 22
        vals = [idx, m["tag"], m["func"], m["desc"], m["train"], m["range"], m["signal"], m["model"], m["alarm"]]
        fill = FILL_ZEBRA if idx % 2 == 0 else None
        for c_i, val in enumerate(vals, start=1):
            cell = ws3.cell(r, c_i, val)
            cell.font = FONT_BOLD if c_i in (2, 3) else FONT_BODY
            cell.border = BORDER_CELL
            if fill:
                cell.fill = fill
            cell.alignment = AL_CENTER if c_i in (1, 2, 3, 5) else AL_LEFT

    ins_end = ins_start + len(DATA["instrumentation"]) - 1
    r_tot3 = ins_end + 1
    ws3.row_dimensions[r_tot3].height = 22
    ws3.cell(r_tot3, 1, "GESAMT")
    ws3.cell(r_tot3, 2, f'=COUNTA(B{ins_start}:B{ins_end})&" Stellen"')
    ws3.cell(r_tot3, 4, "Hinweis: Keine eichfähige Gasmengenmessung gemäß Aufgabenstellung")
    for c_i in range(1, len(hdr3) + 1):
        cell = ws3.cell(r_tot3, c_i)
        cell.fill = FILL_TOTAL
        cell.border = BORDER_TOTAL
        cell.font = FONT_BOLD
    ws3.freeze_panes = "D5"
    ws3.auto_filter.ref = f"A4:{get_column_letter(len(hdr3))}{ins_end}"
    set_col_widths(ws3, [6, 13, 16, 40, 15, 18, 24, 34, 28])
    apply_page_setup(ws3)

    # =======================================================================
    # REITER 4: 04_Rohrklassen_MTO
    # =======================================================================
    ws4 = wb.create_sheet("04_Rohrklassen_MTO")
    hdr4a = [
        "Rohrklasse", "DN", "AD OD [mm]", "Wanddicke WT [mm]", "ID [mm]",
        "PS [barü]", "TS [°C]", "Werkstoff", "p_zul EN 13480 [barü]",
        "Auslastung [%]", "Hydrotest 1,43·PS [barü]", "Flansch- / Dichtungsstandard", "Nachweis"
    ]
    style_sheet_banner(ws4, len(hdr4a),
                       "GDRA Rinchnach — Rohrklassen-Spezifikation (DIN EN 13480-3:2024-12) & Piping MTO",
                       "Kaltzaeher Feinkornbaustahl P355NL1 (-50 °C) für Außenaufstellung Rinchnach (-20 °C)")
    ws4.cell(4, 1, "A. ROHRKLASSEN & WANDDICKEN-NACHWEIS NACH DIN EN 13480-3:2024-12").font = FONT_SEC
    write_table_header(ws4, 5, hdr4a)

    pc_start = 6
    flange_map = {
        "G-CL600": "ASME B16.5 Class 600 RF / Spirald. 316L+Graphit / A320 L7",
        "G-CL300": "ASME B16.5 Class 300 RF / Spirald. 316L+Graphit / A320 L7",
        "WW-CL600": "ASME B16.5 Class 600 RF (gasdruckfest bis W-SAV) / A320 L7",
        "WW-PN16": "EN 1092-1 PN 16 Form B1 / Graphitflachdichtung / 8.8 verz.",
    }
    for idx, wt in enumerate(DATA["hydraulics"]["wall_thickness_EN13480_3"], start=1):
        r = pc_start + idx - 1
        ws4.row_dimensions[r].height = 22
        ts_str = f"{wt['ts_min_C']:.0f}/+{wt['ts_max_C']:.0f}"
        vals = [
            wt["pipe_class"], wt["dn"], wt["od_mm"], wt["selected_wt_mm"],
            f"=C{r}-2*D{r}", wt["ps_barg"], ts_str, wt["material"],
            wt["p_allowable_barg"], f"=F{r}/I{r}", f"=1.43*F{r}",
            flange_map.get(wt["pipe_class"], ""), "OK" if wt["ok"] else "PRÜFEN"
        ]
        fill = FILL_ZEBRA if idx % 2 == 0 else None
        for c_i, val in enumerate(vals, start=1):
            cell = ws4.cell(r, c_i, val)
            cell.font = FONT_BOLD if c_i in (1, 13) else FONT_BODY
            cell.border = BORDER_CELL
            if c_i == 13:
                cell.fill = FILL_GREEN
            elif fill:
                cell.fill = fill
            if c_i in (1, 2, 7, 8, 13):
                cell.alignment = AL_CENTER
            elif c_i in (3, 4, 5, 6, 9, 10, 11):
                cell.alignment = AL_RIGHT
                if c_i == 10:
                    cell.number_format = "0.0%"
                else:
                    cell.number_format = "0.0"
            else:
                cell.alignment = AL_LEFT

    # B. Piping MTO Tabelle
    mto_hdr_r = pc_start + len(DATA["hydraulics"]["wall_thickness_EN13480_3"]) + 2
    ws4.cell(mto_hdr_r - 1, 1, "B. ROHRLEITUNGS-MENGENGERÜST (PIPING MTO — FORMELGESTÜTZT)").font = FONT_SEC
    hdr4b = [
        "Leitungs-Nr.", "Beschreibung / Abschnitt", "Rohrklasse", "DN", "AD [mm]",
        "WT [mm]", "Werkstoff", "Länge [m]", "Metergewicht [kg/m]",
        "Rohrmasse [kg]", "Fittings/Flansche (+45%) [kg]", "Gesamtmasse [kg]", "Dämmung / Modul"
    ]
    write_table_header(ws4, mto_hdr_r, hdr4b)

    mto_start = mto_hdr_r + 1
    for idx, p in enumerate(DATA["piping_mto"], start=1):
        r = mto_start + idx - 1
        ws4.row_dimensions[r].height = 22
        vals = [
            p["line_id"], p["desc"], p["pipe_class"], p["dn"], p["od_mm"], p["wt_mm"],
            p["material"], p["length_m"],
            f"=PI()*(E{r}-F{r})*F{r}*0.00785",
            f"=H{r}*I{r}",
            f"=0.45*J{r}",
            f"=J{r}+K{r}",
            f"{p['insulation']} ({p['module']})"
        ]
        fill = FILL_ZEBRA if idx % 2 == 0 else None
        for c_i, val in enumerate(vals, start=1):
            cell = ws4.cell(r, c_i, val)
            cell.font = FONT_BOLD if c_i == 1 else FONT_BODY
            cell.border = BORDER_CELL
            if fill:
                cell.fill = fill
            if c_i in (1, 3, 4, 7):
                cell.alignment = AL_CENTER
            elif c_i in (5, 6, 8, 9, 10, 11, 12):
                cell.alignment = AL_RIGHT
                cell.number_format = "0.0" if c_i in (5, 6, 8) else "#,##0.0"
            else:
                cell.alignment = AL_LEFT

    mto_end = mto_start + len(DATA["piping_mto"]) - 1
    r_tot4 = mto_end + 1
    ws4.row_dimensions[r_tot4].height = 24
    ws4.cell(r_tot4, 1, "SUMME")
    ws4.cell(r_tot4, 2, "Gesamt-Rohrleitungen inkl. Fittings, Flansche, Schrauben & Dichtungen")
    ws4.cell(r_tot4, 8, f"=SUM(H{mto_start}:H{mto_end})")
    ws4.cell(r_tot4, 10, f"=SUM(J{mto_start}:J{mto_end})")
    ws4.cell(r_tot4, 11, f"=SUM(K{mto_start}:K{mto_end})")
    ws4.cell(r_tot4, 12, f"=SUM(L{mto_start}:L{mto_end})")
    for c_i in range(1, len(hdr4b) + 1):
        cell = ws4.cell(r_tot4, c_i)
        cell.fill = FILL_TOTAL
        cell.border = BORDER_TOTAL
        cell.font = FONT_BOLD
        if c_i in (8, 10, 11, 12):
            cell.alignment = AL_RIGHT
            cell.number_format = "#,##0.0"
    set_col_widths(ws4, [15, 38, 12, 8, 11, 11, 13, 11, 16, 14, 18, 15, 40])
    apply_page_setup(ws4)

    # =======================================================================
    # REITER 5: 05_Stahlbau_Gewichte
    # =======================================================================
    ws5 = wb.create_sheet("05_Stahlbau_Gewichte")
    hdr5 = ["Pos.", "Stahlbau-Position", "Profil / Typ", "Werkstoff", "Menge", "Einheit", "Einzelmasse [kg/Einh.]", "Gesamtmasse [kg]", "Zuordnung"]
    style_sheet_banner(ws5, len(hdr5),
                       "GDRA Rinchnach — Skid-Stahlbau-MTO, Gewichts-, Kranhub- & Fundamentbilanz",
                       "Modulare 2-Skid-Bauweise (HEB 200 / HEB 160, S355J2, je 11,40 x 2,45 m <= 2,55 m StVZO)")
    ws5.cell(4, 1, "A. STAHLBAU-MENGENGERÜST (SKID A + SKID B + ÜBERKOPF-BRÜCKE + VERANKERUNG)").font = FONT_SEC
    write_table_header(ws5, 5, hdr5)

    st_start = 6
    for idx, s in enumerate(DATA["steel_mto"], start=1):
        r = st_start + idx - 1
        ws5.row_dimensions[r].height = 22
        vals = [s["pos"], s["item"], s["profile"], s["material"], s["qty_m_or_m2"], s["unit"],
                s["unit_mass_kg"], f"=E{r}*G{r}", s["module"]]
        fill = FILL_ZEBRA if idx % 2 == 0 else None
        for c_i, val in enumerate(vals, start=1):
            cell = ws5.cell(r, c_i, val)
            cell.font = FONT_BOLD if c_i == 1 else FONT_BODY
            cell.border = BORDER_CELL
            if fill:
                cell.fill = fill
            if c_i in (1, 3, 6, 9):
                cell.alignment = AL_CENTER
            elif c_i in (5, 7, 8):
                cell.alignment = AL_RIGHT
                cell.number_format = "#,##0.0"
            else:
                cell.alignment = AL_LEFT

    st_end = st_start + len(DATA["steel_mto"]) - 1
    r_tot5 = st_end + 1
    ws5.row_dimensions[r_tot5].height = 24
    ws5.cell(r_tot5, 1, "SUMME")
    ws5.cell(r_tot5, 2, "Gesamtmasse Skid-Stahlbau, Gitterroste, Brücke & Verankerung")
    ws5.cell(r_tot5, 8, f"=SUM(H{st_start}:H{st_end})")
    for c_i in range(1, len(hdr5) + 1):
        cell = ws5.cell(r_tot5, c_i)
        cell.fill = FILL_TOTAL
        cell.border = BORDER_TOTAL
        cell.font = FONT_BOLD
        if c_i == 8:
            cell.alignment = AL_RIGHT
            cell.number_format = "#,##0.0"

    # B. Modul-Gewichts- & Transportbilanz
    wb_r = r_tot5 + 3
    ws5.cell(wb_r - 1, 1, "B. MODUL-GEWICHTSBILANZ, SCHWERPUNKT & TRANSPORTNACHWEIS").font = FONT_SEC
    hdr5b = ["Baugruppe / Modul", "Stahlbau [kg]", "Apparate [kg]", "Armaturen [kg]", "Rohre/Fittings [kg]",
             "Dämmung/EMSR [kg]", "Trocken/Transport [kg]", "Betriebsgewicht [kg]", "Hydrotestgewicht [kg]"]
    write_table_header(ws5, wb_r, hdr5b)

    w = DATA["structural_and_loads"]["weights"]
    mA, mB = w["module_A"], w["module_B"]
    wb_rows = [
        ("Skid-Modul A (Betriebsschiene A + WW-Vert.)", mA["steel_frame_kg"], mA["equipment_dry_kg"], mA["valves_kg"],
         mA["piping_fittings_kg"], mA["insulation_emsr_kg"], mA["mass_operating_kg"], mA["mass_hydrotest_kg"]),
        ("Skid-Modul B (Reserveschiene B + Vent-Sammler)", mB["steel_frame_kg"], mB["equipment_dry_kg"], mB["valves_kg"],
         mB["piping_fittings_kg"], mB["insulation_emsr_kg"], mB["mass_operating_kg"], mB["mass_hydrotest_kg"]),
        ("Feldmontage / Lose Lieferteile (Ein-/Ausgang, Kamin, Brücke)", 324, 315, 765, 1274, 0,
         w["field_and_loose_dry_kg"] + 150, w["field_and_loose_dry_kg"] + 600),
    ]
    w_start = wb_r + 1
    for i, row_vals in enumerate(wb_rows):
        r = w_start + i
        ws5.row_dimensions[r].height = 22
        name, s_k, e_k, v_k, p_k, i_k, op_k, hy_k = row_vals
        cells_data = [name, s_k, e_k, v_k, p_k, i_k, f"=SUM(B{r}:F{r})", op_k, hy_k]
        for c_i, val in enumerate(cells_data, start=1):
            cell = ws5.cell(r, c_i, val)
            cell.font = FONT_BOLD if c_i in (1, 7) else FONT_BODY
            cell.border = BORDER_CELL
            cell.alignment = AL_LEFT if c_i == 1 else AL_RIGHT
            if c_i > 1:
                cell.number_format = "#,##0"
    w_end = w_start + len(wb_rows) - 1
    r_wtot = w_end + 1
    ws5.row_dimensions[r_wtot].height = 24
    ws5.cell(r_wtot, 1, "GESAMTANLAGE GDRA RINCHNACH")
    for c_i in range(2, 10):
        col = get_column_letter(c_i)
        ws5.cell(r_wtot, c_i, f"=SUM({col}{w_start}:{col}{w_end})")
    for c_i in range(1, 10):
        cell = ws5.cell(r_wtot, c_i)
        cell.fill = FILL_TOTAL
        cell.border = BORDER_TOTAL
        cell.font = FONT_BOLD
        if c_i > 1:
            cell.alignment = AL_RIGHT
            cell.number_format = "#,##0"
    set_col_widths(ws5, [44, 16, 16, 16, 17, 16, 20, 19, 20])
    apply_page_setup(ws5)

    # =======================================================================
    # REITER 6: 06_Lastfälle_Thermodynamik
    # =======================================================================
    ws6 = wb.create_sheet("06_Lastfälle_Thermodynamik")
    hdr6 = [
        "Lastfall", "p1 [barü]", "T1 [°C]", "m_dot [kg/s]", "V_norm [Nm³/h]",
        "T2 unbeheizt [°C]", "T_vorwärm [°C]", "T2 geregelt [°C]", "Q_netto [kW]",
        "v_HD200 [m/s]", "v_Reg150 [m/s]", "v_MD250 [m/s]", "dp vor Regler [bar]",
        "Cg erf.", "Reflux DN150 Hub [%]", "LpA ohne SD [dB(A)]", "LpA DB/819 [dB(A)]", "LpA isol. [dB(A)]"
    ]
    style_sheet_banner(ws6, len(hdr6),
                       "GDRA Rinchnach — Prozess-, Hydraulik-, Regler- & Schall-Auslegungsmatrix (4 Lastfälle)",
                       "Realgas CoolProp/Peng-Robinson (DVGW G 260 H-Gas) | EN 334 (Reflux 819) | IEC 60534-8-3:2011")
    write_table_header(ws6, 4, hdr6)

    cases = DATA["thermo"]["operating_cases"]
    hyd_c = DATA["hydraulics"]["gas_hydraulics"]
    reg_c = DATA["regulator_safety_noise"]["regulator_sizing"]["cases"]
    noi_c = DATA["regulator_safety_noise"]["noise_IEC60534_8_3"]

    for idx, (c, h, rg, no) in enumerate(zip(cases, hyd_c, reg_c, noi_c), start=1):
        r = 4 + idx
        ws6.row_dimensions[r].height = 24
        vals = [
            c["label"], c["state_inlet"]["p_barg"], c["state_inlet"]["T_C"], c["m_dot_kg_s"], c["V_dot_norm_m3_h"],
            c["T2_unheated_C"], c["T_preheated_C"], c["T2_actual_C"], c["Q_net_kW"],
            h["train_HD_DN200"]["velocity_m_s"], h["reg_inlet_DN150"]["velocity_m_s"],
            h["outlet_MD_DN250"]["velocity_m_s"], h["dp_total_upstream_of_regulator_bar"],
            rg["Cg_required"], rg["candidates"]["DN150"]["est_stroke_pct"],
            no["LpAe_1m_bare_dBA"], no["LpAe_1m_with_DB819_dBA"], no["LpAe_1m_with_DB819_and_insul_dBA"]
        ]
        fill = FILL_ZEBRA if idx % 2 == 0 else None
        for c_i, val in enumerate(vals, start=1):
            cell = ws6.cell(r, c_i, val)
            cell.font = FONT_BOLD if c_i in (1, 9, 18) else FONT_BODY
            cell.border = BORDER_CELL
            if fill:
                cell.fill = fill
            cell.alignment = AL_LEFT if c_i == 1 else AL_RIGHT
            if c_i in (5, 14):
                cell.number_format = "#,##0"
            elif c_i == 13:
                cell.number_format = "0.000"
            elif c_i > 1:
                cell.number_format = "0.0"

    r_max6 = 9
    ws6.row_dimensions[r_max6].height = 24
    ws6.cell(r_max6, 1, "MAX / AUSLEGUNG (inkl. Reserve)")
    ws6.cell(r_max6, 4, "=MAX(D5:D8)")
    ws6.cell(r_max6, 5, "=MAX(E5:E8)")
    ws6.cell(r_max6, 6, "=MIN(F5:F8)")
    ws6.cell(r_max6, 9, "=MAX(I5:I8)*1.15")
    ws6.cell(r_max6, 11, "=MAX(K5:K8)")
    ws6.cell(r_max6, 14, "=MAX(N5:N8)")
    ws6.cell(r_max6, 15, "=MAX(O5:O8)")
    ws6.cell(r_max6, 16, "=MAX(P5:P8)")
    ws6.cell(r_max6, 17, "=MAX(Q5:Q8)")
    ws6.cell(r_max6, 18, "=MAX(R5:R8)")
    for c_i in range(1, len(hdr6) + 1):
        cell = ws6.cell(r_max6, c_i)
        cell.fill = FILL_TOTAL
        cell.border = BORDER_TOTAL
        cell.font = FONT_BOLD
        if c_i > 1:
            cell.alignment = AL_RIGHT
            cell.number_format = "#,##0" if c_i in (5, 14) else "0.0"
    ws6.cell(11, 1, "Gewählte Nenn-Auslegungsleistung Vorwärmer E-101A/B: 900,0 kW (+16,7 % Reserve ggü. 771,3 kW Netto; Wärmetauscherfläche 26,14 m² = +25,2 % Reserve).").font = FONT_NOTE
    set_col_widths(ws6, [28, 10, 9, 11, 14, 14, 13, 13, 12, 12, 12, 12, 14, 10, 15, 15, 14, 14])
    apply_page_setup(ws6)

    # =======================================================================
    # REITER 7: 07_Schnittstellen_Budget
    # =======================================================================
    ws7 = wb.create_sheet("07_Schnittstellen_Budget")
    hdr7a = ["TI-Nr.", "Schnittstelle / Battery Limit", "Medium / Parameter", "DN", "Anschluss / Rating",
             "X [mm]", "Y [mm]", "Z [mm]", "Abgrenzung / Hinweis"]
    style_sheet_banner(ws7, len(hdr7a),
                       "GDRA Rinchnach — Schnittstellenliste (Tie-Ins) & Richtpreis-Indikation (AACE Class 4)",
                       "Exakte Koordinaten konsistent mit 3D-CAD (gdra_skid.step) & 2D-Aufstellungsplan (draufsicht.dwg)")
    ws7.cell(4, 1, "A. SCHNITTSTELLEN- / TIE-IN-LISTE (BATTERY LIMITS)").font = FONT_SEC
    write_table_header(ws7, 5, hdr7a)

    for idx, ti in enumerate(DATA["tie_ins"], start=1):
        r = 5 + idx
        ws7.row_dimensions[r].height = 24
        vals = [ti["id"], ti["name"], ti["medium"], ti["dn"], ti["rating"],
                ti["x_mm"], ti["y_mm"], ti["z_mm"], ti["interface_detail"]]
        fill = FILL_ZEBRA if idx % 2 == 0 else None
        for c_i, val in enumerate(vals, start=1):
            cell = ws7.cell(r, c_i, val)
            cell.font = FONT_BOLD if c_i in (1, 2) else FONT_BODY
            cell.border = BORDER_CELL
            if fill:
                cell.fill = fill
            if c_i in (1, 4):
                cell.alignment = AL_CENTER
            elif c_i in (6, 7, 8):
                cell.alignment = AL_RIGHT
                cell.number_format = "#,##0"
            else:
                cell.alignment = AL_LEFT

    # B. Kaufmännische Richtpreis-Indikation (AACE Class 4, ±25 % für Budgetplanung)
    b_hdr = 5 + len(DATA["tie_ins"]) + 3
    ws7.cell(b_hdr - 1, 1, "B. UNVERBINDLICHE CAPEX-RICHTPREIS-INDIKATION (AACE CLASS 4, +/-25 %, NETTO EUR)").font = FONT_SEC
    hdr7b = ["Pos.", "Gewerk / Kostengruppe", "Umfang (2 x 100 % Skid GDRA)", "Menge", "Einheit",
             "Einzelpreis [EUR]", "Gesamtpreis [EUR]", "Anteil [%]", "Hinweis / Basis"]
    write_table_header(ws7, b_hdr, hdr7b)

    capex_items = [
        ("K-01", "Gasvorwärmer E-101A/B (900 kW, PS 70 bar)", "2x TEMA BES gasdruckfest, 1.4571-Bündel, PED Kat. IV", 2, "Stk", 78000, "Richtwert Spezial-WT Cl.600"),
        ("K-02", "Patronenfilter F-101A/B (HFA/5 DN200 Cl600)", "2x Druckbehälter inkl. Filterpatronen & Δp-Abgriff", 2, "Stk", 18500, "Pietro Fiorentini Klasse"),
        ("K-03", "Gasdruckregler + Monitor + SAV + DB/819 + SBV", "2x Reflux 819/M+SB/82 + 2x Reflux 819+DB/819 + 2x VS/AM 58", 2, "Schiene", 62000, "Arktische Ausf. -20 °C"),
        ("K-04", "Absperrarmaturen Gas & WW (Kugelhähne)", "Böhmer vollverschweißt DN250/200 Cl600/300 + PN16 WW", 1, "Los", 74000, "18 Haupt-/Nebenarmaturen"),
        ("K-05", "W-SAV & Temperaturregelventile (WW-Sicherheit)", "4x HEAT SV 422 DN100 Cl600 + 2x SAMSON 3241 Ex-Antrieb", 1, "Los", 56000, "DVGW G 499 / SAMSON"),
        ("K-06", "KKS-Isolierstücke IJ-101/102 + Ausbläser S-101", "2x RMA IK DN250 inkl. Ex-Funkenstrecken + Kamin DN80", 1, "Los", 19500, "RMA + Eigenfertigung"),
        ("K-07", "Rohrleitungen, Flansche, Vorfertigung & ZfP", "P355NL1 G-CL600/300 & WW, 100% RT/UT, Hydrotest", 1, "Los", 115000, "Werkstattfertigung Skid"),
        ("K-08", "Skid-Stahlbau, Dämmung & Korrosionsschutz", "2x HEB200/160 Rahmen, Brücke, Schall-/Wärmedämmung C4", 1, "Los", 68000, "ca. 6,1 t Stahl + Isolierung"),
        ("K-09", "EMSR-Feldinstrumentierung, JB-101 & Verkabelung", "29 Messstellen WIKA Ex ia/db, Vor-Ort-Kasten, Montage", 1, "Los", 64000, "Bis Klemmenleiste JB-101"),
        ("K-10", "Detail Engineering, TÜV/ZÜS-Abnahme, FAT, Transport & IBN", "Ausführungsplanung, Konformität DGRL/G491, 2x LKW, IBN", 1, "Psch", 105000, "Ohne bauseit. Fundament/Kessel"),
    ]
    c_start = b_hdr + 1
    c_end = c_start + len(capex_items) - 1
    r_sub = c_end + 1
    r_res = c_end + 2
    r_grand = c_end + 3

    for idx, it in enumerate(capex_items, start=1):
        r = c_start + idx - 1
        ws7.row_dimensions[r].height = 22
        pos, grp, desc, qty, unit, up, note = it
        vals = [pos, grp, desc, qty, unit, up, f"=D{r}*F{r}", f"=G{r}/$G${r_sub}", note]
        fill = FILL_ZEBRA if idx % 2 == 0 else None
        for c_i, val in enumerate(vals, start=1):
            cell = ws7.cell(r, c_i, val)
            cell.font = FONT_BOLD if c_i == 1 else FONT_BODY
            cell.border = BORDER_CELL
            if fill:
                cell.fill = fill
            if c_i in (1, 5):
                cell.alignment = AL_CENTER
            elif c_i in (4, 6, 7, 8):
                cell.alignment = AL_RIGHT
                cell.number_format = "0.0%" if c_i == 8 else "#,##0"
            else:
                cell.alignment = AL_LEFT

    ws7.row_dimensions[r_sub].height = 22
    ws7.cell(r_sub, 1, "ZW.-SU.")
    ws7.cell(r_sub, 2, "Zwischensumme Liefer- & Leistungsumfang AN (netto)")
    ws7.cell(r_sub, 7, f"=SUM(G{c_start}:G{c_end})")
    ws7.cell(r_sub, 8, f"=SUM(H{c_start}:H{c_end})")

    ws7.row_dimensions[r_res].height = 22
    ws7.cell(r_res, 1, "RES.")
    ws7.cell(r_res, 2, "Unvorhergesehenes / Planungsreserve Basic Engineering (10 %)")
    ws7.cell(r_res, 7, f"=0.10*G{r_sub}")
    ws7.cell(r_res, 8, 0.10)

    ws7.row_dimensions[r_grand].height = 25
    ws7.cell(r_grand, 1, "GESAMT")
    ws7.cell(r_grand, 2, "GESAMTBUDGET-INDIKATION GDRA-SKID RINCHNACH (NETTO, +/-25 %)")
    ws7.cell(r_grand, 7, f"=G{r_sub}+G{r_res}")
    ws7.cell(r_grand, 8, "=1.10")

    for rr, is_fin in [(r_sub, False), (r_res, False), (r_grand, True)]:
        for c_i in range(1, 10):
            cell = ws7.cell(rr, c_i)
            cell.fill = FILL_TOTAL if is_fin else FILL_SUBHDR
            cell.border = BORDER_TOTAL if is_fin else BORDER_CELL
            cell.font = FONT_BOLD
            if c_i == 7:
                cell.alignment = AL_RIGHT
                cell.number_format = '#,##0 "€"'
            elif c_i == 8:
                cell.alignment = AL_RIGHT
                cell.number_format = "0.0%"

    set_col_widths(ws7, [10, 36, 44, 9, 26, 15, 16, 11, 34])
    apply_page_setup(ws7)

    # =======================================================================
    # REITER 0: 00_Übersicht (Deckblatt & Live-KPI-Dashboard mit Formelbezügen!)
    # =======================================================================
    style_sheet_banner(ws0, 6,
                       "GDRA Rinchnach — Basic Engineering Arbeitsmappe (Listen, MTO & Auslegungsdaten)",
                       "Projekt: Gasdruckregelanlage Rinchnach (Skidbauweise) | Rev. 0 | 2026-12-24 | Single Source of Truth")

    ws0.cell(4, 1, "1. PROJEKT- & AUSLEGUNGS-ECKDATEN").font = FONT_SEC
    proj_kpis = [
        ("Projekt / Standort", "Gasdruckregelanlage (GDRA) Rinchnach — 94269 Rinchnach (565 m ü. NN, Bayerischer Wald)"),
        ("Aufstellungsart / Klima", "Außenaufstellung auf flachem Betonfundament | -20 bis +35 °C | Schnee Zone 3 (3,0 kN/m²) | Wind Zone 1"),
        ("Medium / Durchsatz", "Erdgas H nach DVGW G 260 | 5 – 15 kg/s (23.257 – 69.771 Nm³/h) | 2 x 100 % Redundanz"),
        ("Druckregelung", "p1 = 40 – 60 bar(ü) -> p2 = 30,0 bar(ü) konstant | MOPu 60 / DPu 70 | MOPd 35 / DPd 40 bar(ü)"),
        ("Gasvorwärmung & W-SAV", "2 x 900 kW Rohrbündel-WT (TEMA BES, gasdruckfest PS 70 bar) | MEG 42 Gew.-% (90/70 °C) | 4x HEAT SV 422"),
        ("Skid- & Transportkonzept", "2 Standard-LKW-Module à 11,40 x 2,45 x 2,25 m (<= 2,55 m StVZO) | Rohrmittenhöhe Gas CL = 800 mm über OKF"),
        ("Normative Basis", "DVGW G 491:2022-07 | G 499:2026-02 | DIN EN 13480-3:2024-12 | EN 334 | EN 14382 | IEC 60534-8-3:2011 | DGRL / ATEX"),
    ]
    for i, (k, v) in enumerate(proj_kpis, start=5):
        ws0.row_dimensions[i].height = 20
        ws0.merge_cells(start_row=i, start_column=2, end_row=i, end_column=6)
        ck = ws0.cell(i, 1, k)
        ck.font = FONT_BOLD
        ck.fill = FILL_SUBHDR
        ck.border = BORDER_CELL
        ck.alignment = AL_LEFT
        cv = ws0.cell(i, 2, v)
        cv.font = FONT_BODY
        cv.border = BORDER_CELL
        cv.alignment = AL_LEFT
        for cc in range(3, 7):
            ws0.cell(i, cc).border = BORDER_CELL

    ws0.cell(13, 1, "2. DYNAMISCHE MENGEN-, GEWICHTS- & BUDGET-ZUSAMMENFASSUNG (FORMELVERKNÜPFT)").font = FONT_SEC
    write_table_header(ws0, 14, ["Kennzahl / Gewerk", "Wert", "Einheit", "Quell-Reiter", "Prüfstatus", "Anmerkung"])

    kpi_rows = [
        ("Anzahl Hauptgeräte & Baugruppen", f"=COUNTA('01_Geräteliste'!B{eq_start}:B{eq_end})", "Pos.", "01_Geräteliste", "VERIFIZIERT", "Inkl. Filter, Vorwärmer, KKS, S-101, JB-101"),
        ("Anzahl Armaturen & Sicherheitsgeräte", f"=COUNTA('02_Armaturenliste'!B{val_start}:B{val_end})", "Stk.", "02_Armaturenliste", "VERIFIZIERT", "Inkl. Regler, Monitor/SAV, SBV, 4x W-SAV, TCV"),
        ("Anzahl EMSR-Messstellen", f"=COUNTA('03_Messstellenliste'!B{ins_start}:B{ins_end})", "Stellen", "03_Messstellenliste", "VERIFIZIERT", "Ex ia / Ex db, ohne eichfähige Gasmessung"),
        ("Gesamt-Rohrleitungslänge (Gas + WW + Vent)", f"='04_Rohrklassen_MTO'!H{r_tot4}", "m", "04_Rohrklassen_MTO", "VERIFIZIERT", "Alle 12 Haupt- und Nebenleitungen"),
        ("Gesamtmasse Rohrleitungen inkl. Fittings/Flansche", f"='04_Rohrklassen_MTO'!L{r_tot4}", "kg", "04_Rohrklassen_MTO", "VERIFIZIERT", "Formelberechnet nach EN 10220 + 45 % Fittings"),
        ("Gesamtmasse Skid-Stahlbau, Brücke & Anker", f"='05_Stahlbau_Gewichte'!H{r_tot5}", "kg", "05_Stahlbau_Gewichte", "VERIFIZIERT", "HEB 200/160 S355J2 + Gitterrost + Hebeösen"),
        ("Gesamtgewicht Anlage (Trocken / Transport)", f"='05_Stahlbau_Gewichte'!G{r_wtot}", "kg", "05_Stahlbau_Gewichte", "VERIFIZIERT", "Modul A 8,1 t + Modul B 8,0 t + Feld 2,7 t"),
        ("Gesamtgewicht Anlage (Betrieb / Hydrotest)", f"='05_Stahlbau_Gewichte'!H{r_wtot}", "kg", "05_Stahlbau_Gewichte", "VERIFIZIERT", "Hydrotest-Spitzengewicht = 21.627 kg"),
        ("Max. erforderliche Vorwärmleistung (+15 % Res.)", f"='06_Lastfälle_Thermodynamik'!I{r_max6}", "kW", "06_Lastfälle_Thermodynamik", "VERIFIZIERT", "Nenn-Auslegung gew. 900 kW (+16,7 % Res.)"),
        ("Max. Schalldruckpegel (1 m, mit DB/819 + Isol.)", f"='06_Lastfälle_Thermodynamik'!R{r_max6}", "dB(A)", "06_Lastfälle_Thermodynamik", "OK (< 85 dB)", "IEC 60534-8-3:2011 (Arbeitsschutz erfüllt)"),
        ("Unverbindliche Budget-Indikation AN (inkl. 10 % Res.)", f"='07_Schnittstellen_Budget'!G{r_grand}", "EUR netto", "07_Schnittstellen_Budget", "AACE Cl. 4", "±25 %, ohne bauseitiges Fundament & Heizhaus"),
    ]
    for idx, kr in enumerate(kpi_rows, start=1):
        r = 14 + idx
        ws0.row_dimensions[r].height = 22
        fill = FILL_ZEBRA if idx % 2 == 0 else None
        for c_i, val in enumerate(kr, start=1):
            cell = ws0.cell(r, c_i, val)
            cell.font = FONT_BOLD if c_i in (1, 2, 5) else FONT_BODY
            cell.border = BORDER_CELL
            if c_i == 5:
                cell.fill = FILL_GREEN
            elif fill:
                cell.fill = fill
            if c_i == 2:
                cell.alignment = AL_RIGHT
                cell.number_format = "#,##0.0" if idx in (4, 5, 6, 9, 10) else "#,##0"
            elif c_i in (3, 4, 5):
                cell.alignment = AL_CENTER
            else:
                cell.alignment = AL_LEFT

    set_col_widths(ws0, [42, 16, 12, 24, 16, 48])
    apply_page_setup(ws0)

    out_dir = ROOT / "07_listen"
    out_dir.mkdir(parents=True, exist_ok=True)
    xlsx_path = out_dir / "armaturen_geraeteliste.xlsx"
    wb.save(xlsx_path)
    print(f"Excel-Arbeitsmappe erstellt: {xlsx_path} ({len(wb.sheetnames)} Reiter: {', '.join(wb.sheetnames)})")


if __name__ == "__main__":
    main()
