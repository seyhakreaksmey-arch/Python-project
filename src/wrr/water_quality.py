"""Water quality data loading, validation, summary statistics, and anomaly detection.

This module uses only the Python standard library and NumPy so that all core
calculations and light unit tests can run even without the heavy geospatial stack.
"""

from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np

PARAMETERS: tuple[str, ...] = (
    "ph",
    "water_temp_c",
    "turbidity_ntu",
    "dissolved_oxygen_mg_l",
)

PARAMETER_LABELS: dict[str, str] = {
    "ph": "pH [-]",
    "water_temp_c": "Water Temperature [°C]",
    "turbidity_ntu": "Turbidity [NTU/FNU]",
    "dissolved_oxygen_mg_l": "Dissolved Oxygen [mg/L]",
}

# Physical plausibility bounds for river surface water.
# Values outside these bounds indicate sensor glitches or data-entry errors.
PHYSICAL_BOUNDS: dict[str, tuple[float, float]] = {
    "ph": (0.0, 14.0),
    "water_temp_c": (0.0, 40.0),
    "turbidity_ntu": (0.0, 2000.0),
    "dissolved_oxygen_mg_l": (0.0, 25.0),
}

# Maps common English and German/LUBW CSV header names to our canonical field names.
COLUMN_ALIASES: dict[str, str] = {
    "sample_id": "sample_id",
    "proben_id": "sample_id",
    "id": "sample_id",
    "station_id": "station_id",
    "messstellen_id": "station_id",
    "mst_id": "station_id",
    "station_name": "station_name",
    "station": "station_name",
    "messstelle": "station_name",
    "timestamp": "timestamp",
    "datum": "timestamp",
    "date": "timestamp",
    "zeitpunkt": "timestamp",
    "messzeitpunkt": "timestamp",
    "ph": "ph",
    "ph_wert": "ph",
    "water_temp_c": "water_temp_c",
    "wassertemperatur": "water_temp_c",
    "wassertemperatur_c": "water_temp_c",
    "temp_c": "water_temp_c",
    "temp": "water_temp_c",
    "turbidity_ntu": "turbidity_ntu",
    "turbidity_fnu": "turbidity_ntu",
    "turbidity": "turbidity_ntu",
    "truebung": "turbidity_ntu",
    "truebung_fnu": "turbidity_ntu",
    "dissolved_oxygen_mg_l": "dissolved_oxygen_mg_l",
    "do_mg_l": "dissolved_oxygen_mg_l",
    "sauerstoffgehalt": "dissolved_oxygen_mg_l",
    "sauerstoff_mg_l": "dissolved_oxygen_mg_l",
    "o2_mg_l": "dissolved_oxygen_mg_l",
    "turbidity_unit": "turbidity_unit",
    "data_origin": "data_origin",
    "notes": "notes",
    "bemerkung": "notes",
}


@dataclass(frozen=True)
class StationInfo:
    """Metadata and WGS84 coordinates for a Neckar monitoring station."""

    station_id: str
    hvz_id: str
    station_name: str
    river: str
    operator: str
    latitude: float
    longitude: float
    crs: str = "EPSG:4326"
    has_temp: bool = False
    has_do: bool = False
    has_ph: bool = False
    has_turbidity: bool = False
    has_conductivity: bool = False
    has_all_four: bool = False


@dataclass(frozen=True)
class WaterQualitySample:
    """Single water quality observation with the four core monitoring parameters."""

    sample_id: str
    station_id: str
    station_name: str
    timestamp: str
    ph: float | None
    water_temp_c: float | None
    turbidity_ntu: float | None
    dissolved_oxygen_mg_l: float | None
    turbidity_unit: str = "FNU"
    data_origin: str = "unknown"
    notes: str = ""

    def get_parameter(self, param_name: str) -> float | None:
        """Return the measurement for one of the four canonical parameter names."""
        if param_name not in PARAMETERS:
            raise ValueError(f"Unknown parameter '{param_name}'. Expected one of {PARAMETERS}.")
        return getattr(self, param_name)


def _normalize_header(name: str) -> str:
    """Normalize CSV column names to lowercase underscore format for alias lookup."""
    cleaned = name.strip().lower()
    for old, new in (
        (" ", "_"),
        ("-", "_"),
        ("/", "_"),
        ("(", ""),
        (")", ""),
        ("°", ""),
        ("ä", "ae"),
        ("ö", "oe"),
        ("ü", "ue"),
        ("ß", "ss"),
    ):
        cleaned = cleaned.replace(old, new)
    while "__" in cleaned:
        cleaned = cleaned.replace("__", "_")
    return cleaned.strip("_")


def parse_numeric_value(
    raw_value: str | float | int | None, *, decimal_comma: bool = False
) -> float | None:
    """Parse a numeric field, handling empty cells, 'NA', and '<LOD' censored strings.

    For below-detection-limit strings such as '<0.5', half the detection limit (0.25)
    is returned as a common environmental screening convention.
    """
    if raw_value is None:
        return None
    if isinstance(raw_value, (int, float)):
        val = float(raw_value)
        return None if math.isnan(val) else val

    text = raw_value.strip()
    if text == "" or text.lower() in {"na", "nan", "null", "none", "-", "n.a."}:
        return None

    if decimal_comma and "," in text and "." not in text:
        text = text.replace(",", ".")

    # Handle below-detection-limit values such as "<0.5" or "< 0,5"
    if text.startswith("<"):
        limit_text = text[1:].strip()
        try:
            limit = float(limit_text)
            return 0.5 * limit
        except ValueError:
            return None

    try:
        val = float(text)
    except ValueError:
        return None
    return None if math.isnan(val) else val


def _parse_bool(raw_value: str | bool | None) -> bool:
    """Parse boolean strings from CSV files."""
    if isinstance(raw_value, bool):
        return raw_value
    if raw_value is None:
        return False
    return raw_value.strip().lower() in {"true", "1", "yes", "ja"}


def load_stations_csv(csv_path: str | Path) -> list[StationInfo]:
    """Load monitoring station metadata from a CSV file."""
    path = Path(csv_path)
    stations: list[StationInfo] = []
    with path.open("r", newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            stations.append(
                StationInfo(
                    station_id=str(row.get("station_id", "")).strip(),
                    hvz_id=str(row.get("hvz_id", "")).strip(),
                    station_name=str(row.get("station_name", "")).strip(),
                    river=str(row.get("river", "Neckar")).strip(),
                    operator=str(row.get("operator", "")).strip(),
                    latitude=float(row["latitude"]),
                    longitude=float(row["longitude"]),
                    crs=str(row.get("crs", "EPSG:4326")).strip() or "EPSG:4326",
                    has_temp=_parse_bool(row.get("has_temp")),
                    has_do=_parse_bool(row.get("has_do")),
                    has_ph=_parse_bool(row.get("has_ph")),
                    has_turbidity=_parse_bool(row.get("has_turbidity")),
                    has_conductivity=_parse_bool(row.get("has_conductivity")),
                    has_all_four=_parse_bool(row.get("has_all_four")),
                )
            )
    return stations


def load_water_quality_csv(csv_path: str | Path) -> list[WaterQualitySample]:
    """Load water quality samples from either the demo CSV or a real LUBW/UDO CSV export.

    Automatically detects comma (',') vs. semicolon (';') delimiters and handles German
    decimal commas when semicolon-delimited files are imported.
    """
    path = Path(csv_path)
    with path.open("r", newline="", encoding="utf-8-sig") as handle:
        sample_text = handle.read(4096)
        handle.seek(0)
        # Semicolon-separated CSVs are common in German Excel / LUBW UDO exports.
        delimiter = ";" if sample_text.count(";") > sample_text.count(",") else ","
        decimal_comma = delimiter == ";"

        reader = csv.DictReader(handle, delimiter=delimiter)
        if reader.fieldnames is None:
            return []

        header_map: dict[str, str] = {}
        for raw_col in reader.fieldnames:
            norm = _normalize_header(raw_col)
            if norm in COLUMN_ALIASES:
                header_map[raw_col] = COLUMN_ALIASES[norm]

        samples: list[WaterQualitySample] = []
        for idx, raw_row in enumerate(reader, start=1):
            mapped: dict[str, str] = {}
            for raw_col, val in raw_row.items():
                canonical = header_map.get(raw_col)
                if canonical and canonical not in mapped:
                    mapped[canonical] = (val or "").strip()

            station_name = mapped.get("station_name") or "Unknown"
            station_id = mapped.get("station_id") or station_name
            sample_id = mapped.get("sample_id") or f"ROW-{idx:03d}"

            samples.append(
                WaterQualitySample(
                    sample_id=sample_id,
                    station_id=station_id,
                    station_name=station_name,
                    timestamp=mapped.get("timestamp", ""),
                    ph=parse_numeric_value(mapped.get("ph"), decimal_comma=decimal_comma),
                    water_temp_c=parse_numeric_value(
                        mapped.get("water_temp_c"), decimal_comma=decimal_comma
                    ),
                    turbidity_ntu=parse_numeric_value(
                        mapped.get("turbidity_ntu"), decimal_comma=decimal_comma
                    ),
                    dissolved_oxygen_mg_l=parse_numeric_value(
                        mapped.get("dissolved_oxygen_mg_l"), decimal_comma=decimal_comma
                    ),
                    turbidity_unit=mapped.get("turbidity_unit") or "FNU",
                    data_origin=mapped.get("data_origin") or "imported_csv",
                    notes=mapped.get("notes", ""),
                )
            )
    return samples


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


def get_valid_values(samples: list[WaterQualitySample], param_name: str) -> np.ndarray:
    """Return a 1D NumPy array of physically valid measurements for one parameter."""
    valid: list[float] = []
    for sample in samples:
        value = sample.get_parameter(param_name)
        ok, _ = validate_parameter_value(param_name, value)
        if ok and value is not None:
            valid.append(float(value))
    return np.asarray(valid, dtype=float)


def compute_parameter_summary(
    samples: list[WaterQualitySample], param_name: str
) -> dict[str, float | int | str | None]:
    """Compute summary statistics (mean, std, min, median, max) on valid readings."""
    values = get_valid_values(samples, param_name)
    total = len(samples)
    valid_count = int(values.size)
    invalid_or_missing = total - valid_count

    if valid_count == 0:
        return {
            "parameter": param_name,
            "label": PARAMETER_LABELS[param_name],
            "total_samples": total,
            "valid_count": 0,
            "missing_or_invalid_count": invalid_or_missing,
            "mean": None,
            "std": None,
            "min": None,
            "median": None,
            "max": None,
        }

    std_val = float(np.std(values, ddof=1)) if valid_count > 1 else 0.0
    return {
        "parameter": param_name,
        "label": PARAMETER_LABELS[param_name],
        "total_samples": total,
        "valid_count": valid_count,
        "missing_or_invalid_count": invalid_or_missing,
        "mean": round(float(np.mean(values)), 3),
        "std": round(std_val, 3),
        "min": round(float(np.min(values)), 3),
        "median": round(float(np.median(values)), 3),
        "max": round(float(np.max(values)), 3),
    }


def compute_station_summaries(samples: list[WaterQualitySample]) -> list[dict[str, object]]:
    """Aggregate valid counts and mean parameter values per monitoring station."""
    grouped: dict[str, list[WaterQualitySample]] = {}
    for sample in samples:
        grouped.setdefault(sample.station_name, []).append(sample)

    rows: list[dict[str, object]] = []
    for station_name, station_samples in grouped.items():
        station_id = station_samples[0].station_id
        row: dict[str, object] = {
            "station_id": station_id,
            "station_name": station_name,
            "sample_count": len(station_samples),
        }
        for param in PARAMETERS:
            summary = compute_parameter_summary(station_samples, param)
            row[f"{param}_mean"] = summary["mean"]
            row[f"{param}_valid_n"] = summary["valid_count"]
        rows.append(row)
    return rows


def detect_abnormal_measurements(
    samples: list[WaterQualitySample],
    z_threshold: float = 2.0,
) -> list[dict[str, object]]:
    """Identify missing values, physically invalid faults, and statistical outliers.

    Returns a list of issue dictionaries suitable for exporting as an anomalies CSV table.
    """
    # Precompute sample mean and std for valid observations of each parameter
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
    return abnormal
