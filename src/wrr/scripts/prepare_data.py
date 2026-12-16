"""Prepare station metadata and demonstration water quality data for the Neckar River.

Run via:
    python -m wrr.scripts.prepare_data
    python -m wrr.scripts.prepare_data --fetch-live
    python -m wrr.scripts.prepare_data --input-csv path/to/real_lubw_export.csv

Real station metadata (coordinates and measured parameter flags) come from the
Landesanstalt fuer Umwelt Baden-Wuerttemberg (LUBW) Niedrigwasser-Informationszentrum
(NIZ) public station directory. Because NIZ multi-week time series require a portal
header and UDO exports require interactive browser filtering, this script generates a
reproducible 18-sample synthetic demonstration CSV unless a real CSV is provided.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import shutil
import urllib.request
from pathlib import Path

DATA_DIR = Path("data")
STATIONS_CSV = DATA_DIR / "neckar_stations.csv"
DEMO_WQ_CSV = DATA_DIR / "neckar_water_quality_demo.csv"
VALIDATED_REAL_CSV = DATA_DIR / "neckar_water_quality_real.csv"

LUBW_NIZ_STATIONS_URL = "https://inovum-services.de/gmb/md/v1/gewaesser;1.0.0?page[limit]=1000"

# Verified official LUBW NIZ Neckar stations (EPSG:4326, WGS84), ordered upstream to downstream.
# Source: https://niz.baden-wuerttemberg.de/oberflaechengewaesser/gueteparameter
OFFLINE_NECKAR_STATIONS: list[dict[str, object]] = [
    {
        "station_id": "112236",
        "hvz_id": "00439",
        "station_name": "Oberndorf",
        "river": "Neckar",
        "operator": "RP Freiburg - DS Donaueschingen",
        "latitude": 48.289861,
        "longitude": 8.577899,
        "has_temp": True,
        "has_do": False,
        "has_ph": False,
        "has_turbidity": False,
        "has_conductivity": False,
    },
    {
        "station_id": "31942",
        "hvz_id": "00117",
        "station_name": "Horb",
        "river": "Neckar",
        "operator": "RP Karlsruhe - DS Freudenstadt",
        "latitude": 48.445978,
        "longitude": 8.706280,
        "has_temp": True,
        "has_do": False,
        "has_ph": False,
        "has_turbidity": False,
        "has_conductivity": False,
    },
    {
        "station_id": "31940",
        "hvz_id": "00086",
        "station_name": "Kirchentellinsfurt",
        "river": "Neckar",
        "operator": "RP Tübingen - DS Tübingen",
        "latitude": 48.534809,
        "longitude": 9.133616,
        "has_temp": True,
        "has_do": False,
        "has_ph": False,
        "has_turbidity": False,
        "has_conductivity": False,
    },
    {
        "station_id": "2875",
        "hvz_id": "00017",
        "station_name": "Wendlingen",
        "river": "Neckar",
        "operator": "LUBW",
        "latitude": 48.677322,
        "longitude": 9.371051,
        "has_temp": True,
        "has_do": True,
        "has_ph": True,
        "has_turbidity": True,
        "has_conductivity": True,
    },
    {
        "station_id": "2872",
        "hvz_id": "00013",
        "station_name": "Hofen",
        "river": "Neckar",
        "operator": "LUBW",
        "latitude": 48.837673,
        "longitude": 9.223332,
        "has_temp": True,
        "has_do": True,
        "has_ph": True,
        "has_turbidity": True,
        "has_conductivity": True,
    },
    {
        "station_id": "2871",
        "hvz_id": "00014",
        "station_name": "Aldingen",
        "river": "Neckar",
        "operator": "LUBW",
        "latitude": 48.866177,
        "longitude": 9.258256,
        "has_temp": True,
        "has_do": True,
        "has_ph": True,
        "has_turbidity": True,
        "has_conductivity": True,
    },
    {
        "station_id": "2870",
        "hvz_id": "00016",
        "station_name": "Poppenweiler",
        "river": "Neckar",
        "operator": "LUBW",
        "latitude": 48.912706,
        "longitude": 9.247959,
        "has_temp": True,
        "has_do": True,
        "has_ph": True,
        "has_turbidity": True,
        "has_conductivity": True,
    },
    {
        "station_id": "2868",
        "hvz_id": "00019",
        "station_name": "Pleidelsheim",
        "river": "Neckar",
        "operator": "LUBW",
        "latitude": 48.959160,
        "longitude": 9.196645,
        "has_temp": True,
        "has_do": True,
        "has_ph": True,
        "has_turbidity": False,
        "has_conductivity": True,
    },
    {
        "station_id": "2866",
        "hvz_id": "00018",
        "station_name": "Besigheim",
        "river": "Neckar",
        "operator": "LUBW",
        "latitude": 49.002320,
        "longitude": 9.147202,
        "has_temp": True,
        "has_do": True,
        "has_ph": True,
        "has_turbidity": True,
        "has_conductivity": True,
    },
    {
        "station_id": "2865",
        "hvz_id": "00010",
        "station_name": "Lauffen",
        "river": "Neckar",
        "operator": "LUBW",
        "latitude": 49.071874,
        "longitude": 9.160631,
        "has_temp": True,
        "has_do": True,
        "has_ph": False,
        "has_turbidity": False,
        "has_conductivity": False,
    },
    {
        "station_id": "2863",
        "hvz_id": "00140",
        "station_name": "Kochendorf",
        "river": "Neckar",
        "operator": "LUBW",
        "latitude": 49.216485,
        "longitude": 9.208106,
        "has_temp": True,
        "has_do": True,
        "has_ph": True,
        "has_turbidity": True,
        "has_conductivity": True,
    },
    {
        "station_id": "2862",
        "hvz_id": "00141",
        "station_name": "Gundelsheim",
        "river": "Neckar",
        "operator": "LUBW",
        "latitude": 49.279992,
        "longitude": 9.155481,
        "has_temp": True,
        "has_do": True,
        "has_ph": True,
        "has_turbidity": False,
        "has_conductivity": True,
    },
    {
        "station_id": "113997",
        "hvz_id": "09102",
        "station_name": "Haßmersheim",
        "river": "Neckar",
        "operator": "WSA Neckar",
        "latitude": 49.307052,
        "longitude": 9.149480,
        "has_temp": True,
        "has_do": False,
        "has_ph": False,
        "has_turbidity": False,
        "has_conductivity": False,
    },
    {
        "station_id": "2861",
        "hvz_id": "00245",
        "station_name": "Guttenbach",
        "river": "Neckar",
        "operator": "LUBW",
        "latitude": 49.384119,
        "longitude": 9.075223,
        "has_temp": True,
        "has_do": True,
        "has_ph": True,
        "has_turbidity": False,
        "has_conductivity": True,
    },
    {
        "station_id": "2860",
        "hvz_id": "00036",
        "station_name": "Rockenau",
        "river": "Neckar",
        "operator": "LUBW",
        "latitude": 49.431775,
        "longitude": 9.006080,
        "has_temp": True,
        "has_do": True,
        "has_ph": True,
        "has_turbidity": False,
        "has_conductivity": True,
    },
    {
        "station_id": "2858",
        "hvz_id": "00098",
        "station_name": "Neckargemünd",
        "river": "Neckar",
        "operator": "LUBW",
        "latitude": 49.409968,
        "longitude": 8.778010,
        "has_temp": True,
        "has_do": True,
        "has_ph": True,
        "has_turbidity": False,
        "has_conductivity": True,
    },
    {
        "station_id": "2855",
        "hvz_id": "00009",
        "station_name": "Mannheim",
        "river": "Neckar",
        "operator": "LUBW",
        "latitude": 49.494292,
        "longitude": 8.468707,
        "has_temp": True,
        "has_do": True,
        "has_ph": True,
        "has_turbidity": True,
        "has_conductivity": True,
    },
]

# Reproducible synthetic demonstration dataset (18 samples across 4 Neckar stations).
# Clearly marked as synthetic_demo; NOT real LUBW observations.
SYNTHETIC_DEMO_SAMPLES: list[dict[str, object]] = [
    # Spring / early summer baseline (May)
    {
        "sample_id": "NQ-001",
        "station_id": "2872",
        "station_name": "Hofen",
        "timestamp": "2025-05-10 10:00",
        "ph": 7.7,
        "water_temp_c": 14.2,
        "turbidity_ntu": 6.8,
        "dissolved_oxygen_mg_l": 10.1,
        "turbidity_unit": "FNU",
        "data_origin": "synthetic_demo",
        "notes": "Spring baseflow",
    },
    {
        "sample_id": "NQ-002",
        "station_id": "2870",
        "station_name": "Poppenweiler",
        "timestamp": "2025-05-10 11:00",
        "ph": 7.8,
        "water_temp_c": 14.6,
        "turbidity_ntu": 7.4,
        "dissolved_oxygen_mg_l": 9.8,
        "turbidity_unit": "FNU",
        "data_origin": "synthetic_demo",
        "notes": "Spring baseflow",
    },
    {
        "sample_id": "NQ-003",
        "station_id": "2866",
        "station_name": "Besigheim",
        "timestamp": "2025-05-10 12:00",
        "ph": 7.9,
        "water_temp_c": 15.1,
        "turbidity_ntu": 8.2,
        "dissolved_oxygen_mg_l": 9.5,
        "turbidity_unit": "FNU",
        "data_origin": "synthetic_demo",
        "notes": "Spring baseflow",
    },
    {
        "sample_id": "NQ-004",
        "station_id": "2855",
        "station_name": "Mannheim",
        "timestamp": "2025-05-10 14:00",
        "ph": 8.0,
        "water_temp_c": 15.8,
        "turbidity_ntu": 9.5,
        "dissolved_oxygen_mg_l": 9.2,
        "turbidity_unit": "FNU",
        "data_origin": "synthetic_demo",
        "notes": "Spring baseflow",
    },
    # Early summer warming + runoff pulse (June)
    {
        "sample_id": "NQ-005",
        "station_id": "2872",
        "station_name": "Hofen",
        "timestamp": "2025-06-18 09:00",
        "ph": 7.6,
        "water_temp_c": 19.4,
        "turbidity_ntu": 16.5,
        "dissolved_oxygen_mg_l": 8.1,
        "turbidity_unit": "FNU",
        "data_origin": "synthetic_demo",
        "notes": "Moderate rainfall runoff",
    },
    {
        "sample_id": "NQ-006",
        "station_id": "2870",
        "station_name": "Poppenweiler",
        "timestamp": "2025-06-18 10:00",
        "ph": 7.5,
        "water_temp_c": 20.4,
        "turbidity_ntu": 28.4,
        "dissolved_oxygen_mg_l": 7.6,
        "turbidity_unit": "FNU",
        "data_origin": "synthetic_demo",
        "notes": "Storm turbidity pulse",
    },
    {
        "sample_id": "NQ-007",
        "station_id": "2866",
        "station_name": "Besigheim",
        "timestamp": "2025-06-18 12:00",
        "ph": 7.6,
        "water_temp_c": 20.8,
        "turbidity_ntu": 31.2,
        "dissolved_oxygen_mg_l": 7.4,
        "turbidity_unit": "FNU",
        "data_origin": "synthetic_demo",
        "notes": "Storm turbidity pulse",
    },
    {
        "sample_id": "NQ-008",
        "station_id": "2855",
        "station_name": "Mannheim",
        "timestamp": "2025-06-18 15:00",
        "ph": 7.8,
        "water_temp_c": 21.3,
        "turbidity_ntu": 22.0,
        "dissolved_oxygen_mg_l": 7.2,
        "turbidity_unit": "FNU",
        "data_origin": "synthetic_demo",
        "notes": "Post-storm attenuation",
    },
    # Peak summer low-flow heatwave (August)
    {
        "sample_id": "NQ-009",
        "station_id": "2872",
        "station_name": "Hofen",
        "timestamp": "2025-08-05 14:00",
        "ph": 8.4,
        "water_temp_c": 23.6,
        "turbidity_ntu": 5.9,
        "dissolved_oxygen_mg_l": 6.4,
        "turbidity_unit": "FNU",
        "data_origin": "synthetic_demo",
        "notes": "Warm summer low flow",
    },
    {
        "sample_id": "NQ-010",
        "station_id": "2870",
        "station_name": "Poppenweiler",
        "timestamp": "2025-08-05 15:00",
        "ph": 8.6,
        "water_temp_c": 25.4,
        "turbidity_ntu": 6.2,
        "dissolved_oxygen_mg_l": 4.7,
        "turbidity_unit": "FNU",
        "data_origin": "synthetic_demo",
        "notes": "Thermal stress and low DO",
    },
    {
        "sample_id": "NQ-011",
        "station_id": "2866",
        "station_name": "Besigheim",
        "timestamp": "2025-08-05 16:00",
        "ph": 8.5,
        "water_temp_c": 24.8,
        "turbidity_ntu": 7.1,
        "dissolved_oxygen_mg_l": 5.4,
        "turbidity_unit": "FNU",
        "data_origin": "synthetic_demo",
        "notes": "Warm summer low flow",
    },
    {
        "sample_id": "NQ-012",
        "station_id": "2855",
        "station_name": "Mannheim",
        "timestamp": "2025-08-05 17:00",
        "ph": 8.7,
        "water_temp_c": 26.2,
        "turbidity_ntu": 8.9,
        "dissolved_oxygen_mg_l": 4.5,
        "turbidity_unit": "FNU",
        "data_origin": "synthetic_demo",
        "notes": "Heatwave hypoxia risk",
    },
    # Late summer / early autumn recovery + intentional data quality test cases
    {
        "sample_id": "NQ-013",
        "station_id": "2872",
        "station_name": "Hofen",
        "timestamp": "2025-09-12 10:00",
        "ph": 7.8,
        "water_temp_c": 18.2,
        "turbidity_ntu": 8.5,
        "dissolved_oxygen_mg_l": "",
        "turbidity_unit": "FNU",
        "data_origin": "synthetic_demo",
        "notes": "Missing DO sensor reading",
    },
    {
        "sample_id": "NQ-014",
        "station_id": "2870",
        "station_name": "Poppenweiler",
        "timestamp": "2025-09-12 11:00",
        "ph": -1.2,
        "water_temp_c": 18.5,
        "turbidity_ntu": 9.1,
        "dissolved_oxygen_mg_l": 8.3,
        "turbidity_unit": "FNU",
        "data_origin": "synthetic_demo",
        "notes": "Invalid negative pH sensor fault",
    },
    {
        "sample_id": "NQ-015",
        "station_id": "2866",
        "station_name": "Besigheim",
        "timestamp": "2025-09-12 12:00",
        "ph": 7.9,
        "water_temp_c": 18.9,
        "turbidity_ntu": -3.5,
        "dissolved_oxygen_mg_l": 8.0,
        "turbidity_unit": "FNU",
        "data_origin": "synthetic_demo",
        "notes": "Invalid negative turbidity fault",
    },
    {
        "sample_id": "NQ-016",
        "station_id": "2855",
        "station_name": "Mannheim",
        "timestamp": "2025-09-12 14:00",
        "ph": 8.0,
        "water_temp_c": 19.6,
        "turbidity_ntu": 12.4,
        "dissolved_oxygen_mg_l": 7.8,
        "turbidity_unit": "FNU",
        "data_origin": "synthetic_demo",
        "notes": "Early autumn recovery",
    },
    # Cool autumn baseline (October)
    {
        "sample_id": "NQ-017",
        "station_id": "2872",
        "station_name": "Hofen",
        "timestamp": "2025-10-15 09:00",
        "ph": 7.7,
        "water_temp_c": 11.4,
        "turbidity_ntu": 5.2,
        "dissolved_oxygen_mg_l": 10.6,
        "turbidity_unit": "FNU",
        "data_origin": "synthetic_demo",
        "notes": "Autumn cool baseflow",
    },
    {
        "sample_id": "NQ-018",
        "station_id": "2855",
        "station_name": "Mannheim",
        "timestamp": "2025-10-15 11:00",
        "ph": 7.9,
        "water_temp_c": 12.1,
        "turbidity_ntu": 7.8,
        "dissolved_oxygen_mg_l": 10.3,
        "turbidity_unit": "FNU",
        "data_origin": "synthetic_demo",
        "notes": "Autumn cool baseflow",
    },
]


def sha256_file(path: Path) -> str:
    """Compute the SHA-256 hex digest of a file."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(8192), b""):
            digest.update(chunk)
    return digest.hexdigest()


def fetch_live_neckar_stations(url: str = LUBW_NIZ_STATIONS_URL) -> list[dict[str, object]]:
    """Fetch Neckar monitoring station metadata from the public LUBW NIZ endpoint."""
    request = urllib.request.Request(url, headers={"User-Agent": "wrr-neckar-student-project/1.0"})
    with urllib.request.urlopen(request, timeout=20) as response:
        payload = json.loads(response.read().decode("utf-8"))

    stations: list[dict[str, object]] = []
    for item in payload.get("data", []):
        attrs = item.get("attributes", {})
        if "neckar" not in (attrs.get("gewaesser") or "").lower():
            continue
        geom = attrs.get("geometry", {})
        mr = attrs.get("messreihen", {})
        stations.append(
            {
                "station_id": str(item.get("id", "")),
                "hvz_id": str(attrs.get("hvz_id", "")),
                "station_name": str(attrs.get("name", "")),
                "river": str(attrs.get("gewaesser", "Neckar")),
                "operator": str(attrs.get("betreiber", "")),
                "latitude": round(float(geom["lat"]), 6),
                "longitude": round(float(geom["lon"]), 6),
                "has_temp": "temp" in mr,
                "has_do": "o2" in mr,
                "has_ph": "pH" in mr,
                "has_turbidity": "tr" in mr,
                "has_conductivity": "lf" in mr,
            }
        )
    stations.sort(key=lambda row: float(row["latitude"]))
    return stations


def write_stations_csv(stations: list[dict[str, object]], out_path: Path) -> None:
    """Write Neckar station metadata with parameter availability flags to CSV."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "station_id",
        "hvz_id",
        "station_name",
        "river",
        "operator",
        "latitude",
        "longitude",
        "crs",
        "has_temp",
        "has_do",
        "has_ph",
        "has_turbidity",
        "has_conductivity",
        "has_all_four",
    ]
    with out_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in stations:
            all_four = bool(
                row["has_temp"] and row["has_do"] and row["has_ph"] and row["has_turbidity"]
            )
            writer.writerow(
                {
                    **row,
                    "crs": "EPSG:4326",
                    "has_all_four": all_four,
                }
            )


def write_demo_water_quality_csv(out_path: Path) -> None:
    """Write the reproducible 18-sample synthetic demonstration CSV."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "sample_id",
        "station_id",
        "station_name",
        "timestamp",
        "ph",
        "water_temp_c",
        "turbidity_ntu",
        "dissolved_oxygen_mg_l",
        "turbidity_unit",
        "data_origin",
        "notes",
    ]
    with out_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(SYNTHETIC_DEMO_SAMPLES)


def main(argv: list[str] | None = None) -> None:
    """Prepare Neckar station metadata and water quality input CSVs."""
    parser = argparse.ArgumentParser(description="Prepare Neckar water quality datasets.")
    parser.add_argument(
        "--fetch-live",
        action="store_true",
        help="Attempt to fetch live station metadata from the public LUBW NIZ JSON endpoint.",
    )
    parser.add_argument(
        "--input-csv",
        type=Path,
        default=None,
        help="Optional path to a real water quality CSV to copy into data/ for analysis.",
    )
    args = parser.parse_args(argv)

    stations = OFFLINE_NECKAR_STATIONS
    source_note = "cached official LUBW NIZ station snapshot"
    if args.fetch_live:
        try:
            stations = fetch_live_neckar_stations()
            source_note = "live LUBW NIZ station directory"
        except Exception as exc:  # noqa: BLE001 - graceful offline fallback
            print(f"Live fetch failed ({exc}); falling back to {source_note}.")

    write_stations_csv(stations, STATIONS_CSV)
    print(f"Wrote {len(stations)} stations ({source_note}) to {STATIONS_CSV}")
    print(f"  SHA-256: {sha256_file(STATIONS_CSV)}")

    if args.input_csv is not None:
        if not args.input_csv.exists():
            raise FileNotFoundError(f"Provided --input-csv does not exist: {args.input_csv}")
        VALIDATED_REAL_CSV.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(args.input_csv, VALIDATED_REAL_CSV)
        print(f"Copied real input CSV to {VALIDATED_REAL_CSV}")
        print(f"  SHA-256: {sha256_file(VALIDATED_REAL_CSV)}")
    else:
        write_demo_water_quality_csv(DEMO_WQ_CSV)
        print(f"Wrote {len(SYNTHETIC_DEMO_SAMPLES)} synthetic demo samples to {DEMO_WQ_CSV}")
        print(f"  SHA-256: {sha256_file(DEMO_WQ_CSV)}")


if __name__ == "__main__":
    main()
