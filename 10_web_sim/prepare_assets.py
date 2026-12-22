"""
Bereitet alle visuellen Assets und Engineering-Diagramme fuer das
Post-Benchmark Web-Dashboard von Run 3 (run-03-core-v3) auf Basis von
01_auslegung/master_data.json und 08_report/metrics.json auf.
"""

import json
import os
import shutil

os.environ["MPLCONFIGDIR"] = os.path.join(os.environ.get("TEMP", "."), "mpl_cache")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pymupdf

os.makedirs("09_marketing", exist_ok=True)
os.makedirs("10_web_sim/assets", exist_ok=True)

with open("01_auslegung/master_data.json", "r", encoding="utf-8") as f:
    md = json.load(f)
with open("08_report/metrics.json", "r", encoding="utf-8") as f:
    met = json.load(f)

print("MASTER KEYS:", list(md.keys()))
for k, v in md.items():
    if isinstance(v, dict):
        print(f"  {k}: dict keys={list(v.keys())[:10]}")
    elif isinstance(v, list):
        print(f"  {k}: list len={len(v)}")

# 1. PDF-Seiten hochaufloesend rendern + vorhandene PNGs kopieren
for src_pdf, out_png in [
    ("05_zeichnungen_2d/draufsicht.pdf", "10_web_sim/assets/draufsicht.png"),
    ("06_isometrie/isometrie_strang_a.pdf", "10_web_sim/assets/isometrie_strang_a.png"),
]:
    doc = pymupdf.open(src_pdf)
    pix = doc[0].get_pixmap(dpi=180)
    pix.save(out_png)
    print(f"Rendered {out_png}: {pix.width}x{pix.height}")

for src, dst in [
    ("02_fliessbild/ri_fliessbild.png", "10_web_sim/assets/ri_fliessbild.png"),
    ("04_cad_3d/views/iso.png", "10_web_sim/assets/view_iso.png"),
    ("04_cad_3d/views/front.png", "10_web_sim/assets/view_front.png"),
    ("04_cad_3d/views/top.png", "10_web_sim/assets/view_top.png"),
    ("01_auslegung/master_data.json", "10_web_sim/assets/master_data.json"),
    ("08_report/metrics.json", "10_web_sim/assets/metrics.json"),
]:
    shutil.copy2(src, dst)

# 2. Engineering-Diagramme aus master_data.json erzeugen
BG, PANEL, GRID, TEXT = "#0b1120", "#162033", "#26354d", "#f1f5f9"
BLUE, AMBER, RED, GREEN, ORANGE, PURPLE = "#38bdf8", "#f59e0b", "#ef4444", "#22c55e", "#fb923c", "#a855f7"

plt.rcParams.update({
    "figure.facecolor": BG, "axes.facecolor": PANEL, "axes.edgecolor": GRID,
    "axes.labelcolor": TEXT, "xtick.color": TEXT, "ytick.color": TEXT,
    "text.color": TEXT, "grid.color": GRID, "font.family": "DejaVu Sans",
})

oc = md["operating_cases"]
ww_cases = md["warm_water_and_preheater"]["flows_per_case"]
case_keys = ["Fall_A", "Fall_B", "Fall_C", "Fall_N"]
labels = ["Fall A\n(Winter / Max Q)", "Fall B\n(Sommer / Max v)", "Fall C\n(Teillast)", "Fall N\n(Nominal)"]
x = np.arange(4)

# Chart 1: Thermodynamik & Warmwasser 90/70 C
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.2), dpi=180)
fig.suptitle("Lauf 3 (Core v3.0) – CoolProp HEOS Thermodynamik & Warmwasserversorgung 90/70 °C",
             fontsize=13, fontweight="bold", y=0.98)

t1 = [oc[k]["T1_C"] for k in case_keys]
t_unh = [oc[k]["T2_unheated_C"] for k in case_keys]
t_pre = [oc[k]["T1b_preheater_out_C"] for k in case_keys]
t2 = [oc[k]["T2_actual_C"] for k in case_keys]

w = 0.2
ax1.bar(x - 1.5*w, t1, w, label="Eingang T₁ [°C]", color=BLUE)
b_unh = ax1.bar(x - 0.5*w, t_unh, w, label="T₂ OHNE Vorwärmung [°C]", color=RED)
b_pre = ax1.bar(x + 0.5*w, t_pre, w, label="Nach E-101 T₁b [°C]", color=ORANGE)
ax1.bar(x + 1.5*w, t2, w, label="Ausgang T₂ geregelt [°C]", color=GREEN)
ax1.axhline(0, color="#f87171", ls="--", lw=1.1)
ax1.axhline(5, color="#4ade80", ls=":", lw=1.2)
for bar in list(b_unh) + list(b_pre):
    h = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2, h + (0.7 if h >= 0 else -1.1), f"{h:.1f}°",
             ha="center", va="bottom" if h >= 0 else "top", fontsize=7.8, fontweight="bold")
ax1.set_xticks(x); ax1.set_xticklabels(labels, fontsize=8.5)
ax1.set_ylabel("Gastemperatur [°C]"); ax1.set_ylim(-23, 27)
ax1.set_title("Joule-Thomson-Abkühlung vs. geregelte Vorwärmung", fontsize=10.5, fontweight="bold")
ax1.grid(axis="y", alpha=0.35); ax1.legend(loc="lower right", fontsize=7.6, facecolor=BG, edgecolor=GRID)

q_net = [oc[k]["Q_net_kW"] for k in case_keys]
v_ww = [ww_cases[k]["V_dot_ww_m3_h"] for k in case_keys]
bq = ax2.bar(x - 0.18, q_net, 0.34, label="Heizleistung Q̇_net [kW]", color=AMBER)
ax2.axhline(md["warm_water_and_preheater"]["Q_design_kW"], color=ORANGE, ls="--", lw=1.2, label="Auslegung E-101 (900 kW)")
ax2.set_ylabel("Vorwärmleistung [kW]", color=AMBER); ax2.set_ylim(0, 1080)
ax2.set_xticks(x); ax2.set_xticklabels(labels, fontsize=8.5); ax2.grid(axis="y", alpha=0.35)
ax2.set_title("Vorwärmleistung & Warmwasserstrom (90/70 °C, 44 % MPG)", fontsize=10.5, fontweight="bold")
for bar in bq:
    h = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width()/2, h + 18, f"{h:.0f} kW", ha="center", fontsize=8, fontweight="bold", color=AMBER)

ax2r = ax2.twinx()
bww = ax2r.bar(x + 0.18, v_ww, 0.34, label="Warmwasser V̇_WW [m³/h]", color=PURPLE, alpha=0.88)
ax2r.set_ylabel("Warmwasser-Volumenstrom [m³/h]", color=PURPLE); ax2r.set_ylim(0, 50)
ax2r.spines["right"].set_color(PURPLE); ax2r.tick_params(axis="y", colors=PURPLE)
for bar in bww:
    h = bar.get_height()
    ax2r.text(bar.get_x() + bar.get_width()/2, h + 0.9, f"{h:.1f}", ha="center", fontsize=8, fontweight="bold", color=PURPLE)
l1, lb1 = ax2.get_legend_handles_labels(); l2, lb2 = ax2r.get_legend_handles_labels()
ax2.legend(l1 + l2, lb1 + lb2, loc="upper right", fontsize=7.6, facecolor=BG, edgecolor=GRID)

plt.tight_layout(rect=[0, 0, 1, 0.93])
plt.savefig("10_web_sim/assets/chart_thermodynamics.png", dpi=180, facecolor=BG)
plt.close()

# Chart 2: EN 13480-3 Wanddicken & Druckverlust / Geschwindigkeiten
wt = md["piping_and_velocities"]["wall_thickness_en13480_3"]
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 4.9), dpi=180)
fig.suptitle("Lauf 3 (Core v3.0) – DIN EN 13480-3 Wanddicken & Betriebsgeschwindigkeiten",
             fontsize=13, fontweight="bold", y=0.98)

w_lbls = [f"{r['line_group'].replace('_',' ')}\n(DN {r['DN']})" for r in wt[:5]]
e_req = [r.get("e_ord_min_mm", r.get("e_min_mm", 0)) for r in wt[:5]]
e_sel = [r.get("t_selected_mm", r.get("t_nom_mm", 0)) for r in wt[:5]]
yp = np.arange(len(w_lbls))
ax1.barh(yp - 0.17, e_req, 0.32, label="Erforderlich e_min (EN 13480-3 inkl. c0/c1)", color=ORANGE)
ax1.barh(yp + 0.17, e_sel, 0.32, label="Gewählte Normwanddicke t [mm]", color=GREEN)
for i, (er, es) in enumerate(zip(e_req, e_sel)):
    ax1.text(er + 0.15, i - 0.17, f"{er:.2f} mm", va="center", fontsize=7.8, color=ORANGE, fontweight="bold")
    ax1.text(es + 0.15, i + 0.17, f"{es:.1f} mm", va="center", fontsize=7.8, color=GREEN, fontweight="bold")
ax1.set_yticks(yp); ax1.set_yticklabels(w_lbls, fontsize=8); ax1.invert_yaxis()
ax1.set_xlabel("Wanddicke [mm]"); ax1.set_xlim(0, max(e_sel + [10]) * 1.25)
ax1.set_title("Rohrwanddicken-Nachweis P355NL1 (EN 13480-3)", fontsize=10.5, fontweight="bold")
ax1.grid(axis="x", alpha=0.35); ax1.legend(loc="lower right", fontsize=7.6, facecolor=BG, edgecolor=GRID)

# Velocities per case (HD DN200 vs MD DN250/200)
A_hd = np.pi * (0.2031 / 2) ** 2
A_md = np.pi * (0.2588 / 2) ** 2
v_hd = [oc[k]["V_dot_1_m3_s"] / A_hd for k in case_keys]
v_md = [oc[k]["V_dot_2_m3_s"] / A_md for k in case_keys]
ax2.bar(x - 0.18, v_hd, 0.34, label="HD-Leitung DN 200 [m/s]", color=BLUE)
ax2.bar(x + 0.18, v_md, 0.34, label="MD-Leitung DN 250 [m/s]", color="#2dd4bf")
ax2.axhline(20.0, color=RED, ls="--", lw=1.2, label="DVGW G 491 Richtwert (20 m/s)")
for i, (vh, vm) in enumerate(zip(v_hd, v_md)):
    ax2.text(i - 0.18, vh + 0.4, f"{vh:.1f}", ha="center", fontsize=8, fontweight="bold", color=BLUE)
    ax2.text(i + 0.18, vm + 0.4, f"{vm:.1f}", ha="center", fontsize=8, fontweight="bold", color="#2dd4bf")
ax2.set_xticks(x); ax2.set_xticklabels(labels, fontsize=8.5); ax2.set_ylim(0, 23)
ax2.set_ylabel("Strömungsgeschwindigkeit [m/s]")
ax2.set_title("Gasgeschwindigkeiten über alle Betriebsfälle", fontsize=10.5, fontweight="bold")
ax2.grid(axis="y", alpha=0.35); ax2.legend(loc="upper right", fontsize=7.6, facecolor=BG, edgecolor=GRID)

plt.tight_layout(rect=[0, 0, 1, 0.93])
plt.savefig("10_web_sim/assets/chart_hydraulics_skid.png", dpi=180, facecolor=BG)
plt.close()
print("Charts and previews generated successfully.")
