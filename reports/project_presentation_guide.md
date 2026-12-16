# Presentation & Study Guide: Water Quality Monitoring and Analysis Using Python (Neckar River)

**Purpose:** Concise oral presentation plan, code-walkthrough cheat sheet, and rapid-fire lecturer Q&A prep based strictly on the actual `wrr` repository implementation.

---

## 1. Elevator Pitch (30-Second Summary)

> *"My project builds a modular Python pipeline inside the `wrr` starter template to monitor and screen freshwater quality along the Neckar River in Baden-Württemberg. Using real official LUBW NIZ station metadata (17 stations, 6 actively measuring pH, water temperature, turbidity, and dissolved oxygen) paired with a reproducible 18-sample demonstration CSV, the program validates measurements against physical bounds, flags abnormal readings and statistical outliers, classifies every sample as `Good`, `Acceptable`, `Poor`, or `Incomplete` using educational thresholds, exports CSV/Markdown tables and Matplotlib figures, maps all stations in UTM Zone 32N (`EPSG:25832`) via GDAL/OSR and GeoPandas, and verifies everything with 34 automated `pytest` tests and Ruff checks."*

---

## 2. Suggested 10-Slide Presentation Outline

| Slide | Title | Key Points to Say Out Loud | Visual / File to Show |
|---|---|---|---|
| **1** | **Title & Motivation** | Neckar River case study; why pH, temperature, turbidity, and DO matter together (summer heatwaves, oxygen depletion, storm sediment). | Title + Scope Disclaimer |
| **2** | **LUBW Data Investigation** | Investigated LUBW NIZ & UDO: found 17 Neckar stations (`EPSG:4326`), 6 active 4-parameter stations; explained `FNU` vs `NTU` and why real NIZ station metadata is paired with 18 `synthetic_demo` samples. | `data/neckar_stations.csv` & `data/README.md` |
| **3** | **Repository & Environment** | Kept `src/wrr/` template intact (`standard_step.py`, `gdal_utils.py`); Python 3.14 (`wrr-proj` Conda env), `environment.yml`, `pyproject.toml`, `ruff.toml`. | Repo tree diagram |
| **4** | **Educational Thresholds** | Explain why threshold screening (`Good`, `Acceptable`, `Poor`, `Incomplete`) was chosen over CCME WQI, and clarify it is educational (not OGewV/drinking water). | Threshold table (`src/wrr/classification.py`) |
| **5** | **Data Processing Pipeline** | Raw CSV → auto-detect `,`/`;` & `<LOD` → `PHYSICAL_BOUNDS` validation → parameter classification → z-score outliers → overall worst-case rating → export. | Flowchart |
| **6** | **Code Walkthrough (`src/wrr/`)** | Explain `WaterQualitySample` dataclass, `validate_parameter_value()`, `classify_parameter()`, `classify_sample()`, and `detect_abnormal_measurements()`. | Code excerpts |
| **7** | **Results: Tables & Anomalies** | 18 samples: **6 Good (33.3%), 5 Acceptable (27.8%), 4 Poor (22.2%), 3 Incomplete (16.7%)**; 6 abnormal flags (1 missing, 2 invalid faults, 3 z-score outliers). | `results/summary_report.md` |
| **8** | **Visualizations** | Walk through time-series threshold bands (June turbidity spike, August heat + low DO) and classification stacked bars. | `figures/water_quality_timeseries.png` & `classification_summary.png` |
| **9** | **GIS Integration (`EPSG:25832`)** | Explain `EPSG:4326` → `EPSG:25832` using `osgeo.osr` (`OAMS_TRADITIONAL_GIS_ORDER`), GeoPackage layers (`results/neckar_stations.gpkg`), and station map. | `figures/neckar_stations_map.png` |
| **10** | **Testing, Limitations & Future Work** | 31 light tests + 3 heavy GIS/raster tests = **34 passed**; Ruff 0 errors; notebooks executed; future work: real LUBW UDO multi-year CSVs, conductivity, AWGN river network. | `pytest` output & `results-report.ipynb` |

---

## 3. Numbers & Thresholds Cheat Sheet (Memorize for Q&A)

### Educational Thresholds (`src/wrr/classification.py`)
- **pH (`-`)**: Good `6.5–8.5` | Acceptable `6.0–6.5` or `8.5–9.0` | Poor `< 6.0` or `> 9.0` | Physical bounds `[0, 14]`
- **Water Temperature (`°C`)**: Good `0–20` | Acceptable `20–25` | Poor `> 25` | Physical bounds `[0, 40]`
- **Turbidity (`FNU/NTU`)**: Good `0–10` | Acceptable `10–25` | Poor `> 25` | Physical bounds `[0, 2000]`
- **Dissolved Oxygen (`mg/L`)**: Good `>= 7.0` | Acceptable `5.0–7.0` | Poor `< 5.0` | Physical bounds `[0, 25]`

### Key Results (`data/neckar_water_quality_demo.csv`, $n = 18$)
- **Overall Counts**: `Good = 6` (33.3%), `Acceptable = 5` (27.8%), `Poor = 4` (22.2%), `Incomplete = 3` (16.7%).
- **Valid Parameter Means**: pH `7.965` ($n=17$), Temp `18.906 °C` ($n=18$), Turbidity `11.829 FNU` ($n=17$), DO `7.935 mg/L` ($n=17$).
- **Abnormal Flags (6 total)**:
  - Missing (`1`): `NQ-013` (Hofen, missing DO) → `Incomplete`
  - Invalid sensor faults (`2`): `NQ-014` (`pH = -1.2`), `NQ-015` (`turbidity = -3.5`) → `Incomplete`
  - Statistical outliers ($|z| \ge 2.0$, `3`): `NQ-006` (`28.4` FNU, $z=+2.08$), `NQ-007` (`31.2` FNU, $z=+2.43$), `NQ-012` (`pH = 8.7`, $z=+2.01$).

---

## 4. Code-Walkthrough Cheat Sheet (How to Explain Each Module)

1. **`src/wrr/water_quality.py`**:
   - Uses `@dataclass(frozen=True)` for `StationInfo` and `WaterQualitySample` (clean, immutable records).
   - `load_water_quality_csv()` handles real German CSV quirks automatically (`;` delimiter, decimal commas, German headers like `Wassertemperatur` via `COLUMN_ALIASES`, `<0.5` → `0.25`).
   - `get_valid_values()` filters out `None` and out-of-range faults before calling `np.mean()`, `np.std(..., ddof=1)`, `np.min()`, `np.median()`, `np.max()`.
2. **`src/wrr/classification.py`**:
   - `classify_parameter()` checks `validate_parameter_value()` first, then applies threshold `if/elif` rules.
   - `classify_sample()` uses `Invalid` → `Incomplete` first, then worst-case (`Poor` > `Acceptable` > `Good`).
3. **`src/wrr/plotting.py`**:
   - Preserves `plot_profile()`. Adds `plot_parameter_timeseries()`, `plot_classification_summary()`, and `plot_station_comparison()`.
4. **`src/wrr/gis_stations.py`**:
   - `transform_point_with_osr()` uses `osgeo.osr.SpatialReference` + `CoordinateTransformation` (`EPSG:4326` → `EPSG:25832`) with `OAMS_TRADITIONAL_GIS_ORDER`.
   - `UPSTREAM_TO_DOWNSTREAM_ORDER` orders the 17 stations correctly along the river (`Rockenau` before `Neckargemünd`) so the corridor polyline does not zig-zag.
5. **`src/wrr/scripts/prepare_data.py` & `run_analysis.py`**:
   - Entry points runnable with `python -m wrr.scripts.prepare_data` and `python -m wrr.scripts.run_analysis` (plus `--input-csv` for real LUBW exports).

---

## 5. Live Demo Commands (Verified Working)

```powershell
# 1. Activate environment
conda activate wrr-proj

# 2. Generate station metadata and demo CSV
python -m wrr.scripts.prepare_data

# 3. Run full analysis, tables, plots, and GIS map
python -m wrr.scripts.run_analysis

# 4. Run light tests vs. all tests (with GDAL/GeoPandas)
pytest -m "not heavy"
pytest

# 5. Run code style checks
ruff check .
ruff format --check .
```

---

## 6. Top 10 Rapid-Fire Lecturer Questions

1. **"Are your 18 water quality values real LUBW measurements?"**
   *No.* The 17 station coordinates and parameter flags in `data/neckar_stations.csv` are real LUBW NIZ records, while the 18 time-series rows are explicitly labeled `synthetic_demo` because NIZ series need an `X-Build-Sig` header and UDO requires browser export.
2. **"How would you run this on real data tomorrow?"**
   Export a CSV from LUBW UDO and pass `--input-csv path/to/file.csv` to `prepare_data.py` and `run_analysis.py`. No core code changes are needed.
3. **"Why did `NQ-014` (`pH = -1.2`) not pull down your mean pH?"**
   Because `get_valid_values()` filters through `validate_parameter_value()` (`PHYSICAL_BOUNDS["ph"] = (0.0, 14.0)`), excluding `-1.2` from statistics while flagging it in `abnormal_measurements.csv`.
4. **"Why is `NQ-013` rated `Incomplete` instead of `Good`?"**
   Its dissolved oxygen cell is empty (`None` → `Invalid`), and `classify_sample()` gives `Incomplete` top priority whenever any required parameter is missing or invalid.
5. **"Why does `water_quality.py` avoid importing `pandas` or `geopandas`?"**
   So the 31 light tests run in GitHub Actions `lint-and-light-tests` (`pip install -e .[dev]`) without needing the 1+ GB Conda geo stack.
6. **"Why did you reproject `EPSG:4326` to `EPSG:25832`?"**
   `EPSG:4326` is in angular degrees, whereas `EPSG:25832` (ETRS89 / UTM Zone 32N) provides metric Easting/Northing coordinates (`m`) appropriate for Baden-Württemberg.
7. **"What does `SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)` do?"**
   It forces GDAL 3+ OSR to interpret inputs as `(longitude, latitude)` instead of `(latitude, longitude)`, avoiding swapped-axis projection bugs.
8. **"Why is `FNU` noted next to `NTU`?"**
   LUBW online turbidity sensors report `FNU` (ISO 7027 infrared scatter), which is calibrated 1:1 with formazin like `NTU` but uses an infrared light source.
9. **"What is the difference between your thresholds and official German OGewV?"**
   Mine are simplified educational screening rules; OGewV evaluates multi-year ecological biology and river-type-specific chemical norms.
10. **"What would you add next if extending this project?"**
    Multi-year real LUBW UDO CSV series, electrical conductivity (`lf`), oxygen percent saturation, Seasonal Mann–Kendall trend tests, and the official LUBW AWGN river polyline shapefile.
