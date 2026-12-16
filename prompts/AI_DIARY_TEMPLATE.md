# AI Collaboration Diary

Ground rules (see also the README and course policy):
- Never commit code you cannot explain.
- Verify AI output with hand checks, physical limits, or reference calculations — then keep those checks as unit tests in `tests/`.
- Log your AI use honestly; the diary is part of the deliverable.

## 2026-12-12 — Repository Review, LUBW Data Investigation, and Implementation

1. **What we asked the assistant and why**:
   - Inspected the existing `wrr` starter template (`README.md`, `environment.yml`, `pyproject.toml`, `Makefile`, `src/wrr/`, `tests/`, `notebooks/`) before writing code so all new water quality modules preserved existing hydraulics/GDAL functionality and CI workflows.
   - Investigated official LUBW *Niedrigwasser-Informationszentrum* (NIZ) and *UDO* portals for Neckar River stations measuring pH, water temperature, turbidity, and dissolved oxygen.
   - Implemented the project in stages: dataset preparation (`prepare_data.py`), water quality analysis (`water_quality.py`), threshold classification (`classification.py`), tables & figures (`plotting.py`, `run_analysis.py`), basic GIS station map (`gis_stations.py`), unit tests (`tests/test_water_quality.py`, `tests/test_gis_stations.py`), and notebooks/docs.

2. **Key findings & suggestions received**:
   - Official LUBW NIZ station directory (`https://inovum-services.de/gmb/md/v1/gewaesser;1.0.0?page[limit]=1000`) lists 17 Neckar stations with `EPSG:4326` coordinates; 6 stations actively report all four requested parameters (`Wendlingen`, `Hofen`, `Aldingen`, `Poppenweiler`, `Besigheim`, `Mannheim`), with turbidity measured in `FNU` (ISO 7027) rather than `NTU`.
   - Multi-week NIZ time-series endpoints require a portal header (`X-Build-Sig`) and UDO requires interactive browser export, so a reproducible 18-sample synthetic demonstration CSV (`data/neckar_water_quality_demo.csv`) was created while supporting direct `--input-csv` import of real German/LUBW CSV files (handling `;` delimiters, decimal commas, and `<LOD` strings).
   - Core analysis and classification modules were kept free of `pandas`/`geopandas`/`gdal` imports so fast unit tests pass in the lightweight CI job (`pytest -m "not heavy"`).

3. **What was accepted, refined, or caught**:
   - **Caught and fixed during visual inspection**: The first GIS corridor line sorted stations purely by latitude, causing a zig-zag between `Rockenau` and `Neckargemünd` where the Neckar bends westward; fixed by specifying downstream river order (`UPSTREAM_TO_DOWNSTREAM_ORDER`). Also adjusted label offsets and legend limits in `classification_summary.png` and `neckar_stations_map.png` to eliminate overlapping text.
   - **Caught and fixed during execution**: Added `osr.UseExceptions()` in `gis_stations.py` to prevent GDAL 4 deprecation warnings, and added `"outputs": []` to code cells in `notebooks/results-report.ipynb` so `jupyter nbconvert --execute` validates cleanly.

4. **How we verified the results**:
   - Ran `python -m wrr.scripts.prepare_data` and `python -m wrr.scripts.run_analysis`, confirming outputs in `results/` and visually inspecting all 4 generated PNGs in `figures/`.
   - Ran `pytest -m "not heavy"` (31 light tests passed) and `pytest` (all 34 tests passed, including GDAL OSR vs. GeoPandas `EPSG:25832` coordinate verification).
   - Executed `notebooks/project-definition-TEMPLATE.ipynb` and `notebooks/results-report.ipynb` via `jupyter nbconvert --execute` and checked code style with `ruff`.
