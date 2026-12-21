"""
Automatisierte Vollstaendigkeits- und Konsistenzpruefung ueber alle 10 Liefergegenstaende
des Erstlaufs (GDRA Rinchnach). Wiederverwendbar fuer zukuenftige Benchmark-Laeufe.
"""

import json
import os
import zipfile
from openpyxl import load_workbook

DELIVERABLES = [
    "01_auslegung/rahmendaten.md",
    "01_auslegung/calc_gdra.py",
    "01_auslegung/calc_results.json",
    "02_fliessbild/ri_fliessbild.svg",
    "02_fliessbild/ri_fliessbild.pdf",
    "02_fliessbild/ri_fliessbild.png",
    "02_fliessbild/ri_fliessbild.vectorcraft",
    "03_komponenten/komponentenrecherche.md",
    "04_cad_3d/gdra_anlage.step",
    "04_cad_3d/gdra_anlage.sc",
    "04_cad_3d/gdra_anlage.stl",
    "04_cad_3d/gdra_anlage.3mf",
    "05_zeichnungen_2d/draufsicht.dwg",
    "05_zeichnungen_2d/draufsicht.pdf",
    "06_isometrie/isometrie_strang_a.dwg",
    "06_isometrie/isometrie_strang_a.pdf",
    "07_listen/armaturen_geraeteliste.xlsx",
    "08_3d_druck/gdra_modell.3mf",
    "08_3d_druck/druckhinweise.md",
    "09_marketing/gdra_marketing_iso.png",
]

CORE_TAGS = [
    "F-101A", "F-101B", "E-101A", "E-101B",
    "SSV-101A", "SSV-101B", "PCV-101A", "PCV-101B",
    "PSV-101A", "PSV-101B",
    "XV-101", "XV-102A", "XV-102B", "XV-103A", "XV-103B", "XV-104",
    "IJ-101", "IJ-102", "H-101", "H-102",
]

ISO_A_TAGS = ["XV-102A", "F-101A", "XV-105A", "XV-106A", "E-101A", "SSV-101A", "PCV-101A", "PSV-101A", "XV-103A", "H-101", "H-102"]

print("=== 1. DATEI- & FORMATPRUEFUNG ===")
all_files_ok = True
file_stats = {}
for p in DELIVERABLES:
    exists = os.path.exists(p) and os.path.getsize(p) > 0
    all_files_ok = all_files_ok and exists
    sz = os.path.getsize(p) if exists else 0
    hdr = ""
    if exists:
        with open(p, "rb") as f:
            b = f.read(16)
        if p.endswith(".dwg"):
            hdr = b[:6].decode("ascii", "ignore")
        elif p.endswith(".pdf"):
            hdr = b[:8].decode("ascii", "ignore")
        elif p.endswith(".step"):
            hdr = b[:10].decode("ascii", "ignore")
        elif p.endswith(".png"):
            hdr = "PNG" if b[:8] == b"\x89PNG\r\n\x1a\n" else "BAD_PNG"
        elif p.endswith(".3mf"):
            with zipfile.ZipFile(p) as z:
                names = z.namelist()
                has_orca = "Metadata/project_settings.config" in names
                hdr = f"ZIP/{len(names)} entries" + (" +OrcaConfig" if has_orca else "")
    status = "OK" if exists else "FAIL"
    print(f"[{status:4s}] {p:42s} {sz:>10,d} B  {hdr}")
    file_stats[p] = {"ok": exists, "bytes": sz, "header": hdr}

print("\n=== 2. ARTEFAKT-UEBERGREIFENDE TAG-KONSISTENZ ===")
sources = {
    "PID_SVG": open("02_fliessbild/ri_fliessbild_source.svg", encoding="utf-8").read(),
    "GA_DXF": open("05_zeichnungen_2d/draufsicht.dxf", encoding="utf-8").read(),
    "CAD_3D": open("04_cad_3d/gdra_solidcraft_script.json", encoding="utf-8").read().replace("_", "-"),
}
wb = load_workbook("07_listen/armaturen_geraeteliste.xlsx", data_only=False)
xl_tags = set()
for s in ["Geräte", "Armaturen", "Instrumentierung"]:
    ws = wb[s]
    for r in range(5, ws.max_row):
        v = ws.cell(r, 1).value
        if v:
            xl_tags.add(str(v).strip())

tag_results = {}
for name, txt in sources.items():
    missing = [t for t in CORE_TAGS if t not in txt]
    tag_results[name] = {"matched": len(CORE_TAGS) - len(missing), "total": len(CORE_TAGS), "missing": missing}
    print(f"{name:10s}: {len(CORE_TAGS)-len(missing)}/{len(CORE_TAGS)} Core-Tags | missing={missing}")

xl_missing = [t for t in CORE_TAGS if t not in xl_tags]
tag_results["EXCEL_XLSX"] = {"matched": len(CORE_TAGS) - len(xl_missing), "total": len(CORE_TAGS), "missing": xl_missing}
print(f"EXCEL_XLSX: {len(CORE_TAGS)-len(xl_missing)}/{len(CORE_TAGS)} Core-Tags | missing={xl_missing}")

iso_txt = open("06_isometrie/isometrie_strang_a.dxf", encoding="utf-8").read()
iso_missing = [t for t in ISO_A_TAGS if t not in iso_txt]
tag_results["ISO_A_DXF"] = {"matched": len(ISO_A_TAGS) - len(iso_missing), "total": len(ISO_A_TAGS), "missing": iso_missing}
print(f"ISO_A_DXF : {len(ISO_A_TAGS)-len(iso_missing)}/{len(ISO_A_TAGS)} Strang-A-Tags | missing={iso_missing}")

print("\nALL_DELIVERABLES_OK:", all_files_ok)
