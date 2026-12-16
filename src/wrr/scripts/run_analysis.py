"""End-to-end Neckar River water quality monitoring and GIS mapping pipeline.

Run with defaults (uses the reproducible demonstration CSV and LUBW station metadata):
    python -m wrr.scripts.run_analysis

Or analyze a real CSV exported from LUBW UDO without changing any core code:
    python -m wrr.scripts.run_analysis --input-csv path/to/real_lubw_export.csv
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # Headless backend for file output and CI
import matplotlib.pyplot as plt

from wrr.classification import (
    EDUCATIONAL_THRESHOLDS,
    classify_dataset,
    summarize_classifications,
)
from wrr.gis_stations import (
    build_station_geodataframe,
    export_stations_geopackage,
    plot_neckar_station_map,
)
from wrr.plotting import (
    plot_classification_summary,
    plot_parameter_timeseries,
    plot_station_comparison,
)
from wrr.scripts.prepare_data import DEMO_WQ_CSV, STATIONS_CSV
from wrr.scripts.prepare_data import main as prepare_data_main
from wrr.water_quality import (
    PARAMETERS,
    compute_parameter_summary,
    compute_station_summaries,
    detect_abnormal_measurements,
    load_stations_csv,
    load_water_quality_csv,
)

RESULTS_DIR = Path("results")
FIGURES_DIR = Path("figures")


def _write_dict_rows_csv(
    rows: list[dict[str, object]], fieldnames: list[str], out_path: Path
) -> None:
    """Write a list of dictionaries to a UTF-8 CSV file."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _write_markdown_summary(
    input_csv: Path,
    total_samples: int,
    counts: dict[str, int],
    param_summaries: list[dict[str, object]],
    station_summaries: list[dict[str, object]],
    abnormal_rows: list[dict[str, object]],
    out_path: Path,
) -> None:
    """Write a concise Markdown report of analysis tables and findings to results/."""
    lines: list[str] = [
        "# Neckar River Water Quality Analysis Summary",
        "",
        f"- **Input dataset**: `{input_csv.as_posix()}` ({total_samples} samples)",
        "- **Scope notice**: Educational freshwater threshold assessment "
        "(not official OGewV/EU WFD certification).",
        "",
        "## 1. Educational Classification Thresholds",
        "",
        "| Parameter | Unit | Good | Acceptable | Poor |",
        "|---|---|---|---|---|",
    ]
    for rule in EDUCATIONAL_THRESHOLDS:
        lines.append(
            f"| `{rule.parameter}` | {rule.unit} | {rule.good_description} | "
            f"{rule.acceptable_description} | {rule.poor_description} |"
        )

    lines.extend(
        [
            "",
            "## 2. Overall Classification Counts",
            "",
            "| Category | Count |",
            "|---|---|",
        ]
    )
    for category, count in counts.items():
        lines.append(f"| {category} | {count} |")

    lines.extend(
        [
            "",
            "## 3. Parameter Summary Statistics (Valid Observations Only)",
            "",
            "| Parameter | Valid (n) | Missing/Invalid | Mean | Std | Min | Median | Max |",
            "|---|---|---|---|---|---|---|---|",
        ]
    )
    for row in param_summaries:
        lines.append(
            f"| {row['label']} | {row['valid_count']} | {row['missing_or_invalid_count']} | "
            f"{row['mean']} | {row['std']} | {row['min']} | {row['median']} | {row['max']} |"
        )

    lines.extend(
        [
            "",
            "## 4. Station-Level Mean Values",
            "",
            "| Station | Samples | Mean pH | Mean Temp (°C) | "
            "Mean Turbidity (FNU/NTU) | Mean DO (mg/L) |",
            "|---|---|---|---|---|---|",
        ]
    )
    for row in station_summaries:
        lines.append(
            f"| {row['station_name']} | {row['sample_count']} | {row['ph_mean']} | "
            f"{row['water_temp_c_mean']} | {row['turbidity_ntu_mean']} | "
            f"{row['dissolved_oxygen_mg_l_mean']} |"
        )

    lines.extend(
        [
            "",
            f"## 5. Flagged Abnormal Measurements ({len(abnormal_rows)} flags)",
            "",
            "| Sample | Station | Parameter | Value | Issue Type | Detail |",
            "|---|---|---|---|---|---|",
        ]
    )
    for row in abnormal_rows:
        lines.append(
            f"| {row['sample_id']} | {row['station_name']} | `{row['parameter']}` | "
            f"{row['value']} | {row['issue_type']} | {row['detail']} |"
        )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> None:
    """Run the full Neckar water quality analysis, table export, plotting, and GIS map pipeline."""
    parser = argparse.ArgumentParser(description="Run Neckar water quality monitoring analysis.")
    parser.add_argument("--input-csv", type=Path, default=DEMO_WQ_CSV)
    parser.add_argument("--stations-csv", type=Path, default=STATIONS_CSV)
    parser.add_argument("--results-dir", type=Path, default=RESULTS_DIR)
    parser.add_argument("--figures-dir", type=Path, default=FIGURES_DIR)
    parser.add_argument("--skip-gis", action="store_true", help="Skip GeoPackage and map output.")
    args = parser.parse_args(argv)

    # Ensure default data files exist on a fresh clone
    if not args.stations_csv.exists() or (
        args.input_csv == DEMO_WQ_CSV and not args.input_csv.exists()
    ):
        prepare_data_main([])

    samples = load_water_quality_csv(args.input_csv)
    stations = load_stations_csv(args.stations_csv)

    # Core statistical summaries & classification
    param_summaries = [compute_parameter_summary(samples, p) for p in PARAMETERS]
    station_summaries = compute_station_summaries(samples)
    classified_rows = classify_dataset(samples)
    classification_counts = summarize_classifications(classified_rows)
    abnormal_rows = detect_abnormal_measurements(samples)

    # Export CSV and Markdown tables
    args.results_dir.mkdir(parents=True, exist_ok=True)
    _write_dict_rows_csv(
        classified_rows,
        [
            "sample_id",
            "station_id",
            "station_name",
            "timestamp",
            "ph",
            "ph_status",
            "water_temp_c",
            "water_temp_c_status",
            "turbidity_ntu",
            "turbidity_ntu_status",
            "dissolved_oxygen_mg_l",
            "dissolved_oxygen_mg_l_status",
            "overall_status",
            "limiting_parameters",
            "data_origin",
        ],
        args.results_dir / "classified_samples.csv",
    )
    _write_dict_rows_csv(
        param_summaries,
        [
            "parameter",
            "label",
            "total_samples",
            "valid_count",
            "missing_or_invalid_count",
            "mean",
            "std",
            "min",
            "median",
            "max",
        ],
        args.results_dir / "parameter_summary.csv",
    )
    _write_dict_rows_csv(
        station_summaries,
        [
            "station_id",
            "station_name",
            "sample_count",
            "ph_mean",
            "ph_valid_n",
            "water_temp_c_mean",
            "water_temp_c_valid_n",
            "turbidity_ntu_mean",
            "turbidity_ntu_valid_n",
            "dissolved_oxygen_mg_l_mean",
            "dissolved_oxygen_mg_l_valid_n",
        ],
        args.results_dir / "station_summary.csv",
    )
    _write_dict_rows_csv(
        abnormal_rows,
        ["sample_id", "station_name", "timestamp", "parameter", "value", "issue_type", "detail"],
        args.results_dir / "abnormal_measurements.csv",
    )
    _write_markdown_summary(
        args.input_csv,
        len(samples),
        classification_counts,
        param_summaries,
        station_summaries,
        abnormal_rows,
        args.results_dir / "summary_report.md",
    )

    # Generate figures
    args.figures_dir.mkdir(parents=True, exist_ok=True)
    fig_ts = plot_parameter_timeseries(samples, args.figures_dir / "water_quality_timeseries.png")
    plt.close(fig_ts)
    fig_cls = plot_classification_summary(
        classified_rows, args.figures_dir / "classification_summary.png"
    )
    plt.close(fig_cls)
    fig_stn = plot_station_comparison(
        station_summaries, args.figures_dir / "station_comparison.png"
    )
    plt.close(fig_stn)

    # Basic GIS integration and station map
    if not args.skip_gis:
        station_gdf = build_station_geodataframe(
            stations,
            station_summaries=station_summaries,
            classified_rows=classified_rows,
        )
        export_stations_geopackage(station_gdf, args.results_dir / "neckar_stations.gpkg")
        fig_map = plot_neckar_station_map(station_gdf, args.figures_dir / "neckar_stations_map.png")
        plt.close(fig_map)

    print(f"Processed {len(samples)} samples across {len(station_summaries)} stations.")
    print(f"Classification counts: {classification_counts}")
    print(f"Flagged abnormal measurements: {len(abnormal_rows)}")
    print(f"Wrote tables to {args.results_dir}/ and plots to {args.figures_dir}/")


if __name__ == "__main__":
    main()
