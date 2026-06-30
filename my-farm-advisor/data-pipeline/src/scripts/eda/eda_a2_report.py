#!/usr/bin/env python3
"""
eda_a2_report.py - Generate EDA Assignment 2 report artifacts (DOCX + Markdown)

Reads all pre-generated EDA outputs from eda/assignment-2/output/ and
produces a summary report in both .docx and .md formats.

Output: eda/assignment-2/output/report/EDA_Assignment_2_Report.{docx,md}
"""

import sys
from pathlib import Path

_SCRIPTS_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_SCRIPTS_DIR))

from lib.paths import DATA_ROOT

_EDA_ROOT = DATA_ROOT / "eda" / "assignment-2" / "output"
_REPORT_DIR = _EDA_ROOT / "report"

_BOUNDARIES_DIR = _EDA_ROOT / "field_boundaries"
_CDL_DIR = _EDA_ROOT / "cdl"
_WEATHER_DIR = _EDA_ROOT / "weather"
_MAP_DIR = _EDA_ROOT / "map"


def _ensure_report_dir():
    _REPORT_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# DOCX generation
# ---------------------------------------------------------------------------

def _build_docx():
    from docx import Document
    from docx.shared import Inches, Pt
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    doc = Document()

    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)
    style.paragraph_format.space_after = Pt(6)

    def heading(text, level=1):
        h = doc.add_heading(text, level=level)
        for run in h.runs:
            run.font.name = "Calibri"

    def para(text):
        doc.add_paragraph(text)

    def add_image(path, caption=None):
        if not path.exists():
            para(f"[Image not found: {path.name}]")
            return
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        run.add_picture(str(path), width=Inches(6.0))
        doc.add_paragraph()

    # ---- Title ----
    title = doc.add_heading("EDA Assignment 2: Cross-Grower Analysis", level=0)
    for run in title.runs:
        run.font.name = "Calibri"
    para("Automated exploratory data analysis comparing 30 fields across three Midwestern growers.")

    # ---- 1. Dataset Overview ----
    heading("1. Dataset Overview", level=1)
    para(
        "This analysis covers three grower operations, each with a single farm of 10 fields, "
        "for a total of 30 agricultural fields across the U.S. Midwest:"
    )
    para("• IL (Iroquois County, Illinois) — il-grower — 10 fields, 568 total acres")
    para("• IA (Kossuth County, Iowa) — ia-grower — 10 fields, 921 total acres")
    para("• NE (Buffalo County, Nebraska) — ne-grower — 10 fields, 1,257 total acres")
    para(
        "Four data layers were compiled for every field: (1) field boundary geometry from "
        "OpenStreetMap, (2) CDL cropland data layer (2021–2025 full composition and rotation), "
        "(3) daily weather (NASA POWER, 2021–2025, 1,826 days per field with no missing values), "
        "and (4) satellite imagery (Landsat + Sentinel). Soil analysis was explicitly scoped out."
    )

    # ---- 2. Comparison Levels ----
    heading("2. Comparison Levels", level=1)
    para(
        "Visualizations and summary statistics were produced at four levels of comparison:"
    )
    para("• Field-level — individual field attributes such as size, shape, OSM landuse tag, dominant crop, and weather time series.")
    para("• Field-year — CDL composition broken out by year (2021–2025) to capture rotation and trends.")
    para("• Grower-level — acreage totals, mean crop diversity, aggregate growing-season climate.")
    para("• Across-grower — side-by-side comparisons of IL, IA, and NE to highlight regional differences in crop mix, field size, and climate.")

    # ---- 3. Field Boundary Analysis ----
    heading("3. Field Boundary Analysis", level=1)
    para(
        "Field boundaries were loaded from each farm's GeoJSON and analyzed for size distribution, "
        "landuse tag frequency, and spatial spread. Three visualizations were generated:"
    )
    para(
        "• Field Size Histogram — A stacked histogram of field acreage per grower. IL has the smallest "
        "fields (many under 30 acres with one 2-acre outlier) while NE has the largest (several over 100 acres)."
    )
    add_image(_BOUNDARIES_DIR / "field_size_histogram.png")

    para(
        "• OSM Landuse Tag by Grower — A grouped bar chart of the crop_name field from OpenStreetMap. "
        "All fields carry a 'farmland' tag; no other OSM landuse categories are present."
    )
    add_image(_BOUNDARIES_DIR / "field_size_by_tag.png")

    para(
        "• Field Size Box Plot — A box-and-whisker comparison confirming NE has both the highest "
        "median field size and the widest spread, while IL fields are uniformly small."
    )
    add_image(_BOUNDARIES_DIR / "field_size_boxplot.png")

    # ---- 4. CDL / Crop Analysis ----
    heading("4. CDL / Crop Analysis", level=1)
    para(
        "The CDL full-composition files (2021–2025) were loaded per farm. Each field's yearly "
        "crop percentages were aggregated to determine the dominant crop. Three plots were produced:"
    )
    para(
        "• Crop Composition per Field — A 100% stacked horizontal bar chart sorted by dominant-crop "
        "percentage. Corn dominates IL (7 of 10 fields) and IA (8 of 10 fields), while NE has a "
        "larger share of Soybeans and Grass/Pasture."
    )
    add_image(_CDL_DIR / "crop_dominance_by_field.png")

    para(
        "• Crop Diversity by Grower — Mean Shannon-style diversity score from the rotation table. "
        "IA shows the highest diversity (more crop switching year-to-year), while IL and NE are "
        "more specialized."
    )
    add_image(_CDL_DIR / "crop_diversity_by_grower.png")

    para(
        "• Corn vs Soybeans Allocation — A faceted grouped-bar chart showing the annual field-area "
        "percentage allocated to Corn vs Soybeans per grower (2021–2025). The Corn–Soybeans ratio "
        "is relatively stable across years within each grower."
    )
    add_image(_CDL_DIR / "corn_vs_soybeans_by_grower.png")

    # ---- 5. Weather Analysis ----
    heading("5. Weather Analysis", level=1)
    para(
        "Per-field daily weather CSVs (1826 days each, no missing values) were loaded and "
        "aggregated to growing-season (April–October) and annual metrics. Three plots were generated:"
    )
    para(
        "• Growing Season Climate — A 3-panel faceted bar chart showing mean temperature, total "
        "precipitation, and mean solar radiation per year per grower. IA and NE have notably lower "
        "growing-season precipitation than IL across all five years."
    )
    add_image(_WEATHER_DIR / "growing_season_climate.png")

    para(
        "• Cumulative GDD — A multi-line chart of cumulative growing degree days (base 10°C) "
        "averaged over 2021–2025. NE accumulates GDD fastest due to higher daytime temperatures, "
        "while IL and IA follow a similar but slower trajectory."
    )
    add_image(_WEATHER_DIR / "cumulative_gdd.png")

    para(
        "• Monthly Precipitation Violin — One violin plot per grower showing the distribution of "
        "daily precipitation by calendar month. All three growers show peak precipitation in "
        "late spring and early summer (May–July), consistent with Midwestern climate patterns."
    )
    add_image(_WEATHER_DIR / "monthly_precip_violin.png")

    # ---- 6. Geospatial Maps ----
    heading("6. Geospatial Maps", level=1)
    para(
        "One static map was generated per grower, each zoomed to the farm's geographic extent. "
        "A satellite basemap (Esri World Imagery) provides geographic context. Field boundaries "
        "are filled by their dominant CDL crop category (Corn, Soybeans, Grass/Pasture) with "
        "white edge lines for visibility."
    )
    for g, label in [("il-grower", "IL (Iroquois County)"),
                      ("ia-grower", "IA (Kossuth County)"),
                      ("ne-grower", "NE (Buffalo County)")]:
        para(f"{label}:")
        add_image(_MAP_DIR / f"map_{g}.png")

    # ---- 7. Comparisons & Correlations ----
    heading("7. Comparisons & Correlations", level=1)
    para(
        "The CDL analysis directly compares crop allocation across the three growers (corn vs soybeans "
        "by year, diversity score, dominant-crop composition). The weather analysis compares growing-season "
        "climate (temperature, precipitation, solar radiation) and cumulative GDD trajectories. "
        "Field size distributions are compared across growers through histograms and box plots. "
        "A notable cross-grower finding is that NE has larger fields, faster GDD accumulation, "
        "and a more diverse crop mix than IL, which has the smallest fields and the highest corn dominance."
    )

    # ---- 8. Limitations ----
    heading("8. Limitations & Assumptions", level=1)
    para(
        "• CDL data at 30 m resolution may misclassify small or irregular field boundaries.\n"
        "• GDD is calculated with a base temperature of 10°C per the existing pipeline convention.\n"
        "• The growing season is defined as April–October for all locations; local planting/harvest dates may vary.\n"
        "• Weather data comes from NASA POWER gridded estimates, not on-farm weather stations.\n"
        "• Satellite NDVI composites were generated but are not analyzed in this EDA scope.\n"
        "• Soil analysis was explicitly excluded — no SSURGO, soil properties, or soil ratings are evaluated."
    )

    para(
        "Soil analysis was not required for this assignment and was deliberately excluded. "
        "All comparisons focus on boundaries, CDL/cropland patterns, and weather data only.",
    )

    path = _REPORT_DIR / "EDA_Assignment_2_Report.docx"
    doc.save(str(path))
    print(f"  Saved: {path}")


# ---------------------------------------------------------------------------
# Markdown generation
# ---------------------------------------------------------------------------

def _build_markdown():
    lines = []

    def out(text=""):
        lines.append(text)

    out("# EDA Assignment 2: Cross-Grower Analysis")
    out()
    out("Automated exploratory data analysis comparing 30 fields across three Midwestern growers.")
    out()

    out("## 1. Dataset Overview")
    out()
    out("This analysis covers three grower operations, each with a single farm of 10 fields, "
        "for a total of 30 agricultural fields across the U.S. Midwest:")
    out()
    out("- **IL (Iroquois County, Illinois)** — il-grower — 10 fields, 568 total acres")
    out("- **IA (Kossuth County, Iowa)** — ia-grower — 10 fields, 921 total acres")
    out("- **NE (Buffalo County, Nebraska)** — ne-grower — 10 fields, 1,257 total acres")
    out()
    out("Four data layers were compiled for every field: (1) field boundary geometry from "
        "OpenStreetMap, (2) CDL cropland data layer (2021–2025 full composition and rotation), "
        "(3) daily weather (NASA POWER, 2021–2025, 1,826 days per field with no missing values), "
        "and (4) satellite imagery (Landsat + Sentinel). Soil analysis was explicitly scoped out.")
    out()

    out("## 2. Comparison Levels")
    out()
    out("- **Field-level** — individual field attributes such as size, shape, OSM landuse tag, dominant crop, and weather time series.")
    out("- **Field-year** — CDL composition broken out by year (2021–2025) to capture rotation and trends.")
    out("- **Grower-level** — acreage totals, mean crop diversity, aggregate growing-season climate.")
    out("- **Across-grower** — side-by-side comparisons of IL, IA, and NE to highlight regional differences in crop mix, field size, and climate.")
    out()

    out("## 3. Field Boundary Analysis")
    out()
    out("Field boundaries were loaded from each farm's GeoJSON and analyzed for size distribution, "
        "landuse tag frequency, and spatial spread.")
    out()
    out("**Field Size Histogram** — A stacked histogram of field acreage per grower. "
        "IL has the smallest fields (many under 30 acres with one 2-acre outlier) while NE has "
        "the largest (several over 100 acres).")
    out()
    out("![Field Size Histogram](../field_boundaries/field_size_histogram.png)")
    out()
    out("**OSM Landuse Tag by Grower** — A grouped bar chart of the crop_name field from OSM. "
        "All fields carry a 'farmland' tag.")
    out()
    out("![OSM Landuse Tag](../field_boundaries/field_size_by_tag.png)")
    out()
    out("**Field Size Box Plot** — NE has the highest median field size and widest spread; "
        "IL fields are uniformly small.")
    out()
    out("![Field Size Box Plot](../field_boundaries/field_size_boxplot.png)")
    out()

    out("## 4. CDL / Crop Analysis")
    out()
    out("**Crop Composition per Field** — A 100% stacked horizontal bar chart sorted by "
        "dominant-crop percentage. Corn dominates IL (7 of 10 fields) and IA (8 of 10 fields), "
        "while NE has more Soybeans and Grass/Pasture.")
    out()
    out("![Crop Composition per Field](../cdl/crop_dominance_by_field.png)")
    out()
    out("**Crop Diversity by Grower** — IA shows the highest diversity (more crop switching "
        "year-to-year); IL and NE are more specialized.")
    out()
    out("![Crop Diversity by Grower](../cdl/crop_diversity_by_grower.png)")
    out()
    out("**Corn vs Soybeans Allocation** — Faceted grouped-bar chart of annual field-area "
        "percentage for Corn vs Soybeans per grower (2021–2025). Ratios are stable within each grower.")
    out()
    out("![Corn vs Soybeans](../cdl/corn_vs_soybeans_by_grower.png)")
    out()

    out("## 5. Weather Analysis")
    out()
    out("**Growing Season Climate** — Mean temperature, total precipitation, and mean solar "
        "radiation per year per grower. IA and NE have notably lower growing-season precipitation "
        "than IL across all five years.")
    out()
    out("![Growing Season Climate](../weather/growing_season_climate.png)")
    out()
    out("**Cumulative GDD** — NE accumulates GDD fastest due to higher daytime temperatures; "
        "IL and IA follow a similar but slower trajectory.")
    out()
    out("![Cumulative GDD](../weather/cumulative_gdd.png)")
    out()
    out("**Monthly Precipitation Violin** — All three growers show peak precipitation in "
        "late spring and early summer (May–July), consistent with Midwestern climate.")
    out()
    out("![Monthly Precipitation Violin](../weather/monthly_precip_violin.png)")
    out()

    out("## 6. Geospatial Maps")
    out()
    out("One static map per grower, zoomed to the farm's extent, with a satellite basemap "
        "(Esri World Imagery). Field boundaries are filled by dominant CDL crop category "
        "(Corn, Soybeans, Grass/Pasture) with white edge lines.")

    for g, label in [("il-grower", "IL (Iroquois County)"),
                      ("ia-grower", "IA (Kossuth County)"),
                      ("ne-grower", "NE (Buffalo County)")]:
        out()
        out(f"**{label}:**")
        out()
        out(f"![Map {label}](../map/map_{g}.png)")
    out()

    out("## 7. Comparisons & Correlations")
    out()
    out("The CDL analysis directly compares crop allocation across the three growers (corn vs soybeans "
        "by year, diversity score, dominant-crop composition). The weather analysis compares growing-season "
        "climate (temperature, precipitation, solar radiation) and cumulative GDD trajectories. "
        "Field size distributions are compared across growers through histograms and box plots. "
        "A notable cross-grower finding is that NE has larger fields, faster GDD accumulation, "
        "and a more diverse crop mix than IL, which has the smallest fields and the highest corn dominance.")
    out()

    out("## 8. Limitations & Assumptions")
    out()
    out("- CDL data at 30 m resolution may misclassify small or irregular field boundaries.")
    out("- GDD is calculated with a base temperature of 10°C per the existing pipeline convention.")
    out("- The growing season is defined as April–October for all locations; local dates may vary.")
    out("- Weather data comes from NASA POWER gridded estimates, not on-farm stations.")
    out("- Satellite NDVI composites were generated but are not analyzed in this EDA scope.")
    out("- Soil analysis was explicitly excluded — no SSURGO, soil properties, or soil ratings are evaluated.")
    out()
    out("Soil analysis was not required for this assignment and was deliberately excluded. "
        "All comparisons focus on boundaries, CDL/cropland patterns, and weather data only.")
    out()

    path = _REPORT_DIR / "EDA_Assignment_2_Report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    print(f"  Saved: {path}")


def main():
    print("=" * 60)
    print("EDA A2: Report Generation")
    print("=" * 60)

    _ensure_report_dir()

    print("  Generating DOCX ...")
    _build_docx()

    print("  Generating Markdown ...")
    _build_markdown()

    print("\nReport generation complete\n")


if __name__ == "__main__":
    main()
