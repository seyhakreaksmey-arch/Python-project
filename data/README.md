# Data Inventory and Provenance

This project focuses on the **Neckar River (Baden-Württemberg, Germany)**.

## 1. Official Data Sources Investigated

### A. LUBW Niedrigwasser-Informationszentrum (NIZ) — Güteparameter
- **Portal URL**: <https://niz.baden-wuerttemberg.de/oberflaechengewaesser/gueteparameter>
- **Operator**: Landesanstalt für Umwelt Baden-Württemberg (LUBW)
- **Public station directory endpoint inspected**: `https://inovum-services.de/gmb/md/v1/gewaesser;1.0.0?page[limit]=1000`
- **CRS of station coordinates**: `EPSG:4326` (WGS84 latitude/longitude); projected to `EPSG:25832` (ETRS89 / UTM Zone 32N) for metric mapping.
- **Measured online parameters & units**:
  - Water temperature (`temp`): `°C`
  - Dissolved oxygen (`o2`): `mg/L` (`mg/l`)
  - pH (`pH`): dimensionless (`pH units`)
  - Turbidity (`tr`): `FNU` (Formazine Nephelometric Units, ISO 7027 infrared nephelometry)
  - Electrical conductivity (`lf`): `µS/cm` (reported alongside the four project parameters)

#### Neckar Station Parameter Availability (Verified from LUBW NIZ Directory)
Out of **17 Neckar monitoring stations** in the LUBW NIZ network, **7 stations** have sensors configured for all four target parameters (`temp`, `o2`, `pH`, `tr`), and **6 stations** were actively reporting all four parameters during inspection:

| Station | HVZ ID | Latitude (°N) | Longitude (°E) | Temp | DO | pH | Turbidity (FNU) | Notes |
|---|---|---|---|---|---|---|---|---|
| Wendlingen | 00017 | 48.67732 | 9.37105 | Yes | Yes | Yes | Yes | All 4 active |
| Hofen | 00013 | 48.83767 | 9.22333 | Yes | Yes | Yes | Yes | All 4 active (Stuttgart reach) |
| Aldingen | 00014 | 48.86618 | 9.25826 | Yes | Yes | Yes | Yes | All 4 active |
| Poppenweiler | 00016 | 48.91271 | 9.24796 | Yes | Yes | Yes | Yes | All 4 active |
| Besigheim | 00018 | 49.00232 | 9.14720 | Yes | Yes | Yes | Yes | All 4 active |
| Kochendorf | 00140 | 49.21648 | 9.20811 | Yes | Yes | Sensor blank | Sensor blank | `pH`/`lf`/`tr` blank during check |
| Mannheim | 00009 | 49.49429 | 8.46871 | Yes | Yes | Yes | Yes | All 4 active (LAWA BW06, km 2.95) |

The remaining 10 Neckar stations (Oberndorf, Horb, Kirchentellinsfurt, Pleidelsheim, Lauffen, Gundelsheim, Haßmersheim, Guttenbach, Neckargemünd, Rockenau) monitor subsets (e.g., temperature only, or temp + DO + pH + conductivity without turbidity).

### B. LUBW Fließgewässerdaten / UDO 4.0 (Historical & Chemical Monitoring)
- **Portal URL**: <https://udo.lubw.baden-wuerttemberg.de/> (Workbook: *Fließgewässergüte*)
- **Format**: Interactive browser filtering with manual CSV / Excel table exports (daily/hourly online series and periodic grab-sample chemistry).

### Data-Quality & Access Limitations
1. **Unvalidated recent NIZ readings**: NIZ online portal displays provisional hourly values for the last 6 weeks (`ungeprüfte Rohdaten`), whereas quality-assured historical series are distributed via UDO.
2. **Turbidity unit (`FNU` vs. `NTU`)**: LUBW measures turbidity in **FNU** (ISO 7027). While FNU and NTU use the same formazin calibration (approx. 1:1 for typical mineral/organic turbidity), optical differences can arise at high or colored sediment loads.
3. **Programmatic time-series access**: The open NIZ JSON directory provides station metadata, coordinates, and the latest reading only; multi-week hourly time-series requests in the NIZ web app require a portal-issued `X-Build-Sig` header, and UDO requires interactive web filtering. Therefore, no unauthenticated bulk historical CSV API is available directly from NIZ/UDO.

---

## 2. Generated Local Files (`data/`, untracked by git)

Run `python -m wrr.scripts.prepare_data` (or `make data`) to generate:

1. **`data/neckar_stations.csv`** (Real official station metadata)
   - **Content**: 17 Neckar River stations from LUBW NIZ with `station_id`, `hvz_id`, `station_name`, `operator`, `latitude`, `longitude`, `crs` (`EPSG:4326`), and parameter flags.
   - **SHA-256**: `5f857e04a641d571325eebdecd69d9031a8a4abfb74df2f8ccaf68679c0fb081`

2. **`data/neckar_water_quality_demo.csv`** (Reproducible synthetic demonstration data)
   - **Content**: 18 synthetic samples across 4 representative 4-parameter Neckar stations (**Hofen**, **Poppenweiler**, **Besigheim**, **Mannheim**) spanning May–October (`2025-05-10` to `2025-10-15`), explicitly marked `data_origin = synthetic_demo`.
   - **Purpose**: Exercises seasonal patterns, storm turbidity pulses, warm low-DO stress, and intentional data-quality edge cases (1 missing DO value, 1 invalid negative pH, 1 invalid negative turbidity). **These measurements are NOT real LUBW observations.**
   - **SHA-256**: `e90084d6bcd9b56309a8139c893001d4a9365323d7ed626d6d8ebce3f976d1f5`

### Importing Real LUBW/UDO CSV Data Later
To analyze real CSV data exported from LUBW UDO without changing any core analysis code:
```bash
python -m wrr.scripts.prepare_data --input-csv path/to/your_lubw_export.csv
python -m wrr.scripts.run_analysis --input-csv data/neckar_water_quality_real.csv
```
The loader in `src/wrr/water_quality.py` automatically normalizes common English and German/LUBW column names, semicolons (`;`), decimal commas (`,`), and below-detection-limit strings (e.g., `<0.5`).
