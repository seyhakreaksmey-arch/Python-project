# GDAL and Coordinate Reference System (CRS) Notes

This project preserves the starter raster helpers in `src/wrr/gdal_utils.py` and adds a focused vector/CRS workflow for Neckar River monitoring stations in `src/wrr/gis_stations.py`.

## Coordinate Reference Systems Used

- **Source CRS**: `EPSG:4326` (WGS84 geographic latitude/longitude), as published in the LUBW NIZ public station metadata directory.
- **Target Processing & Mapping CRS**: `EPSG:25832` (ETRS89 / UTM Zone 32N, metric easting/northing in meters), standard for Baden-Württemberg water resources engineering.

## GDAL / OSR Python Bindings Used

In `src/wrr/gis_stations.py` (`transform_point_with_osr`):
- `osgeo.osr.SpatialReference().ImportFromEPSG(4326)` and `ImportFromEPSG(25832)` define the source and target spatial reference systems.
- `SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)` ensures unambiguous `(longitude, latitude)` -> `(easting_m, northing_m)` coordinate axis ordering under GDAL 3+.
- `osgeo.osr.CoordinateTransformation` transforms station coordinates into metric UTM Zone 32N coordinates (`easting_m`, `northing_m`), cross-checked against `geopandas.GeoDataFrame.to_crs("EPSG:25832")` in `tests/test_gis_stations.py`.

## Vector Outputs

- `results/neckar_stations.gpkg` (CRS: `EPSG:25832`) contains two layers:
  1. `neckar_stations` — Point layer of all 17 LUBW Neckar monitoring stations joined with study sample counts, parameter means, and worst observed classification status.
  2. `neckar_corridor` — Schematic ordered polyline connecting the stations upstream-to-downstream (`Oberndorf` -> `Mannheim`).
