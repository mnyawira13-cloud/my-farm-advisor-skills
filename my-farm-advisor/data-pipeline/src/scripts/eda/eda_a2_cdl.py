#!/usr/bin/env python3
"""
eda_a2_cdl.py - CDL / cropland data layer comparison (Assignment 2)

Compares crop dominance, diversity, and corn vs soybeans allocation
across growers. Creates three plots and a summary CSV.

Input:  farm_cdl_full_composition_path(g, f), farm_cdl_rotation_path(g, f)
Output: eda/assignment-2/output/cdl/
"""

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

_SCRIPTS_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_SCRIPTS_DIR))

from lib.paths import DATA_ROOT, farm_cdl_full_composition_path, farm_cdl_rotation_path

_EDA_OUTPUT = DATA_ROOT / "eda" / "assignment-2" / "output" / "cdl"

_DEFAULT_PAIRS = [
    ("il-grower", "il-grower-illinois"),
    ("ia-grower", "ia-grower-iowa"),
    ("ne-grower", "ne-grower-buffalo"),
]

GROWER_COLORS = {"il-grower": "#2196F3", "ia-grower": "#4CAF50", "ne-grower": "#FF9800"}
STATE_LABELS = {"il-grower": "IL (Iroquois)", "ia-grower": "IA (Kossuth)", "ne-grower": "NE (Buffalo)"}


def _parse_args():
    parser = argparse.ArgumentParser(
        description="EDA: compare CDL/cropland data across growers"
    )
    parser.add_argument(
        "--grower-slugs",
        default=",".join(p[0] for p in _DEFAULT_PAIRS),
        help="Comma-separated grower slugs",
    )
    parser.add_argument(
        "--farm-slugs",
        default=",".join(p[1] for p in _DEFAULT_PAIRS),
        help="Comma-separated farm slugs (order must match --grower-slugs)",
    )
    return parser.parse_args()


def _load_cdl(grower_slugs, farm_slugs):
    comp_frames = []
    rot_frames = []
    for g, f in zip(grower_slugs, farm_slugs):
        cpath = farm_cdl_full_composition_path(g, f)
        rpath = farm_cdl_rotation_path(g, f)
        if not cpath.exists():
            print(f"  WARNING: CDL composition not found for {g}/{f}, skipping")
            continue
        cdf = pd.read_csv(cpath)
        cdf["grower_slug"] = g
        cdf["farm_slug"] = f
        comp_frames.append(cdf)
        if rpath.exists():
            rdf = pd.read_csv(rpath)
            rdf["grower_slug"] = g
            rdf["farm_slug"] = f
            rot_frames.append(rdf)
    if not comp_frames:
        raise RuntimeError("No CDL data found")
    comp = pd.concat(comp_frames, ignore_index=True)
    rot = pd.concat(rot_frames, ignore_index=True) if rot_frames else None
    return comp, rot


def main():
    args = _parse_args()
    grower_list = [s.strip() for s in args.grower_slugs.split(",") if s.strip()]
    farm_list = [s.strip() for s in args.farm_slugs.split(",") if s.strip()]
    if len(grower_list) != len(farm_list):
        raise ValueError("--grower-slugs and --farm-slugs must have the same count")

    print("=" * 60)
    print("EDA A2: CDL / Cropland Data Layer Comparison")
    print("=" * 60)

    _EDA_OUTPUT.mkdir(parents=True, exist_ok=True)

    comp, rot = _load_cdl(grower_list, farm_list)
    comp["pct"] = comp["pct"].astype(float)
    print(f"\nLoaded CDL for {comp['field_id'].nunique()} fields across {len(grower_list)} growers")
    for g in grower_list:
        subset = comp[comp["grower_slug"] == g]
        print(f"  {g}: {subset['field_id'].nunique()} fields")

    # ===========================
    # Plot 1: Dominant crop per field (stacked horizontal)
    # ===========================
    pivot = comp.pivot_table(
        index=["grower_slug", "field_id"], columns="crop_name", values="pct", fill_value=0
    )
    pivot.index.name = None
    dominant_pct = pivot.max(axis=1)
    dominant_sorted = dominant_pct.sort_values(ascending=True)
    pivot = pivot.loc[dominant_sorted.index]

    fig, ax = plt.subplots(figsize=(11, 8))
    pivot.plot(
        kind="barh", stacked=True, ax=ax, colormap="Set2", edgecolor="white", width=0.85
    )
    ax.set_xlabel("Percent of Field (%)")
    ax.set_ylabel("Field")
    ax.set_title("Crop Composition per Field (5-Year Avg)", fontsize=13, fontweight="bold")
    ax.legend(loc="lower right", fontsize=7)
    ax.grid(True, alpha=0.3, axis="x")
    yticklabels = []
    for idx in pivot.index:
        g, fid = idx
        yticklabels.append(f"{fid[:18]}... ({STATE_LABELS.get(g, g)})")
    ax.set_yticklabels(yticklabels, fontsize=7)
    plt.tight_layout()
    path = _EDA_OUTPUT / "crop_dominance_by_field.png"
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  Saved: {path}")

    # ===========================
    # Plot 2: Crop diversity by grower
    # ===========================
    if rot is not None:
        fig, ax = plt.subplots(figsize=(8, 5))
        div = rot.groupby("grower_slug")["crop_diversity"].mean().reset_index()
        div["crop_diversity"] = div["crop_diversity"].astype(float)
        colors = [GROWER_COLORS.get(g, "#333") for g in grower_list if g in div["grower_slug"].values]
        labels = [STATE_LABELS.get(g, g) for g in grower_list if g in div["grower_slug"].values]
        ax.bar(labels, div["crop_diversity"].values, color=colors, edgecolor="black", width=0.5)
        ax.set_ylabel("Mean Crop Diversity Score")
        ax.set_title("Crop Diversity by Grower", fontsize=13, fontweight="bold")
        ax.grid(True, alpha=0.3, axis="y")
        ax.set_ylim(0, div["crop_diversity"].max() + 1)
        for i, v in enumerate(div["crop_diversity"].values):
            ax.text(i, v + 0.1, f"{v:.1f}", ha="center", fontweight="bold")
        plt.tight_layout()
        path = _EDA_OUTPUT / "crop_diversity_by_grower.png"
        plt.savefig(path, dpi=150, bbox_inches="tight")
        plt.close()
        print(f"  Saved: {path}")
    else:
        print("  SKIP: crop diversity (no rotation data)")

    # ===========================
    # Plot 3: Corn vs Soybeans by grower (5-year trend)
    # ===========================
    corn_soy = comp[comp["crop_name"].isin(["Corn", "Soybeans"])].copy()
    yearly = (
        corn_soy.groupby(["grower_slug", "year", "crop_name"])["pct"]
        .sum()
        .reset_index()
    )
    fig, axes = plt.subplots(1, len(grower_list), figsize=(5 * len(grower_list), 4), sharey=True)
    if len(grower_list) == 1:
        axes = [axes]
    for ax, g in zip(axes, grower_list):
        gdata = yearly[yearly["grower_slug"] == g]
        cp = gdata[gdata["crop_name"] == "Corn"]
        sp = gdata[gdata["crop_name"] == "Soybeans"]
        years = sorted(gdata["year"].unique())
        corn_vals = [cp[cp["year"] == y]["pct"].sum() for y in years]
        soy_vals = [sp[sp["year"] == y]["pct"].sum() for y in years]
        x = np.arange(len(years))
        w = 0.3
        ax.bar(x - w / 2, corn_vals, w, label="Corn", color="#F4A582", edgecolor="black")
        ax.bar(x + w / 2, soy_vals, w, label="Soybeans", color="#92C5DE", edgecolor="black")
        ax.set_title(STATE_LABELS.get(g, g), fontweight="bold")
        ax.set_xticks(x)
        ax.set_xticklabels([str(y) for y in years])
        ax.grid(True, alpha=0.3, axis="y")
        if g == grower_list[0]:
            ax.set_ylabel("Crop % of Field Area")
    axes[0].legend(fontsize=8)
    fig.suptitle("Corn vs Soybeans Allocation (2021–2025)", fontsize=13, fontweight="bold")
    plt.tight_layout()
    path = _EDA_OUTPUT / "corn_vs_soybeans_by_grower.png"
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  Saved: {path}")

    # ===========================
    # Summary CSV
    # ===========================
    if rot is not None:
        summary = rot[["field_id", "grower_slug", "farm_slug",
                       "rotation_sequence", "crop_diversity",
                       "corn_years", "soybean_years",
                       "predicted_next_crop", "rotation_confidence"]].copy()
    else:
        summary = comp.groupby(["grower_slug", "farm_slug", "field_id"]).first().reset_index()
    csv_path = _EDA_OUTPUT / "cdl_summary.csv"
    summary.to_csv(csv_path, index=False)
    print(f"  Saved: {csv_path}")

    print("\nCDL EDA complete\n")


if __name__ == "__main__":
    main()
