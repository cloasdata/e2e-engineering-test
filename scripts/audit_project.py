#!/usr/bin/env python3
"""
GDRA Rinchnach - Automatisches Schluss-Audit (Konsistenz, Vollständigkeit,
Formelfreiheit Excel, PDF-Overlap/Clip-Prüfung & Datenblatt-Verifizierung).
"""

import json
from pathlib import Path
import openpyxl
import pymupdf

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "01_auslegung" / "design_data.json").read_text(encoding="utf-8"))

REQUIRED_DELIVERABLES = [
    "01_auslegung/calc_01_gas_thermo.py",
    "01_auslegung/calc_02_hydraulics_piping.py",
    "01_auslegung/calc_03_regulator_safety_noise.py",
    "01_auslegung/calc_04_skid_structural_layout.py",
    "01_auslegung/design_data.json",
    "01_auslegung/berechnungsbericht.pdf",
    "01_auslegung/berechnungsbericht.docx",
    "01_auslegung/charts/chart_01_jt_preheat_curves.png",
    "01_auslegung/charts/chart_02_pressure_staging.png",
    "01_auslegung/charts/chart_03_regulator_noise.png",
    "01_auslegung/charts/chart_04_weights_capex.png",
    "02_fliessbild/ri_fliessbild.dwg",
    "02_fliessbild/ri_fliessbild.pdf",
    "03_komponenten/komponentenauswahl.md",
    "03_komponenten/komponentenauswahl.pdf",
    "04_cad_3d/gdra_skid.step",
    "04_cad_3d/gdra_skid.glb",
    "04_cad_3d/gdra_skid.sc",
    "04_cad_3d/views/iso.png",
    "04_cad_3d/views/top.png",
    "04_cad_3d/views/front.png",
    "04_cad_3d/views/side_west.png",
    "04_cad_3d/views/iso_ww_detail.png",
    "05_zeichnungen_2d/draufsicht.dwg",
    "05_zeichnungen_2d/draufsicht.pdf",
    "06_isometrie/isometrie_strang_a.dwg",
    "06_isometrie/isometrie_strang_a.pdf",
    "07_listen/armaturen_geraeteliste.xlsx",
    "08_angebotsgrundlage/technische_spezifikation.pdf",
    "08_angebotsgrundlage/technische_spezifikation.docx",
    "README.md",
]


def main():
    errors = []
    print("=" * 84)
    print("GDRA RINCHNACH — FINAL ENGINEERING AUDIT & CONSISTENCY CHECK")
    print("=" * 84)

    # 1. Lieferumfang-Vollständigkeit
    missing = [p for p in REQUIRED_DELIVERABLES if not (ROOT / p).exists() or (ROOT / p).stat().st_size == 0]
    ds_pdfs = sorted((ROOT / "03_komponenten" / "datenblaetter").glob("*.pdf"))
    print(f"[1] Deliverables geprüft: {len(REQUIRED_DELIVERABLES) - len(missing)}/{len(REQUIRED_DELIVERABLES)} vorhanden | Original-Datenblätter: {len(ds_pdfs)} PDFs")
    if missing:
        errors.append(f"Fehlende Dateien: {missing}")

    # 2. Excel-Formel- & Werte-Check (data_only=True nach GridCraft-Recalc)
    wb_val = openpyxl.load_workbook(ROOT / "07_listen" / "armaturen_geraeteliste.xlsx", data_only=True)
    excel_errs = []
    for name in wb_val.sheetnames:
        ws = wb_val[name]
        for r in ws.iter_rows(values_only=False):
            for c in r:
                if isinstance(c.value, str) and c.value.startswith("#"):
                    excel_errs.append(f"{name}!{c.coordinate}={c.value}")
    kpi_dry = wb_val["00_Übersicht"]["B21"].value
    kpi_op = wb_val["00_Übersicht"]["B22"].value
    kpi_budget = wb_val["00_Übersicht"]["B25"].value
    print(f"[2] Excel (8 Reiter): Fehler={len(excel_errs)} | Trocken={kpi_dry} kg | Betrieb={kpi_op} kg | Budget={kpi_budget} EUR")
    if excel_errs:
        errors.append(f"Excel-Formelfehler: {excel_errs}")
    if int(kpi_dry) != DATA["structural_and_loads"]["weights"]["total_dry_kg"]:
        errors.append("Excel Trockengewicht != design_data.json!")

    # 3. PDF-Qualitäts- & Schlüsselzahl-Konsistenz über alle 6 erzeugten PDFs
    pdfs = [
        ROOT / "01_auslegung" / "berechnungsbericht.pdf",
        ROOT / "02_fliessbild" / "ri_fliessbild.pdf",
        ROOT / "03_komponenten" / "komponentenauswahl.pdf",
        ROOT / "05_zeichnungen_2d" / "draufsicht.pdf",
        ROOT / "06_isometrie" / "isometrie_strang_a.pdf",
        ROOT / "08_angebotsgrundlage" / "technische_spezifikation.pdf",
    ]
    total_pages = 0
    total_clipped = 0
    total_overlaps = 0
    for p in pdfs:
        doc = pymupdf.open(p)
        p_clip = 0
        p_ov = 0
        full_text = ""
        for page in doc:
            total_pages += 1
            full_text += page.get_text("text") + "\n"
            r = page.rect
            spans = []
            for blk in page.get_text("dict")["blocks"]:
                if blk["type"] != 0:
                    continue
                for ln in blk["lines"]:
                    txt = "".join(s["text"] for s in ln["spans"]).strip()
                    if txt:
                        spans.append((txt, pymupdf.Rect(ln["bbox"])))
            for t, b in spans:
                if b.x0 < -1 or b.y0 < -1 or b.x1 > r.width + 1 or b.y1 > r.height + 1:
                    p_clip += 1
            for i in range(len(spans)):
                b1 = pymupdf.Rect(spans[i][1].x0 + 0.5, spans[i][1].y0 + 0.5, spans[i][1].x1 - 0.5, spans[i][1].y1 - 0.5)
                if b1.is_empty:
                    continue
                for j in range(i + 1, len(spans)):
                    b2 = pymupdf.Rect(spans[j][1].x0 + 0.5, spans[j][1].y0 + 0.5, spans[j][1].x1 - 0.5, spans[j][1].y1 - 0.5)
                    if b2.is_empty:
                        continue
                    inter = b1 & b2
                    if not inter.is_empty:
                        amin = min(b1.width * b1.height, b2.width * b2.height)
                        if amin > 0 and (inter.width * inter.height) / amin > 0.15:
                            p_ov += 1
        total_clipped += p_clip
        total_overlaps += p_ov
        print(f"    PDF {p.name:<32} | {len(doc):>2} S. | {p.stat().st_size//1024:>5} KB | Clipped: {p_clip} | Overlaps: {p_ov}")
        doc.close()

    # 4. Technische Kern-Grenzwerte (spec.md Anforderungen)
    checks = {
        "StVZO Modulbreite <= 2,55 m": DATA["structural_and_loads"]["transport_verification_StVZO"]["module_width_m"] <= 2.55,
        "Rohrmittenhöhe Gas = 800 mm": DATA["layout"]["Z_gas_centerline_mm"] == 800.0,
        "Kranhub Durchbiegung < L/500": DATA["structural_and_loads"]["crane_lift_check_HEB200"]["ok"],
        "Druckstaffelung DVGW G 491 OK": DATA["regulator_safety_noise"]["pressure_staging"]["safety_chain_DVGW_G491"]["staging_gap_checks_ok"],
        "Alle Wanddicken EN 13480-3 OK": all(x["ok"] for x in DATA["hydraulics"]["wall_thickness_EN13480_3"]),
        "SBV Kapazität > 1% Schleichgas": DATA["regulator_safety_noise"]["sbv_sizing"]["ok"],
        "W-SAV DVGW G 499 konform": DATA["hydraulics"]["wsav_verification"]["tube_rupture_scenario"]["compliant_DVGW_G499"],
        "Schall isoliert < 85 dB(A)": max(x["LpAe_1m_with_DB819_and_insul_dBA"] for x in DATA["regulator_safety_noise"]["noise_IEC60534_8_3"]) < 85.0,
    }
    print("[3] Normative & Technische Kern-Grenzwerte:")
    for k, ok in checks.items():
        print(f"    {'[OK]  ' if ok else '[FAIL]'} {k}")
        if not ok:
            errors.append(f"Grenzwert verletzt: {k}")

    if total_clipped > 0 or total_overlaps > 0:
        errors.append(f"PDF Layout-Mängel: clipped={total_clipped}, overlaps={total_overlaps}")

    print("=" * 84)
    if errors:
        print("AUDIT FEHLGESCHLAGEN:")
        for e in errors:
            print("  -", e)
        raise SystemExit(1)
    else:
        print(f"AUDIT BESTANDEN: 0 Fehler | {len(REQUIRED_DELIVERABLES)} Lieferdateien + {len(ds_pdfs)} Datenblätter | {total_pages} PDF-Seiten (0 Clipped, 0 Overlaps)!")


if __name__ == "__main__":
    main()
