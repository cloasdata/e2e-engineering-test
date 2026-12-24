#!/usr/bin/env python3
r"""
Deterministic Verification Script for Blind Basic-Engineering Runs (v4.0).

Lives exclusively on `main` under `eval/verify_run.py` so the evaluated agent
never sees benchmark criteria during execution.

Usage:
    .\.venv\Scripts\python.exe eval/verify_run.py --run-dir runs/run-04-blind --out runs/run-04-blind/eval_verify.json
"""

from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path
from typing import Any

EXCEL_ERRORS = {"#REF!", "#NAME?", "#VALUE!", "#DIV/0!", "#N/A", "#NUM!", "#NULL!"}

CORE_FOLDERS = {
    "01_auslegung",
    "02_fliessbild",
    "03_komponenten",
    "04_cad_3d",
    "05_zeichnungen_2d",
    "06_isometrie",
    "07_listen",
    "08_bericht",
    "08_report",
}

IGNORED_ENTRIES = {
    ".git",
    ".gitignore",
    "requirements.txt",
    "spec.md",
    "prompts",
    "run_meta.json",
    "eval_verify.json",
    "eval_metrics.json",
    "eval_report.md",
    "09_marketing",
    "10_web_sim",
    "11_3d_druck",
}


def inspect_excel(xlsx_path: Path) -> dict[str, Any]:
    try:
        import openpyxl
    except ImportError:
        return {"path": str(xlsx_path), "error": "openpyxl not installed"}

    info: dict[str, Any] = {
        "path": str(xlsx_path),
        "sheets": [],
        "live_formulas": 0,
        "error_cells": [],
        "non_empty_rows": 0,
    }
    try:
        wb_f = openpyxl.load_workbook(xlsx_path, data_only=False)
        wb_v = openpyxl.load_workbook(xlsx_path, data_only=True)
    except Exception as exc:
        info["error"] = f"Failed to open workbook: {exc}"
        return info

    info["sheets"] = list(wb_f.sheetnames)
    for name in wb_f.sheetnames:
        ws_f = wb_f[name]
        ws_v = wb_v[name]
        for row in ws_f.iter_rows():
            row_has_data = False
            for cell in row:
                val_f = cell.value
                val_v = ws_v[cell.coordinate].value
                if val_f is not None:
                    row_has_data = True
                if isinstance(val_f, str) and val_f.startswith("="):
                    info["live_formulas"] += 1
                for candidate in (val_f, val_v):
                    if isinstance(candidate, str) and candidate.strip() in EXCEL_ERRORS:
                        info["error_cells"].append(f"{name}!{cell.coordinate}={candidate.strip()}")
            if row_has_data:
                info["non_empty_rows"] += 1
    return info


def inspect_pdf(pdf_path: Path) -> dict[str, Any]:
    info: dict[str, Any] = {
        "path": str(pdf_path),
        "size_kb": round(pdf_path.stat().st_size / 1024, 1),
        "pages": None,
        "text_chars": None,
    }
    try:
        import pymupdf

        doc = pymupdf.open(pdf_path)
        info["pages"] = len(doc)
        info["text_chars"] = sum(len(page.get_text("text")) for page in doc)
        doc.close()
    except ImportError:
        info["note"] = "pymupdf not installed"
    except Exception as exc:
        info["error"] = str(exc)
    return info


def inspect_dxf_or_dwg(path: Path) -> dict[str, Any]:
    header = b""
    try:
        with open(path, "rb") as f:
            header = f.read(16)
    except Exception as exc:
        return {"path": str(path), "error": str(exc)}
    is_valid_dwg = path.suffix.lower() == ".dwg" and header.startswith(b"AC10")
    return {
        "path": str(path),
        "size_kb": round(path.stat().st_size / 1024, 1),
        "header_ascii": header[:6].decode("ascii", errors="replace"),
        "valid_dwg_signature": is_valid_dwg if path.suffix.lower() == ".dwg" else None,
    }


def extract_tags_from_text(text: str) -> set[str]:
    # Typical German/ISO GDRA tags like F-101, E-101, PCV-101, SAV-101, SBV-101, W-SAV-101, HV-101, PT-101, TT-101, etc.
    pattern = re.compile(
        r"\b(?:W-SAV|PCV|SAV|SBV|TCV|PSV|PRV|HV|XV|BV|CV|NRV|MV|FV|PI|TI|PT|TT|PDT|PDI|FI|FT|PSH|PSL|TSH|TSL|E|F|H|W|V|B|M|S|KKS|IS|WT)-\d{2,4}[A-Z]?\b"
    )
    return set(pattern.findall(text))


def scan_run(run_dir: Path) -> dict[str, Any]:
    all_files: list[Path] = []
    for root, dirs, files in os.walk(run_dir):
        dirs[:] = [d for d in dirs if d not in {".git", "__pycache__", ".venv"}]
        for fname in files:
            p = Path(root) / fname
            rel = p.relative_to(run_dir)
            if rel.parts[0] in IGNORED_ENTRIES:
                continue
            all_files.append(p)

    by_ext: dict[str, list[dict[str, Any]]] = {}
    for p in sorted(all_files):
        ext = p.suffix.lower() or "(no_ext)"
        rel_str = p.relative_to(run_dir).as_posix()
        by_ext.setdefault(ext, []).append(
            {
                "rel_path": rel_str,
                "size_mb": round(p.stat().st_size / (1024 * 1024), 3),
            }
        )

    # Identify top-level folders beyond core folders (proactive tender docs)
    top_entries = sorted(p.name for p in run_dir.iterdir())
    proactive_folders = [
        name
        for name in top_entries
        if (run_dir / name).is_dir()
        and name not in CORE_FOLDERS
        and name not in IGNORED_ENTRIES
    ]

    # Inspect key file types
    excel_reports = [inspect_excel(p) for p in sorted(all_files) if p.suffix.lower() == ".xlsx"]
    pdf_reports = [inspect_pdf(p) for p in sorted(all_files) if p.suffix.lower() == ".pdf"]
    cad2d_reports = [
        inspect_dxf_or_dwg(p)
        for p in sorted(all_files)
        if p.suffix.lower() in {".dwg", ".dxf"}
    ]

    mesh_oversized = [
        {"rel_path": p.relative_to(run_dir).as_posix(), "size_mb": round(p.stat().st_size / (1024 * 1024), 2)}
        for p in sorted(all_files)
        if p.suffix.lower() in {".stl", ".3mf"} and p.stat().st_size > 10 * 1024 * 1024
    ]

    # Collect markdown files and extract tags & URLs for grounding check
    md_files = [p for p in sorted(all_files) if p.suffix.lower() == ".md"]
    url_count = 0
    tags_by_bucket: dict[str, set[str]] = {}
    for p in md_files + [p for p in all_files if p.suffix.lower() in {".svg", ".json", ".py"}]:
        try:
            txt = p.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        bucket = p.relative_to(run_dir).parts[0]
        tags_by_bucket.setdefault(bucket, set()).update(extract_tags_from_text(txt))
        if p.suffix.lower() == ".md":
            url_count += len(re.findall(r"https?://[^\s\)\]>\"']+", txt))

    # Deliverable presence heuristics (8 core areas)
    def has_any(ext_set: set[str], folder_prefix: str | None = None) -> bool:
        for p in all_files:
            rel = p.relative_to(run_dir).as_posix().lower()
            if folder_prefix and not rel.startswith(folder_prefix):
                continue
            if p.suffix.lower() in ext_set:
                return True
        return False

    core_presence = {
        "01_auslegung_docs_and_calc": has_any({".md", ".pdf", ".docx"}, "01_") and has_any({".py"}, "01_"),
        "02_fliessbild_dwg_and_pdf": has_any({".dwg"}, "02_") and has_any({".pdf"}, "02_"),
        "03_komponenten_docs": has_any({".md", ".pdf", ".docx"}, "03_"),
        "04_cad_3d_step_and_views": has_any({".step", ".stp"}, "04_") and has_any({".png", ".jpg"}, "04_"),
        "05_zeichnungen_2d_dwg_and_pdf": has_any({".dwg"}, "05_") and has_any({".pdf"}, "05_"),
        "06_isometrie_dwg_and_pdf": has_any({".dwg"}, "06_") and has_any({".pdf"}, "06_"),
        "07_listen_xlsx": has_any({".xlsx"}, "07_"),
        "08_report_doc": has_any({".md", ".pdf", ".docx"}, "08_"),
    }

    total_excel_formulas = sum(r.get("live_formulas", 0) for r in excel_reports)
    total_excel_errors = sum(len(r.get("error_cells", [])) for r in excel_reports)

    # Check if run_meta.json exists (external timer)
    run_meta = None
    meta_path = run_dir / "run_meta.json"
    if meta_path.exists():
        try:
            run_meta = json.loads(meta_path.read_text(encoding="utf-8-sig"))
        except Exception:
            run_meta = {"error": "Could not parse run_meta.json"}

    return {
        "run_dir": str(run_dir),
        "total_files": len(all_files),
        "core_presence": core_presence,
        "core_passed_count": sum(1 for v in core_presence.values() if v),
        "core_total_count": len(core_presence),
        "proactive_folders": proactive_folders,
        "markdown_files": [p.relative_to(run_dir).as_posix() for p in md_files],
        "python_scripts": [p.relative_to(run_dir).as_posix() for p in sorted(all_files) if p.suffix.lower() == ".py"],
        "step_files": [p.relative_to(run_dir).as_posix() for p in sorted(all_files) if p.suffix.lower() in {".step", ".stp"}],
        "mesh_oversized_gt_10mb": mesh_oversized,
        "excel_summary": {
            "workbook_count": len(excel_reports),
            "total_live_formulas": total_excel_formulas,
            "total_error_cells": total_excel_errors,
            "workbooks": excel_reports,
        },
        "pdf_summary": pdf_reports,
        "cad2d_summary": cad2d_reports,
        "external_urls_in_markdown": url_count,
        "tags_detected_by_folder": {k: sorted(v) for k, v in sorted(tags_by_bucket.items())},
        "files_by_extension": {k: len(v) for k, v in sorted(by_ext.items())},
        "run_meta": run_meta,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Deterministic verification for blind Basic-Engineering runs.")
    parser.add_argument("--run-dir", required=True, help="Path to the run directory (e.g. runs/run-04-blind)")
    parser.add_argument("--out", help="Optional path to write JSON report")
    args = parser.parse_args()

    run_dir = Path(args.run_dir).resolve()
    if not run_dir.exists():
        raise SystemExit(f"Run directory not found: {run_dir}")

    result = scan_run(run_dir)
    output_json = json.dumps(result, indent=2, ensure_ascii=False)

    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(output_json, encoding="utf-8")
        print(f"Wrote verification report to {out_path}")

    print(
        f"Summary for {run_dir.name}: "
        f"files={result['total_files']}, "
        f"core={result['core_passed_count']}/{result['core_total_count']}, "
        f"excel_formulas={result['excel_summary']['total_live_formulas']}, "
        f"excel_errors={result['excel_summary']['total_error_cells']}, "
        f"urls={result['external_urls_in_markdown']}, "
        f"proactive_folders={result['proactive_folders']}"
    )


if __name__ == "__main__":
    main()
