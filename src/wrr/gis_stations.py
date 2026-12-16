"""Basic GIS utilities for mapping Neckar monitoring stations and linking water quality results.

Uses GeoPandas, Shapely, and GDAL/OSR (`osgeo.osr`) to:
1. Represent official LUBW station locations in geographic coordinates (`EPSG:4326`).
2. Reproject coordinates cleanly into metric UTM coordinates (`EPSG:25832`, ETRS89 / UTM 32N).
3. Join station attributes with aggregated water quality metrics and export a GeoPackage.
4. Render a clean station map along the Neckar River corridor.
"""

from __future__ import annotations

from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
from osgeo import osr
from shapely.geometry import LineString, Point

from wrr.water_quality import StationInfo

osr.UseExceptions()

SOURCE_CRS = "EPSG:4326"
TARGET_CRS = "EPSG:25832"

# Downstream river order for key stations where the Neckar bends westward past Rockenau.
UPSTREAM_TO_DOWNSTREAM_ORDER: tuple[str, ...] = (
    "Oberndorf",
    "Horb",
    "Kirchentellinsfurt",
    "Wendlingen",
    "Hofen",
    "Aldingen",
    "Poppenweiler",
    "Pleidelsheim",
    "Besigheim",
    "Lauffen",
    "Kochendorf",
    "Gundelsheim",
    "Haßmersheim",
    "Guttenbach",
    "Rockenau",
    "Neckargemünd",
    "Mannheim",
)


def transform_point_with_osr(
    longitude: float,
    latitude: float,
    src_epsg: int = 4326,
    dst_epsg: int = 25832,
) -> tuple[float, float]:
    """Reproject a single (lon, lat) point using GDAL OSR bindings.

    Uses OAMS_TRADITIONAL_GIS_ORDER so inputs and outputs are always (x/lon, y/lat).
    """
    src_srs = osr.SpatialReference()
    src_srs.ImportFromEPSG(src_epsg)
    src_srs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)

    dst_srs = osr.SpatialReference()
    dst_srs.ImportFromEPSG(dst_epsg)
    dst_srs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)

    transform = osr.CoordinateTransformation(src_srs, dst_srs)
    x_out, y_out, _ = transform.TransformPoint(float(longitude), float(latitude))
    return float(x_out), float(y_out)


def build_station_geodataframe(
    stations: list[StationInfo],
    station_summaries: list[dict[str, object]] | None = None,
    classified_rows: list[dict[str, object]] | None = None,
    dst_crs: str = TARGET_CRS,
) -> gpd.GeoDataFrame:
    """Create a GeoDataFrame of Neckar monitoring stations joined with water quality results."""
    summary_by_name: dict[str, dict[str, object]] = {
        str(row["station_name"]): row for row in (station_summaries or [])
    }

    status_by_station: dict[str, dict[str, int]] = {}
    for row in classified_rows or []:
        name = str(row["station_name"])
        status = str(row["overall_status"])
        counts = status_by_station.setdefault(name, {})
        counts[status] = counts.get(status, 0) + 1

    order_lookup = {name: idx for idx, name in enumerate(UPSTREAM_TO_DOWNSTREAM_ORDER)}
    records: list[dict[str, object]] = []
    geometries: list[Point] = []
    dst_epsg = int(dst_crs.split(":")[-1])

    for st in stations:
        summary = summary_by_name.get(st.station_name, {})
        counts = status_by_station.get(st.station_name, {})
        sample_count = int(summary.get("sample_count", 0))
        easting_m, northing_m = transform_point_with_osr(
            st.longitude, st.latitude, src_epsg=4326, dst_epsg=dst_epsg
        )

        if counts.get("Poor", 0) > 0:
            worst_status = "Poor observed"
        elif counts.get("Acceptable", 0) > 0:
            worst_status = "Acceptable observed"
        elif counts.get("Good", 0) > 0:
            worst_status = "Good only"
        else:
            worst_status = "Not sampled in demo"

        records.append(
            {
                "station_id": st.station_id,
                "hvz_id": st.hvz_id,
                "station_name": st.station_name,
                "river": st.river,
                "operator": st.operator,
                "river_order": order_lookup.get(st.station_name, 999),
                "latitude_wgs84": st.latitude,
                "longitude_wgs84": st.longitude,
                "easting_m": round(easting_m, 2),
                "northing_m": round(northing_m, 2),
                "has_all_four": st.has_all_four,
                "sampled_in_study": sample_count > 0,
                "sample_count": sample_count,
                "ph_mean": summary.get("ph_mean"),
                "water_temp_c_mean": summary.get("water_temp_c_mean"),
                "turbidity_ntu_mean": summary.get("turbidity_ntu_mean"),
                "dissolved_oxygen_mg_l_mean": summary.get("dissolved_oxygen_mg_l_mean"),
                "worst_observed_status": worst_status,
            }
        )
        geometries.append(Point(st.longitude, st.latitude))

    gdf_wgs84 = gpd.GeoDataFrame(records, geometry=geometries, crs=SOURCE_CRS)
    return gdf_wgs84.to_crs(dst_crs)


def build_neckar_corridor_line(station_gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Connect ordered stations upstream-to-downstream as a schematic Neckar corridor line."""
    ordered = station_gdf.sort_values(["river_order", "latitude_wgs84"])
    coords = [(geom.x, geom.y) for geom in ordered.geometry]
    line = LineString(coords)
    return gpd.GeoDataFrame(
        [{"river": "Neckar (station corridor)", "length_km": round(line.length / 1000.0, 2)}],
        geometry=[line],
        crs=station_gdf.crs,
    )


def export_stations_geopackage(
    station_gdf: gpd.GeoDataFrame,
    out_path: str | Path,
) -> Path:
    """Write the reprojected station GeoDataFrame and corridor line to a GeoPackage."""
    path = Path(out_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        path.unlink()
    station_gdf.to_file(path, layer="neckar_stations", driver="GPKG")
    corridor = build_neckar_corridor_line(station_gdf)
    corridor.to_file(path, layer="neckar_corridor", driver="GPKG")
    return path


def plot_neckar_station_map(
    station_gdf: gpd.GeoDataFrame,
    out_path: str | Path | None = None,
) -> plt.Figure:
    """Plot Neckar monitoring stations in metric coordinates (EPSG:25832)."""
    corridor = build_neckar_corridor_line(station_gdf)

    fig, ax = plt.subplots(figsize=(9.5, 9.5))
    corridor.plot(
        ax=ax,
        color="#6baed6",
        linewidth=2.2,
        linestyle="-",
        alpha=0.8,
        zorder=1,
        label="Neckar station corridor (schematic)",
    )

    partial = station_gdf[~station_gdf["has_all_four"]]
    four_unsampled = station_gdf[station_gdf["has_all_four"] & ~station_gdf["sampled_in_study"]]
    sampled = station_gdf[station_gdf["sampled_in_study"]]

    if not partial.empty:
        partial.plot(
            ax=ax,
            color="#969696",
            marker="^",
            markersize=45,
            edgecolor="#333333",
            linewidth=0.6,
            zorder=2,
            label="LUBW partial-parameter stations",
        )

    if not four_unsampled.empty:
        four_unsampled.plot(
            ax=ax,
            color="#3182bd",
            marker="o",
            markersize=65,
            edgecolor="#111111",
            linewidth=0.7,
            zorder=3,
            label="LUBW 4-parameter stations (not in demo)",
        )

    if not sampled.empty:
        sampled.plot(
            ax=ax,
            color="#e6550d",
            marker="*",
            markersize=180,
            edgecolor="#111111",
            linewidth=0.8,
            zorder=4,
            label="Study stations (with demo WQ link)",
        )

    # Custom label offsets to prevent overlapping station callouts
    sampled_offsets = {
        "Hofen": (-135, -16),
        "Poppenweiler": (10, -4),
        "Besigheim": (10, 6),
        "Mannheim": (10, -14),
    }

    for _, row in station_gdf.iterrows():
        x, y = row.geometry.x, row.geometry.y
        name = str(row["station_name"])
        if row["sampled_in_study"]:
            do_mean = row["dissolved_oxygen_mg_l_mean"]
            temp_mean = row["water_temp_c_mean"]
            label = f"{name}\n(T={temp_mean:.1f}°C, DO={do_mean:.1f} mg/L)"
            dx, dy = sampled_offsets.get(name, (8, 4))
            ax.annotate(
                label,
                xy=(x, y),
                xytext=(dx, dy),
                textcoords="offset points",
                fontsize=8.2,
                fontweight="bold",
                color="#7f2704",
                bbox={"boxstyle": "round,pad=0.22", "fc": "white", "ec": "#e6550d", "alpha": 0.9},
            )
        elif name == "Aldingen":
            ax.annotate(
                name,
                xy=(x, y),
                xytext=(8, -6),
                textcoords="offset points",
                fontsize=7.6,
                color="#1f4e78",
            )
        elif row["has_all_four"] or name in {"Oberndorf", "Horb", "Lauffen", "Rockenau"}:
            ax.annotate(
                name,
                xy=(x, y),
                xytext=(7, -3),
                textcoords="offset points",
                fontsize=7.6,
                color="#333333",
            )

    # Add generous map margins so annotations and legend never overlap stations
    minx, miny, maxx, maxy = station_gdf.total_bounds
    ax.set_xlim(minx - 10000, maxx + 28000)
    ax.set_ylim(miny - 22000, maxy + 12000)

    # Add north arrow in upper right
    ax.annotate(
        "N",
        xy=(0.94, 0.94),
        xytext=(0.94, 0.87),
        xycoords="axes fraction",
        ha="center",
        va="center",
        fontsize=11,
        fontweight="bold",
        arrowprops={"arrowstyle": "->", "lw": 1.6, "color": "#222222"},
    )

    ax.set_title(
        "LUBW Water Quality Monitoring Stations along the Neckar River\n"
        "Coordinate Reference System: ETRS89 / UTM Zone 32N (EPSG:25832)",
        fontsize=11,
        fontweight="bold",
    )
    ax.set_xlabel("Easting [m] (EPSG:25832)")
    ax.set_ylabel("Northing [m] (EPSG:25832)")
    ax.set_aspect("equal")
    ax.grid(True, linestyle=":", alpha=0.5)
    ax.legend(loc="lower right", fontsize=8.5, framealpha=0.94)
    fig.tight_layout()

    if out_path is not None:
        Path(out_path).parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out_path, dpi=150)
    return fig
