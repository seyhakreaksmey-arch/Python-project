# Water Quality Monitoring and Analysis Using Python – A Case Study of the Neckar River, Baden-Württemberg, Germany

**Course:** Python Programming for Water Resources Engineering and Research
**Institution:** University of Stuttgart
**Project Package:** `wrr` (Version `0.0.1`, Python `3.14`)
**Study Area:** Neckar River, Baden-Württemberg, Germany
**Report Date:** December 12, 2026
**Scope Notice:** Educational freshwater monitoring, threshold-based screening, anomaly detection, and station-level GIS mapping (not official German OGewV / EU WFD regulatory compliance or drinking water certification).

---

## Table of Contents

- [Chapter 1. Introduction](#chapter-1-introduction)
- [Chapter 2. Project Environment and Development Setup](#chapter-2-project-environment-and-development-setup)
- [Chapter 3. Data Collection and Preparation](#chapter-3-data-collection-and-preparation)
- [Chapter 4. Methodology and Water Quality Assessment](#chapter-4-methodology-and-water-quality-assessment)
- [Chapter 5. Python Program Implementation](#chapter-5-python-program-implementation)
- [Chapter 6. Data Visualization and Graphical Outputs](#chapter-6-data-visualization-and-graphical-outputs)
- [Chapter 7. Geospatial Analysis and GIS Integration](#chapter-7-geospatial-analysis-and-gis-integration)
- [Chapter 8. Results and Discussion](#chapter-8-results-and-discussion)
- [Chapter 9. Testing and Quality Assurance](#chapter-9-testing-and-quality-assurance)
- [Chapter 10. How to Run and Use the Program](#chapter-10-how-to-run-and-use-the-program)
- [Chapter 11. Limitations and Recommendations](#chapter-11-limitations-and-recommendations)
- [Chapter 12. Conclusion](#chapter-12-conclusion)
- [Understanding My Python Project: Questions and Answers](#understanding-my-python-project-questions-and-answers)
- [Glossary of Python Programming and Water Engineering Terms](#glossary-of-python-programming-and-water-engineering-terms)
- [References and Bibliography](#references-and-bibliography)

---

## Chapter 1. Introduction

### 1.1 Background of Water Quality Monitoring
Freshwater rivers are dynamic physical, chemical, and biological systems whose condition varies continuously across seasons, hydrological events (storms, droughts, heatwaves), and human land-use pressures (urban wastewater discharges, industrial cooling water, agricultural runoff, and river impoundment). Systematic water quality monitoring measures key physicochemical indicators over space and time so engineers and environmental agencies can detect stress events early, distinguish natural seasonal variability from pollution or sensor faults, and support sustainable river-basin management.

### 1.2 Importance of Freshwater Quality Monitoring in Water Resources Engineering
In water resources engineering, quantity (discharge, water level, flow velocity) and quality are tightly coupled. Low-flow conditions reduce dilution capacity and slow reaeration, whereas high water temperatures simultaneously lower the saturation solubility of dissolved oxygen and accelerate biological oxygen demand. Storm runoff mobilizes fine sediments and particulate pollutants, increasing turbidity. Without quantitative monitoring and automated screening, engineers cannot evaluate habitat suitability for aquatic life, plan river aeration or thermal discharge limits, or maintain reliable sensor networks.

### 1.3 Why Python Is Useful for Water Quality Data Processing and Analysis
Python is widely used in modern water resources research because it combines readable syntax with a mature scientific and geospatial ecosystem:
- **Reproducible automation**: Scripts can ingest CSV files, validate bounds, classify observations, and export tables and figures identically on any machine.
- **Data resilience**: Python makes it straightforward to handle real-world environmental data issues such as missing observations, German/English CSV formatting differences (`;` vs `,` delimiters, decimal commas), and censored below-detection-limit strings (`<0.5`).
- **Numerical & visual integration**: `numpy`, `pandas`, and `matplotlib` provide vectorized statistics and publication-quality plots within a single workflow.
- **Geospatial interoperability**: `geopandas`, `shapely`, `pyproj`, and `gdal` (`osgeo.osr`) connect station coordinates directly to metric map projections and GIS vector formats such as GeoPackage (`.gpkg`).
- **Automated verification**: `pytest` and `ruff` ensure mathematical rules and code style remain reliable as the codebase evolves.

### 1.4 Introduction to the Neckar River Case Study
The **Neckar River** is a major tributary of the Rhine flowing through Baden-Württemberg, Germany, passing major urban, agricultural, and industrial corridors including Tübingen, Stuttgart, Ludwigsburg, Heilbronn, Heidelberg, and Mannheim. Much of the navigable middle and lower Neckar is regulated by weirs and locks (*Staustufen*), making the river particularly sensitive to summer warming, thermal stress, and dissolved-oxygen depletion in impounded reaches during low-flow periods.

Water quality across the Neckar is monitored by the **Landesanstalt für Umwelt Baden-Württemberg (LUBW)** through its online monitoring stations (reported in near-real-time via the *Niedrigwasser-Informationszentrum*, **NIZ**) and its historical environmental database (*Umwelt-Daten und -Karten Online*, **UDO 4.0**).

### 1.5 Problem Statement
Raw river monitoring datasets—whether exported from environmental portals or collected from continuous sensor probes—cannot be interpreted directly without structured processing. Analysts must address:
1. Heterogeneous CSV formats (comma vs. semicolon delimiters, German decimal commas, missing values, and censored `<LOD` readings).
2. Sensor glitches and physically implausible readings (such as negative pH or negative turbidity) that corrupt summary statistics if not filtered.
3. Parameter-by-parameter evaluation against clear freshwater thresholds and transparent aggregation into overall sample ratings.
4. Spatial linkage between tabular measurements and monitoring station coordinates in a metric Coordinate Reference System (CRS).

### 1.6 Project Objectives
This project was designed to fulfill the following concrete objectives within the existing `wrr` repository architecture:
1. **Investigate official LUBW Neckar monitoring resources** (NIZ and UDO) to identify stations measuring pH, water temperature, turbidity, and dissolved oxygen, verify their coordinates and units, and document data access limitations.
2. **Prepare a clean, reproducible dataset** combining verified official LUBW station metadata (`data/neckar_stations.csv`) with an 18-sample synthetic demonstration time series (`data/neckar_water_quality_demo.csv`), while supporting direct import of real CSV exports without modifying core functions.
3. **Implement modular Python analysis and threshold-based classification** (`src/wrr/water_quality.py` and `src/wrr/classification.py`) classifying each parameter as `Good`, `Acceptable`, `Poor`, or `Invalid`, and each sample as `Good`, `Acceptable`, `Poor`, or `Incomplete`.
4. **Generate summary tables and detect abnormal measurements** (`src/wrr/scripts/run_analysis.py` writing CSV and Markdown tables under `results/`).
5. **Produce clear graphical visualizations** (`src/wrr/plotting.py` writing PNG charts under `figures/`).
6. **Integrate a focused GIS component** (`src/wrr/gis_stations.py`) using GDAL/OSR and GeoPandas to project station locations from `EPSG:4326` to `EPSG:25832`, export a GeoPackage (`results/neckar_stations.gpkg`), and render a Neckar station map (`figures/neckar_stations_map.png`).
7. **Verify correctness and code quality** using `pytest` unit tests (light and heavy markers), `ruff`, and executable Jupyter notebooks.

### 1.7 Project Scope and Limitations
- **Educational screening scope**: Thresholds classify freshwater status into `Good`, `Acceptable`, `Poor`, and `Incomplete` for educational monitoring; they are **not** official German *Oberflächengewässerverordnung* (OGewV) or EU Water Framework Directive (WFD) legal status assessments, nor drinking-water compliance standards.
- **Data scope**: Monitoring station metadata (`data/neckar_stations.csv`) are real official LUBW NIZ records, whereas the 18 time-series observations (`data/neckar_water_quality_demo.csv`) are explicitly labeled synthetic demonstration data because LUBW NIZ multi-week series require a portal signature header (`X-Build-Sig`) and UDO requires interactive browser filtering.
- **GIS scope**: Focused intentionally on station coordinates, CRS transformation, attribute linkage, and a schematic corridor map; complex DEM processing, catchment delineation, and land-cover modeling were deliberately excluded at this stage.

### 1.8 Engineering Relevance of the Four Selected Parameters
- **pH (`-`)**: Controls chemical speciation (e.g., toxic un-ionized ammonia $\text{NH}_3$ vs. $\text{NH}_4^+$), carbonate buffering, and physiological tolerance of fish and macroinvertebrates.
- **Water Temperature (`°C`)**: Governs aquatic metabolism, microbial reaction rates, and oxygen solubility; high summer temperatures cause direct thermal stress in river ecosystems.
- **Turbidity (`FNU` / `NTU`)**: Quantifies light scattering by suspended sediment, clay, silt, and plankton; spikes indicate storm runoff, bank erosion, or sediment resuspension.
- **Dissolved Oxygen (`mg/L`)**: Essential for aerobic respiration of fish and benthic organisms as well as self-purification; oxygen depletion during warm low-flow periods represents one of the primary ecological risks on the regulated Neckar River.

### 1.9 Expected Contributions and Outputs
Running the implemented pipeline produces:
- Cleaned input datasets under `data/` (`neckar_stations.csv`, `neckar_water_quality_demo.csv`).
- Five tabular/text summaries and one two-layer GeoPackage under `results/`.
- Four publication-style PNG figures under `figures/`.
- Automated light (`31` tests) and full (`34` tests) verification suites under `tests/`.
- Documented Jupyter notebooks (`notebooks/project-definition-TEMPLATE.ipynb`, `notebooks/results-report.ipynb`).

---

## Chapter 2. Project Environment and Development Setup

### 2.1 Overview of the Existing Starter Repository
The project is built inside a starter template titled **Open Python for WRR Data Project** (`README.md`, package `wrr` v0.0.1). The template enforces professional engineering separation: **reusable functions and modules live in `src/wrr/`, pipeline entry points live in `src/wrr/scripts/`, verification lives in `tests/`, and narrative reporting lives in `notebooks/`**. All existing starter hydraulics (`src/wrr/standard_step.py`), raster helpers (`src/wrr/gdal_utils.py`), and `plot_profile()` (`src/wrr/plotting.py`) were preserved intact.

### 2.2 Repository Structure and Folder Purposes

```text
python-project-template/
├── .github/workflows/ci.yml   # GitHub Actions: light CI (lint + non-heavy tests) & full conda CI
├── .pre-commit-config.yaml    # Pre-commit hooks (Ruff lint/format, >5 MB file guard, whitespace)
├── environment.yml            # Reproducible conda-forge environment ('wrr-proj', Python 3.14)
├── pyproject.toml             # Packaging metadata (src/ layout, [dev] extras, pytest markers)
├── Makefile                   # Pipeline shortcuts (data, build, test, test-all, lint, fmt, clean)
├── ruff.toml                  # Linting & formatting configuration (line-length=100, py314)
├── README.md                  # Main project documentation and quick start
├── data/                      # Untracked local CSV inputs + tracked provenance log (data/README.md)
├── figures/                   # Untracked generated PNG plots (gitignored except .gitkeep)
├── gdal/                      # Tracked GDAL/CRS command & transformation log (gdal/README.md)
├── notebooks/                 # Project definition & results report Jupyter notebooks
├── prompts/                   # Mandatory AI collaboration diary (AI_DIARY_TEMPLATE.md)
├── reports/                   # Technical implementation report & presentation study guide
├── results/                   # Untracked CSV/Markdown/GPKG outputs (gitignored except .gitkeep)
├── src/wrr/                   # Installable 'wrr' Python package
│   ├── __init__.py
│   ├── standard_step.py       # Preserved 1D open-channel hydraulics module
│   ├── gdal_utils.py          # Preserved starter geospatial raster helpers
│   ├── water_quality.py       # CSV import, physical validation, stats, anomaly detection
│   ├── classification.py      # Educational threshold classification rules & sample rating
│   ├── plotting.py            # Hydraulics profile + water quality Matplotlib visualizations
│   ├── gis_stations.py        # GDAL/OSR reprojection, GeoPackage export, Neckar station map
│   └── scripts/
│       ├── prepare_data.py    # Generates/validates station metadata & water quality CSVs
│       └── run_analysis.py    # End-to-end CLI pipeline producing results/ and figures/
└── tests/                     # Automated pytest suite
    ├── test_standard_step.py  # Preserved 1D hydraulics tests (4 light tests)
    ├── test_gdal_utils.py     # Preserved raster sampling test (1 heavy test)
    ├── test_water_quality.py  # Core water quality & classification tests (27 light tests)
    └── test_gis_stations.py   # GDAL/OSR & GeoPackage integration tests (2 heavy tests)
```

### 2.3 Python Version and Environment Management
- **Python Version**: The repository specifies `python=3.14` in `environment.yml` and `requires-python = ">=3.14"` in `pyproject.toml`. Local execution was verified using **Python 3.14.10** inside the `wrr-proj` Conda environment.
- **Environment Manager**: **Miniforge (`mamba`)** or **Anaconda/Miniconda (`conda`)** using the `conda-forge` channel. Geospatial C/C++ libraries (`gdal`, `rasterio`, `geopandas`, `pyproj`) are installed from `conda-forge` because binary compilation via `pip` on Windows is error-prone.

### 2.4 Explanation of `environment.yml`
`environment.yml` defines the reproducible environment named `wrr-proj`:
- **Channel**: `conda-forge` (ensures ABI compatibility across GDAL, PROJ, GEOS, NumPy, and Python 3.14).
- **Scientific core**: `numpy`, `pandas`, `scipy`, `matplotlib`.
- **Notebooks**: `jupyterlab`.
- **Geospatial stack**: `geopandas`, `shapely`, `pyproj`, `rasterio`, `rioxarray`, `gdal`, `xarray`, `dask`.
- **Developer tools**: `pytest`, `ruff=0.16`, `pre-commit`, `pip`.
- **Editable self-install**: `-e .` under `pip:` installs `src/wrr` in editable mode so `import wrr` works from any directory or notebook without manually adjusting `PYTHONPATH`.

### 2.5 Explanation of `pyproject.toml`
`pyproject.toml` configures `setuptools` with `package-dir = { "" = "src" }` and package discovery `include = ["wrr*"]`. Notably:
- `dependencies = []` is intentionally empty so `pip install` does not attempt to pull GDAL or rasterio from PyPI.
- `[project.optional-dependencies]` defines `dev = ["numpy", "pytest", "ruff>=0.16,<0.17", "pre-commit"]`. This allows the fast GitHub Actions job (`lint-and-light-tests` in `.github/workflows/ci.yml`) to run `pip install -e .[dev]` and execute `pytest -m "not heavy"` without downloading the ~1+ GB geospatial stack.
- `[tool.pytest.ini_options]` registers the `heavy` marker (`heavy: needs the full geospatial stack (GDAL/rasterio); skipped in light CI`).

### 2.6 Required Python Libraries and Their Purposes

| Library | Source | Purpose in This Project |
|---|---|---|
| `csv`, `math`, `pathlib`, `dataclasses`, `argparse`, `hashlib`, `urllib.request`, `json`, `datetime` | Python 3.14 Standard Library | CSV reading/writing, data structures, path handling, CLI parsing, SHA-256 verification, optional live LUBW metadata fetch, timestamp parsing |
| `numpy` | `conda-forge` & `[dev]` | Vectorized statistical calculations (`mean`, `std`, `min`, `median`, `max`) and array sorting/indexing |
| `pandas` | `conda-forge` | Interactive tabular inspection and DataFrame display inside `notebooks/results-report.ipynb` |
| `matplotlib` | `conda-forge` | Headless (`Agg`) generation of time-series, classification, station comparison, and map figures |
| `geopandas` & `shapely` | `conda-forge` | Point and polyline GeoDataFrames, CRS reprojection (`to_crs`), GeoPackage I/O, and map plotting |
| `gdal` (`osgeo.osr`) | `conda-forge` | Explicit EPSG spatial reference creation and coordinate transformation (`EPSG:4326` → `EPSG:25832`) |
| `pytest` | `conda-forge` & `[dev]` | Automated unit testing with parametrization, temporary directories (`tmp_path`), and `heavy` markers |
| `ruff` (`0.16`) | `conda-forge` & `[dev]` | Single fast tool for linting (`E`, `W`, `F`, `I`, `UP`, `B`, `NPY`) and formatting (`line-length = 100`) |

### 2.7 Git, Pre-Commit, and Continuous Integration Roles
- **Git & `.gitignore`**: Tracks source code, tests, notebooks, and documentation (`data/README.md`, `gdal/README.md`), while ignoring large/regenerable artifacts (`data/*`, `results/*`, `figures/*`, `__pycache__/`).
- **`.pre-commit-config.yaml`**: Automatically runs `ruff-check --fix`, `ruff-format`, `check-added-large-files` (`--maxkb=5000`), `end-of-file-fixer`, and `trailing-whitespace` before commits.
- **`.github/workflows/ci.yml`**: Runs two CI jobs on every push/PR: `lint-and-light-tests` (Ruff + `pytest -m "not heavy"`) and `full-tests` (micromamba with `environment.yml` + full `pytest`).

### 2.8 Installing, Activating, and Executing the Project
1. Create the environment once from the repository root:
   ```bash
   mamba env create -f environment.yml
   mamba activate wrr-proj
   ```
   On Windows Anaconda Prompt, substitute `conda` for `mamba`.
2. Prepare data and run the full pipeline:
   ```bash
   python -m wrr.scripts.prepare_data
   python -m wrr.scripts.run_analysis
   ```
   On Unix-like shells with `make`, `make data`, `make build`, `make test`, `make test-all`, `make lint`, and `make fmt` invoke the corresponding commands from `Makefile`.

---

## Chapter 3. Data Collection and Preparation

### 3.1 Study Area: Neckar River, Baden-Württemberg, Germany
The study corridor spans the Neckar River from its upper monitoring gauge at **Oberndorf** ($48.289861^\circ\text{N}, 8.577899^\circ\text{E}$) through the densely populated and regulated Stuttgart/Ludwigsburg/Heilbronn reaches (**Wendlingen**, **Hofen**, **Aldingen**, **Poppenweiler**, **Besigheim**, **Lauffen**, **Kochendorf**) down to its confluence with the Rhine at **Mannheim** ($49.494292^\circ\text{N}, 8.468707^\circ\text{E}$).

### 3.2 Data Sources and Responsible Organization
Two official portals operated by the **Landesanstalt für Umwelt Baden-Württemberg (LUBW)** were investigated:
1. **LUBW Niedrigwasser-Informationszentrum (NIZ) – Güteparameter**
   - Portal: `https://niz.baden-wuerttemberg.de/oberflaechengewaesser/gueteparameter`
   - Public station metadata JSON endpoint inspected: `https://inovum-services.de/gmb/md/v1/gewaesser;1.0.0?page[limit]=1000`
2. **LUBW Umwelt-Daten und -Karten Online (UDO 4.0) – Fließgewässergüte**
   - Portal: `https://udo.lubw.baden-wuerttemberg.de/`
   - Interactive web workbook providing historical online station time series and grab-sample chemistry tables via manual browser CSV/Excel export.

### 3.3 Monitoring Stations and Geographical Locations
Inspection of the public LUBW NIZ JSON directory identified **17 Neckar monitoring stations** (out of 135 total Baden-Württemberg stations in the directory). All coordinates are published in **WGS84 (`EPSG:4326`)**. Of these 17 stations, **7 stations** have sensors configured for all four required parameters (`temp`, `o2`, `pH`, `tr`), and **6 stations** were actively reporting non-empty readings for all four during inspection:

| Station ID | HVZ ID | Station Name | Operator | Latitude (°N) | Longitude (°E) | Temp | DO | pH | Turbidity (FNU) | Conductivity | All Four Active |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `112236` | `00439` | Oberndorf | RP Freiburg - DS Donaueschingen | 48.289861 | 8.577899 | Yes | No | No | No | No | No |
| `31942` | `00117` | Horb | RP Karlsruhe - DS Freudenstadt | 48.445978 | 8.706280 | Yes | No | No | No | No | No |
| `31940` | `00086` | Kirchentellinsfurt | RP Tübingen - DS Tübingen | 48.534809 | 9.133616 | Yes | No | No | No | No | No |
| `2875` | `00017` | Wendlingen | LUBW | 48.677322 | 9.371051 | Yes | Yes | Yes | Yes | Yes | Yes |
| **`2872`** | **`00013`** | **Hofen** | **LUBW** | **48.837673** | **9.223332** | **Yes** | **Yes** | **Yes** | **Yes** | **Yes** | **Yes (Study)** |
| `2871` | `00014` | Aldingen | LUBW | 48.866177 | 9.258256 | Yes | Yes | Yes | Yes | Yes | Yes |
| **`2870`** | **`00016`** | **Poppenweiler** | **LUBW** | **48.912706** | **9.247959** | **Yes** | **Yes** | **Yes** | **Yes** | **Yes** | **Yes (Study)** |
| `2868` | `00019` | Pleidelsheim | LUBW | 48.959160 | 9.196645 | Yes | Yes | Yes | No | Yes | No |
| **`2866`** | **`00018`** | **Besigheim** | **LUBW** | **49.002320** | **9.147202** | **Yes** | **Yes** | **Yes** | **Yes** | **Yes** | **Yes (Study)** |
| `2865` | `00010` | Lauffen | LUBW | 49.071874 | 9.160631 | Yes | Yes | No | No | No | No |
| `2863` | `00140` | Kochendorf | LUBW | 49.216485 | 9.208106 | Yes | Yes | Yes* | Yes* | Yes* | Configured (`pH`/`lf`/`tr` blank) |
| `2862` | `00141` | Gundelsheim | LUBW | 49.279992 | 9.155481 | Yes | Yes | Yes | No | Yes | No |
| `113997` | `09102` | Haßmersheim | WSA Neckar | 49.307052 | 9.149480 | Yes | No | No | No | No | No |
| `2861` | `00245` | Guttenbach | LUBW | 49.384119 | 9.075223 | Yes | Yes | Yes | No | Yes | No |
| `2860` | `00036` | Rockenau | LUBW | 49.431775 | 9.006080 | Yes | Yes | Yes | No | Yes | No |
| `2858` | `00098` | Neckargemünd | LUBW | 49.409968 | 8.778010 | Yes | Yes | Yes | No | Yes | No |
| **`2855`** | **`00009`** | **Mannheim** | **LUBW** | **49.494292** | **8.468707** | **Yes** | **Yes** | **Yes** | **Yes** | **Yes** | **Yes (Study)** |

### 3.4 Real Station Metadata vs. Synthetic Demonstration Time Series
To adhere strictly to scientific integrity ("do not invent missing observations or present synthetic measurements as real data"), the project separates real metadata from demonstration time series:
- **Real official metadata (`data/neckar_stations.csv`, SHA-256 `5f857e04...fb081`)**: Contains the exact 17 Neckar station records, IDs, operators, coordinates (`EPSG:4326`), and parameter flags verified from LUBW NIZ.
- **Synthetic demonstration time series (`data/neckar_water_quality_demo.csv`, SHA-256 `e90084d6...d1f5`)**: Because the open NIZ endpoint only exposes the latest reading without historical series (multi-week requests require a portal-issued `X-Build-Sig` header, and UDO requires interactive browser export), `prepare_data.py` generates **18 reproducible synthetic samples** (`NQ-001` through `NQ-018`) across four representative 4-parameter stations (**Hofen**, **Poppenweiler**, **Besigheim**, **Mannheim**) from `2025-05-10 10:00` to `2025-10-15 11:00`. Every row is explicitly tagged `data_origin = synthetic_demo`.

### 3.5 Parameters, Units, and CSV Structure
The four canonical parameters in `src/wrr/water_quality.py` (`PARAMETERS`) are:
1. `ph` — pH (`-`, dimensionless pH units)
2. `water_temp_c` — Water Temperature (`°C`)
3. `turbidity_ntu` — Turbidity (`FNU` in LUBW NIZ / `NTU` reference; note that ISO 7027 `FNU` and `NTU` share 1:1 formazin calibration)
4. `dissolved_oxygen_mg_l` — Dissolved Oxygen (`mg/L`)

Sample excerpt of `data/neckar_water_quality_demo.csv` (11 columns):

| sample_id | station_id | station_name | timestamp | ph | water_temp_c | turbidity_ntu | dissolved_oxygen_mg_l | turbidity_unit | data_origin | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| NQ-001 | 2872 | Hofen | 2025-05-10 10:00 | 7.7 | 14.2 | 6.8 | 10.1 | FNU | synthetic_demo | Spring baseflow |
| NQ-006 | 2870 | Poppenweiler | 2025-06-18 10:00 | 7.5 | 20.4 | 28.4 | 7.6 | FNU | synthetic_demo | Storm turbidity pulse |
| NQ-010 | 2870 | Poppenweiler | 2025-08-05 15:00 | 8.6 | 25.4 | 6.2 | 4.7 | FNU | synthetic_demo | Thermal stress and low DO |
| NQ-013 | 2872 | Hofen | 2025-09-12 10:00 | 7.8 | 18.2 | 8.5 | *(empty)* | FNU | synthetic_demo | Missing DO sensor reading |
| NQ-014 | 2870 | Poppenweiler | 2025-09-12 11:00 | -1.2 | 18.5 | 9.1 | 8.3 | FNU | synthetic_demo | Invalid negative pH sensor fault |

### 3.6 Data Preparation, Cleaning, and Validation Procedures
- **Preparation (`src/wrr/scripts/prepare_data.py`)**: Writes `data/neckar_stations.csv` (either from the cached verified snapshot `OFFLINE_NECKAR_STATIONS` or live via `--fetch-live`) and `data/neckar_water_quality_demo.csv`, or copies a user-supplied real CSV via `--input-csv`.
- **Flexible Import & Cleaning (`load_water_quality_csv`, `parse_numeric_value`)**:
  - Reads UTF-8 with optional BOM (`utf-8-sig`).
  - Auto-detects delimiter (`,` vs `;`) by comparing delimiter counts in the first 4096 bytes; when `;` is detected (typical of German Excel / LUBW UDO exports), `decimal_comma=True` automatically converts `7,8` to `7.8`.
  - Normalizes headers (`_normalize_header`) and maps German/English variants (`Messstelle`, `Wassertemperatur`, `pH-Wert`, `Truebung`, `Sauerstoffgehalt`, etc.) via `COLUMN_ALIASES`.
  - Converts empty strings, `"NA"`, `"nan"`, `"null"`, `"none"`, `"-"`, and `"n.a."` to `None`.
  - Converts below-detection-limit strings (`<0.5`) to `0.5 * limit` (`0.25`), a standard environmental screening convention.
- **Physical Bounds Validation (`validate_parameter_value`)**: Checks each measurement against `PHYSICAL_BOUNDS`:
  - `ph`: `[0.0, 14.0]`
  - `water_temp_c`: `[0.0, 40.0]` °C
  - `turbidity_ntu`: `[0.0, 2000.0]` NTU/FNU
  - `dissolved_oxygen_mg_l`: `[0.0, 25.0]` mg/L
  Values outside these ranges (such as `NQ-014` with `ph = -1.2` and `NQ-015` with `turbidity_ntu = -3.5`) or missing values (`NQ-013`) are rejected from valid statistics and flagged.

### 3.7 Dataset Limitations
1. LUBW NIZ online values for the last 6 weeks are unvalidated raw readings (`ungeprüfte Rohdaten`).
2. LUBW uses `FNU` (infrared 90° scatter, ISO 7027) rather than white-light `NTU`; while 1:1 comparable under formazin calibration, colored or coarse particulates can cause minor optical differences.
3. Only 6 active Neckar stations continuously measure all four parameters simultaneously.
4. The demonstration time series contains 18 synthetic samples rather than multi-year continuous LUBW hourly series.

---

## Chapter 4. Methodology and Water Quality Assessment

### 4.1 Water Quality Parameters and Abnormal Indicators
- **pH (`-`)**: Logarithmic measure of hydrogen-ion activity. Values below 6.0 (acidic) mobilize toxic metals and stress gill membranes; values above 9.0 (strongly alkaline, often triggered by intense algal photosynthesis consuming dissolved $\text{CO}_2$ during summer blooms) shift ammonium ($\text{NH}_4^+$) toward toxic unionized ammonia ($\text{NH}_3$).
- **Water Temperature (`°C`)**: Elevated river temperatures (> 20–25 °C) reduce oxygen saturation concentration, increase metabolic oxygen demand of aquatic organisms, and can trigger thermal stress or fish kills when compounded by warm industrial/power-plant cooling returns and low flow.
- **Turbidity (`NTU` / `FNU`)**: Optical proxy for suspended solids. Rapid increases (> 25 FNU/NTU) typically reflect heavy rainfall runoff, agricultural soil erosion, or bed resuspension, which clog fish gills, reduce light penetration, and transport particle-bound nutrients or pollutants.
- **Dissolved Oxygen (`mg/L`)**: Concentrations $\ge 7.0\text{ mg/L}$ support healthy riverine fish and macroinvertebrate communities; values between $5.0$ and $7.0\text{ mg/L}$ indicate moderate oxygen depletion; values $< 5.0\text{ mg/L}$ signal acute hypoxia risk (along the regulated Neckar, LUBW monitors oxygen closely to trigger emergency river aeration when levels fall critically low).

### 4.2 Educational Water Quality Thresholds
Rather than a composite weighted index (such as CCME WQI or Weighted Arithmetic WQI), the program applies transparent **threshold-based screening** defined in `src/wrr/classification.py` (`EDUCATIONAL_THRESHOLDS` and `classify_parameter`):

| Parameter | Unit | Good | Acceptable | Poor | Invalid (Triggers `Incomplete`) | Primary Reference Basis |
|---|---|---|---|---|---|---|
| `ph` | pH units | $6.5 \le \text{pH} \le 8.5$ | $6.0 \le \text{pH} < 6.5$ or $8.5 < \text{pH} \le 9.0$ | $\text{pH} < 6.0$ or $\text{pH} > 9.0$ (within $[0, 14]$) | $< 0.0$, $> 14.0$, or missing | Circumneutral freshwater aquatic life range (EU Freshwater Fish Directive 2006/44/EC; German OGewV guidance) |
| `water_temp_c` | °C | $0.0 \le T \le 20.0$ | $20.0 < T \le 25.0$ | $T > 25.0$ (within $[0, 40]$) | $< 0.0$, $> 40.0$, or missing | Warm-water/cyprinid river guidance; $> 25\,^\circ\text{C}$ indicates thermal stress (LUBW NIZ guidance) |
| `turbidity_ntu` | NTU / FNU | $0.0 \le \text{Turb} \le 10.0$ | $10.0 < \text{Turb} \le 25.0$ | $\text{Turb} > 25.0$ (within $[0, 2000]$) | $< 0.0$, $> 2000.0$, or missing | Educational suspended-sediment clarity bands (LUBW measures `FNU`) |
| `dissolved_oxygen_mg_l` | mg/L | $\text{DO} \ge 7.0$ (up to $25.0$) | $5.0 \le \text{DO} < 7.0$ | $0.0 \le \text{DO} < 5.0$ | $< 0.0$, $> 25.0$, or missing | Freshwater fish oxygenation threshold; $< 5.0\text{ mg/L}$ indicates hypoxia risk (EU Fish Directive / OGewV) |

**Distinction from Official Regulations**: Official German **OGewV (2016)** and **EU WFD** assessments evaluate multi-year biological quality elements (fish, macroinvertebrates, macrophytes, diatoms) alongside river-type-specific seasonal chemical standards (e.g., nutrients, temperature maxima by fish zone, and oxygen minima). Drinking-water regulations (*TrinkwV*) use much stricter turbidity standards (e.g., $\le 1.0\text{ NTU}$ at waterworks). The thresholds implemented here are intentionally simplified **educational surface-water screening bands**.

### 4.3 Data Processing and Assessment Method
Every execution of `python -m wrr.scripts.run_analysis` follows a deterministic seven-step pipeline:

```mermaid
flowchart LR
    A["Raw CSV Data<br/>(demo or LUBW/UDO export)"] --> B["Data Import<br/>load_water_quality_csv()"]
    B --> C["Physical Validation<br/>validate_parameter_value()"]
    C --> D["Parameter Assessment<br/>classify_parameter()"]
    C --> E["Summary Stats & Outliers<br/>z-score >= 2.0"]
    D --> F["Overall Sample Rating<br/>classify_sample()"]
    E --> G["Results Export<br/>CSV, Markdown, PNG, GPKG"]
    F --> G
```

For valid observations of each parameter (when sample count $n \ge 4$ and sample standard deviation $s > 0$), `detect_abnormal_measurements()` computes the **sample z-score**:

$$z_i = \frac{x_i - \bar{x}}{s}, \qquad \bar{x} = \frac{1}{n}\sum_{i=1}^{n} x_i, \qquad s = \sqrt{\frac{1}{n-1}\sum_{i=1}^{n}(x_i - \bar{x})^2}$$

Any valid reading satisfying $|z_i| \ge 2.0$ is flagged as a `statistical_outlier`, while missing or out-of-bounds readings are flagged as `missing` or `invalid_sensor_value` before statistics are computed.

### 4.4 Overall Water Quality Classification Algorithm
The function `classify_sample()` in `src/wrr/classification.py` applies a precautionary **worst-case ("one-out, all-out") rule** inspired by European river assessment practice:
1. Evaluate all four parameters independently via `classify_parameter()`.
2. If **any** parameter returns `Invalid` (missing or outside `PHYSICAL_BOUNDS`), the overall sample is **`Incomplete`** (even if other parameters are `Good` or `Poor`).
3. Else if **any** parameter is `Poor`, the overall sample is **`Poor`**.
4. Else if **any** parameter is `Acceptable`, the overall sample is **`Acceptable`**.
5. Else (all four parameters are `Good`), the overall sample is **`Good`**.

**Walkthrough with Actual Dataset Samples** (from `results/classified_samples.csv`):
- **`NQ-001` (Hofen, May 10)**: $\text{pH}=7.7$ (`Good`), $T=14.2\,^\circ\text{C}$ (`Good`), $\text{Turb}=6.8\text{ FNU}$ (`Good`), $\text{DO}=10.1\text{ mg/L}$ (`Good`) → Overall **`Good`** (`limiting_parameters = none`).
- **`NQ-005` (Hofen, June 18)**: $\text{pH}=7.6$ (`Good`), $T=19.4\,^\circ\text{C}$ (`Good`), $\text{Turb}=16.5\text{ FNU}$ (`Acceptable`), $\text{DO}=8.1\text{ mg/L}$ (`Good`) → Overall **`Acceptable`** (`limiting_parameters = turbidity_ntu`).
- **`NQ-010` (Poppenweiler, August 5)**: $\text{pH}=8.6$ (`Acceptable`), $T=25.4\,^\circ\text{C}$ (`Poor`), $\text{Turb}=6.2\text{ FNU}$ (`Good`), $\text{DO}=4.7\text{ mg/L}$ (`Poor`) → Overall **`Poor`** (`limiting_parameters = water_temp_c, dissolved_oxygen_mg_l`).
- **`NQ-013` (Hofen, September 12)**: $\text{DO}=\text{None}$ (`Invalid`) → Overall **`Incomplete`** (`limiting_parameters = dissolved_oxygen_mg_l`).
- **`NQ-014` (Poppenweiler, September 12)**: $\text{pH}=-1.2$ (`Invalid`, out of $[0, 14]$) → Overall **`Incomplete`** (`limiting_parameters = ph`).

---

## Chapter 5. Python Program Implementation

### 5.1 Package Architecture and Module Overview
All reusable logic resides in `src/wrr/` (`__init__.py` exports `standard_step`, `gdal_utils`, `plotting`, `water_quality`, `classification`, and `gis_stations`).

| Module Path | Purpose | Main Inputs | Main Outputs | Interacts With |
|---|---|---|---|---|
| `src/wrr/water_quality.py` | CSV import, cleaning, physical validation, statistics, outlier detection | CSV file paths (`str`/`Path`) | `list[WaterQualitySample]`, `list[StationInfo]`, summary dicts, anomaly dicts | Used by `classification.py`, `plotting.py`, `gis_stations.py`, `run_analysis.py` |
| `src/wrr/classification.py` | Educational threshold rules and sample-level ratings | `WaterQualitySample` objects | Status strings, classified row dicts, category counts | Imports `water_quality.py`; used by `plotting.py`, `run_analysis.py` |
| `src/wrr/plotting.py` | Matplotlib chart creation (plus preserved `plot_profile`) | Samples, classified rows, station summaries | `matplotlib.figure.Figure` & saved `.png` files | Imports `water_quality.py`, `classification.py`; used by `run_analysis.py` & report notebook |
| `src/wrr/gis_stations.py` | GDAL/OSR reprojection, GeoPackage export, Neckar station map | `list[StationInfo]`, summaries, classified rows | Reprojected `GeoDataFrame`, `.gpkg` file, map `.png` | Imports `water_quality.py`; used by `run_analysis.py` & report notebook |
| `src/wrr/scripts/prepare_data.py` | Creates station CSV & synthetic demo CSV (or copies real CSV) | Optional `--fetch-live` or `--input-csv` | `data/neckar_stations.csv`, `data/neckar_water_quality_demo.csv` | Called via CLI or automatically by `run_analysis.py` |
| `src/wrr/scripts/run_analysis.py` | Orchestrates end-to-end analysis, tables, plots, and GIS | `--input-csv`, `--stations-csv`, output dirs | Files in `results/` and `figures/` | Coordinates all modules above |
| `src/wrr/standard_step.py` | Preserved starter 1D open-channel hydraulics calculations | Hydraulic flow/channel scalars | Depths, Froude number, energy, profile | Tested by `tests/test_standard_step.py` |
| `src/wrr/gdal_utils.py` | Preserved starter raster/profile helpers | GeoTIFFs, polygons, `LineString` | Sampled elevation profiles / rasters | Tested by `tests/test_gdal_utils.py` |

### 5.2 Core Python Language Features Used Across the Project
- **Data Types & Structures**:
  - `dataclass(frozen=True)`: `StationInfo`, `WaterQualitySample`, and `ThresholdSummary` group related fields with type safety and immutability.
  - **Dictionaries (`dict`)**: Used for fast O(1) lookup (`COLUMN_ALIASES`, `PHYSICAL_BOUNDS`, `summary_by_name`, `stats_by_param`) and tabular row representation prior to CSV export.
  - **Lists & Tuples**: `list[WaterQualitySample]` stores ordered observations, while `PARAMETERS` (`tuple[str, ...]`) guarantees a fixed, immutable parameter sequence.
- **Type Hints**: Modern Python 3.14 union syntax (`float | None`, `str | Path`) documents expected inputs and outputs for readability and static linting.
- **CSV Reading/Writing & Pandas DataFrames**: Core library functions use Python's built-in `csv.DictReader` and `csv.DictWriter` so core tests do not depend on `pandas`, while `notebooks/results-report.ipynb` wraps the returned lists of dictionaries in `pd.DataFrame(...)` for interactive HTML tables (`display(param_df)`).
- **Exception Handling (`try`/`except`, `raise ValueError`)**: Used in `parse_numeric_value` (catching non-numeric strings), `_parse_timestamp` (trying multiple date formats), `prepare_data.main` (falling back gracefully if live HTTP fetch fails), and `get_parameter` (raising `ValueError` on unknown parameter names).
- **File & Directory Management (`pathlib.Path`)**: `out_path.parent.mkdir(parents=True, exist_ok=True)` ensures output folders (`data/`, `results/`, `figures/`) are created safely without OS-specific slash bugs.

### 5.3 Detailed Function Reference and Line-by-Line Code Walkthroughs

#### A. `validate_parameter_value` (`src/wrr/water_quality.py`, lines 277–286)
- **Purpose**: Verify that a single measurement is non-missing, not `NaN`, and within physically plausible river bounds.
- **Inputs**: `param_name: str`, `value: float | None`.
- **Returns**: `tuple[bool, str | None]` — `(True, None)` if valid, or `(False, reason)` if invalid.

```python
def validate_parameter_value(param_name: str, value: float | None) -> tuple[bool, str | None]:
    """Check whether a parameter value is present and physically plausible."""
    if param_name not in PHYSICAL_BOUNDS:
        raise ValueError(f"Unknown parameter '{param_name}'.")
    if value is None or math.isnan(value):
        return False, "missing"
    low, high = PHYSICAL_BOUNDS[param_name]
    if value < low or value > high:
        return False, f"out_of_physical_range [{low}, {high}]"
    return True, None
```

**Line-by-line explanation**:
1. Checks whether `param_name` exists in `PHYSICAL_BOUNDS`; raises an explicit `ValueError` if a typo is passed.
2. Uses short-circuit `or` (`value is None or math.isnan(value)`) so `math.isnan` is never called on `None`; returns `(False, "missing")` early.
3. Unpacks the `(low, high)` tuple from `PHYSICAL_BOUNDS[param_name]` (for example `(0.0, 14.0)` for `ph`).
4. Checks whether `value` falls outside `[low, high]`; if so, returns `False` along with a formatted diagnostic string.
5. Reaches the final `return True, None` only if all checks pass (early-return pattern avoids deep nested `if/else` blocks).

#### B. `detect_abnormal_measurements` (`src/wrr/water_quality.py`, lines 360–411)
- **Purpose**: Flag missing readings, physically invalid sensor faults, and statistical outliers (`|z| >= z_threshold`).
- **Inputs**: `samples: list[WaterQualitySample]`, `z_threshold: float = 2.0`.
- **Returns**: `list[dict[str, object]]`.

```python
    stats_by_param: dict[str, tuple[float, float, int]] = {}
    for param in PARAMETERS:
        vals = get_valid_values(samples, param)
        if vals.size >= 4:
            std = float(np.std(vals, ddof=1))
            stats_by_param[param] = (float(np.mean(vals)), std, int(vals.size))

    abnormal: list[dict[str, object]] = []
    for sample in samples:
        for param in PARAMETERS:
            value = sample.get_parameter(param)
            is_valid, reason = validate_parameter_value(param, value)
            if not is_valid:
                abnormal.append(
                    {
                        "sample_id": sample.sample_id,
                        "station_name": sample.station_name,
                        "timestamp": sample.timestamp,
                        "parameter": param,
                        "value": value,
                        "issue_type": "missing" if reason == "missing" else "invalid_sensor_value",
                        "detail": reason,
                    }
                )
                continue

            if value is not None and param in stats_by_param:
                mean_val, std_val, _ = stats_by_param[param]
                if std_val > 0.0:
                    z_score = (value - mean_val) / std_val
                    if abs(z_score) >= z_threshold:
                        abnormal.append(
                            {
                                "sample_id": sample.sample_id,
                                "station_name": sample.station_name,
                                "timestamp": sample.timestamp,
                                "parameter": param,
                                "value": value,
                                "issue_type": "statistical_outlier",
                                "detail": f"z_score={z_score:+.2f} (threshold=±{z_threshold:.1f})",
                            }
                        )
```

**Line-by-line explanation**:
1. First loop builds `stats_by_param`: calls `get_valid_values()` so invalid numbers like `-1.2` or `-3.5` do not distort the mean or standard deviation. Requires at least 4 valid points (`vals.size >= 4`) and uses sample standard deviation (`ddof=1`).
2. Nested `for sample in samples` / `for param in PARAMETERS` inspects all $18 \times 4 = 72$ cells.
3. Calls `validate_parameter_value()`. If invalid, appends a dictionary classified as `"missing"` or `"invalid_sensor_value"` and uses `continue` to skip z-score calculation for that cell.
4. For valid values, unpacks `(mean_val, std_val, _)`, guards against division by zero (`if std_val > 0.0`), computes `z_score`, and appends a `"statistical_outlier"` record whenever `abs(z_score) >= z_threshold`.

#### C. `classify_parameter` (`src/wrr/classification.py`, lines 72–106)
- **Purpose**: Map a single parameter measurement to `"Good"`, `"Acceptable"`, `"Poor"`, or `"Invalid"`.
- **Inputs**: `param_name: str`, `value: float | None`.
- **Returns**: `str`.

```python
def classify_parameter(param_name: str, value: float | None) -> str:
    """Classify one parameter reading as Good, Acceptable, Poor, or Invalid."""
    is_valid, _ = validate_parameter_value(param_name, value)
    if not is_valid or value is None:
        return STATUS_INVALID

    if param_name == "ph":
        if 6.5 <= value <= 8.5:
            return STATUS_GOOD
        if (6.0 <= value < 6.5) or (8.5 < value <= 9.0):
            return STATUS_ACCEPTABLE
        return STATUS_POOR

    if param_name == "water_temp_c":
        if value <= 20.0:
            return STATUS_GOOD
        if value <= 25.0:
            return STATUS_ACCEPTABLE
        return STATUS_POOR
```

**Line-by-line explanation**:
1. Calls `validate_parameter_value()` first; any missing or out-of-physical-range reading immediately returns `STATUS_INVALID` (`"Invalid"`).
2. For `ph`, chained comparison `6.5 <= value <= 8.5` checks the two-sided `Good` band, followed by the two symmetric `Acceptable` shoulders (`[6.0, 6.5)` and `(8.5, 9.0]`), defaulting any remaining valid pH to `Poor`.
3. For `water_temp_c` (and similarly `turbidity_ntu`), since `< 0.0` was already filtered out by `validate_parameter_value()`, checking `value <= 20.0` then `value <= 25.0` cleanly partitions `[0, 20]`, `(20, 25]`, and `(25, 40]`.
4. For `dissolved_oxygen_mg_l`, the direction is reversed (higher is better): `>= 7.0` is `Good`, `>= 5.0` is `Acceptable`, and `< 5.0` is `Poor`.

#### D. `classify_sample` (`src/wrr/classification.py`, lines 109–153)
- **Purpose**: Combine the four parameter statuses into an overall sample rating and record limiting parameters.
- **Inputs**: `sample: WaterQualitySample`.
- **Returns**: `dict[str, object]`.

```python
    param_statuses: dict[str, str] = {
        param: classify_parameter(param, sample.get_parameter(param)) for param in PARAMETERS
    }

    invalid_params = [p for p, st in param_statuses.items() if st == STATUS_INVALID]
    poor_params = [p for p, st in param_statuses.items() if st == STATUS_POOR]
    acceptable_params = [p for p, st in param_statuses.items() if st == STATUS_ACCEPTABLE]

    if invalid_params:
        overall = STATUS_INCOMPLETE
        limiting = ", ".join(invalid_params)
    elif poor_params:
        overall = STATUS_POOR
        limiting = ", ".join(poor_params)
    elif acceptable_params:
        overall = STATUS_ACCEPTABLE
        limiting = ", ".join(acceptable_params)
    else:
        overall = STATUS_GOOD
        limiting = "none"
```

**Line-by-line explanation**:
1. Dictionary comprehension evaluates `classify_parameter()` for each of the four parameters.
2. Three list comprehensions collect parameter names belonging to `Invalid`, `Poor`, and `Acceptable`.
3. Priority order `if invalid_params` → `elif poor_params` → `elif acceptable_params` → `else` guarantees `Incomplete` takes precedence whenever any sensor value is missing or invalid, and otherwise assigns the worst valid rating.
4. `", ".join(...)` formats `limiting_parameters` as a readable CSV cell (for example `"water_temp_c, dissolved_oxygen_mg_l"`).

#### E. Summary of Remaining Key Functions
- `load_water_quality_csv(csv_path)` (`src/wrr/water_quality.py`, lines 217–274): Auto-detects CSV delimiter and decimal comma convention, maps header aliases, parses numeric fields, and returns `list[WaterQualitySample]`.
- `compute_parameter_summary(samples, param_name)` (`src/wrr/water_quality.py`, lines 300–335): Computes `valid_count`, `missing_or_invalid_count`, `mean`, `std`, `min`, `median`, `max` rounded to 3 decimal places.
- `compute_station_summaries(samples)` (`src/wrr/water_quality.py`, lines 338–357): Groups samples by `station_name` into a dictionary of lists and summarizes valid counts and means per station.
- `summarize_classifications(classified_rows)` (`src/wrr/classification.py`, lines 161–172): Tallies sample counts across `Good`, `Acceptable`, `Poor`, and `Incomplete`.
- `transform_point_with_osr(longitude, latitude, src_epsg=4326, dst_epsg=25832)` (`src/wrr/gis_stations.py`, lines 48–68): Reprojects coordinates using GDAL `osr`.

---

## Chapter 6. Data Visualization and Graphical Outputs

All figures are generated non-interactively using `matplotlib.use("Agg")` in `run_analysis.py` and saved at `dpi=150` under `figures/`.

### 6.1 `water_quality_timeseries.png` (`plot_parameter_timeseries`)
- **Purpose**: Show temporal evolution of all four parameters across the four sampled Neckar stations relative to educational threshold zones.
- **Input Data**: `samples: list[WaterQualitySample]`.
- **Graph Type & Axes**: `2 × 2` subplot grid (`figsize=(12, 8)`, shared X-axis `Sample Date` formatted `%Y-%m-%d`). Y-axes: `pH [-]`, `Water Temperature [°C]`, `Turbidity [FNU / NTU]`, `Dissolved Oxygen [mg/L]`.
- **Threshold Lines & Bands**: `ax.axhspan()` shades `Good` zones green (`#d9f0d3`) and `Acceptable` zones amber (`#fef0d9`); `ax.axhline()` draws dashed green and dotted orange boundary lines.
- **Matplotlib Calls**: `plt.subplots(2, 2, ...)`, `ax.axhspan()`, `ax.axhline()`, `ax.plot(..., marker="o")`, `mdates.DateFormatter`, `fig.legend()`, `fig.tight_layout()`, `fig.savefig(..., dpi=150)`.
- **Interpretation & Engineering Significance**: Missing/invalid values (`NQ-013`, `NQ-014`, `NQ-015`) are excluded before plotting so sensor faults never create misleading spikes. The June storm pulse is clearly visible in turbidity (Poppenweiler `28.4`, Besigheim `31.2` FNU), while August shows inverse coupling between peak water temperatures (`25.4–26.2 °C`) and dissolved oxygen hypoxia (`4.5–4.7 mg/L`).

![Neckar River Water Quality Time Series](../figures/water_quality_timeseries.png)
*Figure 6.1: Multi-station temporal variation of pH, water temperature, turbidity, and dissolved oxygen across the synthetic demonstration dataset (`NQ-001`–`NQ-018`), with shaded educational threshold bands.*

### 6.2 `classification_summary.png` (`plot_classification_summary`)
- **Purpose**: Summarize overall sample classification totals alongside parameter-level rating counts so engineers can see which parameters drive downgrades.
- **Input Data**: `classified_rows: list[dict[str, object]]`.
- **Graph Type & Axes**: `1 × 2` figure (`figsize=(12, 4.8)`). Left: categorical bar chart (`Good`, `Acceptable`, `Poor`, `Incomplete` vs. `Number of Samples`). Right: stacked bar chart (`pH`, `Temp (°C)`, `Turbidity`, `DO (mg/L)` vs. `Number of Measurements`).
- **Matplotlib Calls**: `ax_left.bar()`, `ax_left.bar_label()`, `ax_right.bar(..., bottom=bottom)` for stacked bars.
- **Interpretation & Engineering Significance**: Shows `6` Good, `5` Acceptable, `4` Poor, and `3` Incomplete samples on the left, while the right panel reveals that water temperature (`7` Acceptable/Poor readings) and turbidity (`5` Acceptable/Poor readings) caused the most frequent threshold exceedances.

![Educational Threshold-Based Water Quality Classification](../figures/classification_summary.png)
*Figure 6.2: Overall sample ratings (left) and parameter-level threshold breakdown (right) for the 18 demonstration samples.*

### 6.3 `station_comparison.png` (`plot_station_comparison`)
- **Purpose**: Compare upstream-to-downstream spatial averages across **Hofen**, **Poppenweiler**, **Besigheim**, and **Mannheim**.
- **Input Data**: `station_summaries: list[dict[str, object]]`.
- **Graph Type & Axes**: `1 × 3` bar chart panels (`Mean Water Temp [°C]`, `Mean Dissolved Oxygen [mg/L]`, `Mean Turbidity [FNU / NTU]`) with dashed green `Good limit` reference lines (`20.0 °C`, `7.0 mg/L`, `10.0 FNU/NTU`).
- **Interpretation & Engineering Significance**: All four stations maintain mean DO above `7.0 mg/L` (`7.6–8.8 mg/L`) and mean temperature below `20.0 °C` (`17.4–19.9 °C`), whereas downstream mean turbidity rises above `10.0 FNU` at Poppenweiler (`12.8`), Besigheim (`15.5`), and Mannheim (`12.1`) due to the June runoff pulse.

![Upstream-to-Downstream Station Mean Comparison](../figures/station_comparison.png)
*Figure 6.3: Mean temperature, dissolved oxygen, and turbidity across the four sampled Neckar stations (computed from valid observations only).*

*(Figure 6.4 / Map output `figures/neckar_stations_map.png` is presented and analyzed in Chapter 7.)*

---

## Chapter 7. Geospatial Analysis and GIS Integration

### 7.1 Monitoring Station Coordinates and CRS
Official LUBW NIZ station locations are published in geographic coordinates (**WGS84, `EPSG:4326`** in decimal degrees). Because degrees are angular units and not constant metric distances, spatial visualization and corridor length measurements require projection into a metric planar CRS. The project uses **ETRS89 / UTM Zone 32N (`EPSG:25832`)**, the standard engineering CRS for Baden-Württemberg.

### 7.2 GDAL/OSR and GeoPandas Implementation (`src/wrr/gis_stations.py`)
1. **Explicit GDAL/OSR Coordinate Transformation (`transform_point_with_osr`)**:
   - Calls `osr.UseExceptions()`.
   - Instantiates `osr.SpatialReference()` for `EPSG:4326` and `EPSG:25832`.
   - Sets `SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)` so coordinates are always passed in `(longitude, latitude)` order rather than EPSG's swapped `(lat, lon)` convention under GDAL 3+.
   - Executes `osr.CoordinateTransformation(src_srs, dst_srs).TransformPoint(lon, lat)` to populate explicit `easting_m` and `northing_m` attributes.
2. **Spatial–Water Quality Linkage (`build_station_geodataframe`)**:
   - Joins all 17 `StationInfo` records with `station_summaries` (`sample_count`, mean pH, temperature, turbidity, DO) and `classified_rows` (`worst_observed_status`).
   - Builds a `GeoDataFrame` in `EPSG:4326` from `shapely.geometry.Point(longitude, latitude)` and reprojects to `EPSG:25832` via `.to_crs(dst_crs)`.
3. **Schematic Corridor & GeoPackage Export (`build_neckar_corridor_line`, `export_stations_geopackage`)**:
   - Orders the 17 stations upstream-to-downstream using `UPSTREAM_TO_DOWNSTREAM_ORDER` (ensuring `Rockenau` precedes `Neckargemünd` where the Neckar bends westward) and builds a `LineString`.
   - Exports `results/neckar_stations.gpkg` containing two vector layers: `neckar_stations` (17 points) and `neckar_corridor` (1 polyline).

### 7.3 Reprojected Study Station Table (Verified Output)
From the executed `notebooks/results-report.ipynb` output:

| Station Name | HVZ ID | Latitude (`EPSG:4326`) | Longitude (`EPSG:4326`) | Easting [m] (`EPSG:25832`) | Northing [m] (`EPSG:25832`) | Demo Samples | Worst Observed Status |
|---|---|---|---|---|---|---|---|
| Hofen | `00013` | 48.837673 | 9.223332 | 516388.08 | 5409434.96 | 5 | Acceptable observed |
| Poppenweiler | `00016` | 48.912706 | 9.247959 | 518168.01 | 5417781.43 | 4 | Poor observed |
| Besigheim | `00018` | 49.002320 | 9.147202 | 510766.22 | 5427724.12 | 4 | Poor observed |
| Mannheim | `00009` | 49.494292 | 8.468707 | 461525.97 | 5482541.87 | 5 | Poor observed |

### 7.4 Station Map (`figures/neckar_stations_map.png`)
`plot_neckar_station_map()` renders the corridor in metric UTM coordinates (`ax.set_aspect("equal")`), visually separating:
- **Gray triangles**: 10 LUBW partial-parameter stations.
- **Blue circles**: 3 additional LUBW 4-parameter stations (`Wendlingen`, `Aldingen`, `Kochendorf`) not included in the 4-station demo time series.
- **Orange stars with callout boxes**: The 4 sampled study stations annotated with their mean water temperature and dissolved oxygen.

![LUBW Water Quality Monitoring Stations along the Neckar River](../figures/neckar_stations_map.png)
*Figure 7.1: Metric GIS map (`EPSG:25832`) of all 17 LUBW Neckar monitoring stations, highlighting the 4-parameter network and linking study stations to mean water quality metrics.*

### 7.5 GIS Functionality Intentionally Not Implemented
As agreed in the project scope, the pipeline does **not** perform DEM pit-filling, D8 flow routing, watershed delineation, land-cover raster overlay, or polygon rasterization, and uses a schematic straight-line station corridor rather than an official AWGN river-centerline shapefile. In addition, the starter placeholders `build_vrt()` and `warp_resample()` in `src/wrr/gdal_utils.py` remain untouched from the course template.

---

## Chapter 8. Results and Discussion

> **Data Basis Reminder**: All water quality measurements below come from the **18-sample synthetic demonstration dataset** (`data/neckar_water_quality_demo.csv`), linked to **real official LUBW station coordinates** (`data/neckar_stations.csv`).

### 8.1 Complete Water Quality Classification Table (`results/classified_samples.csv`)

| Sample ID | Station | Timestamp | pH | pH Status | Temp (°C) | Temp Status | Turbidity (FNU) | Turbidity Status | DO (mg/L) | DO Status | Overall Status | Limiting Parameter(s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| NQ-001 | Hofen | 2025-05-10 10:00 | 7.7 | Good | 14.2 | Good | 6.8 | Good | 10.1 | Good | **Good** | none |
| NQ-002 | Poppenweiler | 2025-05-10 11:00 | 7.8 | Good | 14.6 | Good | 7.4 | Good | 9.8 | Good | **Good** | none |
| NQ-003 | Besigheim | 2025-05-10 12:00 | 7.9 | Good | 15.1 | Good | 8.2 | Good | 9.5 | Good | **Good** | none |
| NQ-004 | Mannheim | 2025-05-10 14:00 | 8.0 | Good | 15.8 | Good | 9.5 | Good | 9.2 | Good | **Good** | none |
| NQ-005 | Hofen | 2025-06-18 09:00 | 7.6 | Good | 19.4 | Good | 16.5 | Acceptable | 8.1 | Good | **Acceptable** | `turbidity_ntu` |
| NQ-006 | Poppenweiler | 2025-06-18 10:00 | 7.5 | Good | 20.4 | Acceptable | 28.4 | Poor | 7.6 | Good | **Poor** | `turbidity_ntu` |
| NQ-007 | Besigheim | 2025-06-18 12:00 | 7.6 | Good | 20.8 | Acceptable | 31.2 | Poor | 7.4 | Good | **Poor** | `turbidity_ntu` |
| NQ-008 | Mannheim | 2025-06-18 15:00 | 7.8 | Good | 21.3 | Acceptable | 22.0 | Acceptable | 7.2 | Good | **Acceptable** | `water_temp_c, turbidity_ntu` |
| NQ-009 | Hofen | 2025-08-05 14:00 | 8.4 | Good | 23.6 | Acceptable | 5.9 | Good | 6.4 | Acceptable | **Acceptable** | `water_temp_c, dissolved_oxygen_mg_l` |
| NQ-010 | Poppenweiler | 2025-08-05 15:00 | 8.6 | Acceptable | 25.4 | Poor | 6.2 | Good | 4.7 | Poor | **Poor** | `water_temp_c, dissolved_oxygen_mg_l` |
| NQ-011 | Besigheim | 2025-08-05 16:00 | 8.5 | Good | 24.8 | Acceptable | 7.1 | Good | 5.4 | Acceptable | **Acceptable** | `water_temp_c, dissolved_oxygen_mg_l` |
| NQ-012 | Mannheim | 2025-08-05 17:00 | 8.7 | Acceptable | 26.2 | Poor | 8.9 | Good | 4.5 | Poor | **Poor** | `water_temp_c, dissolved_oxygen_mg_l` |
| NQ-013 | Hofen | 2025-09-12 10:00 | 7.8 | Good | 18.2 | Good | 8.5 | Good | *(empty)* | Invalid | **Incomplete** | `dissolved_oxygen_mg_l` |
| NQ-014 | Poppenweiler | 2025-09-12 11:00 | -1.2 | Invalid | 18.5 | Good | 9.1 | Good | 8.3 | Good | **Incomplete** | `ph` |
| NQ-015 | Besigheim | 2025-09-12 12:00 | 7.9 | Good | 18.9 | Good | -3.5 | Invalid | 8.0 | Good | **Incomplete** | `turbidity_ntu` |
| NQ-016 | Mannheim | 2025-09-12 14:00 | 8.0 | Good | 19.6 | Good | 12.4 | Acceptable | 7.8 | Good | **Acceptable** | `turbidity_ntu` |
| NQ-017 | Hofen | 2025-10-15 09:00 | 7.7 | Good | 11.4 | Good | 5.2 | Good | 10.6 | Good | **Good** | none |
| NQ-018 | Mannheim | 2025-10-15 11:00 | 7.9 | Good | 12.1 | Good | 7.8 | Good | 10.3 | Good | **Good** | none |

### 8.2 Overall Classification Counts and Percentages

| Overall Category | Sample Count | Percentage of Total ($n = 18$) | Percentage of Complete Samples ($n = 15$) |
|---|---|---|---|
| **Good** | 6 | 33.3% | 40.0% |
| **Acceptable** | 5 | 27.8% | 33.3% |
| **Poor** | 4 | 22.2% | 26.7% |
| **Incomplete** | 3 | 16.7% | — |
| **Total** | **18** | **100.0%** | **100.0%** |

### 8.3 Parameter Summary Statistics (`results/parameter_summary.csv`)

| Parameter | Valid ($n$) | Missing / Invalid | Mean | Std Dev | Min | Median | Max |
|---|---|---|---|---|---|---|---|
| pH (`-`) | 17 | 1 | 7.965 | 0.366 | 7.5 | 7.90 | 8.7 |
| Water Temperature (`°C`) | 18 | 0 | 18.906 | 4.423 | 11.4 | 19.15 | 26.2 |
| Turbidity (`NTU/FNU`) | 17 | 1 | 11.829 | 7.966 | 5.2 | 8.50 | 31.2 |
| Dissolved Oxygen (`mg/L`) | 17 | 1 | 7.935 | 1.889 | 4.5 | 8.00 | 10.6 |

### 8.4 Station-Level Means (`results/station_summary.csv`)

| Station | Samples | Mean pH (`n`) | Mean Temp °C (`n`) | Mean Turbidity FNU (`n`) | Mean DO mg/L (`n`) |
|---|---|---|---|---|---|
| Hofen | 5 | 7.840 (5) | 17.360 (5) | 8.580 (5) | 8.800 (4) |
| Poppenweiler | 4 | 7.967 (3) | 19.725 (4) | 12.775 (4) | 7.600 (4) |
| Besigheim | 4 | 7.975 (4) | 19.900 (4) | 15.500 (3) | 7.575 (4) |
| Mannheim | 5 | 8.080 (5) | 19.000 (5) | 12.120 (5) | 7.800 (5) |

### 8.5 Flagged Abnormal Measurements (`results/abnormal_measurements.csv`)

| Sample ID | Station | Timestamp | Parameter | Value | Issue Type | Detail |
|---|---|---|---|---|---|---|
| NQ-006 | Poppenweiler | 2025-06-18 10:00 | `turbidity_ntu` | 28.4 | `statistical_outlier` | `z_score=+2.08 (threshold=±2.0)` |
| NQ-007 | Besigheim | 2025-06-18 12:00 | `turbidity_ntu` | 31.2 | `statistical_outlier` | `z_score=+2.43 (threshold=±2.0)` |
| NQ-012 | Mannheim | 2025-08-05 17:00 | `ph` | 8.7 | `statistical_outlier` | `z_score=+2.01 (threshold=±2.0)` |
| NQ-013 | Hofen | 2025-09-12 10:00 | `dissolved_oxygen_mg_l` | *(empty)* | `missing` | `missing` |
| NQ-014 | Poppenweiler | 2025-09-12 11:00 | `ph` | -1.2 | `invalid_sensor_value` | `out_of_physical_range [0.0, 14.0]` |
| NQ-015 | Besigheim | 2025-09-12 12:00 | `turbidity_ntu` | -3.5 | `invalid_sensor_value` | `out_of_physical_range [0.0, 2000.0]` |

### 8.6 Engineering Discussion of Findings
1. **Threshold exceedance frequency**: Across the 18 demonstration samples, **water temperature** exceeded the `Good` limit (`20.0 °C`) most often (`7` times: `5` `Acceptable`, `2` `Poor`), followed by **turbidity** (`5` times: `3` `Acceptable`, `2` `Poor`), **dissolved oxygen** (`4` times: `2` `Acceptable`, `2` `Poor`), and **pH** (`2` `Acceptable` readings at Poppenweiler `8.6` and Mannheim `8.7`).
2. **Physical coupling in synthetic events**: June runoff (`NQ-006`, `NQ-007`) triggers turbidity spikes (`28.4` and `31.2` FNU) flagged both as `Poor` and as positive statistical outliers ($z = +2.08$ and $+2.43$). August heatwave conditions (`NQ-010`, `NQ-012`) drive temperatures above $25\,^\circ\text{C}$ alongside oxygen drops below $5.0\text{ mg/L}$ (`4.7` and `4.5 mg/L`), demonstrating the inverse temperature–oxygen solubility relationship.
3. **Resilience of data cleaning**: Because `NQ-014` (`pH = -1.2`) and `NQ-015` (`turbidity = -3.5`) were rejected by `validate_parameter_value()`, the valid parameter means (`7.965` pH and `11.829` FNU) remained uncorrupted, while all 3 faulty rows were transparently isolated in `Incomplete`.

---

## Chapter 9. Testing and Quality Assurance

### 9.1 Purpose, Framework, and Light vs. Heavy Test Split
Automated testing with **`pytest`** verifies mathematical thresholds, parser edge cases, anomaly logic, and GIS transformations deterministically on every change. Tests are split using the `heavy` marker registered in `pyproject.toml` so fast CI (`pytest -m "not heavy"`) runs without GDAL/GeoPandas, while `pytest` executes everything in `wrr-proj`.

### 9.2 Executed Test Suites and Verified Outcomes
All tests below were executed after the final edit in the `wrr-proj` environment (Python 3.14.10, `pytest 9.2.0`):

| Test File | Marker | Test Count | Covered Functions & Scenarios | Outcome |
|---|---|---|---|---|
| `tests/test_standard_step.py` | Light | 4 | Preserved Manning closure, hand calc, critical Froude $= 1$, specific energy | **4 passed** |
| `tests/test_water_quality.py` | Light | 27 | 23 parametrized threshold/invalid checks (`classify_parameter`), `classify_sample` worst-case & `Incomplete` precedence, semicolon + decimal-comma + `<0.5` LOD German CSV import, valid-only summary stats, anomaly flagging | **27 passed** |
| `tests/test_gdal_utils.py` | `heavy` | 1 | Preserved synthetic GeoTIFF profile sampling (`sample_profile_from_raster`) | **1 passed** |
| `tests/test_gis_stations.py` | `heavy` | 2 | GDAL `osr` vs GeoPandas `EPSG:25832` transformation (`abs=0.05 m`), GeoPackage two-layer export & reload | **2 passed** |

- **Light test run (`pytest -m "not heavy"`)**: **31 passed, 3 deselected** in `1.72s`.
- **Full test run (`pytest`)**: **34 passed** in `2.12s`.

### 9.3 Code Quality, Notebook Execution, and Output Verification
- **Ruff (`ruff check .` and `ruff format --check .`)**: Passed with **0 errors** across all **20** checked files (`line-length = 100`, Python 3.14 target).
- **Notebook execution (`jupyter nbconvert --to notebook --execute --inplace`)**: Both `project-definition-TEMPLATE.ipynb` and `results-report.ipynb` executed end-to-end with exit code `0`.
- **Visual & file verification**: All 4 PNG figures in `figures/`, all 5 text/CSV outputs in `results/`, and both GeoPackage layers in `results/neckar_stations.gpkg` were generated and verified.

---

## Chapter 10. How to Run and Use the Program

1. **Open the project folder**:
   ```powershell
   cd "D:\scholarship\University of Stuttgart\Semester 1\Python programming\Project\python-project-template"
   ```
2. **Activate the Conda environment**:
   ```powershell
   conda activate wrr-proj
   ```
   *(If running from a shell without `conda init`, prepend `C:\Users\User\anaconda3\envs\wrr-proj`, `...\Library\bin`, and `...\Scripts` to `PATH`, and set `GDAL_DATA` to `...\Library\share\gdal`.)*
3. **Prepare the default station metadata and demonstration CSV**:
   ```powershell
   python -m wrr.scripts.prepare_data
   ```
   To attempt a live refresh of LUBW NIZ station metadata:
   ```powershell
   python -m wrr.scripts.prepare_data --fetch-live
   ```
4. **Replace the demonstration dataset with a real LUBW/UDO CSV**:
   - Export a CSV from LUBW UDO (`https://udo.lubw.baden-wuerttemberg.de/`) containing columns matching any alias in `COLUMN_ALIASES` (e.g., `Messstelle`, `Datum`, `pH-Wert`, `Wassertemperatur`, `Truebung`, `Sauerstoffgehalt`).
   - Run:
     ```powershell
     python -m wrr.scripts.prepare_data --input-csv path\to\your_lubw_export.csv
     python -m wrr.scripts.run_analysis --input-csv data\neckar_water_quality_real.csv
     ```
5. **Modify assessment thresholds (if required for another study)**:
   - Edit `classify_parameter()` and `EDUCATIONAL_THRESHOLDS` in `src/wrr/classification.py` (and `PHYSICAL_BOUNDS` in `src/wrr/water_quality.py` if needed), then update corresponding expectations in `tests/test_water_quality.py` and re-run `pytest`.
6. **Run the full analysis pipeline on the default demo data**:
   ```powershell
   python -m wrr.scripts.run_analysis
   ```
   *(Add `--skip-gis` if running in a minimal environment without GeoPandas/GDAL.)*
7. **Access generated tables and GeoPackage**:
   - Open `results/summary_report.md`, `results/classified_samples.csv`, `results/parameter_summary.csv`, `results/station_summary.csv`, `results/abnormal_measurements.csv`, or load `results/neckar_stations.gpkg` in QGIS.
8. **Access generated graphs**:
   - Open `figures/water_quality_timeseries.png`, `figures/classification_summary.png`, `figures/station_comparison.png`, and `figures/neckar_stations_map.png`.
9. **Run quality checks**:
   ```powershell
   pytest -m "not heavy"
   pytest
   ruff check .
   ruff format --check .
   ```

---

## Chapter 11. Limitations and Recommendations

1. **Data Availability Limitations**: Multi-week NIZ time series are protected behind a portal request header (`X-Build-Sig`), and UDO requires interactive browser exports. Consequently, the demonstration relies on 18 synthetic samples across 4 stations rather than multi-year hourly observations.
2. **Turbidity Unit Difference (`FNU` vs. `NTU`)**: LUBW measures infrared ISO 7027 turbidity (`FNU`), whereas educational literature often writes `NTU`. Although calibrated identically with formazin, real deployments should distinguish optical methods when comparing across agencies.
3. **Worst-Case Threshold Classification Limitations**: A worst-case ("one-out, all-out") scheme is sensitive to a single parameter exceedance and does not quantify how far a measurement exceeds a limit (e.g., `25.1 °C` and `35.0 °C` both yield `Poor`). It also excludes nutrients ($\text{NO}_3^-$, $\text{NH}_4^+$, $\text{PO}_4^{3-}$), biological indices, and conductivity.
4. **Temporal & Statistical Limitations**: With 4–5 samples per station, z-score outlier detection ($|z| \ge 2.0$) is computed across the pooled dataset rather than per station or per season, and formal trend tests (e.g., Seasonal Mann–Kendall) are not meaningful on 18 points.
5. **GIS Limitations**: The map connects stations via a schematic straight-line corridor rather than the official LUBW AWGN hydrographic centerline, and uses no DEM, river-kilometer chainage, or catchment land-cover overlay. Starter functions `build_vrt()` and `warp_resample()` in `src/wrr/gdal_utils.py` remain unimplemented template placeholders.

### Realistic Future Developments
- Ingest multi-year CSV exports from LUBW UDO for all 6 active 4-parameter Neckar stations plus `Kochendorf` and `Pleidelsheim`.
- Add electrical conductivity (`lf`, already reported by LUBW NIZ in `µS/cm`) and nutrient parameters ($\text{NO}_3^-$, $\text{PO}_4^{3-}$).
- Compute oxygen percent saturation as a function of water temperature and barometric pressure, plus Seasonal Mann–Kendall trend tests (`scipy.stats.kendalltau`).
- Import the official LUBW AWGN river network shapefile into `gis_stations.py` to compute true river-kilometer longitudinal profiles.
- Combine `standard_step.py` discharge/velocity estimates with water quality dilution calculations or build an interactive Jupyter dashboard.

---

## Chapter 12. Conclusion

This project successfully integrated a complete, modular **Neckar River Water Quality Monitoring and Analysis** workflow into the existing `wrr` repository without breaking any starter hydraulics, raster utilities, or CI checks. Using Python 3.14, clean dataclasses, NumPy statistics, flexible English/German CSV ingestion, educational threshold screening, Matplotlib visualizations, and GDAL/OSR + GeoPandas mapping (`EPSG:4326` → `EPSG:25832`), the program transforms raw monitoring tables into validated statistics, anomaly flags, classification reports, figures, and a two-layer GeoPackage. All 34 automated unit tests, Ruff lint/format checks, and both Jupyter notebooks pass cleanly. Beyond producing working deliverables, the modular `src/wrr/` architecture illustrates professional water-resources software engineering: separating data preparation, domain logic, visualization, GIS projection, and testing into transparent, verifiable components.

---

## Understanding My Python Project: Questions and Answers

**Q1. Why did you choose Python for this water quality monitoring project?**
Because Python provides clean readability alongside `numpy` for vectorized statistics, `csv` for custom German/English file parsing, `matplotlib` for reproducible figures, `geopandas`/`gdal` for CRS transformations, and `pytest`/`ruff` for automated verification—all inside a single reproducible `conda-forge` environment (`environment.yml`).

**Q2. Why did you select pH, water temperature, turbidity, and dissolved oxygen?**
They are the core physicochemical indicators of river ecosystem health: temperature and dissolved oxygen control aquatic respiration and heatwave hypoxia along the regulated Neckar, pH governs chemical toxicity and buffering, and turbidity tracks storm-driven suspended sediment. Our LUBW NIZ investigation confirmed 6 active Neckar stations measure all four continuously.

**Q3. Where did your station locations and water quality numbers come from—are they real?**
The **17 station metadata records and coordinates** in `data/neckar_stations.csv` are real official records from the LUBW NIZ station directory (`EPSG:4326`). The **18 water quality rows** in `data/neckar_water_quality_demo.csv` are synthetic demonstration data (`data_origin = synthetic_demo`) created because NIZ time series require a portal header (`X-Build-Sig`) and UDO requires manual browser export.

**Q4. Can your program run on real LUBW CSV data without changing the code?**
Yes. Passing `--input-csv <path>` to `prepare_data.py` or `run_analysis.py` calls `load_water_quality_csv()`, which automatically detects `,` vs `;` delimiters, handles German decimal commas, normalizes German/English headers via `COLUMN_ALIASES`, and converts `<LOD` strings (`<0.5` → `0.25`).

**Q5. What is the purpose of Pandas in this project, and what is a DataFrame?**
A Pandas `DataFrame` is a two-dimensional labeled table with named columns and row indices. In `notebooks/results-report.ipynb`, `pd.DataFrame(...)` converts the lists of dictionaries returned by `src/wrr/` into nicely formatted interactive HTML tables (`param_df`, `classified_df`, `abnormal_df`), while `geopandas.GeoDataFrame` extends a DataFrame with a `geometry` column for GIS operations.

**Q6. Why don't `water_quality.py` and `classification.py` import Pandas or GDAL?**
Because `.github/workflows/ci.yml` runs a fast `lint-and-light-tests` job installing only `.[dev]` (`numpy`, `pytest`, `ruff`, `pre-commit`). Keeping `water_quality.py` and `classification.py` dependent only on the Python standard library and `numpy` allows all 31 light unit tests (`pytest -m "not heavy"`) to run in under 2 seconds in light CI.

**Q7. Why did you use `@dataclass(frozen=True)` for `WaterQualitySample` and `StationInfo`?**
`dataclasses` eliminate boilerplate `__init__` and `__repr__` code, enforce clear field types, and `frozen=True` makes each loaded sample read-only so analysis functions cannot accidentally mutate raw measurements.

**Q8. How does your program handle missing data and invalid sensor values?**
`parse_numeric_value()` converts blank cells and `"NA"`/`"-"` strings to `None`. `validate_parameter_value()` then checks for `None`, `math.isnan()`, and values outside `PHYSICAL_BOUNDS` (such as `pH = -1.2` in `NQ-014` or `turbidity = -3.5` in `NQ-015`). Invalid readings are excluded from `get_valid_values()` (so they do not corrupt means), flagged in `abnormal_measurements.csv`, and force the sample's overall status to `Incomplete`.

**Q9. How does `detect_abnormal_measurements()` identify statistical outliers?**
For each parameter with at least 4 valid observations (`vals.size >= 4`) and nonzero sample standard deviation (`ddof=1`), it computes $z = (x - \bar{x}) / s$ and flags any valid reading where $|z| \ge 2.0$ as a `statistical_outlier` (catching `NQ-006`, `NQ-007`, and `NQ-012`).

**Q10. How are your thresholds defined, and are they official German OGewV limits?**
Thresholds are stored in `src/wrr/classification.py` (`classify_parameter` and `EDUCATIONAL_THRESHOLDS`), informed by general freshwater references (EU Freshwater Fish Directive 2006/44/EC, German OGewV guidance, and LUBW NIZ stress indicators). They are **educational screening bands**, not official OGewV legal status ratings or drinking-water limits.

**Q11. How does the overall sample classification algorithm work?**
`classify_sample()` checks all four parameters: if any parameter is `Invalid`, the sample is `Incomplete`; otherwise it applies the worst-case rule (`Poor` > `Acceptable` > `Good`) and records which parameter(s) caused the downgrade in `limiting_parameters`.

**Q12. Why does `Incomplete` take priority over `Poor` (e.g., if temperature is Poor and DO is missing)?**
Because when a required parameter is missing or physically corrupted, the full four-parameter condition of the sample is unknown. Marking it `Incomplete` prevents drawing a false final judgment from partial or broken sensor telemetry.

**Q13. What is the difference between `FNU` (measured by LUBW) and `NTU`?**
`FNU` (*Formazine Nephelometric Units*, ISO 7027) uses an infrared light source at a 90° angle, which is standard for European online probes like LUBW's; `NTU` (*Nephelometric Turbidity Units*) historically uses white light. Both use formazin calibration and are approximately 1:1 comparable in typical freshwater screening, though optical differences can occur with colored water.

**Q14. Why did you use Matplotlib with `matplotlib.use("Agg")` in `run_analysis.py`?**
`Agg` is a non-interactive file-rendering backend. It lets `run_analysis.py` generate and save PNG plots cleanly on headless servers, CI runners, or automated scripts without popping up GUI windows, and `plt.close(fig)` frees memory after each figure is saved.

**Q15. How did you visually highlight thresholds in `water_quality_timeseries.png`?**
Using `ax.axhspan()` to shade the `Good` zone green and `Acceptable` zone amber, combined with `ax.axhline()` dashed/dotted boundary lines, so threshold crossings are immediately visible without inspecting raw numbers.

**Q16. What is a Coordinate Reference System (CRS), and why did you reproject from `EPSG:4326` to `EPSG:25832`?**
A CRS defines how coordinates map to locations on Earth. `EPSG:4326` (WGS84) uses spherical degrees (latitude/longitude), where 1 degree of longitude is shorter than 1 degree of latitude in Germany. `EPSG:25832` (ETRS89 / UTM Zone 32N) projects coordinates onto a flat metric grid in meters (`easting_m`, `northing_m`), preserving local angles and distances for accurate Baden-Württemberg maps.

**Q17. How does the GIS component in `gis_stations.py` work, and how does it use GDAL?**
`transform_point_with_osr()` uses GDAL's `osgeo.osr.SpatialReference` and `CoordinateTransformation` (with `OAMS_TRADITIONAL_GIS_ORDER`) to transform `(lon, lat)` to metric `(easting_m, northing_m)`. `build_station_geodataframe()` joins those stations with mean water quality metrics and `worst_observed_status`, exports a two-layer GeoPackage (`results/neckar_stations.gpkg`), and plots `figures/neckar_stations_map.png`.

**Q18. Why did you add `UPSTREAM_TO_DOWNSTREAM_ORDER` in `gis_stations.py`?**
During visual inspection of the initial map, sorting stations strictly by latitude caused a zig-zag between `Rockenau` and `Neckargemünd` because the Neckar bends westward past Heidelberg (`Rockenau` is slightly further north at $49.4318^\circ\text{N}$ even though `Neckargemünd` at $49.4100^\circ\text{N}$ is downstream). Explicit river order fixes the corridor geometry.

**Q19. What is the purpose of unit testing, and why are some tests marked `@pytest.mark.heavy`?**
Unit tests verify that individual functions produce expected outputs on known boundary and edge cases (such as exact threshold cutoffs or German comma parsing). Tests requiring `rasterio`, `geopandas`, or `gdal` are marked `@pytest.mark.heavy` with `pytest.importorskip()` so light CI skips them while `full-tests` runs all 34 tests.

**Q20. What role does `ruff` play in this repository?**
Configured in `ruff.toml`, Ruff enforces consistent formatting (`line-length = 100`) and catches undefined names, unused imports, import ordering (`I`), mutable default bugs (`B`), and NumPy pitfalls (`NPY`) in milliseconds.

**Q21. How did you preserve the existing starter repository functionality?**
`standard_step.py`, `gdal_utils.py`, `plot_profile()`, `test_standard_step.py`, `test_gdal_utils.py`, and all `Makefile` / CI workflows remain intact and passing. New water quality logic was added in cleanly separated modules under `src/wrr/`.

**Q22. What are the main limitations of your assessment methodology, and how could this program be used in a real monitoring system?**
Main limitations are the 18-sample synthetic demo size, worst-case rating sensitivity without severity weighting, and lack of nutrient/biological indicators or true AWGN river-network geometry. In a real agency workflow, automated scheduled downloads from LUBW UDO/WFS could feed `run_analysis.py` directly via `--input-csv` to screen daily station telemetry, flag broken probes, and publish GIS-linked alerts.

---

## Glossary of Python Programming and Water Engineering Terms

- **Anomaly / Outlier**: A reading that either violates physical sensor bounds (`invalid_sensor_value`), is missing (`missing`), or deviates substantially from the dataset mean ($|z| \ge 2.0$, `statistical_outlier`).
- **CRS (Coordinate Reference System)**: Mathematical model linking coordinates to physical locations on Earth (`EPSG:4326` = WGS84 geographic degrees; `EPSG:25832` = ETRS89 / UTM Zone 32N in meters).
- **Dataclass (`@dataclass`)**: Python decorator that automatically generates `__init__`, `__repr__`, and equality methods for structured data classes.
- **Dissolved Oxygen (DO, `mg/L`)**: Mass of molecular oxygen ($\text{O}_2$) dissolved per liter of water, essential for aquatic aerobic respiration.
- **FNU / NTU**: Turbidity units measuring 90° scattered light calibrated with formazin (`FNU` uses ISO 7027 infrared light; `NTU` uses white light).
- **GDAL / OSR**: Geospatial Data Abstraction Library and its Spatial Reference submodule (`osgeo.osr`) for reading/writing geodata and transforming CRSs.
- **GeoDataFrame / GeoPackage (`.gpkg`)**: A GeoPandas tabular structure containing a vector `geometry` column, and an open SQLite-based GIS file format storing vector layers and CRS metadata.
- **LOD (Limit of Detection)**: Lowest analyte concentration reliably distinguished from zero; censored `<LOD` strings are substituted with `0.5 * LOD` in `parse_numeric_value()`.
- **LUBW / NIZ / UDO**: *Landesanstalt für Umwelt Baden-Württemberg*, its *Niedrigwasser-Informationszentrum* (online low-water & quality portal), and *Umwelt-Daten und -Karten Online* (historical data portal).
- **OGewV / WFD**: German *Oberflächengewässerverordnung* (Surface Water Ordinance) implementing the EU Water Framework Directive (2000/60/EC).
- **Unit Test / Marker (`@pytest.mark.heavy`)**: Automated test checking a small code unit against known outcomes; markers allow selective execution (`pytest -m "not heavy"`).
- **Z-score**: Standardized deviation $z = (x - \bar{x}) / s$ measuring how many sample standard deviations a value lies from the mean.

---

## References and Bibliography

1. **Landesanstalt für Umwelt Baden-Württemberg (LUBW)** — *Niedrigwasser-Informationszentrum (NIZ): Güteparameter*. Official station directory and online parameter portal: <https://niz.baden-wuerttemberg.de/oberflaechengewaesser/gueteparameter> (Public station metadata endpoint: `https://inovum-services.de/gmb/md/v1/gewaesser;1.0.0?page[limit]=1000`).
2. **Landesanstalt für Umwelt Baden-Württemberg (LUBW)** — *Umwelt-Daten und -Karten Online (UDO 4.0): Fließgewässergüte*: <https://udo.lubw.baden-wuerttemberg.de/>.
3. **Bundesanstalt für Gewässerkunde (BfG)** — *Undine: Gütemessstelle Mannheim, Neckar (BW06)*: <https://undine.bafg.de/rhein/guetemessstellen/rhein_mst_mannheim_neckar.html>.
4. **European Parliament and Council (2000)** — *Directive 2000/60/EC establishing a framework for Community action in the field of water policy (EU Water Framework Directive)*.
5. **European Parliament and Council (2006)** — *Directive 2006/44/EC on the quality of fresh waters needing protection or improvement in order to support fish life*.
6. **Federal Republic of Germany (2016)** — *Verordnung zum Schutz der Oberflächengewässer (Oberflächengewässerverordnung – OGewV)*.
7. **ISO 7027-1 (2016)** — *Water quality — Determination of turbidity* (Formazine Nephelometric Units, FNU).
8. **Software Documentation**: Python 3.14 Standard Library, NumPy, Pandas, Matplotlib, GeoPandas, Shapely, GDAL/OSR (`osgeo.osr`), pytest, and Ruff (`ruff.toml`).
