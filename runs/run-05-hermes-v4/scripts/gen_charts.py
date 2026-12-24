#!/usr/bin/env python3
"""
GDRA Rinchnach - Basic Engineering
Erzeugt 4 publikationsreife Engineering-Diagramme (300 DPI, deutsch beschriftet)
aus `01_auslegung/design_data.json` für Berechnungsbericht & Technische Spezifikation:
  1. chart_01_jt_preheat_curves.png  (Joule-Thomson-Abkühlung, Hydratgrenze & Vorwärmbedarf)
  2. chart_02_pressure_staging.png   (Druckstaffelung DVGW G 491 & W-SAV-Absicherung G 499)
  3. chart_03_regulator_noise.png    (Reflux 819 Stellbereich DN100 vs. DN150 & Schall IEC 60534-8-3)
  4. chart_04_weights_capex.png      (Modul-Gewichtsbilanz & CAPEX-Budgetstruktur AACE Class 4)
"""

import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "01_auslegung" / "design_data.json").read_text(encoding="utf-8"))
OUT = ROOT / "01_auslegung" / "charts"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.5,
    "axes.titlesize": 11,
    "axes.titleweight": "bold",
    "axes.labelsize": 9.5,
    "axes.grid": True,
    "grid.alpha": 0.3,
    "grid.linestyle": "--",
    "figure.dpi": 300,
})

NAVY = "#1B365D"
BLUE = "#0369A1"
AMBER = "#D97706"
RED = "#DC2626"
GREEN = "#15803D"
SLATE = "#475569"
TEAL = "#0F766E"


# ---------------------------------------------------------------------------
# Chart 1: Joule-Thomson-Abkühlung & Heizleistungsbedarf (2 Panels)
# ---------------------------------------------------------------------------
def make_chart_1():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.6))
    fig.suptitle("GDRA Rinchnach — Realgas-Thermodynamik: Joule-Thomson-Effekt & Gasvorwärmung",
                 fontsize=12.5, fontweight="bold", color=NAVY, y=0.98)

    cases = DATA["thermo"]["operating_cases"]
    labels = ["Fall A\n(60 bar, 0°C\n15 kg/s)", "Fall B\n(40 bar, 15°C\n15 kg/s)",
              "Fall C\n(60 bar, 15°C\n5 kg/s)", "Fall N\n(50 bar, 8°C\n10 kg/s)"]
    x = np.arange(len(cases))
    t_in = [c["state_inlet"]["T_C"] for c in cases]
    t_unh = [c["T2_unheated_C"] for c in cases]
    t_pre = [c["T_preheated_C"] for c in cases]
    t_out = [c["T2_actual_C"] for c in cases]
    q_net = [c["Q_net_kW"] for c in cases]

    w = 0.24
    ax1.bar(x - w, t_in, width=w, color=SLATE, label="Eintritt T1 [°C]")
    ax1.bar(x, t_unh, width=w, color=RED, alpha=0.85, label="Austritt T2 unbeheizt [°C]")
    ax1.bar(x + w, t_pre, width=w, color=AMBER, label="Vorwärmtemp. T_pre [°C]")
    ax1.axhline(5.0, color=GREEN, lw=1.8, ls="-", label="Mindest-Austritt T2 >= +5,0 °C")
    ax1.axhline(0.0, color="#111827", lw=0.9, ls=":")
    ax1.axhline(7.2, color=BLUE, lw=1.3, ls="--", label="Hydratgrenze (gesättigt @ 30 barü: 7,2 °C)")
    for i in range(len(cases)):
        ax1.text(x[i], t_unh[i] + (-1.6 if t_unh[i] < 0 else 0.7), f"{t_unh[i]:.1f}°C",
                 ha="center", va="top" if t_unh[i] < 0 else "bottom", fontsize=7.8, fontweight="bold", color=RED)
        ax1.text(x[i] + w, t_pre[i] + 0.7, f"{t_pre[i]:.1f}°C",
                 ha="center", va="bottom", fontsize=7.8, fontweight="bold", color="#92400E")
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, fontsize=8.3)
    ax1.set_ylabel("Gastemperatur [°C]")
    ax1.set_ylim(-22, 26)
    ax1.set_title("A) Temperaturprofil & JT-Abkühlung (CoolProp / PR)")
    ax1.legend(loc="lower right", fontsize=7.5, framealpha=0.92)

    bars = ax2.bar(x, q_net, width=0.52, color=[RED, SLATE, BLUE, TEAL], alpha=0.9, label="Netto-Heizleistung Q_net [kW]")
    ax2.axhline(771.3 * 1.15, color=AMBER, lw=1.8, ls="--", label="Erforderlich inkl. 15 % Reserve (887 kW)")
    ax2.axhline(900.0, color=NAVY, lw=2.2, ls="-", label="Gewählte Nennleistung E-101A/B (900 kW, +16,7 %)")
    for i, val in enumerate(q_net):
        ax2.text(x[i], val + 18, f"{val:.1f} kW", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#111827")
    ax2.set_xticks(x)
    ax2.set_xticklabels(labels, fontsize=8.3)
    ax2.set_ylabel("Wärmeleistung [kW]")
    ax2.set_ylim(0, 1040)
    ax2.set_title("B) Vorwärm-Leistungsbedarf je Lastfall vs. Auslegung")
    ax2.legend(loc="upper right", fontsize=7.8, framealpha=0.92)

    plt.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(OUT / "chart_01_jt_preheat_curves.png", dpi=300)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Chart 2: Druckstaffelung & Sicherheitskette (DVGW G 491 & G 499)
# ---------------------------------------------------------------------------
def make_chart_2():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.4), gridspec_kw={"width_ratios": [1.55, 1.0]})
    fig.suptitle("GDRA Rinchnach — Druckstaffelung & Sicherheitskette (DVGW G 491 / DIN EN 12186 & DVGW G 499)",
                 fontsize=12.0, fontweight="bold", color=NAVY, y=0.98)

    items = [
        ("p_ds,B (Standby-Regler PCV-101B)", 29.5, BLUE),
        ("p_ds,A (Betriebs-Regler PCV-101A)", 30.0, NAVY),
        ("p_ds,Mon (Monitor M-PCV-101A/B, AC 2,5)", 31.5, TEAL),
        ("p_so (Schleichgas-SBV PSV-101A/B)", 32.8, AMBER),
        ("p_dso (SAV Abschaltdruck SDV-101A/B, AG 2,5)", 34.0, RED),
        ("MOP_d (Max. Betriebsdruck Ausgang)", 35.0, "#7C2D12"),
        ("MIP_d (Max. zul. Störfalldruck 1,1·MOPd)", 38.5, "#64748B"),
        ("DP_d / PS_d (Auslegungsdruck G-CL300)", 40.0, "#334155"),
    ]
    y = np.arange(len(items))
    vals = [it[1] for it in items]
    cols = [it[2] for it in items]
    lbls = [it[0] for it in items]

    ax1.barh(y, vals, height=0.60, color=cols, alpha=0.92)
    for i, v in enumerate(vals):
        ax1.text(v + 0.25, i, f"{v:.1f} bar(ü)", va="center", ha="left", fontsize=8.5, fontweight="bold", color="#111827")
    ax1.set_yticks(y)
    ax1.set_yticklabels(lbls, fontsize=8.3)
    ax1.set_xlim(26, 43.2)
    ax1.set_xlabel("Überdruck Ausgangsseite [bar(ü)]")
    ax1.set_title("A) Gasseitige Druckstaffelung (Ausgang 30 barü)")
    ax1.invert_yaxis()

    # Rechtes Panel: Warmwasser- & Rohrbündelschutz (DVGW G 499)
    ww_items = [
        ("WW-Betriebsdruck\n(Heizkreis PN 16)", 3.0, BLUE),
        ("W-SAV Auslösung\n(HEAT SV 422, AG 10)", 6.0, RED),
        ("Prüfdruck Heizkreis\n(PN 16, EN 1092-1)", 16.0, SLATE),
        ("Gasdruckfester Mantel\nE-101 & W-SAV (Cl.600)", 70.0, NAVY),
    ]
    y2 = np.arange(len(ww_items))
    v2 = [it[1] for it in ww_items]
    c2 = [it[2] for it in ww_items]
    ax2.barh(y2, v2, height=0.55, color=c2, alpha=0.92)
    for i, v in enumerate(v2):
        ax2.text(v + 1.2, i, f"{v:.0f} bar(ü)", va="center", ha="left", fontsize=8.8, fontweight="bold", color="#111827")
    ax2.set_yticks(y2)
    ax2.set_yticklabels([it[0] for it in ww_items], fontsize=8.3)
    ax2.set_xlim(0, 84)
    ax2.set_xlabel("Überdruck Warmwasserseite [bar(ü)]")
    ax2.set_title("B) Rohrbündel- & W-SAV-Absicherung (G 499)")
    ax2.invert_yaxis()

    plt.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(OUT / "chart_02_pressure_staging.png", dpi=300)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Chart 3: Regler-Auslegung (Reflux 819 DN100 vs DN150) & Schall IEC 60534-8-3
# ---------------------------------------------------------------------------
def make_chart_3():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.6))
    fig.suptitle("GDRA Rinchnach — Gasdruckregler-Auslegung (EN 334) & Schallprognose (IEC 60534-8-3:2011)",
                 fontsize=12.0, fontweight="bold", color=NAVY, y=0.98)

    reg_cases = DATA["regulator_safety_noise"]["regulator_sizing"]["cases"]
    noi_cases = DATA["regulator_safety_noise"]["noise_IEC60534_8_3"]
    lbls = ["Fall A\n(Winter Voll)", "Fall B\n(Sommer Voll)", "Fall C\n(Teillast)", "Fall N\n(Nominal)"]
    x = np.arange(len(reg_cases))

    hub_100 = [c["candidates"]["DN100"]["est_stroke_pct"] for c in reg_cases]
    hub_150 = [c["candidates"]["DN150"]["est_stroke_pct"] for c in reg_cases]

    ax1.axhspan(15, 75, color=GREEN, alpha=0.12, label="Optimaler Regelbereich (15 – 75 % Hub)")
    w = 0.34
    ax1.bar(x - w / 2, hub_100, width=w, color=SLATE, alpha=0.85, label="Alternative DN 100 (Cg=5.774)")
    ax1.bar(x + w / 2, hub_150, width=w, color=BLUE, alpha=0.95, label="Gewählt: DN 150 (Cg=11.990, inkl. DB/819)")
    for i in range(len(x)):
        ax1.text(x[i] - w / 2, hub_100[i] + 1.5, f"{hub_100[i]:.1f}%", ha="center", va="bottom", fontsize=8.0, color=SLATE, fontweight="bold")
        ax1.text(x[i] + w / 2, hub_150[i] + 1.5, f"{hub_150[i]:.1f}%", ha="center", va="bottom", fontsize=8.0, color=NAVY, fontweight="bold")
    ax1.set_xticks(x)
    ax1.set_xticklabels(lbls, fontsize=8.5)
    ax1.set_ylabel("Geschätzter Ventilhub [%]")
    ax1.set_ylim(0, 96)
    ax1.set_title("A) Reflux 819 Ventilhub: DN 100 vs. DN 150 (gewählt)")
    ax1.legend(loc="upper right", fontsize=7.6, framealpha=0.92)

    bare = [n["LpAe_1m_bare_dBA"] for n in noi_cases]
    db819 = [n["LpAe_1m_with_DB819_dBA"] for n in noi_cases]
    insul = [n["LpAe_1m_with_DB819_and_insul_dBA"] for n in noi_cases]

    w2 = 0.25
    ax2.bar(x - w2, bare, width=w2, color=RED, alpha=0.85, label="Ohne Schalldämpfer (Bare)")
    ax2.bar(x, db819, width=w2, color=AMBER, alpha=0.90, label="Mit DB/819 (-15 dB)")
    ax2.bar(x + w2, insul, width=w2, color=GREEN, alpha=0.90, label="DB/819 + 50 mm Schallisol. (-30 dB)")
    ax2.axhline(85.0, color=RED, lw=1.8, ls="--", label="Arbeitsschutz-Grenzwert 85 dB(A) (1 m)")
    for i in range(len(x)):
        ax2.text(x[i] - w2, bare[i] + 1.0, f"{bare[i]:.0f}", ha="center", va="bottom", fontsize=7.8, color=RED, fontweight="bold")
        ax2.text(x[i] + w2, insul[i] + 1.0, f"{insul[i]:.1f}", ha="center", va="bottom", fontsize=7.8, color=GREEN, fontweight="bold")
    ax2.set_xticks(x)
    ax2.set_xticklabels(lbls, fontsize=8.5)
    ax2.set_ylabel("Schalldruckpegel LpA in 1 m [dB(A)]")
    ax2.set_ylim(55, 118)
    ax2.set_title("B) Aerodynamischer Schallpegel (IEC 60534-8-3:2011)")
    ax2.legend(loc="upper right", fontsize=7.5, framealpha=0.92)

    plt.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(OUT / "chart_03_regulator_noise.png", dpi=300)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Chart 4: Modul-Gewichtsbilanz & CAPEX-Budgetstruktur (AACE Class 4)
# ---------------------------------------------------------------------------
def make_chart_4():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.5))
    fig.suptitle("GDRA Rinchnach — Modul-Gewichtsbilanz (Transport/Betrieb/Hydrotest) & CAPEX-Struktur",
                 fontsize=12.0, fontweight="bold", color=NAVY, y=0.98)

    w = DATA["structural_and_loads"]["weights"]
    cats = ["Skid-Modul A\n(Betrieb)", "Skid-Modul B\n(Reserve)", "Feld / Lose\n(Ein/Ausg.)", "GESAMT-\nANLAGE"]
    dry = [w["module_A"]["mass_dry_transport_kg"] / 1000, w["module_B"]["mass_dry_transport_kg"] / 1000,
           w["field_and_loose_dry_kg"] / 1000, w["total_dry_kg"] / 1000]
    op = [w["module_A"]["mass_operating_kg"] / 1000, w["module_B"]["mass_operating_kg"] / 1000,
          (w["field_and_loose_dry_kg"] + 150) / 1000, w["total_operating_kg"] / 1000]
    hyd = [w["module_A"]["mass_hydrotest_kg"] / 1000, w["module_B"]["mass_hydrotest_kg"] / 1000,
           (w["field_and_loose_dry_kg"] + 600) / 1000, w["total_hydrotest_kg"] / 1000]

    x = np.arange(len(cats))
    bw = 0.25
    ax1.bar(x - bw, dry, width=bw, color=SLATE, label="Trocken / Transport [t]")
    ax1.bar(x, op, width=bw, color=BLUE, label="Betrieb [t]")
    ax1.bar(x + bw, hyd, width=bw, color=NAVY, label="Hydrotest [t]")
    for i in range(len(cats)):
        ax1.text(x[i] - bw, dry[i] + 0.35, f"{dry[i]:.1f}t", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color=SLATE)
        ax1.text(x[i] + bw, hyd[i] + 0.35, f"{hyd[i]:.1f}t", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color=NAVY)
    ax1.set_xticks(x)
    ax1.set_xticklabels(cats, fontsize=8.5)
    ax1.set_ylabel("Masse [Tonnen]")
    ax1.set_ylim(0, 25.5)
    ax1.set_title("A) Gewichtsbilanz (Standard-LKW Nutzlast je 24 t >> 8,1 t)")
    ax1.legend(loc="upper left", fontsize=8.0, framealpha=0.92)

    # Rechtes Panel: CAPEX-Richtpreis-Struktur (ohne Reserve = 818,5 kEUR; +10% Reserve = 900,4 kEUR)
    c_lbls = [
        "Gasvorwärmer E-101A/B (2x 900 kW)",
        "Regler + Monitor + SAV + DB/819 + SBV",
        "Rohrleitungen, Vorfertigung & ZfP",
        "Detail Eng., TÜV, FAT, Transport & IBN",
        "Absperrarmaturen (Böhmer Gas & WW)",
        "Skid-Stahlbau, Brücke & Dämmung",
        "EMSR-Instrumentierung & JB-101",
        "W-SAV (4x SV422) & TCV (2x 3241)",
        "Patronenfilter F-101A/B + KKS + Kamin",
    ]
    c_vals = [156.0, 124.0, 115.0, 105.0, 74.0, 68.0, 64.0, 56.0, 56.5]  # Summe 818,5 kEUR
    y2 = np.arange(len(c_lbls))
    ax2.barh(y2, c_vals, height=0.62, color=TEAL, alpha=0.9)
    for i, v in enumerate(c_vals):
        ax2.text(v + 2.0, i, f"{v:.1f} k€ ({v/8.185:.1f}%)", va="center", ha="left", fontsize=7.8, fontweight="bold", color="#111827")
    ax2.set_yticks(y2)
    ax2.set_yticklabels(c_lbls, fontsize=8.0)
    ax2.set_xlim(0, 212)
    ax2.set_xlabel("Richtpreis netto [kEUR] (AACE Class 4, ±25 %)")
    ax2.set_title("B) CAPEX-Indikation: 818,5 k€ netto (+10% Res. = 900,4 k€)")
    ax2.invert_yaxis()

    plt.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(OUT / "chart_04_weights_capex.png", dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    make_chart_1()
    make_chart_2()
    make_chart_3()
    make_chart_4()
    print(f"Alle 4 Engineering-Diagramme (300 DPI) erstellt in: {OUT}")
