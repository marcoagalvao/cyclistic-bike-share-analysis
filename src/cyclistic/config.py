"""Project paths and labels shared by the pipeline, the notebook and the app."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SQL_DIR = ROOT / "sql"
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
MARTS_DIR = ROOT / "app" / "data"
ASSETS_DIR = ROOT / "docs" / "assets"

RAW_GLOB = RAW_DIR / "*-divvy-tripdata.csv"
CLEAN_PARQUET = PROCESSED_DIR / "trips_clean.parquet"

# SQL steps, executed in this order.
SQL_STEPS = [
    "00_macros.sql",
    "01_load_raw.sql",
    "02_flag_trips.sql",
    "03_quality_log.sql",
    "04_clean_trips.sql",
    "05_marts.sql",
]

# Tables exported for the dashboard (small, versioned) and their file names.
MART_TABLES = [
    "mart_trips",
    "mart_duration",
    "mart_stations",
    "mart_commute_routes",
    "quality_log",
    "pipeline_summary",
]

RIDER_LABELS = {"member": "Member", "casual": "Casual"}
BIKE_LABELS = {
    "classic_bike": "Classic bike",
    "electric_bike": "E-bike",
    "electric_scooter": "E-scooter",
}
DAY_LABELS = {1: "Mon", 2: "Tue", 3: "Wed", 4: "Thu", 5: "Fri", 6: "Sat", 7: "Sun"}
