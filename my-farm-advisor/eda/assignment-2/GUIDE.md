# Assignment 2: Cross-Grower EDA Subskill

This subskill runs four EDA scripts under the My Farm Advisor skill
that compare field boundaries, crop data, weather, and geospatial
maps across 3 growers (IL / IA / NE).

## Scripts

| Script | Analysis | Output dir |
|---|---|---|
| `eda_a2_boundaries.py` | Field size, OSM tags, aspect ratio | `eda/assignment-2/output/boundaries/` |
| `eda_a2_cdl.py` | Crop dominance, diversity, corn vs soy | `eda/assignment-2/output/cdl/` |
| `eda_a2_weather.py` | Growing season climate, cumulative GDD, monthly precip | `eda/assignment-2/output/weather/` |
| `eda_a2_map.py` | Per-farm static map with satellite basemap | `eda/assignment-2/output/map/` |

## Usage

Run any script from the `data-pipeline/` root:

```bash
uv run python src/scripts/eda/eda_a2_boundaries.py
uv run python src/scripts/eda/eda_a2_cdl.py
uv run python src/scripts/eda/eda_a2_weather.py
uv run python src/scripts/eda/eda_a2_map.py
```

Each defaults to the three grower/farm pairs. Override with:

```bash
uv run python src/scripts/eda/eda_a2_cdl.py \
    --grower-slugs il-grower,ia-grower \
    --farm-slugs il-grower-illinois,ia-grower-iowa
```

## Outputs

Each script produces:
- 3 static PNG plots (150 dpi)
- 1 summary CSV

All outputs land under `${DATA_PIPELINE_DATA_ROOT}/eda/assignment-2/output/`.

## How It Works

- Scripts live at `data-pipeline/src/scripts/eda/` alongside existing `eda_*.py`.
- Path helpers from `lib/paths.py` (same as data pipeline).
- Aggregation across growers happens in-memory after loading per-field data.
