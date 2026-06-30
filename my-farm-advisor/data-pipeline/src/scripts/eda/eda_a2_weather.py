#!/usr/bin/env python3
"""
eda_a2_weather.py - Weather data comparison (Assignment 2)

Compares growing season climate, cumulative GDD, and monthly
precipitation patterns across growers using per-field daily weather data.
Creates three plots and a summary CSV.

Input:  field_weather_path(g, f, fs) for each field in each grower/farm
Output: eda/assignment-2/output/weather/
"""

import argparse
import csv
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import geopandas as gpd
import pandas as pd

_SCRIPTS_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_SCRIPTS_DIR))

from lib.paths import DATA_ROOT, field_weather_path, farm_boundary_path

_EDA_OUTPUT = DATA_ROOT / "eda" / "assignment-2" / "output" / "weather"

_DEFAULT_PAIRS = [
    ("il-grower", "il-grower-illinois"),
    ("ia-grower", "ia-grower-iowa"),
    ("ne-grower", "ne-grower-buffalo"),
]

GROWER_COLORS = {"il-grower": "#2196F3", "ia-grower": "#4CAF50", "ne-grower": "#FF9800"}
STATE_LABELS = {"il-grower": "IL (Iroquois)", "ia-grower": "IA (Kossuth)", "ne-grower": "NE (Buffalo)"}


def _parse_args():
    parser = argparse.ArgumentParser(
        description="EDA: compare weather data across growers"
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


def _load_field_ids(grower_slug, farm_slug):
    """Return list of (field_id, field_slug) from farm boundary GeoJSON."""
    path = farm_boundary_path(grower_slug, farm_slug)
    if not path.exists():
        return []
    fields = gpd.read_file(str(path))
    return list(zip(fields["field_id"], fields["field_id"]))


def _load_all_weather(grower_slugs, farm_slugs):
    frames = []
    for g, f in zip(grower_slugs, farm_slugs):
        field_ids = _load_field_ids(g, f)
        if not field_ids:
            print(f"  WARNING: no fields found for {g}/{f}, skipping")
            continue
        count = 0
        for fid, fslug in field_ids:
            wpath = field_weather_path(g, f, fslug)
            if not wpath.exists():
                continue
            df = pd.read_csv(wpath, parse_dates=["date"])
            df["grower_slug"] = g
            df["farm_slug"] = f
            df["field_slug"] = fslug
            frames.append(df)
            count += 1
        print(f"  {g}: loaded weather for {count}/{len(field_ids)} fields")
    if not frames:
        raise RuntimeError("No weather data found")
    return pd.concat(frames, ignore_index=True)


def _calc_gdd(tmin, tmax, base=10):
    avg = (tmin + tmax) / 2.0
    return max(0, avg - base)


def main():
    args = _parse_args()
    grower_list = [s.strip() for s in args.grower_slugs.split(",") if s.strip()]
    farm_list = [s.strip() for s in args.farm_slugs.split(",") if s.strip()]
    if len(grower_list) != len(farm_list):
        raise ValueError("--grower-slugs and --farm-slugs must have the same count")

    print("=" * 60)
    print("EDA A2: Weather Comparison")
    print("=" * 60)

    _EDA_OUTPUT.mkdir(parents=True, exist_ok=True)

    weather = _load_all_weather(grower_list, farm_list)
    weather["month"] = weather["date"].dt.month
    weather["year"] = weather["date"].dt.year
    weather["doy"] = weather["date"].dt.dayofyear
    print(f"\nLoaded {len(weather):,} weather records from {weather['field_slug'].nunique()} fields")

    # ===========================
    # Plot 1: Growing season climate
    # ===========================
    gs = weather[weather["month"].between(4, 10)]
    gs_agg = (
        gs.groupby(["grower_slug", "year"])
        .agg(
            mean_temp=("T2M", "mean"),
            total_precip=("PRECTOTCORR", "sum"),
            mean_solar=("ALLSKY_SFC_SW_DWN", "mean"),
        )
        .reset_index()
    )

    fig, axes = plt.subplots(1, 3, figsize=(14, 4))
    metrics = [
        ("mean_temp", "Mean Temp (°C)", "steelblue"),
        ("total_precip", "Total Precip (mm)", "forestgreen"),
        ("mean_solar", "Mean Solar (MJ/m²/day)", "darkorange"),
    ]
    for ax, (col, ylabel, color) in zip(axes, metrics):
        for g in grower_list:
            sub = gs_agg[gs_agg["grower_slug"] == g]
            ax.bar(
                sub["year"].astype(str),
                sub[col],
                alpha=0.7,
                label=STATE_LABELS.get(g, g),
                color=GROWER_COLORS.get(g, "#333"),
                width=0.25,
            )
        ax.set_title(ylabel, fontweight="bold")
        ax.set_xlabel("Year")
        ax.grid(True, alpha=0.3, axis="y")
        if col == "mean_temp":
            ax.legend(fontsize=7)
    fig.suptitle("Growing Season (Apr–Oct) Climate by Grower", fontsize=13, fontweight="bold")
    plt.tight_layout()
    path = _EDA_OUTPUT / "growing_season_climate.png"
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  Saved: {path}")

    # ===========================
    # Plot 2: Cumulative GDD
    # ===========================
    weather["gdd"] = weather.apply(
        lambda r: _calc_gdd(r["T2M_MIN"], r["T2M_MAX"]), axis=1
    )
    daily_gdd = (
        weather.groupby(["grower_slug", "year", "doy"])["gdd"]
        .mean()
        .reset_index()
    )
    daily_gdd = daily_gdd.sort_values(["grower_slug", "year", "doy"])
    daily_gdd["cum_gdd"] = daily_gdd.groupby(["grower_slug", "year"])["gdd"].cumsum()

    mean_gdd = (
        daily_gdd.groupby(["grower_slug", "doy"])["cum_gdd"]
        .mean()
        .reset_index()
    )

    fig, ax = plt.subplots(figsize=(10, 5))
    for g in grower_list:
        sub = mean_gdd[mean_gdd["grower_slug"] == g]
        ax.plot(
            sub["doy"], sub["cum_gdd"],
            label=STATE_LABELS.get(g, g),
            color=GROWER_COLORS.get(g, "#333"),
            linewidth=2,
        )
    ax.axvline(x=90, color="gray", linestyle="--", alpha=0.4, label="Apr 1")
    ax.axvline(x=304, color="gray", linestyle=":", alpha=0.4, label="Oct 31")
    ax.set_xlabel("Day of Year")
    ax.set_ylabel("Cumulative GDD (base 10°C)")
    ax.set_title("Cumulative Growing Degree Days by Grower (5-Year Avg)", fontsize=13, fontweight="bold")
    ax.legend()
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    path = _EDA_OUTPUT / "cumulative_gdd.png"
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  Saved: {path}")

    # ===========================
    # Plot 3: Monthly precip violin
    # ===========================
    fig, axes = plt.subplots(1, len(grower_list), figsize=(5 * len(grower_list), 5), sharey=True)
    if len(grower_list) == 1:
        axes = [axes]
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
              "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    for ax, g in zip(axes, grower_list):
        sub = weather[weather["grower_slug"] == g]
        data = [sub[sub["month"] == m + 1]["PRECTOTCORR"].values for m in range(12)]
        parts = ax.violinplot(
            data, positions=np.arange(1, 13),
            showmeans=True, showmedians=False,
            widths=0.7,
        )
        for pc in parts["bodies"]:
            pc.set_facecolor(GROWER_COLORS.get(g, "#333"))
            pc.set_alpha(0.5)
        parts["cmeans"].set_color("black")
        ax.set_title(STATE_LABELS.get(g, g), fontweight="bold")
        ax.set_xticks(range(1, 13))
        ax.set_xticklabels(months, fontsize=7)
        ax.grid(True, alpha=0.3, axis="y")
        if g == grower_list[0]:
            ax.set_ylabel("Daily Precipitation (mm)")
    fig.suptitle("Monthly Precipitation Distribution by Grower", fontsize=13, fontweight="bold")
    plt.tight_layout()
    path = _EDA_OUTPUT / "monthly_precip_violin.png"
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  Saved: {path}")

    # ===========================
    # Summary CSV
    # ===========================
    gs = weather[weather["month"].between(4, 10)]
    gs_summary = (
        gs.groupby(["grower_slug", "farm_slug", "field_slug", "year"])
        .agg(
            growing_season_gdd=("gdd", "sum"),
            total_precip=("PRECTOTCORR", "sum"),
            avg_temp=("T2M", "mean"),
        )
        .reset_index()
    )
    csv_path = _EDA_OUTPUT / "weather_summary.csv"
    gs_summary.to_csv(csv_path, index=False)
    print(f"  Saved: {csv_path}")

    print("\nWeather EDA complete\n")


if __name__ == "__main__":
    main()
