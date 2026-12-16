"""Light unit tests for Neckar water quality loading, analysis, and classification.

These tests use only Python's standard library and NumPy so they run quickly in
light CI (`make test` / `pytest -m "not heavy"`).
"""

from __future__ import annotations

import math

import pytest

from wrr.classification import (
    STATUS_ACCEPTABLE,
    STATUS_GOOD,
    STATUS_INCOMPLETE,
    STATUS_INVALID,
    STATUS_POOR,
    classify_parameter,
    classify_sample,
)
from wrr.water_quality import (
    WaterQualitySample,
    compute_parameter_summary,
    detect_abnormal_measurements,
    load_water_quality_csv,
)


@pytest.mark.parametrize(
    ("param", "value", "expected"),
    [
        ("ph", 6.5, STATUS_GOOD),
        ("ph", 8.5, STATUS_GOOD),
        ("ph", 6.2, STATUS_ACCEPTABLE),
        ("ph", 8.8, STATUS_ACCEPTABLE),
        ("ph", 5.8, STATUS_POOR),
        ("ph", 9.3, STATUS_POOR),
        ("ph", -0.5, STATUS_INVALID),
        ("ph", 14.5, STATUS_INVALID),
        ("ph", None, STATUS_INVALID),
        ("ph", math.nan, STATUS_INVALID),
        ("water_temp_c", 15.0, STATUS_GOOD),
        ("water_temp_c", 20.0, STATUS_GOOD),
        ("water_temp_c", 22.5, STATUS_ACCEPTABLE),
        ("water_temp_c", 26.0, STATUS_POOR),
        ("water_temp_c", -2.0, STATUS_INVALID),
        ("turbidity_ntu", 8.0, STATUS_GOOD),
        ("turbidity_ntu", 18.0, STATUS_ACCEPTABLE),
        ("turbidity_ntu", 30.0, STATUS_POOR),
        ("turbidity_ntu", -1.0, STATUS_INVALID),
        ("dissolved_oxygen_mg_l", 9.0, STATUS_GOOD),
        ("dissolved_oxygen_mg_l", 6.0, STATUS_ACCEPTABLE),
        ("dissolved_oxygen_mg_l", 4.2, STATUS_POOR),
        ("dissolved_oxygen_mg_l", -0.1, STATUS_INVALID),
    ],
)
def test_classify_parameter_thresholds(param: str, value: float | None, expected: str) -> None:
    """Each parameter must map accurately to Good, Acceptable, Poor, or Invalid."""
    assert classify_parameter(param, value) == expected


def test_classify_sample_overall_rules() -> None:
    """Verify worst-case overall classification and Incomplete precedence."""
    good_sample = WaterQualitySample(
        sample_id="S1",
        station_id="2872",
        station_name="Hofen",
        timestamp="2025-05-10 10:00",
        ph=7.5,
        water_temp_c=15.0,
        turbidity_ntu=5.0,
        dissolved_oxygen_mg_l=9.5,
    )
    assert classify_sample(good_sample)["overall_status"] == STATUS_GOOD

    acceptable_sample = WaterQualitySample(
        sample_id="S2",
        station_id="2872",
        station_name="Hofen",
        timestamp="2025-07-10 10:00",
        ph=7.6,
        water_temp_c=22.0,  # Acceptable
        turbidity_ntu=6.0,
        dissolved_oxygen_mg_l=8.0,
    )
    res_acc = classify_sample(acceptable_sample)
    assert res_acc["overall_status"] == STATUS_ACCEPTABLE
    assert res_acc["limiting_parameters"] == "water_temp_c"

    poor_sample = WaterQualitySample(
        sample_id="S3",
        station_id="2870",
        station_name="Poppenweiler",
        timestamp="2025-08-05 15:00",
        ph=8.6,  # Acceptable
        water_temp_c=25.5,  # Poor
        turbidity_ntu=6.0,  # Good
        dissolved_oxygen_mg_l=4.7,  # Poor
    )
    res_poor = classify_sample(poor_sample)
    assert res_poor["overall_status"] == STATUS_POOR
    assert "water_temp_c" in str(res_poor["limiting_parameters"])
    assert "dissolved_oxygen_mg_l" in str(res_poor["limiting_parameters"])

    incomplete_sample = WaterQualitySample(
        sample_id="S4",
        station_id="2855",
        station_name="Mannheim",
        timestamp="2025-08-05 16:00",
        ph=7.9,
        water_temp_c=26.5,  # Poor, but missing DO must still yield Incomplete
        turbidity_ntu=8.0,
        dissolved_oxygen_mg_l=None,
    )
    assert classify_sample(incomplete_sample)["overall_status"] == STATUS_INCOMPLETE


def test_load_real_style_german_csv_semicolon_and_lod(tmp_path) -> None:
    """Loader must import semicolon-delimited German CSVs with decimal commas and <LOD."""
    csv_path = tmp_path / "lubw_udo_sample.csv"
    csv_path.write_text(
        "Messstelle;Datum;pH-Wert;Wassertemperatur;Truebung;Sauerstoffgehalt\n"
        "Mannheim;2025-07-01 12:00;7,8;21,4;<0,5;8,2\n"
        "Hofen;2025-07-01 12:00;7,6;19,0;6,4;\n",
        encoding="utf-8",
    )
    samples = load_water_quality_csv(csv_path)
    assert len(samples) == 2

    first = samples[0]
    assert first.station_name == "Mannheim"
    assert first.ph == pytest.approx(7.8)
    assert first.water_temp_c == pytest.approx(21.4)
    assert first.turbidity_ntu == pytest.approx(0.25)  # half of <0.5 detection limit
    assert first.dissolved_oxygen_mg_l == pytest.approx(8.2)
    assert classify_sample(first)["overall_status"] == STATUS_ACCEPTABLE

    second = samples[1]
    assert second.dissolved_oxygen_mg_l is None
    assert classify_sample(second)["overall_status"] == STATUS_INCOMPLETE


def test_summary_stats_ignore_missing_and_invalid() -> None:
    """Summary mean/min/max must ignore None and out-of-range sensor glitches."""
    samples = [
        WaterQualitySample("1", "1", "A", "2025-01-01", 7.0, 10.0, 5.0, 10.0),
        WaterQualitySample("2", "1", "A", "2025-01-02", 8.0, 12.0, 7.0, 8.0),
        WaterQualitySample("3", "1", "A", "2025-01-03", -2.0, 14.0, None, 9.0),  # invalid pH
    ]
    ph_summary = compute_parameter_summary(samples, "ph")
    assert ph_summary["valid_count"] == 2
    assert ph_summary["missing_or_invalid_count"] == 1
    assert ph_summary["mean"] == pytest.approx(7.5)
    assert ph_summary["min"] == pytest.approx(7.0)
    assert ph_summary["max"] == pytest.approx(8.0)


def test_detect_abnormal_measurements_flags_missing_invalid_and_outlier() -> None:
    """Verify detection of missing values, physical range faults, and statistical outliers."""
    samples = [
        WaterQualitySample("1", "1", "A", "2025-01-01", 7.5, 15.0, 5.0, 9.0),
        WaterQualitySample("2", "1", "A", "2025-01-02", 7.6, 15.2, 5.2, 9.1),
        WaterQualitySample("3", "1", "A", "2025-01-03", 7.5, 14.9, 4.9, 8.9),
        WaterQualitySample("4", "1", "A", "2025-01-04", 7.4, 15.1, 5.1, 9.0),
        WaterQualitySample("5", "1", "A", "2025-01-05", 7.5, 15.0, 40.0, 9.0),  # turbidity outlier
        WaterQualitySample("6", "1", "A", "2025-01-06", -1.0, 15.0, 5.0, None),  # invalid + missing
    ]
    issues = detect_abnormal_measurements(samples, z_threshold=2.0)
    issue_types = {(item["sample_id"], item["parameter"], item["issue_type"]) for item in issues}
    assert ("5", "turbidity_ntu", "statistical_outlier") in issue_types
    assert ("6", "ph", "invalid_sensor_value") in issue_types
    assert ("6", "dissolved_oxygen_mg_l", "missing") in issue_types
