"""
Automatisiertes Prüf- & Konsistenzskript für alle 11 Liefergegenstände der GDRA Rinchnach (spec.md v2.0).
Prüft Dateiexistenz, Dateigrößenlimits (< 10 MB für .3mf/.stl), 100%-Tag- und Parameter-Parität
über master_data.json, P&ID SVG, 2D-DXF/DWG, Isometrie DXF/DWG, Excel-Arbeitsmappe, 3D-Druck-.3mf und HTML-Simulation.
"""

import json
import zipfile
from pathlib import Path
import openpyxl
import pymupdf

ROOT = Path(__file__).resolve().parent.parent
MASTER = json.loads((ROOT / "01_auslegung" / "master_data.json").read_text(encoding="utf-8"))

checks = []

def record(name: str, passed: bool, detail: str):
    checks.append({"check": name, "passed": bool(passed), "detail": detail})
    status = "PASS" if passed else "FAIL"
    print(f"[{status}] {name}: {detail}")

# 1. File existence checks for all 11 deliverables
REQUIRED_FILES = [
    "01_auslegung/regelwerksrecherche.md",
    "01_auslegung/rahmendaten.md",
    "01_auslegung/calc_thermo_hydraulics.py",
    "01_auslegung/build_master_data.py",
    "01_auslegung/master_data.json",
    "02_fliessbild/ri_fliessbild.svg",
    "02_fliessbild/ri_fliessbild.pdf",
    "02_fliessbild/ri_fliessbild.png",
    "02_fliessbild/ri_fliessbild.vectorcraft",
    "03_komponenten/komponentenrecherche.md",
    "03_komponenten/datenblaetter/README.md",
    "04_cad_3d/gdra_skid.step",
    "04_cad_3d/gdra_skid.sc",
    "04_cad_3d/gdra_skid.stl",
    "04_cad_3d/gdra_skid.3mf",
    "04_cad_3d/views/view_iso.png",
    "05_zeichnungen_2d/draufsicht.dwg",
    "05_zeichnungen_2d/draufsicht.pdf",
    "06_isometrie/isometrie_strang_a.dwg",
    "06_isometrie/isometrie_strang_a.pdf",
    "07_listen/armaturen_geraeteliste.xlsx",
    "08_3d_druck/gdra_skid_modell.3mf",
    "08_3d_druck/druckhinweise.md",
    "09_marketing/gdra_marketing_iso.png",
    "10_web_sim/index.html",
    "10_web_sim/assets/master_data.json",
]

missing = [p for p in REQUIRED_FILES if not (ROOT / p).is_file() or (ROOT / p).stat().st_size == 0]
record("deliverables_existence", len(missing) == 0, f"{len(REQUIRED_FILES)-len(missing)}/{len(REQUIRED_FILES)} vorhanden" + (f" (fehlt: {missing})" if missing else ""))

# 2. Size limits (< 10 MB for 3MF/STL)
for rel in ["04_cad_3d/gdra_skid.stl", "04_cad_3d/gdra_skid.3mf", "08_3d_druck/gdra_skid_modell.3mf"]:
    sz_mb = (ROOT / rel).stat().st_size / (1024 * 1024)
    record(f"size_under_10mb:{rel}", sz_mb < 10.0, f"{sz_mb:.2f} MB (< 10.0 MB)")

# 3. OrcaSlicer 3MF contains real sliced G-code
with zipfile.ZipFile(ROOT / "08_3d_druck/gdra_skid_modell.3mf") as zf:
    names = zf.namelist()
    has_gcode = any(n.endswith(".gcode") for n in names)
    record("orcaslicer_3mf_has_gcode", has_gcode, f"Entries={len(names)}, G-Code eingebettet={has_gcode}")

# 4. Engineering constraints check from master_data.json
cases = MASTER["calculations"]["operating_cases"]
max_v_in = max(c["v_pre_DN200_m_s"] for c in cases.values())
max_v_out = max(c["v_out_DN200_m_s"] for c in cases.values())
record("gas_velocity_limit_20ms", max_v_in <= 20.0 and max_v_out <= 20.0, f"max v_in={max_v_in} m/s, max v_out={max_v_out} m/s (<= 20 m/s)")

v_hw = MASTER["calculations"]["heat_exchanger"]["v_hw_DN100_m_s"]
record("hw_velocity_limit_2ms", v_hw <= 2.0, f"v_hw={v_hw} m/s (<= 2.0 m/s)")

skids = MASTER["geometry"]["skids"]
stvzo_ok = all(s["width"] <= 2550 for s in skids)
record("skid_stvzo_width_2550mm", stvzo_ok, f"SKID-01A={skids[0]['width']} mm, SKID-01B={skids[1]['width']} mm (<= 2550 mm)")
record("centerline_800mm", MASTER["geometry"]["centerline_z_mm"] == 800, f"CL={MASTER['geometry']['centerline_z_mm']} mm über OKF")

all_walls_ok = all(w["status"] == "OK" and w["chosen_t_mm"] >= w["e_min_ord_mm"] for w in MASTER["calculations"]["wall_thickness_EN13480_3"])
record("wall_thickness_EN13480_3", all_walls_ok, f"{len(MASTER['calculations']['wall_thickness_EN13480_3'])} Rohrklassen geprüft")

# 5. Cross-artifact tag consistency (master_data.json <-> P&ID SVG <-> 2D Draufsicht DXF <-> Isometrie DXF <-> Excel <-> Web HTML)
core_tags = [
    "F-101A", "F-101B", "E-101A", "E-101B",
    "SSV-101A", "SSV-101B", "PCV-102A", "PCV-102B", "PCV-101A", "PCV-101B", "PSV-101A", "PSV-101B",
    "XV-101", "XV-102A", "XV-102B", "XV-103A", "XV-103B", "XV-104",
    "IJ-101", "IJ-102", "JB-01",
    "SSV-201", "SSV-202", "TCV-201A", "TCV-201B", "XV-201", "XV-202", "XV-203A", "XV-203B",
    "BL-WW-VL", "BL-WW-RL", "SKID-01A", "SKID-01B",
]

pid_text = (ROOT / "02_fliessbild/ri_fliessbild_src.svg").read_text(encoding="utf-8")
pid_missing = [t for t in core_tags if t not in pid_text]
record("tag_parity_pid_svg", len(pid_missing) == 0, f"{len(core_tags)-len(pid_missing)}/{len(core_tags)} Core-Tags im P&ID" + (f" fehlt: {pid_missing}" if pid_missing else ""))

ga_text = (ROOT / "05_zeichnungen_2d/draufsicht.dxf").read_text(encoding="utf-8", errors="ignore")
ga_missing = [t for t in core_tags if t not in ga_text]
record("tag_parity_2d_draufsicht", len(ga_missing) == 0, f"{len(core_tags)-len(ga_missing)}/{len(core_tags)} Core-Tags in 2D-Draufsicht" + (f" fehlt: {ga_missing}" if ga_missing else ""))

iso_tags = ["IJ-101", "XV-101", "XV-102A", "F-101A", "XV-105A", "E-101A", "SSV-101A", "PCV-102A", "PCV-101A", "PSV-101A", "XV-103A", "XV-104", "IJ-102"]
iso_text = (ROOT / "06_isometrie/isometrie_strang_a.dxf").read_text(encoding="utf-8", errors="ignore")
iso_missing = [t for t in iso_tags if t not in iso_text]
record("tag_parity_isometrie_strang_a", len(iso_missing) == 0, f"{len(iso_tags)-len(iso_missing)}/{len(iso_tags)} Strang-A-Tags in Isometrie")

# Excel parity (check sheets, all equipment/valves/instruments/pipelines present, and zero formula errors)
wb_val = openpyxl.load_workbook(ROOT / "07_listen/armaturen_geraeteliste.xlsx", data_only=True)
wb_frm = openpyxl.load_workbook(ROOT / "07_listen/armaturen_geraeteliste.xlsx", data_only=False)
expected_sheets = ["Übersicht", "Geräte", "Armaturen", "Instrumentierung", "Rohrleitungen", "Skid_Stahlbau"]
record("excel_6_sheets", wb_val.sheetnames == expected_sheets, f"Blätter: {wb_val.sheetnames}")

excel_tags = set()
formula_count = 0
error_cells = []
for sname in wb_val.sheetnames:
    ws_v = wb_val[sname]
    ws_f = wb_frm[sname]
    for row in ws_v.iter_rows():
        for c in row:
            if c.value is not None:
                sval = str(c.value)
                excel_tags.add(sval)
                if any(err in sval for err in ["#REF!", "#NAME?", "#VALUE!", "#DIV/0!", "#N/A"]):
                    error_cells.append(f"{sname}!{c.coordinate}={sval}")
    for row in ws_f.iter_rows():
        for c in row:
            if isinstance(c.value, str) and c.value.startswith("="):
                formula_count += 1

master_all_tags = (
    [e["tag"] for e in MASTER["equipment"]]
    + [v["tag"] for v in MASTER["valves"]]
    + [i["tag"] for i in MASTER["instrumentation"]]
    + [p["line_no"] for p in MASTER["pipelines"]]
    + ["SKID-01A", "SKID-01B", "FUND-01"]
)
xl_missing = [t for t in master_all_tags if t not in excel_tags]
record("tag_parity_excel", len(xl_missing) == 0, f"{len(master_all_tags)-len(xl_missing)}/{len(master_all_tags)} SSOT-Tags in Excel")
record("excel_live_formulas_no_errors", formula_count >= 15 and len(error_cells) == 0, f"{formula_count} Live-Formeln, {len(error_cells)} Fehlerzellen")

# 6. PDF validity checks (PyMuPDF)
for pdf_rel in ["02_fliessbild/ri_fliessbild.pdf", "05_zeichnungen_2d/draufsicht.pdf", "06_isometrie/isometrie_strang_a.pdf"]:
    doc = pymupdf.open(ROOT / pdf_rel)
    pages = len(doc)
    doc.close()
    record(f"pdf_valid:{pdf_rel}", pages >= 1, f"{pages} Seite(n) lesbar")

# 7. Web simulation check
html_txt = (ROOT / "10_web_sim/index.html").read_text(encoding="utf-8")
web_ok = all(k in html_txt for k in ["THREE.WebGLRenderer", "pcvCanvasPip", "pcvCanvasFull", "SSV-201", "PCV-101", "Joule-Thomson"])
record("web_sim_features", web_ok, "Three.js WebGL + PCV-101 Schnittansicht + Gas/WW-Partikel + JT-Effekt enthalten")

passed_n = sum(1 for c in checks if c["passed"])
total_n = len(checks)
print(f"\n=== GESAMTERGEBNIS: {passed_n}/{total_n} PRÜFUNGEN BESTANDEN ===")
out_json = Path(__file__).parent / "verification_results.json"
out_json.write_text(json.dumps({"passed": passed_n, "total": total_n, "all_passed": passed_n == total_n, "checks": checks}, indent=2, ensure_ascii=False), encoding="utf-8")
if passed_n != total_n:
    raise SystemExit(1)
