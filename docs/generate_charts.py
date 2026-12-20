"""
Erzeugt hochaufloesende Engineering-Diagramme fuer die GitHub-Pages-Visualisierung
direkt aus den Python-Berechnungsergebnissen (01_auslegung/calc_results.json).
"""

import json
import os
import shutil

os.environ["MPLCONFIGDIR"] = os.path.join(os.environ.get("TEMP", "."), "mpl_cache")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

with open("01_auslegung/calc_results.json", "r", encoding="utf-8") as f:
    data = json.load(f)

os.makedirs("docs/assets", exist_ok=True)

# Farbpalette (Industrial Navy / Slate / Amber / Red / Blue)
BG = "#0f172a"
PANEL = "#1e293b"
GRID = "#334155"
TEXT = "#f1f5f9"
MUTED = "#94a3b8"
BLUE = "#38bdf8"
AMBER = "#f59e0b"
RED = "#ef4444"
GREEN = "#22c55e"
ORANGE = "#fb923c"

plt.rcParams.update({
    "figure.facecolor": BG,
    "axes.facecolor": PANEL,
    "axes.edgecolor": GRID,
    "axes.labelcolor": TEXT,
    "xtick.color": TEXT,
    "ytick.color": TEXT,
    "text.color": TEXT,
    "grid.color": GRID,
    "font.family": "DejaVu Sans",
})

cases = data["operating_cases"]
labels = [
    "Fall A\n(Winter / Max. Q)",
    "Fall B\n(Sommer / Max. v)",
    "Fall C\n(Teillast)",
    "Fall N\n(Nominal)"
]
x = np.arange(len(cases))

# ---------------------------------------------------------------------------
# CHART 1: Joule-Thomson-Temperaturen & Vorwaermleistung
# ---------------------------------------------------------------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.4), dpi=180)
fig.suptitle("Verfahrenstechnische Auslegung – Thermodynamik & Joule-Thomson-Kompensation (Peng-Robinson EOS)",
             fontsize=13, fontweight="bold", color=TEXT, y=0.98)

t1 = [c["T1_C"] for c in cases]
t_unh = [c["T2_unheated_C"] for c in cases]
t_pre = [c["T_pre_C"] for c in cases]
t2_act = [c["T2_actual_C"] for c in cases]

w = 0.2
b1 = ax1.bar(x - 1.5*w, t1, w, label="Eingang T1 [°C]", color=BLUE)
b2 = ax1.bar(x - 0.5*w, t_unh, w, label="Ausgang T2 OHNE Vorwärmung [°C]", color=RED)
b3 = ax1.bar(x + 0.5*w, t_pre, w, label="Nach Vorwärmer T_pre [°C]", color=ORANGE)
b4 = ax1.bar(x + 1.5*w, t2_act, w, label="Ausgang T2 MIT Vorwärmung [°C]", color=GREEN)

ax1.axhline(0.0, color="#f87171", linestyle="--", linewidth=1.2, alpha=0.85)
ax1.text(3.45, -1.6, "Frostgrenze 0 °C", color="#fca5a5", fontsize=8, ha="right")
ax1.axhline(5.0, color="#4ade80", linestyle=":", linewidth=1.3, alpha=0.9)
ax1.text(3.45, 5.7, "Ziel T2 ≥ 5 °C", color="#86efac", fontsize=8, ha="right")

for bars in (b2, b3):
    for bar in bars:
        h = bar.get_height()
        va = "bottom" if h >= 0 else "top"
        dy = 0.7 if h >= 0 else -0.8
        ax1.text(bar.get_x() + bar.get_width()/2, h + dy, f"{h:.1f}°",
                 ha="center", va=va, fontsize=7.8, fontweight="bold", color=TEXT)

ax1.set_xticks(x)
ax1.set_xticklabels(labels, fontsize=8.5)
ax1.set_ylabel("Gastemperatur [°C]")
ax1.set_ylim(-24, 28)
ax1.set_title("Joule-Thomson-Abkühlung vs. geregelte Vorwärmung", fontsize=10.5, fontweight="bold", pad=10)
ax1.grid(axis="y", alpha=0.4)
ax1.legend(loc="lower right", fontsize=7.8, facecolor=BG, edgecolor=GRID)

# Panel 2: Waermebedarf & Regler-KG
q_net = [c["Q_net_kW"] for c in cases]
kg_req = [c["KG_req_Nm3_h_bar"] for c in cases]

bars_q = ax2.bar(x - 0.18, q_net, 0.34, label="Netto-Heizleistung Q_net [kW]", color=AMBER)
ax2.axhline(1000.0, color=ORANGE, linestyle="--", linewidth=1.3, label="Auslegung Vorwärmer (1.000 kW)")
ax2.set_ylabel("Vorwärmleistung [kW]", color=AMBER)
ax2.set_ylim(0, 1180)
ax2.set_xticks(x)
ax2.set_xticklabels(labels, fontsize=8.5)
ax2.grid(axis="y", alpha=0.4)
ax2.set_title("Heizleistungsbedarf & Regler-Kennwert K_G", fontsize=10.5, fontweight="bold", pad=10)

for bar in bars_q:
    h = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width()/2, h + 22, f"{h:.0f} kW",
             ha="center", va="bottom", fontsize=8, fontweight="bold", color=AMBER)

ax2_r = ax2.twinx()
bars_kg = ax2_r.bar(x + 0.18, kg_req, 0.34, label="Erf. Regler K_G [Nm³/(h·bar)]", color=BLUE, alpha=0.88)
ax2_r.set_ylabel("Regler-Kennwert K_G [Nm³/(h·bar)]", color=BLUE)
ax2_r.set_ylim(0, 5600)
ax2_r.spines["right"].set_color(BLUE)
ax2_r.tick_params(axis="y", colors=BLUE)
for bar in bars_kg:
    h = bar.get_height()
    ax2_r.text(bar.get_x() + bar.get_width()/2, h + 110, f"{h:.0f}",
               ha="center", va="bottom", fontsize=8, fontweight="bold", color=BLUE)

lines1, lbls1 = ax2.get_legend_handles_labels()
lines2, lbls2 = ax2_r.get_legend_handles_labels()
ax2.legend(lines1 + lines2, lbls1 + lbls2, loc="upper right", fontsize=7.8, facecolor=BG, edgecolor=GRID)

plt.tight_layout(rect=[0, 0, 1, 0.93])
plt.savefig("docs/assets/chart_thermodynamics.png", dpi=180, facecolor=BG)
plt.close()

# ---------------------------------------------------------------------------
# CHART 2: Druckverlustbilanz (Fall B) & Anlagenmassen
# ---------------------------------------------------------------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.0), dpi=180)
fig.suptitle("Hydraulik & Mengengerüst – Druckverlustbilanz (Fall B) & Trockenmassen",
             fontsize=13, fontweight="bold", color=TEXT, y=0.98)

dp = data["pressure_drop_fall_B"]["summary_bar"]
dp_cats = ["HD-Rohr &\nArmaturen", "Patronenfilter\n(sauber / Alarm)", "Gasvorwärmer\n(Gasseite)", "SAV HON 711\n(axial)", "MD-Rohr &\nArmaturen"]
dp_clean = [dp["HD_Rohrleitung_und_Armaturen"], dp["Patronenfilter_sauber"], dp["Gasvorwaermer_Gasseite"], dp["SAV_RMG_711_axial"], dp["MD_Rohrleitung_und_Armaturen"]]
dp_dirty = [dp["HD_Rohrleitung_und_Armaturen"], dp["Patronenfilter_verschmutzt_Alarm"], dp["Gasvorwaermer_Gasseite"], dp["SAV_RMG_711_axial"], dp["MD_Rohrleitung_und_Armaturen"]]

y_pos = np.arange(len(dp_cats))
ax1.barh(y_pos - 0.18, dp_clean, 0.34, label="Betrieb sauber (Σ vor Regler = 0,59 bar)", color=BLUE)
ax1.barh(y_pos + 0.18, dp_dirty, 0.34, label="Filter verschmutzt / Alarm (Σ = 1,04 bar)", color=ORANGE)
for i, (vc, vd) in enumerate(zip(dp_clean, dp_dirty)):
    ax1.text(vc + 0.012, i - 0.18, f"{vc:.3f} bar", va="center", fontsize=8, color=BLUE, fontweight="bold")
    if abs(vd - vc) > 1e-4:
        ax1.text(vd + 0.012, i + 0.18, f"{vd:.3f} bar", va="center", fontsize=8, color=ORANGE, fontweight="bold")

ax1.set_yticks(y_pos)
ax1.set_yticklabels(dp_cats, fontsize=8.8)
ax1.invert_yaxis()
ax1.set_xlabel("Druckverlust Δp [bar] bei 15 kg/s (Fall B, v_HD = 13,75 m/s)")
ax1.set_xlim(0, 0.65)
ax1.set_title("Druckverlustanteile je Funktionsgruppe (Darcy-Weisbach)", fontsize=10.5, fontweight="bold", pad=10)
ax1.grid(axis="x", alpha=0.4)
ax1.legend(loc="lower right", fontsize=8, facecolor=BG, edgecolor=GRID)

# Panel 2: Massenverteilung nach Kategorie (aus Excel / GridCraft = 10.957 kg)
m_cats = ["Gasvorwärmer\n(E-101A/B)", "Armaturen &\nSicherheit (18×)", "Rohrleitungen\n(P355NL1, 32 m)", "Patronenfilter\n(F-101A/B)", "Sammler, KKS &\nSchaltschrank", "Instrumentierung\n(12×)"]
m_vals = [5600, 2555, 978, 960, 840, 24]
m_cols = [AMBER, BLUE, GREEN, "#818cf8", "#94a3b8", "#f472b6"]

yp2 = np.arange(len(m_cats))
bars_m = ax2.barh(yp2, m_vals, 0.58, color=m_cols)
for i, v in enumerate(m_vals):
    pct = 100.0 * v / sum(m_vals)
    ax2.text(v + 90, i, f"{v:,d} kg ({pct:.1f} %)".replace(",", "."), va="center", fontsize=8.5, fontweight="bold", color=TEXT)
ax2.set_yticks(yp2)
ax2.set_yticklabels(m_cats, fontsize=8.8)
ax2.invert_yaxis()
ax2.set_xlabel("Trockenmasse [kg] – Gesamt ohne Fundament: 10.957 kg")
ax2.set_xlim(0, 7200)
ax2.set_title("Massenverteilung der Anlage nach Gewerk (2 × 100 %)", fontsize=10.5, fontweight="bold", pad=10)
ax2.grid(axis="x", alpha=0.4)

plt.tight_layout(rect=[0, 0, 1, 0.93])
plt.savefig("docs/assets/chart_masses_dp.png", dpi=180, facecolor=BG)
plt.close()

# Bestehende Visualisierungen nach docs/assets kopieren
copies = [
    ("09_marketing/gdra_marketing_iso.png", "docs/assets/marketing_iso.png"),
    ("09_marketing/cad_reference_iso.png", "docs/assets/cad_iso.png"),
    ("02_fliessbild/ri_fliessbild.png", "docs/assets/pid_iso10628.png"),
    ("05_zeichnungen_2d/draufsicht_preview.png", "docs/assets/ga_2d_plan.png"),
    ("06_isometrie/isometrie_preview.png", "docs/assets/pipe_isometric.png"),
]
for src, dst in copies:
    shutil.copy2(src, dst)
    print(f"Copied {src} -> {dst}")

print("Charts and web assets generated successfully.")
