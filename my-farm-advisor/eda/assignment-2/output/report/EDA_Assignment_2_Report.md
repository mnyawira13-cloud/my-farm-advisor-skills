# EDA Assignment 2: Cross-Grower Analysis

Automated exploratory data analysis comparing 30 fields across three Midwestern growers.

## 1. Dataset Overview

This analysis covers three grower operations, each with a single farm of 10 fields, for a total of 30 agricultural fields across the U.S. Midwest:

- **IL (Iroquois County, Illinois)** — il-grower — 10 fields, 568 total acres
- **IA (Kossuth County, Iowa)** — ia-grower — 10 fields, 921 total acres
- **NE (Buffalo County, Nebraska)** — ne-grower — 10 fields, 1,257 total acres

Four data layers were compiled for every field: (1) field boundary geometry from OpenStreetMap, (2) CDL cropland data layer (2021–2025 full composition and rotation), (3) daily weather (NASA POWER, 2021–2025, 1,826 days per field with no missing values), and (4) satellite imagery (Landsat + Sentinel). Soil analysis was explicitly scoped out.

## 2. Comparison Levels

- **Field-level** — individual field attributes such as size, shape, OSM landuse tag, dominant crop, and weather time series.
- **Field-year** — CDL composition broken out by year (2021–2025) to capture rotation and trends.
- **Grower-level** — acreage totals, mean crop diversity, aggregate growing-season climate.
- **Across-grower** — side-by-side comparisons of IL, IA, and NE to highlight regional differences in crop mix, field size, and climate.

## 3. Field Boundary Analysis

Field boundaries were loaded from each farm's GeoJSON and analyzed for size distribution, landuse tag frequency, and spatial spread.

**Field Size Histogram** — A stacked histogram of field acreage per grower. IL has the smallest fields (many under 30 acres with one 2-acre outlier) while NE has the largest (several over 100 acres).

![Field Size Histogram](../field_boundaries/field_size_histogram.png)

**OSM Landuse Tag by Grower** — A grouped bar chart of the crop_name field from OSM. All fields carry a 'farmland' tag.

![OSM Landuse Tag](../field_boundaries/field_size_by_tag.png)

**Field Size Box Plot** — NE has the highest median field size and widest spread; IL fields are uniformly small.

![Field Size Box Plot](../field_boundaries/field_size_boxplot.png)

## 4. CDL / Crop Analysis

**Crop Composition per Field** — A 100% stacked horizontal bar chart sorted by dominant-crop percentage. Corn dominates IL (7 of 10 fields) and IA (8 of 10 fields), while NE has more Soybeans and Grass/Pasture.

![Crop Composition per Field](../cdl/crop_dominance_by_field.png)

**Crop Diversity by Grower** — IA shows the highest diversity (more crop switching year-to-year); IL and NE are more specialized.

![Crop Diversity by Grower](../cdl/crop_diversity_by_grower.png)

**Corn vs Soybeans Allocation** — Faceted grouped-bar chart of annual field-area percentage for Corn vs Soybeans per grower (2021–2025). Ratios are stable within each grower.

![Corn vs Soybeans](../cdl/corn_vs_soybeans_by_grower.png)

## 5. Weather Analysis

**Growing Season Climate** — Mean temperature, total precipitation, and mean solar radiation per year per grower. IA and NE have notably lower growing-season precipitation than IL across all five years.

![Growing Season Climate](../weather/growing_season_climate.png)

**Cumulative GDD** — NE accumulates GDD fastest due to higher daytime temperatures; IL and IA follow a similar but slower trajectory.

![Cumulative GDD](../weather/cumulative_gdd.png)

**Monthly Precipitation Violin** — All three growers show peak precipitation in late spring and early summer (May–July), consistent with Midwestern climate.

![Monthly Precipitation Violin](../weather/monthly_precip_violin.png)

## 6. Geospatial Maps

One static map per grower, zoomed to the farm's extent, with a satellite basemap (Esri World Imagery). Field boundaries are filled by dominant CDL crop category (Corn, Soybeans, Grass/Pasture) with white edge lines.

**IL (Iroquois County):**

![Map IL (Iroquois County)](../map/map_il-grower.png)

**IA (Kossuth County):**

![Map IA (Kossuth County)](../map/map_ia-grower.png)

**NE (Buffalo County):**

![Map NE (Buffalo County)](../map/map_ne-grower.png)

## 7. Comparisons & Correlations

The CDL analysis directly compares crop allocation across the three growers (corn vs soybeans by year, diversity score, dominant-crop composition). The weather analysis compares growing-season climate (temperature, precipitation, solar radiation) and cumulative GDD trajectories. Field size distributions are compared across growers through histograms and box plots. A notable cross-grower finding is that NE has larger fields, faster GDD accumulation, and a more diverse crop mix than IL, which has the smallest fields and the highest corn dominance.

## 8. Limitations & Assumptions

- CDL data at 30 m resolution may misclassify small or irregular field boundaries.
- GDD is calculated with a base temperature of 10°C per the existing pipeline convention.
- The growing season is defined as April–October for all locations; local dates may vary.
- Weather data comes from NASA POWER gridded estimates, not on-farm stations.
- Satellite NDVI composites were generated but are not analyzed in this EDA scope.
- Soil analysis was explicitly excluded — no SSURGO, soil properties, or soil ratings are evaluated.

Soil analysis was not required for this assignment and was deliberately excluded. All comparisons focus on boundaries, CDL/cropland patterns, and weather data only.
