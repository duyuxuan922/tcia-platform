"""Central path and configuration helpers for the Python course project.

Output paths follow the course-required layout:

    backend/data/raw/          -- raw JSON from TCIA API
    backend/data/processed/    -- cleaned CSV
    backend/data/figures/      -- Matplotlib charts
    backend/data/reports/      -- analysis JSON + text report
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

BACKEND_DIR = Path(__file__).resolve().parents[1]
PROJECT_DIR = BACKEND_DIR.parent
DATA_DIR = BACKEND_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
FIGURE_DIR = DATA_DIR / "figures"
REPORT_DIR = DATA_DIR / "reports"
CONFIG_DIR = BACKEND_DIR / "config"

# Raw / processed / report file names (match course spec exactly)
RAW_JSON_NAME = "tcia_collections_raw.json"
CLEAN_CSV_NAME = "tcia_collections_clean.csv"
ANALYSIS_JSON_NAME = "analysis_result.json"
REPORT_TXT_NAME = "analysis_report.txt"
PIPELINE_JSON_NAME = "pipeline_result.json"

# TCIA REST API
TCIA_BASE_URL = "https://services.cancerimagingarchive.net/services/v3"
TCIA_TIMEOUT = (10, 30)  # (connect, read) seconds

# Fallback data marker used in output paths
FALLBACK_MARKER = "__fallback__"


def ensure_project_dirs() -> None:
    """Create all runtime folders used by the data pipeline."""
    for path in [RAW_DIR, PROCESSED_DIR, FIGURE_DIR, REPORT_DIR]:
        path.mkdir(parents=True, exist_ok=True)


def load_json(path: Path) -> dict[str, Any]:
    """Load a UTF-8 JSON configuration file."""
    with path.open("r", encoding="utf-8") as file_obj:
        return json.load(file_obj)


def iso_timestamp() -> str:
    """Return the current UTC time in ISO-8601 format."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
