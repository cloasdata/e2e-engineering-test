"""
Erstellt die normgerechte Armaturen- und Geraeteliste (Excel .xlsx)
fuer die Gasdruckregelanlage (GDRA) Rinchnach 2 x 100 %.
100 % konsistent mit R&I-Fliessbild (GDRA-PID-001), 01_auslegung/rahmendaten.md
und 03_komponenten/komponentenrecherche.md.
"""

import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

wb = Workbook()

# Corporate Styling (Bavaria Gas Engineering GmbH)
NAVY = "0D3B66"
STEEL = "D9E6F2"
ZEBRA = "F7FAFC"
ACCENT = "EBF3FA"
BORDER_COLOR = "B8C4D0"

font_title = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
font_sub = Font(name="Calibri", size=10, italic=True, color="1E293B")
font_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
font_sec = Font(name="Calibri", size=11, bold=True, color=NAVY)
font_body = Font(name="Calibri", size=10, color="111827")
font_bold = Font(name="Calibri", size=10, bold=True, color="111827")
font_tag = Font(name="Calibri", size=10, bold=True, color=NAVY)

fill_navy = PatternFill("solid", fgColor=NAVY)
fill_steel = PatternFill("solid", fgColor=STEEL)
fill_zebra = PatternFill("solid", fgColor=ZEBRA)
fill_accent = PatternFill("solid", fgColor=ACCENT)

thin = Side(style="thin", color=BORDER_COLOR)
med_navy = Side(style="medium", color=NAVY)
border_cell = Border(left=thin, right=thin, top=thin, bottom=thin)
border_total = Border(left=thin, right=thin, top=med_navy, bottom=med_navy)


def style_table_sheet(ws, title, subtitle, headers, rows, col_widths, sum_cols=None, center_cols=None):
    sum_cols = sum_cols or []
    center_cols = center_cols or []
    n_cols = len(headers)

    # Banner
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=n_cols)
    c1 = ws.cell(row=1, column=1, value=title)
    c1.font = font_title
    c1.fill = fill_navy
    c1.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 28

    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=n_cols)
    c2 = ws.cell(row=2, column=1, value=subtitle)
    c2.font = font_sub
    c2.fill = fill_steel
    c2.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[2].height = 20

    # Headers (Row 4)
    hdr_row = 4
    ws.row_dimensions[hdr_row].height = 28
    for col_idx, h in enumerate(headers, 1):
        cell = ws.cell(row=hdr_row, column=col_idx, value=h)
        cell.font = font_hdr
        cell.fill = fill_navy
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border_cell

    # Data rows
    for r_i, row_data in enumerate(rows):
        excel_row = hdr_row + 1 + r_i
        ws.row_dimensions[excel_row].height = 22
        is_zebra = (r_i % 2 == 1)
        for c_i, val in enumerate(row_data, 1):
            cell = ws.cell(row=excel_row, column=c_i, value=val)
            cell.font = font_tag if c_i == 1 else font_body
            if is_zebra:
                cell.fill = fill_zebra
            cell.border = border_cell
            if c_i in center_cols:
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            elif isinstance(val, (int, float)) or (isinstance(val, str) and val.startswith("=")):
                cell.alignment = Alignment(horizontal="right", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)

    # Total row if sum_cols provided
    last_data_row = hdr_row + len(rows)
    if sum_cols:
        tot_row = last_data_row + 1
        ws.row_dimensions[tot_row].height = 24
        ws.cell(row=tot_row, column=1, value="SUMME / GESAMT").font = font_bold
        for c_i in range(1, n_cols + 1):
            cell = ws.cell(row=tot_row, column=c_i)
            cell.fill = fill_accent
            cell.border = border_total
            if c_i in sum_cols:
                col_ltr = get_column_letter(c_i)
                cell.value = f"=SUM({col_ltr}{hdr_row+1}:{col_ltr}{last_data_row})"
                cell.font = font_bold
                cell.alignment = Alignment(horizontal="right", vertical="center")
                cell.number_format = "#,##0"

    # Column widths & view settings
    for c_i, w in enumerate(col_widths, 1):
        ws.column_dimensions[get_column_letter(c_i)].width = w
    ws.freeze_panes = f"A{hdr_row + 1}"
    ws.auto_filter.ref = f"A{hdr_row}:{get_column_letter(n_cols)}{last_data_row}"
    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0


# ===========================================================================
# BLATT 1: UEBERSICHT
# ===========================================================================
ws_ov = wb.active
ws_ov.title = "Übersicht"
ws_ov.merge_cells("A1:F1")
ws_ov["A1"] = "ARMATUREN-, GERÄTE-, INSTRUMENTIERUNGS- & ROHRLEITUNGSLISTE – GDRA RINCHNACH"
ws_ov["A1"].font = font_title
ws_ov["A1"].fill = fill_navy
ws_ov["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
ws_ov.row_dimensions[1].height = 30

meta = [
    ("Projekt / Anlage", "Gasdruckregelanlage (GDRA) Rinchnach 2 × 100 %", "Projekt-Nr.", "BGE-2026-GDRA-01"),
    ("Planungsbüro (Beispiel)", "Bavaria Gas Engineering GmbH, Regensburg", "R&I-Referenz", "GDRA-PID-001 (Rev. A)"),
    ("Standort / Aufstellung", "Rinchnach (Bay. Wald), Außenaufstellung, CL +800 mm", "Datum / Status", "20.12.2026 / Basic Engineering"),
    ("Medium / Durchsatz", "Erdgas H (DVGW G 260), 5 – 15 kg/s (22.971 – 68.914 Nm³/h)", "Normen", "DVGW G 491, EN 12186, EN 13480"),
    ("Druck / Temperatur", "Eingang 40–60 bar(ü), 0–15 °C -> Ausgang 30 bar(ü), ≥ 5 °C", "Fundament", "12.000 × 6.500 × 400 mm Beton"),
]
for idx, (k1, v1, k2, v2) in enumerate(meta, 3):
    ws_ov.row_dimensions[idx].height = 20
    ws_ov.cell(row=idx, column=1, value=k1).font = font_bold
    ws_ov.cell(row=idx, column=2, value=v1).font = font_body
    ws_ov.merge_cells(start_row=idx, start_column=2, end_row=idx, end_column=3)
    ws_ov.cell(row=idx, column=4, value=k2).font = font_bold
    ws_ov.cell(row=idx, column=5, value=v2).font = font_body
    ws_ov.merge_cells(start_row=idx, start_column=5, end_row=idx, end_column=6)
    for col in range(1, 7):
        ws_ov.cell(row=idx, column=col).border = border_cell
        if col in (1, 4):
            ws_ov.cell(row=idx, column=col).fill = fill_steel

ws_ov["A10"] = "ZUSAMMENFASSUNG DER MENGENGERÜSTE (DYNAMISCHE FORMELN)"
ws_ov["A10"].font = font_sec

ov_headers = ["Kategorie / Tabellenblatt", "Anzahl Positionen", "Gesamtstückzahl", "Gesamtmasse leer [kg]", "Referenzdokument", "Status"]
for ci, h in enumerate(ov_headers, 1):
    c = ws_ov.cell(row=11, column=ci, value=h)
    c.font = font_hdr
    c.fill = fill_navy
    c.alignment = Alignment(horizontal="center", vertical="center")
    c.border = border_cell
ws_ov.row_dimensions[11].height = 24

ov_rows = [
    ("Geräte & Apparate (Blatt: Geräte)", "=COUNTA(Geräte!A5:A13)", "=SUM(Geräte!D5:D13)", "=SUM(Geräte!O5:O13)", "GDRA-PID-001 / 3D-CAD", "Geprüft"),
    ("Armaturen & Sicherheit (Blatt: Armaturen)", "=COUNTA(Armaturen!A5:A23)", "=SUM(Armaturen!D5:D23)", "=SUM(Armaturen!M5:M23)", "GDRA-PID-001 / 3D-CAD", "Geprüft"),
    ("Instrumentierung (Blatt: Instrumentierung)", "=COUNTA(Instrumentierung!A5:A16)", "=SUM(Instrumentierung!D5:D16)", "=SUM(Instrumentierung!K5:K16)", "GDRA-PID-001", "Geprüft"),
    ("Rohrleitungsstränge (Blatt: Rohrleitungen)", "=COUNTA(Rohrleitungen!A5:A14)", "=SUM(Rohrleitungen!J5:J14)", "=SUM(Rohrleitungen!K5:K14)", "EN 13480-3 / Isometrie", "Geprüft"),
]
for ri, r in enumerate(ov_rows, 12):
    ws_ov.row_dimensions[ri].height = 22
    for ci, v in enumerate(r, 1):
        c = ws_ov.cell(row=ri, column=ci, value=v)
        c.font = font_bold if ci == 1 else font_body
        c.border = border_cell
        if ci in (2, 3, 4):
            c.alignment = Alignment(horizontal="right", vertical="center")
            c.number_format = "#,##0"
        elif ci == 6:
            c.alignment = Alignment(horizontal="center", vertical="center")

ws_ov.row_dimensions[16].height = 24
ws_ov.cell(row=16, column=1, value="GESAMT ANLAGE (OHNE BETONFUNDAMENT)").font = font_bold
ws_ov.cell(row=16, column=2, value="=SUM(B12:B15)").number_format = "#,##0"
ws_ov.cell(row=16, column=3, value="=SUM(C12:C14)").number_format = "#,##0"
ws_ov.cell(row=16, column=4, value="=SUM(D12:D15)").number_format = "#,##0"
ws_ov.cell(row=16, column=5, value="Single Source of Truth")
ws_ov.cell(row=16, column=6, value="Vollständig")
for ci in range(1, 7):
    c = ws_ov.cell(row=16, column=ci)
    c.font = font_bold
    c.fill = fill_accent
    c.border = border_total
    if ci in (2, 3, 4):
        c.alignment = Alignment(horizontal="right", vertical="center")
    elif ci == 6:
        c.alignment = Alignment(horizontal="center", vertical="center")

for ci, w in enumerate([36, 18, 18, 22, 26, 16], 1):
    ws_ov.column_dimensions[get_column_letter(ci)].width = w

# ===========================================================================
# BLATT 2: GERAETE
# ===========================================================================
ws_eq = wb.create_sheet("Geräte")
eq_headers = [
    "Tag-Nr.", "Benennung / Funktion", "Schiene", "Anz.", "Medium",
    "DN", "PN / Class", "PS [bar(ü)]", "TS [°C]", "Werkstoff",
    "Auslegungsdaten", "Hersteller & Typ", "Hauptabmessungen [mm]",
    "Einzelmasse [kg]", "Gesamtmasse [kg]", "Bemerkungen"
]
eq_rows = [
    ["F-101A", "Patronenfilter (einfach)", "Schiene A", 1, "Erdgas H", "DN 200", "PN 100 / Cl. 600", 70, "-20 / +60", "P355NL1 / A350 LF2", "68.914 Nm³/h, 5 µm (98 %), Δp ≤ 50 mbar", "Pietro Fiorentini HFA-200-600-TRC", "L=1.100, Ø508, H=1.850", 480, "=D5*N5", "Schnellverschluss oben, PED"],
    ["F-101B", "Patronenfilter (einfach)", "Schiene B", 1, "Erdgas H", "DN 200", "PN 100 / Cl. 600", 70, "-20 / +60", "P355NL1 / A350 LF2", "68.914 Nm³/h, 5 µm (98 %), Δp ≤ 50 mbar", "Pietro Fiorentini HFA-200-600-TRC", "L=1.100, Ø508, H=1.850", 480, "=D6*N6", "100 % Redundanz, PED"],
    ["E-101A", "Indirekter Gasvorwärmer (Rohrbündel)", "Schiene A", 1, "Erdgas H / H2O-Glyk.", "DN 200", "PN 100 / Cl. 600", 70, "-20 / +90", "P355NL1 / 1.4404", "Q_Ausl = 1.000 kW (Q_net = 836,3 kW), A ≈ 48,4 m²", "HEAT Gas Technologies GVW-1000", "L=2.600, Ø780 Mantel, H=2.100", 2800, "=D7*N7", "Gasbrenner ATEX Ex-d, 80 mm Isolierung"],
    ["E-101B", "Indirekter Gasvorwärmer (Rohrbündel)", "Schiene B", 1, "Erdgas H / H2O-Glyk.", "DN 200", "PN 100 / Cl. 600", 70, "-20 / +90", "P355NL1 / 1.4404", "Q_Ausl = 1.000 kW (Q_net = 836,3 kW), A ≈ 48,4 m²", "HEAT Gas Technologies GVW-1000", "L=2.600, Ø780 Mantel, H=2.100", 2800, "=D8*N8", "100 % Redundanz, Glykol bis -30 °C"],
    ["H-101", "Eingangssammler (HD-Verteiler)", "Gemeinsam", 1, "Erdgas H", "DN 200", "PN 100 / Cl. 600", 70, "-40 / +60", "P355NL1 (EN 10216-3)", "219,1 × 8,0 mm, v_max = 13,75 m/s", "Eigenfertigung EN 13480", "L=2.800 (Y=1.850..4.650), CL+800", 215, "=D9*N9", "100 % ZfP Schweißnähte"],
    ["H-102", "Ausgangssammler (MD-Sammler)", "Gemeinsam", 1, "Erdgas H", "DN 250", "PN 40 / Cl. 300", 40, "-40 / +60", "P355NL1 (EN 10216-3)", "273,0 × 6,3 mm, v_max = 11,09 m/s", "Eigenfertigung EN 13480", "L=2.800 (Y=1.850..4.650), CL+800", 230, "=D10*N10", "100 % ZfP Schweißnähte"],
    ["IJ-101", "Monoblock-Isolierstück (KKS Eingang)", "Eingang", 1, "Erdgas H", "DN 200", "PN 100 / Cl. 600", 70, "-20 / +60", "L360NB / PUR DIN 30671", "Prüfspannung 5 kV AC, Einschweißenden", "RMA Rheinau Typ IK DN 200", "L=800, Ø310", 95, "=D11*N11", "Erdübergang West (Z = -200..+600)"],
    ["IJ-102", "Monoblock-Isolierstück (KKS Ausgang)", "Ausgang", 1, "Erdgas H", "DN 250", "PN 40 / Cl. 300", 40, "-20 / +60", "L360NB / PUR DIN 30671", "Prüfspannung 5 kV AC, Einschweißenden", "RMA Rheinau Typ IK DN 250", "L=800, Ø365", 115, "=D12*N12", "Erdübergang Ost (Z = -200..+600)"],
    ["SCH-101", "ATEX Feld-Schaltschrank / Messwarte", "Gemeinsam", 1, "Elektro / Signale", "—", "IP 66 / Ex e/ia", 0, "-25 / +55", "Edelstahl 1.4301", "SPS/Fernwirk, Ex-i Trenner, Begleitheizung", "Rittal / Stahl Ex-Ausführung", "1.200 × 480 × 1.650 (+Sockel)", 185, "=D13*N13", "Nordrand Fundament (X=5.400, Y=5.700)"],
]
style_table_sheet(
    ws_eq,
    "GERÄTE- & APPARATELISTE – GDRA RINCHNACH (2 × 100 %)",
    "Projekt: BGE-2026-GDRA-01 | R&I: GDRA-PID-001 | Normen: DVGW G 491, DIN EN 12186, PED 2014/68/EU",
    eq_headers, eq_rows,
    [11, 30, 12, 6, 16, 10, 16, 11, 12, 20, 34, 28, 26, 14, 15, 30],
    sum_cols=[4, 15], center_cols=[1, 3, 4, 6, 7, 8, 9]
)

# ===========================================================================
# BLATT 3: ARMATUREN
# ===========================================================================
ws_v = wb.create_sheet("Armaturen")
v_headers = [
    "Tag-Nr.", "Armaturentyp / Funktion", "Schiene", "Anz.", "DN",
    "PN / Class", "Baulänge [mm]", "Antrieb / Sicherheit", "Soll- / Ansprechdruck",
    "Werkstoff", "Hersteller & Typ", "Einzelmasse [kg]", "Gesamtmasse [kg]", "Norm / Bemerkung"
]
v_rows = [
    ["XV-101", "Hauptabsperrkugelhahn Eingang", "Eingang", 1, "DN 200", "PN 100 / Cl. 600", 660, "Schneckengetriebe + Handrad", "—", "A350 LF2 / 1.4404", "Böhmer FTV DN 200 Cl.600 RF", 295, "=D5*L5", "API 6D, ASME B16.10, Fire-Safe"],
    ["XV-102A", "Schienen-Absperrkugelhahn HD", "Schiene A", 1, "DN 200", "PN 100 / Cl. 600", 660, "Schneckengetriebe + Handrad", "—", "A350 LF2 / 1.4404", "Böhmer FTV DN 200 Cl.600 RF", 295, "=D6*L6", "API 6D, voller Durchgang"],
    ["XV-102B", "Schienen-Absperrkugelhahn HD", "Schiene B", 1, "DN 200", "PN 100 / Cl. 600", 660, "Schneckengetriebe + Handrad", "—", "A350 LF2 / 1.4404", "Böhmer FTV DN 200 Cl.600 RF", 295, "=D7*L7", "API 6D, voller Durchgang"],
    ["SSV-101A", "Sicherheitsabsperrventil (SAV)", "Schiene A", 1, "DN 200", "PN 100 / Cl. 600", 600, "Steuerwerk K 16, ta ≤ 0,5 s", "pdso 35,0 / pdsu 22,0 bar(ü)", "A352 LCC / G20Mn5", "Honeywell RMG HON 711 DN 200", 210, "=D8*L8", "DIN EN 14382, SIL-zertifiziert"],
    ["SSV-101B", "Sicherheitsabsperrventil (SAV)", "Schiene B", 1, "DN 200", "PN 100 / Cl. 600", 600, "Steuerwerk K 16, ta ≤ 0,5 s", "pdso 35,0 / pdsu 22,0 bar(ü)", "A352 LCC / G20Mn5", "Honeywell RMG HON 711 DN 200", 210, "=D9*L9", "DIN EN 14382, SIL-zertifiziert"],
    ["PCV-101A", "Gasdruckregelgerät (Axialregler)", "Schiene A", 1, "DN 150", "PN 100 / Cl. 600", 500, "Pilot HON 650, KG=10.000", "p2 = 30,0 bar(ü)", "A352 LCC / 1.4404", "Honeywell RMG HON 512 DN 150", 145, "=D10*L10", "DIN EN 334, red. Garnitur, inkl. Diffusor"],
    ["PCV-101B", "Gasdruckregelgerät (Axialregler)", "Schiene B", 1, "DN 150", "PN 100 / Cl. 600", 500, "Pilot HON 650, KG=10.000", "p2 = 29,5 bar(ü) (Standby)", "A352 LCC / 1.4404", "Honeywell RMG HON 512 DN 150", 145, "=D11*L11", "DIN EN 334, automatische Reserveübernahme"],
    ["PSV-101A", "Sicherheitsabblaseventil (SBV)", "Schiene A", 1, "DN 50/80", "PN 40 / Cl. 300", 135, "Federbelastet, Vollhub", "pset = 33,0 bar(ü)", "1.0619 / 1.4404", "LESER Typ 441 DN 50×80", 28, "=D12*L12", "ISO 4126-1, Ausblaseleitung Z=+3,2 m"],
    ["PSV-101B", "Sicherheitsabblaseventil (SBV)", "Schiene B", 1, "DN 50/80", "PN 40 / Cl. 300", 135, "Federbelastet, Vollhub", "pset = 33,0 bar(ü)", "1.0619 / 1.4404", "LESER Typ 441 DN 50×80", 28, "=D13*L13", "ISO 4126-1, Ausblaseleitung Z=+3,2 m"],
    ["XV-103A", "Schienen-Absperrkugelhahn MD", "Schiene A", 1, "DN 250", "PN 40 / Cl. 300", 568, "Schneckengetriebe + Handrad", "—", "A350 LF2 / 1.4404", "Böhmer FTV DN 250 Cl.300 RF", 260, "=D14*L14", "API 6D, ASME B16.10"],
    ["XV-103B", "Schienen-Absperrkugelhahn MD", "Schiene B", 1, "DN 250", "PN 40 / Cl. 300", 568, "Schneckengetriebe + Handrad", "—", "A350 LF2 / 1.4404", "Böhmer FTV DN 250 Cl.300 RF", 260, "=D15*L15", "API 6D, ASME B16.10"],
    ["XV-104", "Hauptabsperrkugelhahn Ausgang", "Ausgang", 1, "DN 250", "PN 40 / Cl. 300", 568, "Schneckengetriebe + Handrad", "—", "A350 LF2 / 1.4404", "Böhmer FTV DN 250 Cl.300 RF", 260, "=D16*L16", "API 6D, ASME B16.10"],
    ["XV-105A", "Kondensatablasskugelhahn Filter", "Schiene A", 1, "DN 50", "PN 100 / Cl. 600", 292, "Handhebel abschließbar", "—", "A350 LF2 / 1.4404", "Böhmer KHG DN 50 Cl.600 RF", 22, "=D17*L17", "Inkl. Blindflansch / Kappe"],
    ["XV-105B", "Kondensatablasskugelhahn Filter", "Schiene B", 1, "DN 50", "PN 100 / Cl. 600", 292, "Handhebel abschließbar", "—", "A350 LF2 / 1.4404", "Böhmer KHG DN 50 Cl.600 RF", 22, "=D18*L18", "Inkl. Blindflansch / Kappe"],
    ["XV-106A", "Entspannungskugelhahn HD (Vent)", "Schiene A", 1, "DN 50", "PN 100 / Cl. 600", 292, "Handhebel abschließbar", "—", "A350 LF2 / 1.4404", "Böhmer KHG DN 50 Cl.600 RF", 22, "=D19*L19", "Ausblaseleitung Z=+3,2 m"],
    ["XV-106B", "Entspannungskugelhahn HD (Vent)", "Schiene B", 1, "DN 50", "PN 100 / Cl. 600", 292, "Handhebel abschließbar", "—", "A350 LF2 / 1.4404", "Böhmer KHG DN 50 Cl.600 RF", 22, "=D20*L20", "Ausblaseleitung Z=+3,2 m"],
    ["XV-107A", "Entspannungskugelhahn MD (Vent)", "Schiene A", 1, "DN 50", "PN 40 / Cl. 300", 216, "Handhebel abschließbar", "—", "A350 LF2 / 1.4404", "Böhmer KHG DN 50 Cl.300 RF", 18, "=D21*L21", "Wartungsentspannung MD-Teil"],
    ["XV-107B", "Entspannungskugelhahn MD (Vent)", "Schiene B", 1, "DN 50", "PN 40 / Cl. 300", 216, "Handhebel abschließbar", "—", "A350 LF2 / 1.4404", "Böhmer KHG DN 50 Cl.300 RF", 18, "=D22*L22", "Wartungsentspannung MD-Teil"],
]
# Add 1 extra row? Wait: len(v_rows)=18 -> rows 5..22, update overview formula range to A5:A22!
ws_ov["B13"] = "=COUNTA(Armaturen!A5:A22)"
ws_ov["C13"] = "=SUM(Armaturen!D5:D22)"
ws_ov["D13"] = "=SUM(Armaturen!M5:M22)"

style_table_sheet(
    ws_v,
    "ARMATUREN- & SICHERHEITSVENTILLISTE – GDRA RINCHNACH (2 × 100 %)",
    "Projekt: BGE-2026-GDRA-01 | R&I: GDRA-PID-001 | Baulängen gemäß ASME B16.10 / Herstellerangaben",
    v_headers, v_rows,
    [11, 30, 11, 6, 10, 16, 13, 26, 24, 18, 28, 14, 15, 32],
    sum_cols=[4, 13], center_cols=[1, 3, 4, 5, 6, 7]
)

# ===========================================================================
# BLATT 4: INSTRUMENTIERUNG
# ===========================================================================
ws_in = wb.create_sheet("Instrumentierung")
in_headers = [
    "Tag-Nr.", "Messgröße / Funktion", "Schiene", "Anz.", "Messbereich",
    "Signal / Anzeige", "ATEX-Schutzart", "Anschluss / PN", "Hersteller & Typ",
    "Einzelmasse [kg]", "Gesamtmasse [kg]", "Bemerkungen"
]
in_rows = [
    ["PT-101", "Drucktransmitter Eingang (HD)", "Eingang", 1, "0 – 100 bar(ü)", "4–20 mA HART / Leitwarte", "ATEX II 1/2 G Ex ia IIC T6", "G1/2\" / PN 100", "Endress+Hauser Cerabar PMP71B", 2.5, "=D5*J5", "Inkl. 2-fach Ventilblock"],
    ["PI-101", "Vor-Ort-Manometer Eingang (HD)", "Eingang", 1, "0 – 100 bar(ü)", "Lokal Ø 100 mm, S3", "Mechanisch (kein Ex)", "G1/2\" / PN 100", "WIKA 232.50 (Glyzerin)", 0.9, "=D6*J6", "EN 837-1, Sicherheitsausführung"],
    ["TT-101", "Temperaturtransmitter Eingang", "Eingang", 1, "-40 bis +100 °C", "Pt100, 4–20 mA HART", "ATEX II 1/2 G Ex ia IIC T6", "DN 25 Schutzrohr / PN 100", "Endress+Hauser iTHERM TM131", 2.0, "=D7*J7", "QuickNeck, StrongSens"],
    ["PDI-101A", "Differenzdruck Filter F-101A", "Schiene A", 1, "0 – 1,0 bar Δp", "Lokal Ø 100 mm + Grenzwert", "Ex ia (Schaltkontakt)", "2× G1/2\" / PN 100", "WIKA 732.14 (316L)", 3.8, "=D8*J8", "Alarm bei Δp = 0,5 bar"],
    ["PDI-101B", "Differenzdruck Filter F-101B", "Schiene B", 1, "0 – 1,0 bar Δp", "Lokal Ø 100 mm + Grenzwert", "Ex ia (Schaltkontakt)", "2× G1/2\" / PN 100", "WIKA 732.14 (316L)", 3.8, "=D9*J9", "Alarm bei Δp = 0,5 bar"],
    ["TT-102A", "Temperatur nach Vorwärmer E-101A", "Schiene A", 1, "-40 bis +100 °C", "Pt100, 4–20 mA HART", "ATEX II 1/2 G Ex ia IIC T6", "DN 25 Schutzrohr / PN 100", "Endress+Hauser iTHERM TM131", 2.0, "=D10*J10", "Regelfühler Vorwärmer (Soll ~20,5 °C)"],
    ["TT-102B", "Temperatur nach Vorwärmer E-101B", "Schiene B", 1, "-40 bis +100 °C", "Pt100, 4–20 mA HART", "ATEX II 1/2 G Ex ia IIC T6", "DN 25 Schutzrohr / PN 100", "Endress+Hauser iTHERM TM131", 2.0, "=D11*J11", "Regelfühler Vorwärmer (Soll ~20,5 °C)"],
    ["PI-102A", "Vor-Ort-Manometer nach Regler A", "Schiene A", 1, "0 – 60 bar(ü)", "Lokal Ø 100 mm, S3", "Mechanisch (kein Ex)", "G1/2\" / PN 40", "WIKA 232.50 (Glyzerin)", 0.9, "=D12*J12", "Kontrolle Ausgangsdruck 30 bar(ü)"],
    ["PI-102B", "Vor-Ort-Manometer nach Regler B", "Schiene B", 1, "0 – 60 bar(ü)", "Lokal Ø 100 mm, S3", "Mechanisch (kein Ex)", "G1/2\" / PN 40", "WIKA 232.50 (Glyzerin)", 0.9, "=D13*J13", "Kontrolle Ausgangsdruck 30 bar(ü)"],
    ["PT-102", "Drucktransmitter Ausgang (MD)", "Ausgang", 1, "0 – 40 bar(ü)", "4–20 mA HART / Leitwarte", "ATEX II 1/2 G Ex ia IIC T6", "G1/2\" / PN 40", "Endress+Hauser Cerabar PMP71B", 2.5, "=D14*J14", "Ausgangsdrucküberwachung"],
    ["TT-103", "Temperaturtransmitter Ausgang", "Ausgang", 1, "-40 bis +100 °C", "Pt100, 4–20 mA HART", "ATEX II 1/2 G Ex ia IIC T6", "DN 25 Schutzrohr / PN 40", "Endress+Hauser iTHERM TM131", 2.0, "=D15*J15", "Überwachung T2 ≥ 5 °C (JT-Schutz)"],
    ["PI-103", "Vor-Ort-Manometer Ausgang (MD)", "Ausgang", 1, "0 – 60 bar(ü)", "Lokal Ø 100 mm, S3", "Mechanisch (kein Ex)", "G1/2\" / PN 40", "WIKA 232.50 (Glyzerin)", 0.9, "=D16*J16", "EN 837-1, Sicherheitsausführung"],
]
style_table_sheet(
    ws_in,
    "INSTRUMENTIERUNGS- & PCE-LISTE – GDRA RINCHNACH (2 × 100 %)",
    "Projekt: BGE-2026-GDRA-01 | R&I: GDRA-PID-001 | Explosionsschutz gemäß ATEX 2014/34/EU (Zone 1/2)",
    in_headers, in_rows,
    [11, 30, 11, 6, 18, 24, 24, 22, 30, 14, 15, 32],
    sum_cols=[4, 11], center_cols=[1, 3, 4, 5]
)

# ===========================================================================
# BLATT 5: ROHRLEITUNGEN
# ===========================================================================
ws_p = wb.create_sheet("Rohrleitungen")
p_headers = [
    "Leitungs-Nr.", "Abschnitt / Verlauf", "DN", "Abmessung [mm]", "Werkstoff",
    "PN / Class", "PS [bar(ü)]", "v_max [m/s]", "Isolierung / Schutz",
    "Länge ca. [m]", "Rohrmasse ca. [kg]", "Norm / Prüfung"
]
# Metergewicht Stahlrohr: m' = pi*(Do - t)*t * 7.85e-3 kg/m
# DN200 (219.1x8.0): 41.65 kg/m | DN250 (273x6.3): 41.43 kg/m | DN80 (88.9x4.0): 8.38 kg/m | DN50 (60.3x3.6): 5.03 kg/m
p_rows = [
    ["NG-100-DN200", "Eingang Pipeline (unterird.) bis H-101", "DN 200", "219,1 × 8,0", "P355NL1 (EN 10216-3)", "PN 100 / Cl. 600", 70, 13.75, "PE/PUR (erdverlegt) / RAL 1021", 4.5, "=ROUND(J5*41.65,0)", "DIN EN 13480, 100 % ZfP"],
    ["NG-101A-DN200", "Schiene A HD: H-101 bis PCV-101A", "DN 200", "219,1 × 8,0", "P355NL1 (EN 10216-3)", "PN 100 / Cl. 600", 70, 13.75, "Wärmedämmung nach E-101A (50 mm)", 4.2, "=ROUND(J6*41.65,0)", "DIN EN 13480, 100 % ZfP"],
    ["NG-101B-DN200", "Schiene B HD: H-101 bis PCV-101B", "DN 200", "219,1 × 8,0", "P355NL1 (EN 10216-3)", "PN 100 / Cl. 600", 70, 13.75, "Wärmedämmung nach E-101B (50 mm)", 4.2, "=ROUND(J7*41.65,0)", "DIN EN 13480, 100 % ZfP"],
    ["NG-201A-DN250", "Schiene A MD: Diffusor bis H-102", "DN 250", "273,0 × 6,3", "P355NL1 (EN 10216-3)", "PN 40 / Cl. 300", 40, 11.09, "Korrosionsschutz RAL 1021", 2.2, "=ROUND(J8*41.43,0)", "DIN EN 13480, 100 % ZfP"],
    ["NG-201B-DN250", "Schiene B MD: Diffusor bis H-102", "DN 250", "273,0 × 6,3", "P355NL1 (EN 10216-3)", "PN 40 / Cl. 300", 40, 11.09, "Korrosionsschutz RAL 1021", 2.2, "=ROUND(J9*41.43,0)", "DIN EN 13480, 100 % ZfP"],
    ["NG-200-DN250", "Ausgang H-102 bis Pipeline (unterird.)", "DN 250", "273,0 × 6,3", "P355NL1 (EN 10216-3)", "PN 40 / Cl. 300", 40, 11.09, "PE/PUR (erdverlegt) / RAL 1021", 4.6, "=ROUND(J10*41.43,0)", "DIN EN 13480, 100 % ZfP"],
    ["VENT-101A-DN50", "HD-Entspannung Schiene A (über Z=+3,2 m)", "DN 50", "60,3 × 3,6", "P355NL1 (EN 10216-3)", "PN 100 / Cl. 600", 70, "—", "Feuerverzinkt + Regenkappe", 2.8, "=ROUND(J11*5.03,0)", "DIN EN 13480 / DVGW G 491"],
    ["VENT-101B-DN50", "HD-Entspannung Schiene B (über Z=+3,2 m)", "DN 50", "60,3 × 3,6", "P355NL1 (EN 10216-3)", "PN 100 / Cl. 600", 70, "—", "Feuerverzinkt + Regenkappe", 2.8, "=ROUND(J12*5.03,0)", "DIN EN 13480 / DVGW G 491"],
    ["PSV-101A-DN80", "SBV-Abblaseleitung Schiene A (Z=+3,2 m)", "DN 80", "88,9 × 4,0", "P355NL1 (EN 10216-3)", "PN 40 / Cl. 300", 40, "—", "Feuerverzinkt + Regenkappe", 2.4, "=ROUND(J13*8.38,0)", "DIN EN 13480 / DVGW G 491"],
    ["PSV-101B-DN80", "SBV-Abblaseleitung Schiene B (Z=+3,2 m)", "DN 80", "88,9 × 4,0", "P355NL1 (EN 10216-3)", "PN 40 / Cl. 300", 40, "—", "Feuerverzinkt + Regenkappe", 2.4, "=ROUND(J14*8.38,0)", "DIN EN 13480 / DVGW G 491"],
]
style_table_sheet(
    ws_p,
    "ROHRLEITUNGSLISTE (LINE LIST) – GDRA RINCHNACH (2 × 100 %)",
    "Projekt: BGE-2026-GDRA-01 | Auslegung gemäß DIN EN 13480-3 & DVGW G 491 | Centerline +800 mm OKF",
    p_headers, p_rows,
    [16, 36, 9, 14, 22, 16, 11, 11, 30, 12, 15, 26],
    sum_cols=[10, 11], center_cols=[1, 3, 4, 6, 7, 8]
)

os.makedirs("07_listen", exist_ok=True)
out_xlsx = "07_listen/armaturen_geraeteliste.xlsx"
wb.save(out_xlsx)
print(f"Wrote {out_xlsx}")
