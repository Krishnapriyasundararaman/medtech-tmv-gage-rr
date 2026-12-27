#!/usr/bin/env python3
"""
Two-Way Crossed ANOVA Gage R&R + Process Capability (Cp / Cpk) + Diagnostic Plots
Matches Minitab's Stat > Quality Tools > Gage Study > Gage R&R Study (Crossed)
using 6 * sigma for Study Variation (99.73% spread) and AIAG MSA 4th Ed. formulas.
"""

import math
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


# Consistent MedTech visual palette
NAVY = "#0F2A47"
TEAL = "#0E7490"
AMBER = "#D97706"
CRIMSON = "#B91C1C"
SLATE = "#475569"
LIGHT_BG = "#F8FAFC"
GRID = "#E2E8F0"


def compute_crossed_gage_rr(csv_path: str, part_col="Part_ID", op_col="Operator", val_col="Activation_Force_N"):
    df = pd.read_csv(csv_path)
    lsl = float(df["LSL_N"].iloc[0])
    usl = float(df["USL_N"].iloc[0])
    tol = usl - lsl

    parts = sorted(df[part_col].unique())
    ops = sorted(df[op_col].unique())
    p = len(parts)
    o = len(ops)
    n_total = len(df)
    r = n_total // (p * o)
    assert p * o * r == n_total, "Dataset must be balanced (p * o * r == total rows)."

    grand_mean = df[val_col].mean()
    part_means = df.groupby(part_col)[val_col].mean()
    op_means = df.groupby(op_col)[val_col].mean()
    cell_means = df.groupby([part_col, op_col])[val_col].mean()

    ss_part = o * r * ((part_means - grand_mean) ** 2).sum()
    ss_op = p * r * ((op_means - grand_mean) ** 2).sum()

    ss_int = 0.0
    for part in parts:
        for op in ops:
            ss_int += r * (cell_means.loc[(part, op)] - part_means.loc[part] - op_means.loc[op] + grand_mean) ** 2

    df_merged = df.merge(cell_means.rename("cell_mean"), on=[part_col, op_col])
    ss_rep = ((df_merged[val_col] - df_merged["cell_mean"]) ** 2).sum()

    df_part = p - 1
    df_op = o - 1
    df_int = (p - 1) * (o - 1)
    df_rep = p * o * (r - 1)

    ms_part = ss_part / df_part
    ms_op = ss_op / df_op
    ms_int = ss_int / df_int
    ms_rep = ss_rep / df_rep

    # Interaction F-test
    f_int = ms_int / ms_rep if ms_rep > 0 else 0.0
    p_int = float(1.0 - stats.f.cdf(f_int, df_int, df_rep))

    # Variance components (clamped at 0 per Minitab / AIAG MSA)
    var_rep = max(0.0, ms_rep)
    var_int = max(0.0, (ms_int - ms_rep) / r)
    var_op = max(0.0, (ms_op - ms_int) / (p * r))
    var_reprod = var_op + var_int
    var_grr = var_rep + var_reprod
    var_part = max(0.0, (ms_part - ms_int) / (o * r))
    var_total = var_grr + var_part

    def metrics(var_comp):
        sd = math.sqrt(var_comp)
        sv = 6.0 * sd
        pct_contrib = 100.0 * var_comp / var_total if var_total > 0 else 0.0
        pct_sv = 100.0 * sd / math.sqrt(var_total) if var_total > 0 else 0.0
        pct_tol = 100.0 * sv / tol if tol > 0 else 0.0
        return {
            "VarComp": var_comp,
            "PctContrib": pct_contrib,
            "StdDev": sd,
            "StudyVar": sv,
            "PctStudyVar": pct_sv,
            "PctTol": pct_tol,
        }

    table = {
        "Total Gage R&R": metrics(var_grr),
        "Repeatability": metrics(var_rep),
        "Reproducibility": metrics(var_reprod),
        "Operator": metrics(var_op),
        "Operator*Part": metrics(var_int),
        "Part-to-Part": metrics(var_part),
        "Total Variation": metrics(var_total),
    }

    ndc = max(1, int(math.floor(1.41 * (math.sqrt(var_part) / math.sqrt(var_grr))))) if var_grr > 0 else 0
    overall_mean = float(df[val_col].mean())
    overall_sd = float(df[val_col].std(ddof=1))
    cp = (usl - lsl) / (6.0 * overall_sd)
    cpk = min((usl - overall_mean) / (3.0 * overall_sd), (overall_mean - lsl) / (3.0 * overall_sd))
    sw_stat, sw_p = stats.shapiro(df[val_col])

    grr_sv = table["Total Gage R&R"]["PctStudyVar"]
    grr_tol = table["Total Gage R&R"]["PctTol"]
    verdict = "PASS (<10%)" if grr_sv < 10.0 and grr_tol < 10.0 and ndc >= 5 else (
        "MARGINAL (10–30%)" if grr_sv <= 30.0 and ndc >= 5 else "FAIL (>30% or ndc < 5)"
    )

    return {
        "df": df, "parts": parts, "ops": ops, "p": p, "o": o, "r": r,
        "lsl": lsl, "usl": usl, "tol": tol, "table": table,
        "ndc": ndc, "mean": overall_mean, "sd": overall_sd,
        "cp": cp, "cpk": cpk, "p_int": p_int,
        "sw_stat": float(sw_stat), "sw_p": float(sw_p), "verdict": verdict,
    }


def plot_gage_rr_six_panel(res: dict, out_path: Path, part_col="Part_ID", op_col="Operator", val_col="Activation_Force_N"):
    df = res["df"]
    parts = res["parts"]
    ops = res["ops"]
    table = res["table"]
    p, o, r = res["p"], res["o"], res["r"]

    # Subgroup stats (Part x Operator)
    sub = df.groupby([op_col, part_col])[val_col].agg(
        mean="mean",
        rng=lambda s: s.max() - s.min()
    ).reset_index()

    r_bar = sub["rng"].mean()
    x_dbar = sub["mean"].mean()
    # AIAG control chart constants for subgroup size r = 3
    d4 = 2.574 if r == 3 else 2.282
    a2 = 1.023 if r == 3 else 0.729
    ucl_r = d4 * r_bar
    ucl_x = x_dbar + a2 * r_bar
    lcl_x = x_dbar - a2 * r_bar

    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "axes.edgecolor": "#CBD5E1",
        "axes.linewidth": 0.9,
        "axes.facecolor": "white",
    })

    fig, axes = plt.subplots(3, 2, figsize=(15, 11.5), dpi=200)
    fig.patch.set_facecolor("white")
    fig.suptitle(
        "Auto-Injector Activation Force — Crossed ANOVA Gage R&R Diagnostic Panel",
        fontsize=15, fontweight="bold", color=NAVY, y=0.975
    )
    fig.text(
        0.5, 0.948,
        f"10 Parts × 3 Operators × 3 Trials (n = 90)  |  Spec: {res['lsl']:.1f}–{res['usl']:.1f} N  |  "
        f"Total GRR = {table['Total Gage R&R']['PctStudyVar']:.2f}% StudyVar ({table['Total Gage R&R']['PctTol']:.2f}% Tol)  |  "
        f"ndc = {res['ndc']}  |  {res['verdict']}",
        ha="center", fontsize=10, color=SLATE
    )

    # 1. Components of Variation
    ax = axes[0, 0]
    cats = ["Gage R&R", "Repeat.", "Reprod.", "Part-to-Part"]
    keys = ["Total Gage R&R", "Repeatability", "Reproducibility", "Part-to-Part"]
    x = np.arange(len(cats))
    w = 0.25
    ax.bar(x - w, [table[k]["PctContrib"] for k in keys], width=w, label="% Contribution", color=NAVY)
    ax.bar(x,     [table[k]["PctStudyVar"] for k in keys], width=w, label="% Study Var", color=TEAL)
    ax.bar(x + w, [table[k]["PctTol"] for k in keys], width=w, label="% Tolerance", color=AMBER)
    ax.axhline(10, color="#15803D", linestyle="--", linewidth=1.0, alpha=0.8, label="10% Pass Limit")
    ax.axhline(30, color=CRIMSON, linestyle=":", linewidth=1.0, alpha=0.8, label="30% Max Limit")
    ax.set_xticks(x)
    ax.set_xticklabels(cats, fontsize=9)
    ax.set_ylabel("Percent (%)", fontsize=9.5, color=NAVY)
    ax.set_ylim(0, 112)
    ax.set_title("Components of Variation", fontsize=11, fontweight="bold", color=NAVY, pad=8)
    ax.grid(axis="y", color=GRID, linewidth=0.7)
    ax.set_axisbelow(True)
    ax.legend(fontsize=7.8, ncol=2, loc="upper left", frameon=True, facecolor="white", edgecolor=GRID)

    # 2. Activation Force by Part
    ax = axes[0, 1]
    p_idx = np.arange(p)
    for i, part in enumerate(parts):
        vals = df.loc[df[part_col] == part, val_col].values
        ax.scatter(np.full(len(vals), i), vals, color=TEAL, alpha=0.45, s=22, zorder=2)
    p_means = [df.loc[df[part_col] == part, val_col].mean() for part in parts]
    ax.plot(p_idx, p_means, color=NAVY, marker="o", markersize=5.5, linewidth=1.8, label="Part Mean", zorder=3)
    ax.set_xticks(p_idx)
    ax.set_xticklabels(parts, fontsize=8.5, rotation=30)
    ax.set_ylabel("Activation Force (N)", fontsize=9.5, color=NAVY)
    ax.set_title("Activation Force by Part", fontsize=11, fontweight="bold", color=NAVY, pad=8)
    ax.grid(axis="y", color=GRID, linewidth=0.7)
    ax.legend(fontsize=8.5, loc="upper left", frameon=True, facecolor="white", edgecolor=GRID)

    # 3. R Chart by Operator
    ax = axes[1, 0]
    pos = 0
    op_centers = []
    for op in ops:
        s_op = sub[sub[op_col] == op].set_index(part_col).loc[parts]
        xs = np.arange(pos, pos + p)
        ax.plot(xs, s_op["rng"].values, marker="o", markersize=4.5, linewidth=1.4, color=TEAL)
        op_centers.append((pos + pos + p - 1) / 2.0)
        if pos > 0:
            ax.axvline(pos - 0.5, color="#CBD5E1", linestyle="-", linewidth=1.0)
        pos += p
    ax.axhline(r_bar, color="#15803D", linewidth=1.3, label=f"R-bar = {r_bar:.3f} N")
    ax.axhline(ucl_r, color=CRIMSON, linestyle="--", linewidth=1.2, label=f"UCL = {ucl_r:.3f} N")
    ax.set_xticks(op_centers)
    ax.set_xticklabels(ops, fontsize=9.5, fontweight="bold")
    ax.set_ylabel("Sample Range (N)", fontsize=9.5, color=NAVY)
    ax.set_ylim(0, max(ucl_r * 1.25, sub["rng"].max() * 1.25))
    ax.set_title("R Chart by Operator (Repeatability Control)", fontsize=11, fontweight="bold", color=NAVY, pad=8)
    ax.grid(axis="y", color=GRID, linewidth=0.7)
    ax.legend(fontsize=8.5, loc="upper right", frameon=True, facecolor="white", edgecolor=GRID)

    # 4. Activation Force by Operator
    ax = axes[1, 1]
    op_data = [df.loc[df[op_col] == op, val_col].values for op in ops]
    bp = ax.boxplot(
        op_data, positions=np.arange(o), widths=0.45, patch_artist=True,
        boxprops=dict(facecolor="#E0F2FE", edgecolor=NAVY, linewidth=1.2),
        medianprops=dict(color=AMBER, linewidth=1.8),
        whiskerprops=dict(color=NAVY, linewidth=1.1),
        capprops=dict(color=NAVY, linewidth=1.1),
    )
    op_means = [np.mean(d) for d in op_data]
    ax.plot(np.arange(o), op_means, color=NAVY, marker="D", markersize=6, linewidth=1.6, label="Operator Mean")
    ax.set_xticks(np.arange(o))
    ax.set_xticklabels(ops, fontsize=9.5, fontweight="bold")
    ax.set_ylabel("Activation Force (N)", fontsize=9.5, color=NAVY)
    ax.set_title("Activation Force by Operator (Reproducibility)", fontsize=11, fontweight="bold", color=NAVY, pad=8)
    ax.grid(axis="y", color=GRID, linewidth=0.7)
    ax.legend(fontsize=8.5, loc="upper left", frameon=True, facecolor="white", edgecolor=GRID)

    # 5. Xbar Chart by Operator
    ax = axes[2, 0]
    pos = 0
    for op in ops:
        s_op = sub[sub[op_col] == op].set_index(part_col).loc[parts]
        xs = np.arange(pos, pos + p)
        ax.plot(xs, s_op["mean"].values, marker="o", markersize=4.5, linewidth=1.4, color=NAVY)
        if pos > 0:
            ax.axvline(pos - 0.5, color="#CBD5E1", linestyle="-", linewidth=1.0)
        pos += p
    ax.axhline(x_dbar, color="#15803D", linewidth=1.3, label=f"Xbar-bar = {x_dbar:.2f} N")
    ax.axhline(ucl_x, color=CRIMSON, linestyle="--", linewidth=1.2, label=f"UCL/LCL = {ucl_x:.2f} / {lcl_x:.2f} N")
    ax.axhline(lcl_x, color=CRIMSON, linestyle="--", linewidth=1.2)
    ax.set_xticks(op_centers)
    ax.set_xticklabels(ops, fontsize=9.5, fontweight="bold")
    ax.set_ylabel("Subgroup Mean (N)", fontsize=9.5, color=NAVY)
    ax.set_title("Xbar Chart by Operator (Part-to-Part Discrimination)", fontsize=11, fontweight="bold", color=NAVY, pad=8)
    ax.grid(axis="y", color=GRID, linewidth=0.7)
    ax.legend(fontsize=8.3, loc="lower right", frameon=True, facecolor="white", edgecolor=GRID)

    # 6. Operator * Part Interaction
    ax = axes[2, 1]
    colors = [NAVY, TEAL, AMBER]
    markers = ["o", "s", "^"]
    for op, c, m in zip(ops, colors, markers):
        s_op = sub[sub[op_col] == op].set_index(part_col).loc[parts]
        ax.plot(p_idx, s_op["mean"].values, marker=m, markersize=5, linewidth=1.6, color=c, label=op)
    ax.set_xticks(p_idx)
    ax.set_xticklabels(parts, fontsize=8.5, rotation=30)
    ax.set_ylabel("Mean Activation Force (N)", fontsize=9.5, color=NAVY)
    ax.set_title(f"Operator × Part Interaction (p = {res['p_int']:.3f})", fontsize=11, fontweight="bold", color=NAVY, pad=8)
    ax.grid(axis="y", color=GRID, linewidth=0.7)
    ax.legend(fontsize=8.5, loc="upper left", frameon=True, facecolor="white", edgecolor=GRID)

    plt.tight_layout(rect=[0.01, 0.01, 0.99, 0.935])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=200)
    plt.close(fig)


def plot_capability_and_normality(res: dict, out_path: Path, val_col="Activation_Force_N"):
    vals = res["df"][val_col].values
    lsl, usl = res["lsl"], res["usl"]
    target = (lsl + usl) / 2.0
    mean, sd = res["mean"], res["sd"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.6), dpi=200)
    fig.patch.set_facecolor("white")
    fig.suptitle(
        "Auto-Injector Activation Force — Process Capability (Cp / Cpk) & Normality Check",
        fontsize=14, fontweight="bold", color=NAVY, y=0.97
    )

    # Left: Histogram + Normal curve + Spec limits
    ax1.hist(vals, bins=12, density=True, color="#BAE6FD", edgecolor=NAVY, alpha=0.85, label="Observed Runs (n = 90)")
    xs = np.linspace(lsl - 0.8, usl + 0.8, 300)
    ax1.plot(xs, stats.norm.pdf(xs, mean, sd), color=NAVY, linewidth=2.2, label="Normal Fit")
    ax1.axvline(lsl, color=CRIMSON, linestyle="--", linewidth=1.6, label=f"LSL / USL ({lsl:.0f}–{usl:.0f} N)")
    ax1.axvline(usl, color=CRIMSON, linestyle="--", linewidth=1.6)
    ax1.axvline(target, color="#15803D", linestyle=":", linewidth=1.5, label=f"Nominal ({target:.0f} N)")
    ax1.set_xlim(lsl - 0.8, usl + 0.8)
    ax1.set_xlabel("Activation Force (N)", fontsize=10, color=NAVY)
    ax1.set_ylabel("Density", fontsize=10, color=NAVY)
    ax1.set_title("Distribution vs. Specification Limits", fontsize=11, fontweight="bold", color=NAVY, pad=8)
    ax1.grid(axis="y", color=GRID, linewidth=0.7)
    ax1.legend(fontsize=8.5, loc="upper left", frameon=True, facecolor="white", edgecolor=GRID)

    kpi_text = (
        f"Mean:  {mean:.2f} N\n"
        f"SD:    {sd:.3f} N\n"
        f"Cp:    {res['cp']:.2f}\n"
        f"Cpk:   {res['cpk']:.2f}\n"
        f"ndc:   {res['ndc']}"
    )
    ax1.text(
        0.97, 0.95, kpi_text, transform=ax1.transAxes,
        ha="right", va="top", fontsize=9, family="monospace", color=NAVY,
        bbox=dict(boxstyle="round,pad=0.5", facecolor=LIGHT_BG, edgecolor="#CBD5E1")
    )

    # Right: Normal Probability (Q-Q) Plot
    osm, osr = stats.probplot(vals, dist="norm", fit=False)
    slope, intercept = np.polyfit(osm, osr, 1)
    ax2.scatter(osm, osr, color=TEAL, edgecolor=NAVY, alpha=0.8, s=28, label="Measured Values")
    ax2.plot(osm, slope * osm + intercept, color=AMBER, linewidth=2.0, label="Normal Reference Line")
    ax2.set_xlabel("Theoretical Normal Quantiles", fontsize=10, color=NAVY)
    ax2.set_ylabel("Ordered Activation Force (N)", fontsize=10, color=NAVY)
    ax2.set_title("Normal Probability (Q-Q) Plot", fontsize=11, fontweight="bold", color=NAVY, pad=8)
    ax2.grid(color=GRID, linewidth=0.7)
    ax2.legend(fontsize=8.5, loc="upper left", frameon=True, facecolor="white", edgecolor=GRID)
    ax2.text(
        0.97, 0.06,
        f"Shapiro-Wilk W = {res['sw_stat']:.4f}\np-value = {res['sw_p']:.3f} (Normal: p > 0.05)",
        transform=ax2.transAxes, ha="right", va="bottom", fontsize=8.8, color=NAVY,
        bbox=dict(boxstyle="round,pad=0.45", facecolor=LIGHT_BG, edgecolor="#CBD5E1")
    )

    plt.tight_layout(rect=[0.01, 0.01, 0.99, 0.91])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=200)
    plt.close(fig)


def print_summary(res: dict, csv_name: str):
    table = res["table"]
    print(f"=== TMV Crossed ANOVA Gage R&R Summary ({csv_name}) ===")
    print(f"Design: {res['p']} parts x {res['o']} operators x {res['r']} trials = {len(res['df'])} runs | "
          f"Spec: {res['lsl']:.1f}–{res['usl']:.1f} N (Tol = {res['tol']:.1f} N)\n")
    header = f"{'Source':22s} {'VarComp':>9s} {'%Contrib':>9s} {'StdDev':>8s} {'StudyVar':>9s} {'%StudyVar':>10s} {'%Tol':>8s}"
    print(header)
    print("-" * len(header))
    for display, key in [
        ("Total Gage R&R", "Total Gage R&R"),
        ("  Repeatability", "Repeatability"),
        ("  Reproducibility", "Reproducibility"),
        ("    Operator", "Operator"),
        ("    Operator*Part", "Operator*Part"),
        ("Part-to-Part", "Part-to-Part"),
        ("Total Variation", "Total Variation"),
    ]:
        m = table[key]
        print(f"{display:22s} {m['VarComp']:9.5f} {m['PctContrib']:8.2f}% {m['StdDev']:8.4f} "
              f"{m['StudyVar']:9.4f} {m['PctStudyVar']:9.2f}% {m['PctTol']:7.2f}%")

    print(f"\nNumber of Distinct Categories (ndc): {res['ndc']}  (Target >= 5)")
    print(f"Operator x Part Interaction p-value: {res['p_int']:.4f}")
    print(f"Shapiro-Wilk Normality: W = {res['sw_stat']:.4f}, p = {res['sw_p']:.4f}")
    print(f"Process Mean = {res['mean']:.3f} N | Overall SD = {res['sd']:.3f} N | Cp = {res['cp']:.2f} | Cpk = {res['cpk']:.2f}")
    print(f"MSA Disposition: {res['verdict']}")


if __name__ == "__main__":
    base_dir = Path(__file__).parent
    csv_file = base_dir / "auto_injector_tmv_gage_rr.csv"
    results_dir = base_dir / "results"

    results = compute_crossed_gage_rr(str(csv_file))
    print_summary(results, csv_file.name)

    plot_gage_rr_six_panel(results, results_dir / "01_gage_rr_six_panel.png")
    plot_capability_and_normality(results, results_dir / "02_process_capability_cpk.png")
    print(f"\nSaved diagnostic plots to: {results_dir}")
