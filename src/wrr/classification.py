"""Educational threshold-based freshwater quality classification.

NOTE ON SCOPE:
These thresholds are simplified educational criteria for surface-water screening
(informed by general freshwater ecology references such as the EU Freshwater Fish
Directive 2006/44/EC, German OGewV river guidance, and LUBW NIZ thermal/oxygen
stress indicators). They are NOT official German OGewV / EU WFD ecological status
classifications and are NOT drinking water compliance standards.
"""

from __future__ import annotations

from dataclasses import dataclass

from wrr.water_quality import PARAMETERS, WaterQualitySample, validate_parameter_value

STATUS_GOOD = "Good"
STATUS_ACCEPTABLE = "Acceptable"
STATUS_POOR = "Poor"
STATUS_INVALID = "Invalid"
STATUS_INCOMPLETE = "Incomplete"


@dataclass(frozen=True)
class ThresholdSummary:
    """Reference bounds for educational classification of a single parameter."""

    parameter: str
    unit: str
    good_description: str
    acceptable_description: str
    poor_description: str
    reference_note: str


EDUCATIONAL_THRESHOLDS: tuple[ThresholdSummary, ...] = (
    ThresholdSummary(
        parameter="ph",
        unit="pH units",
        good_description="6.5 <= pH <= 8.5",
        acceptable_description="6.0 <= pH < 6.5 or 8.5 < pH <= 9.0",
        poor_description="pH < 6.0 or pH > 9.0 (within 0..14)",
        reference_note="Circumneutral freshwater aquatic life range (EU Fish / OGewV guidance).",
    ),
    ThresholdSummary(
        parameter="water_temp_c",
        unit="°C",
        good_description="0.0 <= T <= 20.0",
        acceptable_description="20.0 < T <= 25.0",
        poor_description="T > 25.0 (within 0..40)",
        reference_note="Warm-water/cyprinid river guidance; >25 °C signals thermal stress.",
    ),
    ThresholdSummary(
        parameter="turbidity_ntu",
        unit="NTU / FNU",
        good_description="0.0 <= Turb <= 10.0",
        acceptable_description="10.0 < Turb <= 25.0",
        poor_description="Turb > 25.0 (within 0..2000)",
        reference_note="Educational suspended-sediment clarity bands (LUBW measures FNU).",
    ),
    ThresholdSummary(
        parameter="dissolved_oxygen_mg_l",
        unit="mg/L",
        good_description="DO >= 7.0 (up to 25.0)",
        acceptable_description="5.0 <= DO < 7.0",
        poor_description="0.0 <= DO < 5.0",
        reference_note="Freshwater fish oxygenation threshold; <5 mg/L indicates hypoxia risk.",
    ),
)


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

    if param_name == "turbidity_ntu":
        if value <= 10.0:
            return STATUS_GOOD
        if value <= 25.0:
            return STATUS_ACCEPTABLE
        return STATUS_POOR

    if param_name == "dissolved_oxygen_mg_l":
        if value >= 7.0:
            return STATUS_GOOD
        if value >= 5.0:
            return STATUS_ACCEPTABLE
        return STATUS_POOR

    raise ValueError(f"Unsupported parameter '{param_name}'.")


def classify_sample(sample: WaterQualitySample) -> dict[str, object]:
    """Classify each parameter and assign an overall status to one sample.

    Overall sample status rules:
    - 'Incomplete' if any of the 4 parameters is missing or physically invalid.
    - Otherwise worst-case across the 4 parameters ('Poor' > 'Acceptable' > 'Good').
    """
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

    return {
        "sample_id": sample.sample_id,
        "station_id": sample.station_id,
        "station_name": sample.station_name,
        "timestamp": sample.timestamp,
        "ph": sample.ph,
        "ph_status": param_statuses["ph"],
        "water_temp_c": sample.water_temp_c,
        "water_temp_c_status": param_statuses["water_temp_c"],
        "turbidity_ntu": sample.turbidity_ntu,
        "turbidity_ntu_status": param_statuses["turbidity_ntu"],
        "dissolved_oxygen_mg_l": sample.dissolved_oxygen_mg_l,
        "dissolved_oxygen_mg_l_status": param_statuses["dissolved_oxygen_mg_l"],
        "overall_status": overall,
        "limiting_parameters": limiting,
        "data_origin": sample.data_origin,
    }


def classify_dataset(samples: list[WaterQualitySample]) -> list[dict[str, object]]:
    """Classify all samples in a dataset."""
    return [classify_sample(sample) for sample in samples]


def summarize_classifications(classified_rows: list[dict[str, object]]) -> dict[str, int]:
    """Count samples in each overall classification category."""
    counts = {
        STATUS_GOOD: 0,
        STATUS_ACCEPTABLE: 0,
        STATUS_POOR: 0,
        STATUS_INCOMPLETE: 0,
    }
    for row in classified_rows:
        status = str(row.get("overall_status", STATUS_INCOMPLETE))
        counts[status] = counts.get(status, 0) + 1
    return counts
