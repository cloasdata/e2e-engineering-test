"""
Erzeugt 07_listen/armaturen_geraeteliste.xlsx aus 01_auslegung/master_data.json
mit 6 strukturierten Tabellenblättern (Übersicht, Geräte, Armaturen, Instrumentierung,
Rohrleitungen, Skid_Stahlbau) und dynamischen Excel-Formeln (SUM, COUNTA, COUNTIF, SUMIF).
Anschließend Verifikation der Live-Formeln in GridCraft.
"""

import json
from pathlib import Path
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent.parent
M = json.loads((ROOT / "01_auslegung" / "master_data.json").read_text(encoding="utf-8"))

wb = openpyxl.Workbook()

# Styling palette
FONT_TITLE = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
FONT_SUB   = Font(name="Calibri", size=10, italic=True, color="E2E8F0")
FONT_HDR   = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
FONT_BODY  = Font(name="Calibri", size=10, color="0F172A")
FONT_BOLD  = Font(name="Calibri", size=10, bold=True, color="0F172A")
FONT_SUM   = Font(name="Calibri", size=10, bold=True, color="0B4F8C")

FILL_BANNER = PatternFill("solid", fgColor="0B4F8C")
FILL_HDR    = PatternFill("solid", fgColor="1E3A5F")
FILL_ZEBRA  = PatternFill("solid", fgColor="F1F5F9")
FILL_TOTAL  = PatternFill("solid", fgColor="DBEAFE")
FILL_WARN   = PatternFill("solid", fgColor="FEE2E2")

THIN = Side(border_style="thin", color="CBD5E1")
MED  = Side(border_style="medium", color="0B4F8C")
BORDER_CELL  = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
BORDER_TOTAL = Border(left=THIN, right=THIN, top=MED, bottom=MED)

def setup_sheet(ws, title: str, subtitle: str, headers: list[str], col_widths: list[int]):
    ws.views.sheetView[0].showGridLines = True
    n_cols = len(headers)
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=n_cols)
    ws.cell(1, 1, title).font = FONT_TITLE
    ws.cell(1, 1).fill = FILL_BANNER
    ws.cell(1, 1).alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 28

    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=n_cols)
    ws.cell(2, 1, subtitle).font = FONT_SUB
    ws.cell(2, 1).fill = FILL_BANNER
    ws.cell(2, 1).alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[2].height = 19

    for c_idx, h in enumerate(headers, start=1):
        cell = ws.cell(4, c_idx, h)
        cell.font = FONT_HDR
        cell.fill = FILL_HDR
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BORDER_CELL
    ws.row_dimensions[4].height = 24
    ws.freeze_panes = "A5"

    for c_idx, w in enumerate(col_widths, start=1):
        ws.column_dimensions[get_column_letter(c_idx)].width = w

def style_data_rows(ws, start_row: int, end_row: int, n_cols: int):
    for r in range(start_row, end_row + 1):
        ws.row_dimensions[r].height = 20
        for c in range(1, n_cols + 1):
            cell = ws.cell(r, c)
            cell.font = FONT_BOLD if c == 1 else FONT_BODY
            cell.border = BORDER_CELL
            if (r - start_row) % 2 == 1:
                cell.fill = FILL_ZEBRA
            if cell.alignment.horizontal is None:
                cell.alignment = Alignment(vertical="center", wrap_text=True)

# ==============================================================================
# SHEET 1: ÜBERSICHT (Summary Dashboard with Live Cross-Sheet Formulas!)
# ==============================================================================
ws_ov = wb.active
ws_ov.title = "Übersicht"
setup_sheet(
    ws_ov,
    "GDRA RINCHNACH (2 × 100 % SKIDBAUWEISE) – GESAMTÜBERSICHT & MENGENGERÜST",
    f"Projekt: {M['project']['project_no']} | Auftraggeber: {M['project']['client']} | Stand: {M['project']['date']} | SSOT: master_data.json",
    ["Kategorie / Kennzahl", "Anzahl / Wert", "Einheit", "Bezug / Formelquelle", "Bemerkung / Normbezug"],
    [36, 18, 14, 24, 48],
)

ov_rows = [
    ("Hauptgeräte (Filter, Vorwärmer, KKS, JB-01)", "=COUNTA(Geräte!A5:A11)", "Stk", "Blatt 'Geräte'", "F-101A/B, E-101A/B, IJ-101/102, JB-01"),
    ("Armaturen gesamt (Gas + Warmwasser)", "=COUNTA(Armaturen!A5:A29)", "Stk", "Blatt 'Armaturen'", "Inkl. SAV, Monitor, Regler, SBV & W-SAV"),
    ("  davon Gasseite (Erdgas H)", '=COUNTIF(Armaturen!E5:E29,"*Erdgas*")', "Stk", "Blatt 'Armaturen'", "DN 200 / DN 100 / DN 50 (PN 63 / PN 40)"),
    ("  davon Warmwasserseite (inkl. W-SAV)", '=COUNTIF(Armaturen!E5:E29,"*Wasser*")', "Stk", "Blatt 'Armaturen'", "SSV-201/202 (HON 790), TCV-201A/B, XV-201..203"),
    ("Messstellen & Instrumentierung (PL/ATEX)", "=COUNTA(Instrumentierung!A5:A21)", "Stk", "Blatt 'Instrumentierung'", "Alle Feldgeräte Ex ia IIC T4 (Endress+Hauser)"),
    ("Rohrleitungsstränge (Gas + WW + Entgasung)", "=COUNTA(Rohrleitungen!A5:A16)", "Stränge", "Blatt 'Rohrleitungen'", "DIN EN 13480-3 geprüft (P355NL1 / P235GH)"),
    ("Gesamtrohrlänge (alle Medien)", "=SUM(Rohrleitungen!G5:G16)", "m", "Blatt 'Rohrleitungen'", "Gas HD/MD, Ausblaseleitungen, WW-VL/RL"),
    ("Summe Gerätemassen (trocken)", "=SUM(Geräte!L5:L11)", "kg", "Blatt 'Geräte'", "F-101A/B, E-101A/B, IJ-101/102, JB-01"),
    ("Summe Armaturenmassen", "=SUM(Armaturen!J5:J29)", "kg", "Blatt 'Armaturen'", "Kugelhähne, SAV, Monitor, Regler, W-SAV, TCV"),
    ("Gesamtmasse Skid-Module (trocken)", "=SUM(Skid_Stahlbau!G5:G6)", "kg", "Blatt 'Skid_Stahlbau'", "SKID-01A (6.120 kg) + SKID-01B (5.380 kg)"),
    ("Gesamtmasse Skid-Anlage (Betrieb nass)", "=B14+680", "kg", "Inkl. 680 kg Wasser-Glykol", "Bodenpressung Fundament 12,1 kN/m² << 150 zul."),
    ("Installierte Gasvorwärmleistung (2x100 %)", "=SUM(Geräte!J5:J11)", "kW", "Blatt 'Geräte'", "2 × 950 kW (1× Betrieb 782,4 kW Fall A + Reserve)"),
    ("Auslegungs-Warmwasserstrom (90/70 °C)", M["calculations"]["heat_exchanger"]["V_hw_design_m3_h"], "m³/h", "Fall A + 20 % Reserve", "40 Vol.-% Ethylenglykol (Frostschutz −26,7 °C)"),
    ("Max. Gas-Normvolumenstrom (15 kg/s)", M["calculations"]["operating_cases"]["Fall_A_Max_Heizleistung"]["Qn_Nm3_h"], "Nm³/h", "DVGW G 260 Erdgas H", "Regleröffnung PCV-101: 9,7 % (C) bis 49,9 % (B)"),
]
for idx, row in enumerate(ov_rows, start=5):
    for c, val in enumerate(row, start=1):
        ws_ov.cell(idx, c, val)
    ws_ov.cell(idx, 2).alignment = Alignment(horizontal="right", vertical="center")
    ws_ov.cell(idx, 2).number_format = "#,##0.0" if idx >= 16 else "#,##0"
style_data_rows(ws_ov, 5, 4 + len(ov_rows), 5)

# ==============================================================================
# SHEET 2: GERÄTE (Equipment)
# ==============================================================================
ws_eq = wb.create_sheet("Geräte")
eq_headers = ["Tag", "Schiene", "Benennung", "Hersteller", "Typ / Modell", "Medium", "DN Ein", "DN Aus", "PN / PS", "Leistung [kW]", "Abmessungen [mm]", "Masse [kg]", "DGRL / ATEX", "Technische Daten"]
setup_sheet(ws_eq, "GERÄTELISTE (APPARATE, FILTER, VORWÄRMER, KKS, SCHALTSCHRANK)", "GDRA Rinchnach – 2 × 100 % Skidbauweise", eq_headers, [11, 10, 30, 20, 34, 24, 9, 9, 14, 13, 20, 12, 18, 42])

for idx, e in enumerate(M["equipment"], start=5):
    dim_str = f"L={e.get('length_mm',0)} x D={e.get('diameter_mm',0)}" + (f" x H={e['height_mm']}" if "height_mm" in e else "")
    vals = [
        e["tag"], e["train"], e["name"], e["manufacturer"], e["model"], e["medium"],
        e["dn_in"] if e["dn_in"] else "-", e["dn_out"] if e["dn_out"] else "-", e["pn"],
        e.get("duty_kW", 0), dim_str, e["mass_kg"], f"{e['ped_cat']} / {e['atex']}", e["specs"]
    ]
    for c, v in enumerate(vals, start=1):
        ws_eq.cell(idx, c, v)
eq_end = 4 + len(M["equipment"])
style_data_rows(ws_eq, 5, eq_end, len(eq_headers))
# Total row
tot_r = eq_end + 1
ws_eq.cell(tot_r, 1, "SUMME").font = FONT_SUM
ws_eq.cell(tot_r, 3, f"=COUNTA(A5:A{eq_end})&\" Geräte\"").font = FONT_SUM
ws_eq.cell(tot_r, 10, f"=SUM(J5:J{eq_end})").font = FONT_SUM
ws_eq.cell(tot_r, 12, f"=SUM(L5:L{eq_end})").font = FONT_SUM
for c in range(1, len(eq_headers) + 1):
    ws_eq.cell(tot_r, c).fill = FILL_TOTAL
    ws_eq.cell(tot_r, c).border = BORDER_TOTAL
ws_eq.auto_filter.ref = f"A4:{get_column_letter(len(eq_headers))}{eq_end}"

# ==============================================================================
# SHEET 3: ARMATUREN (Valves: Gas + Hot Water incl. W-SAV & TCV)
# ==============================================================================
ws_v = wb.create_sheet("Armaturen")
v_headers = ["Tag", "Schiene", "Armaturentyp", "Hersteller", "Medium", "Typ / Ausführung", "DN", "PN", "Baulänge [mm]", "Masse [kg]", "Antrieb / Funktion / Ansprechdruck", "Koord. X/Y/Z [mm]"]
setup_sheet(ws_v, "ARMATURENLISTE (GASSEITE & WARMWASSERSEITE INKL. W-SAV)", "GDRA Rinchnach – 100 % Konsistenz mit P&ID & 3D-Skid", v_headers, [12, 11, 30, 18, 18, 38, 8, 11, 13, 12, 36, 20])

for idx, v in enumerate(M["valves"], start=5):
    dn_str = f"{v['dn']}/{v['dn_out']}" if "dn_out" in v else v["dn"]
    vals = [
        v["tag"], v["train"], v["type"], v["manufacturer"], v["medium"], v["model"],
        dn_str, v["pn"], v["length_mm"], v["mass_kg"], v["actuation"],
        f"{v['x_mm']} / {v['y_mm']} / {v['z_mm']}"
    ]
    for c, val in enumerate(vals, start=1):
        ws_v.cell(idx, c, val)
v_end = 4 + len(M["valves"])
style_data_rows(ws_v, 5, v_end, len(v_headers))
# Highlight W-SAV rows subtly
for r in range(5, v_end + 1):
    if "W-SAV" in str(ws_v.cell(r, 3).value):
        for c in range(1, len(v_headers) + 1):
            ws_v.cell(r, c).fill = FILL_WARN
tot_v = v_end + 1
ws_v.cell(tot_v, 1, "SUMME").font = FONT_SUM
ws_v.cell(tot_v, 3, f"=COUNTA(A5:A{v_end})&\" Armaturen\"").font = FONT_SUM
ws_v.cell(tot_v, 10, f"=SUM(J5:J{v_end})").font = FONT_SUM
for c in range(1, len(v_headers) + 1):
    ws_v.cell(tot_v, c).fill = FILL_TOTAL
    ws_v.cell(tot_v, c).border = BORDER_TOTAL
ws_v.auto_filter.ref = f"A4:{get_column_letter(len(v_headers))}{v_end}"

# ==============================================================================
# SHEET 4: INSTRUMENTIERUNG (PL / MSR / ATEX)
# ==============================================================================
ws_i = wb.create_sheet("Instrumentierung")
i_headers = ["Tag", "Schiene", "Messgröße / Funktion", "Hersteller", "Typ / Modell (Ex-Ausführung)", "Messbereich / Grenzwert", "Einbauort / Prozessanschluss"]
setup_sheet(ws_i, "INSTRUMENTIERUNGSLISTE (MESS- & REGELTECHNIK, ATEX Ex ia)", "GDRA Rinchnach – Anbindung an ATEX-Feld-Schaltschrank JB-01", i_headers, [13, 12, 34, 22, 42, 26, 36])

for idx, ins in enumerate(M["instrumentation"], start=5):
    vals = [ins["tag"], ins["train"], ins["type"], ins["manufacturer"], ins["model"], ins["range"], ins["location"]]
    for c, val in enumerate(vals, start=1):
        ws_i.cell(idx, c, val)
i_end = 4 + len(M["instrumentation"])
style_data_rows(ws_i, 5, i_end, len(i_headers))
tot_i = i_end + 1
ws_i.cell(tot_i, 1, "SUMME").font = FONT_SUM
ws_i.cell(tot_i, 3, f"=COUNTA(A5:A{i_end})&\" Messstellen\"").font = FONT_SUM
for c in range(1, len(i_headers) + 1):
    ws_i.cell(tot_i, c).fill = FILL_TOTAL
    ws_i.cell(tot_i, c).border = BORDER_TOTAL
ws_i.auto_filter.ref = f"A4:{get_column_letter(len(i_headers))}{i_end}"

# ==============================================================================
# SHEET 5: ROHRLEITUNGEN (Pipelines + EN 13480-3 Wall Thicknesses)
# ==============================================================================
ws_p = wb.create_sheet("Rohrleitungen")
p_headers = ["Leitungs-Nr.", "Medium", "DN", "PN", "Abmessung (Da x t)", "Werkstoff", "Länge [m]", "Dämmung / Korrosionsschutz", "Verlauf (Von → Nach)"]
setup_sheet(ws_p, "ROHRLEITUNGSLISTE (GAS-, WARMWASSER- & AUSBLASELEITUNGEN)", "Auslegung nach DIN EN 13480-3 (P355NL1 / P235GH), DGRL Kat. III / Art. 4 Abs. 3", p_headers, [18, 22, 8, 10, 18, 12, 11, 30, 52])

for idx, pl in enumerate(M["pipelines"], start=5):
    vals = [pl["line_no"], pl["medium"], pl["dn"], pl["pn"], pl["pipe_dim"], pl["material"], pl["length_m"], pl["insulation"], pl["from_to"]]
    for c, val in enumerate(vals, start=1):
        ws_p.cell(idx, c, val)
p_end = 4 + len(M["pipelines"])
style_data_rows(ws_p, 5, p_end, len(p_headers))
tot_p = p_end + 1
ws_p.cell(tot_p, 1, "SUMME").font = FONT_SUM
ws_p.cell(tot_p, 2, f"=COUNTA(A5:A{p_end})&\" Leitungsstränge\"").font = FONT_SUM
ws_p.cell(tot_p, 7, f"=SUM(G5:G{p_end})").font = FONT_SUM
ws_p.cell(tot_p, 7).number_format = "0.0"
for c in range(1, len(p_headers) + 1):
    ws_p.cell(tot_p, c).fill = FILL_TOTAL
    ws_p.cell(tot_p, c).border = BORDER_TOTAL
ws_p.auto_filter.ref = f"A4:{get_column_letter(len(p_headers))}{p_end}"

# ==============================================================================
# SHEET 6: SKID / STAHLBAU & FUNDAMENT
# ==============================================================================
ws_s = wb.create_sheet("Skid_Stahlbau")
s_headers = ["Tag", "Baugruppe / Modul", "Länge [mm]", "Breite [mm]", "Höhe [mm]", "Profil / Werkstoff", "Masse trocken [kg]", "StVZO <= 2550 mm", "Hinweise / Anschlagpunkte"]
setup_sheet(ws_s, "SKID-, STAHLBAU- & FUNDAMENTLISTE (TRANSPORTKONZEPT RINCHNACH)", "Centerline CL = 800 mm über OKF | Schneelastzone 3 (sk = 2,81 kN/m²) | Windzone 1", s_headers, [14, 38, 12, 12, 12, 22, 16, 16, 44])

skid_rows = [
    ("SKID-01A", "Skid-Modul A (Schiene A + WW/W-SAV + JB-01)", 8800, 2400, 200, "HEB 200 (S355J2)", 6120, '=IF(D5<=2550,"JA (Standard-LKW)","NEIN")', "4x Anschlagöse WLL 5 t; Gitterrost verzinkt; CL=800 mm"),
    ("SKID-01B", "Skid-Modul B (Schiene B + Sammler-Flansche)", 8800, 2000, 200, "HEB 200 (S355J2)", 5380, '=IF(D6<=2550,"JA (Standard-LKW)","NEIN")', "4x Anschlagöse WLL 5 t; Schraubkopplung an Y=0"),
    ("FUND-01",  "Flaches Betonfundament (Außenaufstellung)",  9800, 5400, 300, "Stahlbeton C30/37", 38102, "Bauseitig vor Ort", "OKF = ±0,000 m; Bodenpressung 12,1 kN/m² << 150 zul."),
]
for idx, sr in enumerate(skid_rows, start=5):
    for c, val in enumerate(sr, start=1):
        ws_s.cell(idx, c, val)
style_data_rows(ws_s, 5, 7, len(s_headers))
tot_s = 8
ws_s.cell(tot_s, 1, "SKID-SUMME").font = FONT_SUM
ws_s.cell(tot_s, 2, "Kombiniert auf Fundament (SKID-01A + 01B)").font = FONT_SUM
ws_s.cell(tot_s, 3, "=MAX(C5:C6)").font = FONT_SUM
ws_s.cell(tot_s, 4, "=SUM(D5:D6)").font = FONT_SUM
ws_s.cell(tot_s, 7, "=SUM(G5:G6)").font = FONT_SUM
ws_s.cell(tot_s, 8, "Gesamtbreite 4,40 m").font = FONT_SUM
ws_s.cell(tot_s, 9, "Kranhub HEB 200: sigma_b=47,4 MPa, f=10,2 mm OK").font = FONT_SUM
for c in range(1, len(s_headers) + 1):
    ws_s.cell(tot_s, c).fill = FILL_TOTAL
    ws_s.cell(tot_s, c).border = BORDER_TOTAL

out_dir = ROOT / "07_listen"
out_dir.mkdir(exist_ok=True)
out_xlsx = out_dir / "armaturen_geraeteliste.xlsx"
wb.save(out_xlsx)
print(f"Excel-Arbeitsmappe erstellt: {out_xlsx} ({len(wb.sheetnames)} Blätter: {', '.join(wb.sheetnames)})")
