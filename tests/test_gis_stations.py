"""Heavy GIS unit tests for Neckar monitoring station mapping and GDAL OSR reprojection.

Marked 'heavy' because GeoPandas and GDAL/OSR are only installed in the conda
environment (not in the light CI job). Run with: pytest (or make test-all).
"""

from __future__ import annotations

import pytest

geopandas = pytest.importorskip("geopandas")
osr = pytest.importorskip("osgeo.osr")

from wrr.gis_stations import (
    build_station_geodataframe,
    export_stations_geopackage,
    transform_point_with_osr,
)
from wrr.water_quality import StationInfo

pytestmark = pytest.mark.heavy


def test_transform_point_with_osr_matches_geopandas() -> None:
    """GDAL OSR transformation from WGS84 to EPSG:25832 must match GeoPandas to_crs."""
    lon, lat = 9.223332, 48.837673  # Hofen station
    easting_osr, northing_osr = transform_point_with_osr(lon, lat, src_epsg=4326, dst_epsg=25832)

    station = StationInfo(
        station_id="2872",
        hvz_id="00013",
        station_name="Hofen",
        river="Neckar",
        operator="LUBW",
        latitude=lat,
        longitude=lon,
        has_all_four=True,
    )
    gdf = build_station_geodataframe([station], dst_crs="EPSG:25832")
    geom = gdf.geometry.iloc[0]

    assert 500_000 < easting_osr < 550_000
    assert 5_400_000 < northing_osr < 5_430_000
    assert geom.x == pytest.approx(easting_osr, abs=0.05)
    assert geom.y == pytest.approx(northing_osr, abs=0.05)


def test_build_and_export_station_geopackage(tmp_path) -> None:
    """Verify station GeoDataFrame joins summaries and exports a valid GeoPackage."""
    stations = [
        StationInfo(
            "2872", "00013", "Hofen", "Neckar", "LUBW", 48.837673, 9.223332, has_all_four=True
        ),
        StationInfo(
            "2855", "00009", "Mannheim", "Neckar", "LUBW", 49.494292, 8.468707, has_all_four=True
        ),
    ]
    summaries = [
        {
            "station_id": "2872",
            "station_name": "Hofen",
            "sample_count": 2,
            "ph_mean": 7.7,
            "water_temp_c_mean": 16.0,
            "turbidity_ntu_mean": 8.0,
            "dissolved_oxygen_mg_l_mean": 9.1,
        }
    ]
    classified = [
        {"station_name": "Hofen", "overall_status": "Good"},
        {"station_name": "Hofen", "overall_status": "Acceptable"},
    ]

    gdf = build_station_geodataframe(
        stations,
        station_summaries=summaries,
        classified_rows=classified,
        dst_crs="EPSG:25832",
    )
    assert str(gdf.crs) == "EPSG:25832"
    hofen_row = gdf.loc[gdf["station_name"] == "Hofen"].iloc[0]
    assert hofen_row["sample_count"] == 2
    assert hofen_row["worst_observed_status"] == "Acceptable observed"

    gpkg_path = export_stations_geopackage(gdf, tmp_path / "neckar_stations.gpkg")
    assert gpkg_path.exists()
    loaded = geopandas.read_file(gpkg_path, layer="neckar_stations")
    assert len(loaded) == 2
    assert str(loaded.crs) == "EPSG:25832"
