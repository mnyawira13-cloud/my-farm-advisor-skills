#!/usr/bin/env python3
"""
eda_a2_boundaries.py - Field boundary comparison (Assignment 2)

Compares field size, OSM landuse tags, and spatial distribution across
growers. Creates three plots and a summary CSV.

Input:  farm_boundary_path(g, f) for each grower/farm
Output: eda/assignment-2/output/field_boundaries/
"""

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import geopandas as gpd
import pandas as pd

_SCRIPTS_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_SCRIPTS_DIR))

from lib.paths import DATA_ROOT, farm_boundary_path

_EDA_OUTPUT = DATA_ROOT / "eda" / "assignment-2" / "output" / "field_boundaries"

_DEFAULT_PAIRS = [
    ("il-grower", "il-grower-illinois"),
    ("ia-grower", "ia-grower-iowa"),
    ("ne-grower", "ne-grower-buffalo"),
]

GROWER_COLORS = {"il-grower": "#2196F3", "ia-grower": "#4CAF50", "ne-grower": "#FF9800"}
STATE_LABELS = {"il-grower": "IL (Iroquois)", "ia-grower": "IA (Kossuth)", "ne-grower": "NE (Buffalo)"}


def _parse_args():
    parser = argparse.ArgumentParser(
        description="EDA: compare field boundaries across growers"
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


def _load_all_boundaries(grower_slugs, farm_slugs):
    frames = []
    for g, f in zip(grower_slugs, farm_slugs):
        path = farm_boundary_path(g, f)
        if not path.exists():
            print(f"  WARNING: boundary not found for {g}/{f}, skipping")
            continue
        df = gpd.read_file(str(path))
        df["grower_slug"] = g
        df["farm_slug"] = f
        frames.append(df)
    if not frames:
        raise RuntimeError("No field boundaries found for any specified grower/farm")
    return pd.concat(frames, ignore_index=True)


def main():
    args = _parse_args()
    grower_list = [s.strip() for s in args.grower_slugs.split(",") if s.strip()]
    farm_list = [s.strip() for s in args.farm_slugs.split(",") if s.strip()]
    if len(grower_list) != len(farm_list):
        raise ValueError("--grower-slugs and --farm-slugs must have the same count")

    print("=" * 60)
    print("EDA A2: Field Boundary Comparison")
    print("=" * 60)

    _EDA_OUTPUT.mkdir(parents=True, exist_ok=True)

    fields = _load_all_boundaries(grower_list, farm_list)
    fields["area_acres"] = fields["area_acres"].astype(float)
    fields["state_fips"] = fields["state_fips"].astype(str).str.zfill(2)
    print(f"\nLoaded {len(fields)} fields across {len(grower_list)} growers")
    for g in grower_list:
        subset = fields[fields["grower_slug"] == g]
        print(f"  {g}: {len(subset)} fields, {subset['area_acres'].sum():.0f} total acres")

    # ===========================
    # Plot 1: Field size histogram
    # ===========================
    fig, ax = plt.subplots(figsize=(10, 5))
    for g in grower_list:
        subset = fields[fields["grower_slug"] == g]
        ax.hist(
            subset["area_acres"],
            bins=12,
            alpha=0.6,
            label=STATE_LABELS.get(g, g),
            color=GROWER_COLORS.get(g, "#333"),
            edgecolor="white",
        )
    ax.set_xlabel("Field Size (acres)")
    ax.set_ylabel("Number of Fields")
    ax.set_title("Field Size Distribution by Grower", fontsize=13, fontweight="bold")
    ax.legend()
    ax.grid(True, alpha=0.3, axis="y")
    plt.tight_layout()
    path = _EDA_OUTPUT / "field_size_histogram.png"
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  Saved: {path}")

    # ===========================
    # Plot 2: OSM landuse tags
    # ===========================
    fig, ax = plt.subplots(figsize=(9, 5))
    tag_counts = (
        fields.groupby(["grower_slug", "crop_name"])
        .size()
        .unstack(fill_value=0)
    )
    tag_counts.index = [STATE_LABELS.get(i, i) for i in tag_counts.index]
    tag_counts.plot(kind="bar", ax=ax, edgecolor="black", width=0.7)
    ax.set_xlabel("")
    ax.set_ylabel("Number of Fields")
    ax.set_title("OSM Landuse Tag by Grower", fontsize=13, fontweight="bold")
    ax.legend(title="OSM Tag")
    ax.tick_params(axis="x", rotation=0)
    ax.grid(True, alpha=0.3, axis="y")
    plt.tight_layout()
    path = _EDA_OUTPUT / "field_size_by_tag.png"
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  Saved: {path}")

    # ===========================
    # Plot 3: Box plot by grower
    # ===========================
    fig, ax = plt.subplots(figsize=(8, 5))
    plot_data = [fields[fields["grower_slug"] == g]["area_acres"] for g in grower_list]
    labels = [STATE_LABELS.get(g, g) for g in grower_list]
    colors = [GROWER_COLORS.get(g, "#333") for g in grower_list]
    bp = ax.boxplot(plot_data, patch_artist=True, widths=0.5)
    ax.set_xticklabels(labels)
    for patch, color in zip(bp["boxes"], colors):
        patch.set_facecolor(color)
        patch.set_alpha(0.5)
    ax.set_ylabel("Field Size (acres)")
    ax.set_title("Field Size Distribution by Grower", fontsize=13, fontweight="bold")
    ax.grid(True, alpha=0.3, axis="y")
    plt.tight_layout()
    path = _EDA_OUTPUT / "field_size_boxplot.png"
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  Saved: {path}")

    # ===========================
    # Summary CSV
    # ===========================
    summary = fields[
        ["field_id", "grower_slug", "farm_slug", "county_name", "area_acres", "crop_name"]
    ].copy()
    summary.columns = ["field_id", "grower", "farm", "county", "area_acres", "osm_landuse"]
    csv_path = _EDA_OUTPUT / "field_summary.csv"
    summary.to_csv(csv_path, index=False)
    print(f"  Saved: {csv_path}")

    print("\nBoundary EDA complete\n")


if __name__ == "__main__":
    main()
