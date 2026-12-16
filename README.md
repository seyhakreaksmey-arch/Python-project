# Water Quality Monitoring and Analysis Using Python (Neckar River)

University of Stuttgart — *Python Programming for Water Resources Engineering and Research*

This project builds on the `wrr` starter template to analyze freshwater quality along the **Neckar River (Baden-Württemberg, Germany)** across four core parameters (**pH**, **water temperature**, **turbidity**, and **dissolved oxygen**), classify samples using an educational threshold-based system, detect abnormal measurements, generate summary tables and figures, and map official monitoring stations using GeoPandas and GDAL/OSR.

> **Educational Scope Disclaimer**: Threshold classifications in this repository are designed for educational freshwater screening and are **not** official German *Oberflächengewässerverordnung* (OGewV) / EU Water Framework Directive (WFD) compliance certifications or drinking water standards.

---

## Quick Start

1. Create and activate the reproducible environment from the repository root:
   ```bash
   mamba env create -f environment.yml
   mamba activate wrr-proj
   ```
   *(If you use `conda` instead of `mamba`, replace `mamba` with `conda`.)*

2. Prepare the Neckar station metadata (`data/neckar_stations.csv`) and demonstration dataset (`data/neckar_water_quality_demo.csv`):
   ```bash
   python -m wrr.scripts.prepare_data
   ```
   - Optional live refresh of official LUBW NIZ station metadata:
     ```bash
     python -m wrr.scripts.prepare_data --fetch-live
     ```
   - Import a real CSV exported from LUBW UDO without changing any analysis code:
     ```bash
     python -m wrr.scripts.prepare_data --input-csv path/to/real_lubw_export.csv
     python -m wrr.scripts.run_analysis --input-csv data/neckar_water_quality_real.csv
     ```

3. Run the full analysis, table export, figure generation, and GIS station map:
   ```bash
   python -m wrr.scripts.run_analysis
   ```
   On Linux/macOS (or Windows with GNU `make`), you can also use `make data`, `make build`, `make test`, `make test-all`, `make lint`, and `make fmt`.

---

## Repository Structure

```text
.
├── environment.yml              # Conda-forge environment (Python 3.14 + GDAL/GeoPandas)
├── pyproject.toml               # Editable package configuration for src/wrr/
├── Makefile                     # Pipeline commands (data, build, test, lint, fmt)
├── ruff.toml                    # Ruff linting and formatting rules
├── data/
│   ├── README.md                # Official LUBW NIZ/UDO investigation, provenance & checksums
│   ├── neckar_stations.csv      # Generated (untracked): 17 official LUBW Neckar stations
│   └── neckar_water_quality_demo.csv  # Generated (untracked): 18 synthetic demo samples
├── gdal/
│   └── README.md                # Log of GDAL/OSR CRS transformations and GeoPackage output
├── notebooks/
│   ├── project-definition-TEMPLATE.ipynb  # Project definition, scope, and thresholds
│   └── results-report.ipynb     # Narrative report calling src/wrr/ functions
├── prompts/
│   └── AI_DIARY_TEMPLATE.md     # Collaboration log of AI prompts, checks, and verification
├── results/                     # Generated tables & GeoPackage (gitignored except .gitkeep)
├── figures/                     # Generated plots & station map (gitignored except .gitkeep)
├── src/wrr/
│   ├── standard_step.py         # Preserved 1D open-channel hydraulics helpers
│   ├── gdal_utils.py            # Preserved starter raster/profile helpers
│   ├── water_quality.py         # CSV loading (English/German/LUBW), validation, stats, anomalies
│   ├── classification.py        # Educational threshold classification (Good/Acceptable/Poor/Incomplete)
│   ├── plotting.py              # Time series, classification breakdown, station comparison, profile
│   ├── gis_stations.py          # GDAL/OSR reprojection (EPSG:4326 -> EPSG:25832), GeoPackage & map
│   └── scripts/
│       ├── prepare_data.py      # Prepares station metadata and demo/real water quality CSVs
│       └── run_analysis.py      # End-to-end CLI pipeline writing results/ and figures/
└── tests/
    ├── test_standard_step.py    # Preserved hydraulics unit tests (light)
    ├── test_gdal_utils.py       # Preserved raster sampling test (heavy)
    ├── test_water_quality.py    # Unit tests for loading, thresholds, stats, anomalies (light)
    └── test_gis_stations.py     # Unit tests for GDAL/OSR reprojection & GeoPackage export (heavy)
```

---

## Educational Thresholds & Classification Logic

| Parameter | Unit | Good | Acceptable | Poor | Invalid (`Incomplete`) |
|---|---|---|---|---|---|
| `ph` | `-` | `6.5 <= pH <= 8.5` | `6.0 <= pH < 6.5` or `8.5 < pH <= 9.0` | `pH < 6.0` or `pH > 9.0` | `< 0`, `> 14`, or missing |
| `water_temp_c` | `°C` | `0.0 <= T <= 20.0` | `20.0 < T <= 25.0` | `T > 25.0` | `< 0`, `> 40`, or missing |
| `turbidity_ntu` | `NTU / FNU` | `0.0 <= Turb <= 10.0` | `10.0 < Turb <= 25.0` | `Turb > 25.0` | `< 0`, `> 2000`, or missing |
| `dissolved_oxygen_mg_l` | `mg/L` | `DO >= 7.0` | `5.0 <= DO < 7.0` | `0.0 <= DO < 5.0` | `< 0`, `> 25`, or missing |

- **Overall Sample Classification**:
  - **`Incomplete`**: Assigned if any of the four parameters is missing or physically invalid.
  - **`Poor` / `Acceptable` / `Good`**: Worst-case rating across all four valid parameters (`Poor` > `Acceptable` > `Good`).

---

## Outputs Produced by `run_analysis.py`

- **Tables (`results/`)**:
  - `classified_samples.csv` — Per-parameter and overall classification for each sample.
  - `parameter_summary.csv` — Valid sample counts, mean, standard deviation, min, median, and max.
  - `station_summary.csv` — Per-station means and valid counts.
  - `abnormal_measurements.csv` — Flagged missing values, invalid sensor faults, and statistical outliers (`|z| >= 2.0`).
  - `summary_report.md` — Formatted Markdown overview of all tables.
  - `neckar_stations.gpkg` — GeoPackage (`EPSG:25832`) containing `neckar_stations` and `neckar_corridor`.
- **Figures (`figures/`)**:
  - `water_quality_timeseries.png` — Multi-station time series with shaded threshold bands.
  - `classification_summary.png` — Overall sample counts and parameter-level rating breakdown.
  - `station_comparison.png` — Upstream-to-downstream station mean comparisons.
  - `neckar_stations_map.png` — Metric GIS map (`EPSG:25832`) of all 17 LUBW Neckar stations linked to study metrics.

---

## Testing & Code Quality

```bash
pytest -m "not heavy"        # Fast light tests (hydraulics + core water quality)
pytest                       # All tests including GDAL/GeoPandas GIS checks
ruff check .                 # Lint check
ruff format --check .        # Format check
```
