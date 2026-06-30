#!/usr/bin/env python3
"""
eda_a2_map.py - Per-farm static geospatial maps (Assignment 2)

Produces one PNG per grower/farm pair:
  - map_il-grower.png – IL (Iroquois County)
  - map_ia-grower.png – IA (Kossuth County)
  - map_ne-grower.png – NE (Buffalo County)

Each map is zoomed to its farm, with a satellite basemap, state outline,
and field boundaries colored by dominant CDL crop.

Input:  farm_boundary_path(g, f), farm_cdl_full_composition_path(g, f)
        shared/geoadmin/l1_states/states_usa.geojson
Output: eda/assignment-2/output/map/map_{grower_slug}.png
"""

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import contextily as ctx
import geopandas as gpd
import matplotlib.pyplot as plt
import pandas as pd

_SCRIPTS_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_SCRIPTS_DIR))

from lib.paths import DATA_ROOT, farm_boundary_path, farm_cdl_full_composition_path

_EDA_OUTPUT = DATA_ROOT / "eda" / "assignment-2" / "output" / "map"
_STATES_PATH = DATA_ROOT / "shared" / "geoadmin" / "l1_states" / "states_usa.geojson"

_DEFAULT_PAIRS = [
    ("il-grower", "il-grower-illinois"),
    ("ia-grower", "ia-grower-iowa"),
    ("ne-grower", "ne-grower-buffalo"),
]

CROP_COLORS = {
    "Corn": "#F4A582",
    "Soybeans": "#92C5DE",
    "Grass/Pasture": "#B2DF8A",
}

STATE_NAMES = {
    "il-grower": "IL (Iroquois)",
    "ia-grower": "IA (Kossuth)",
    "ne-grower": "NE (Buffalo)",
}


def _parse_args():
    parser = argparse.ArgumentParser(
        description="EDA: per-farm static geospatial maps"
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


def _load_dominant_crop(grower_slug, farm_slug):
    path = farm_cdl_full_composition_path(grower_slug, farm_slug)
    if not path.exists():
        return {}
    cdf = pd.read_csv(path)
    top = (
        cdf.sort_values(["field_id", "pct"], ascending=[True, False])
        .groupby("field_id")
        .first()
        .reset_index()
    )
    return top.set_index("field_id")["crop_name"].to_dict()


def _map_farm(fields, states_web, grower_slug, farm_slug, crop_map):
    fields["crop"] = fields["field_id"].map(crop_map).fillna("Unknown")
    fields_web = fields.to_crs(epsg=3857)

    fig, ax = plt.subplots(figsize=(16, 12))

    bounds = fields_web.total_bounds
    pad = max(bounds[2] - bounds[0], bounds[3] - bounds[1]) * 0.02
    ax.set_xlim(bounds[0] - pad, bounds[2] + pad)
    ax.set_ylim(bounds[1] - pad, bounds[3] + pad)

    try:
        ctx.add_basemap(ax, source=ctx.providers.Esri.WorldImagery, alpha=0.35)
    except Exception as e:
        print(f"    WARNING: basemap failed ({e})")

    states_web.boundary.plot(ax=ax, color="#ffffff", linewidth=1.0, alpha=0.5)

    for crop in CROP_COLORS:
        subset = fields_web[fields_web["crop"] == crop]
        if subset.empty:
            continue
        subset.plot(
            ax=ax,
            facecolor=CROP_COLORS[crop],
            edgecolor="#ffffff",
            linewidth=8.0,
            alpha=0.80,
        )

    legend_handles = [
        plt.Rectangle(
            (0, 0), 1, 1,
            facecolor=CROP_COLORS[c], edgecolor="#ffffff", linewidth=1.5,
        )
        for c in CROP_COLORS
    ]
    ax.legend(
        legend_handles, list(CROP_COLORS.keys()),
        title="Dominant Crop (2021–2025)",
        loc="lower right", fontsize=10, title_fontsize=11, framealpha=0.85,
    )

    name = STATE_NAMES.get(grower_slug, grower_slug)
    ax.set_title(f"{name} – Dominant Crop", fontsize=14, fontweight="bold", pad=10)
    ax.axis("off")
    plt.tight_layout()

    path = _EDA_OUTPUT / f"map_{grower_slug}.png"
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  Saved: {path}")


def main():
    args = _parse_args()
    grower_list = [s.strip() for s in args.grower_slugs.split(",") if s.strip()]
    farm_list = [s.strip() for s in args.farm_slugs.split(",") if s.strip()]
    if len(grower_list) != len(farm_list):
        raise ValueError("--grower-slugs and --farm-slugs must have the same count")

    print("=" * 60)
    print("EDA A2: Per-Farm Geospatial Maps")
    print("=" * 60)

    _EDA_OUTPUT.mkdir(parents=True, exist_ok=True)

    print("  Loading state boundaries ...")
    states = gpd.read_file(str(_STATES_PATH))
    states_web = states.to_crs(epsg=3857)

    for g, f in zip(grower_list, farm_list):
        print(f"  [{g}] loading boundaries ...")
        bpath = farm_boundary_path(g, f)
        if not bpath.exists():
            print(f"    WARNING: boundaries not found, skipping")
            continue
        fields = gpd.read_file(str(bpath))

        print(f"  [{g}] loading CDL ...")
        crop_map = _load_dominant_crop(g, f)
        if not crop_map:
            print(f"    WARNING: no CDL data, skipping")
            continue

        print(f"  [{g}] generating map ({len(fields)} fields, {len(crop_map)} crops) ...")
        _map_farm(fields, states_web, g, f, crop_map)

    print("\nMap EDA complete\n")


if __name__ == "__main__":
    main()
