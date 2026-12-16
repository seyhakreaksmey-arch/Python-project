"""Plotting helpers for hydraulics and Neckar water quality monitoring."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np

from wrr.classification import (
    STATUS_ACCEPTABLE,
    STATUS_GOOD,
    STATUS_INCOMPLETE,
    STATUS_POOR,
)
from wrr.water_quality import (
    PARAMETERS,
    WaterQualitySample,
    validate_parameter_value,
)


def plot_profile(x, zbed, zwse):
    """Plot bed elevation and water surface elevation along a 1D channel reach."""
    plt.figure()
    plt.plot(x, zbed, label="Bed")
    plt.plot(x, zwse, label="Water surface")
    plt.xlabel("x [m]")
    plt.ylabel("Elevation [m]")
    plt.legend()


def _parse_timestamp(ts_text: str) -> datetime | None:
    """Parse common ISO or 'YYYY-MM-DD HH:MM' timestamps for plotting."""
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d", "%d.%m.%Y %H:%M"):
        try:
            return datetime.strptime(ts_text.strip(), fmt)
        except ValueError:
            continue
    return None


def plot_parameter_timeseries(
    samples: list[WaterQualitySample],
    out_path: str | Path | None = None,
) -> plt.Figure:
    """Create a 2x2 time-series plot of pH, temperature, turbidity, and DO by station.

    Shaded green and yellow background bands indicate the educational 'Good' and
    'Acceptable' threshold zones. Missing or physically invalid readings are omitted
    from the plotted lines.
    """
    fig, axes = plt.subplots(2, 2, figsize=(12, 8), sharex=True)
    panel_specs = [
        ("ph", "pH [-]", (6.5, 8.5), (6.0, 9.0), (5.0, 9.5)),
        ("water_temp_c", "Water Temperature [°C]", (0.0, 20.0), (20.0, 25.0), (8.0, 29.0)),
        ("turbidity_ntu", "Turbidity [FNU / NTU]", (0.0, 10.0), (10.0, 25.0), (0.0, 36.0)),
        ("dissolved_oxygen_mg_l", "Dissolved Oxygen [mg/L]", (7.0, 14.0), (5.0, 7.0), (3.0, 12.5)),
    ]

    station_names = list(dict.fromkeys(s.station_name for s in samples))
    colors = plt.cm.tab10(np.linspace(0, 0.8, max(len(station_names), 1)))

    for ax, (param, ylabel, good_band, acc_band, ylim) in zip(axes.flat, panel_specs, strict=True):
        # Educational threshold bands
        ax.axhspan(good_band[0], good_band[1], color="#d9f0d3", alpha=0.45, zorder=0)
        if param == "ph":
            ax.axhspan(6.0, 6.5, color="#fef0d9", alpha=0.55, zorder=0)
            ax.axhspan(8.5, 9.0, color="#fef0d9", alpha=0.55, zorder=0)
            ax.axhline(6.5, color="#238b45", linestyle="--", linewidth=0.9, alpha=0.7)
            ax.axhline(8.5, color="#238b45", linestyle="--", linewidth=0.9, alpha=0.7)
        else:
            ax.axhspan(acc_band[0], acc_band[1], color="#fef0d9", alpha=0.55, zorder=0)
            threshold_line = good_band[1] if param != "dissolved_oxygen_mg_l" else good_band[0]
            poor_line = acc_band[1] if param != "dissolved_oxygen_mg_l" else acc_band[0]
            ax.axhline(threshold_line, color="#238b45", linestyle="--", linewidth=0.9, alpha=0.7)
            ax.axhline(poor_line, color="#d95f0e", linestyle=":", linewidth=1.0, alpha=0.8)

        for station, color in zip(station_names, colors, strict=False):
            dates: list[datetime] = []
            vals: list[float] = []
            for sample in samples:
                if sample.station_name != station:
                    continue
                val = sample.get_parameter(param)
                ok, _ = validate_parameter_value(param, val)
                dt = _parse_timestamp(sample.timestamp)
                if ok and val is not None and dt is not None:
                    dates.append(dt)
                    vals.append(val)
            if dates:
                order = np.argsort(dates)
                ordered_dates = [dates[i] for i in order]
                ordered_vals = [vals[i] for i in order]
                ax.plot(
                    ordered_dates,
                    ordered_vals,
                    marker="o",
                    linewidth=1.6,
                    markersize=5,
                    color=color,
                    label=station,
                )

        ax.set_ylabel(ylabel)
        ax.set_ylim(ylim)
        ax.grid(True, linestyle=":", alpha=0.45)

    axes[1, 0].xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m-%d"))
    axes[1, 1].xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m-%d"))
    for ax in (axes[1, 0], axes[1, 1]):
        ax.tick_params(axis="x", rotation=25)
        ax.set_xlabel("Sample Date")

    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="upper center",
        ncol=min(len(labels), 4),
        bbox_to_anchor=(0.5, 0.94),
    )
    fig.suptitle(
        "Neckar River Water Quality Time Series (Shaded: Green = Good, Amber = Acceptable)",
        fontsize=12,
        fontweight="bold",
        y=0.99,
    )
    fig.tight_layout(rect=(0.0, 0.0, 1.0, 0.90))

    if out_path is not None:
        Path(out_path).parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out_path, dpi=150)
    return fig


def plot_classification_summary(
    classified_rows: list[dict[str, object]],
    out_path: str | Path | None = None,
) -> plt.Figure:
    """Plot overall sample classification counts and parameter-level status breakdown."""
    fig, (ax_left, ax_right) = plt.subplots(1, 2, figsize=(12, 4.8))

    overall_order = [STATUS_GOOD, STATUS_ACCEPTABLE, STATUS_POOR, STATUS_INCOMPLETE]
    status_colors = {
        STATUS_GOOD: "#2ca25f",
        STATUS_ACCEPTABLE: "#fec44f",
        STATUS_POOR: "#de2d26",
        STATUS_INCOMPLETE: "#756bb1",
    }

    overall_counts = [
        sum(1 for row in classified_rows if row.get("overall_status") == st) for st in overall_order
    ]
    bars = ax_left.bar(
        overall_order,
        overall_counts,
        color=[status_colors[st] for st in overall_order],
        edgecolor="#333333",
        linewidth=0.7,
    )
    ax_left.bar_label(bars, padding=3)
    ax_left.set_title("Overall Sample Classification")
    ax_left.set_ylabel("Number of Samples")
    ax_left.set_ylim(0, max(overall_counts + [1]) + 2)
    ax_left.grid(axis="y", linestyle=":", alpha=0.45)

    # Right panel: parameter-level stacked bar chart
    param_short = {
        "ph": "pH",
        "water_temp_c": "Temp (°C)",
        "turbidity_ntu": "Turbidity",
        "dissolved_oxygen_mg_l": "DO (mg/L)",
    }
    param_labels = [param_short[p] for p in PARAMETERS]
    bottom = np.zeros(len(PARAMETERS))
    param_statuses = [
        (STATUS_GOOD, status_colors[STATUS_GOOD], "Good"),
        (STATUS_ACCEPTABLE, status_colors[STATUS_ACCEPTABLE], "Acceptable"),
        (STATUS_POOR, status_colors[STATUS_POOR], "Poor"),
        ("Invalid", status_colors[STATUS_INCOMPLETE], "Invalid / Missing"),
    ]
    for status_key, color, legend_label in param_statuses:
        counts = np.array(
            [
                sum(1 for row in classified_rows if row.get(f"{p}_status") == status_key)
                for p in PARAMETERS
            ],
            dtype=float,
        )
        ax_right.bar(
            param_labels,
            counts,
            bottom=bottom,
            color=color,
            edgecolor="#333333",
            linewidth=0.6,
            label=legend_label,
        )
        bottom += counts

    ax_right.set_title("Parameter-Level Threshold Ratings")
    ax_right.set_ylabel("Number of Measurements")
    ax_right.set_ylim(0, max(len(classified_rows), 1) * 1.25)
    ax_right.grid(axis="y", linestyle=":", alpha=0.45)
    ax_right.legend(loc="upper center", ncol=2, fontsize=8.5)

    fig.suptitle("Educational Threshold-Based Water Quality Classification", fontweight="bold")
    fig.tight_layout()

    if out_path is not None:
        Path(out_path).parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out_path, dpi=150)
    return fig


def plot_station_comparison(
    station_summaries: list[dict[str, object]],
    out_path: str | Path | None = None,
) -> plt.Figure:
    """Compare mean temperature, dissolved oxygen, and turbidity across sampled stations."""
    stations = [str(row["station_name"]) for row in station_summaries]
    x = np.arange(len(stations))

    fig, axes = plt.subplots(1, 3, figsize=(13, 4.5))
    metrics = [
        ("water_temp_c_mean", "Mean Water Temp [°C]", "#ef8a62", 20.0),
        ("dissolved_oxygen_mg_l_mean", "Mean Dissolved Oxygen [mg/L]", "#67a9cf", 7.0),
        ("turbidity_ntu_mean", "Mean Turbidity [FNU / NTU]", "#a6bddb", 10.0),
    ]

    for ax, (col, title, color, ref_line) in zip(axes, metrics, strict=True):
        values = [float(row[col]) if row.get(col) is not None else 0.0 for row in station_summaries]
        bars = ax.bar(x, values, color=color, edgecolor="#333333", linewidth=0.7)
        ax.bar_label(bars, fmt="%.1f", padding=2, fontsize=8.5)
        ax.axhline(ref_line, color="#238b45", linestyle="--", linewidth=1.0, label="Good limit")
        ax.set_xticks(x)
        ax.set_xticklabels(stations, rotation=20, ha="right")
        ax.set_title(title, fontsize=10)
        ax.set_ylim(0, max(values + [ref_line]) * 1.25)
        ax.grid(axis="y", linestyle=":", alpha=0.45)
        ax.legend(fontsize=8)

    fig.suptitle(
        "Upstream-to-Downstream Station Mean Comparison (Valid Readings Only)",
        fontweight="bold",
    )
    fig.tight_layout()

    if out_path is not None:
        Path(out_path).parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out_path, dpi=150)
    return fig
