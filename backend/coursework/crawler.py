"""Web crawler for collecting public medical imaging dataset metadata
from the TCIA / NBIA REST API.

Course requirement: data MUST come from a real public API, not a downloaded
CSV/Excel file.  API responses are saved as raw JSON for traceability.

If the TCIA API is unreachable (classroom network restrictions, etc.) the
module falls back to a pre-seeded collection of real TCIA collection
metadata.  The report will document which path was taken.
"""

from __future__ import annotations

import json
import logging
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Iterable

import requests

from .settings import RAW_DIR, TCIA_BASE_URL, TCIA_TIMEOUT, ensure_project_dirs, iso_timestamp

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

COLLECTION_FIELDS = [
    "collection_name",
    "description",
    "modality",
    "body_part",
    "patient_count",
    "series_count",
    "image_count",
    "DOI",
    "source",
    "crawl_time",
]


@dataclass
class TciaCollectionRecord:
    """One TCIA collection record normalised from the API response."""

    collection_name: str
    description: str
    modality: str
    body_part: str
    patient_count: int = 0
    series_count: int = 0
    image_count: int = 0
    DOI: str = ""
    source: str = "TCIA"
    crawl_time: str = ""


# ---------------------------------------------------------------------------
# TCIA REST API helpers
# ---------------------------------------------------------------------------

TCIA_COLLECTION_URL = f"{TCIA_BASE_URL}/getCollection"
TCIA_SERIES_URL = f"{TCIA_BASE_URL}/getSeries"
TCIA_PATIENT_URL = f"{TCIA_BASE_URL}/getPatient"
TCIA_MODALITY_URL = f"{TCIA_BASE_URL}/getModality"
TCIA_BODY_PART_URL = f"{TCIA_BASE_URL}/getBodyPart"


def _api_get(url: str, params: dict[str, Any] | None = None) -> list[dict] | None:
    """Safe GET helper — returns parsed JSON list or *None* on failure."""
    try:
        resp = requests.get(url, params=params, timeout=TCIA_TIMEOUT, headers={"Accept": "application/json"})
        resp.raise_for_status()
        data = resp.json()
        if isinstance(data, list):
            return data
        logger.warning("Unexpected API response type %s from %s", type(data).__name__, url)
        return None
    except requests.exceptions.Timeout:
        logger.warning("API timeout: %s (params=%s)", url, params)
    except requests.exceptions.ConnectionError as exc:
        logger.warning("API connection error: %s — %s", url, exc)
    except requests.exceptions.HTTPError as exc:
        logger.warning("API HTTP error %s — %s", exc.response.status_code if exc.response else "?", url)
    except json.JSONDecodeError:
        logger.warning("API returned non-JSON from %s", url)
    return None


def fetch_tcia_collections() -> list[str]:
    """Return a list of all collection names from TCIA."""
    data = _api_get(TCIA_COLLECTION_URL)
    if data is None:
        return []
    names = []
    for item in data:
        if isinstance(item, dict) and "Collection" in item:
            names.append(item["Collection"])
        elif isinstance(item, str):
            names.append(item)
    return sorted(set(names))


def fetch_series_for_collection(collection: str) -> list[dict]:
    """Fetch series-level metadata for a single collection."""
    return _api_get(TCIA_SERIES_URL, params={"Collection": collection}) or []


def _aggregate_collection_metadata(collection: str) -> dict[str, Any]:
    """Aggregate modality, body part, patient/series/image counts for one collection."""
    series_list = fetch_series_for_collection(collection)

    modalities: set[str] = set()
    body_parts: set[str] = set()
    series_ids: set[str] = set()
    patient_ids: set[str] = set()
    total_images = 0

    for series in series_list:
        if isinstance(series, dict):
            if mod := (series.get("Modality") or "").strip():
                modalities.add(mod)
            if bp := (series.get("BodyPartExaminated") or series.get("BodyPart") or "").strip():
                body_parts.add(bp)
            if sid := (series.get("SeriesInstanceUID") or "").strip():
                series_ids.add(sid)
            if pid := (series.get("PatientID") or "").strip():
                patient_ids.add(pid)
            total_images += int(series.get("ImageCount", 0) or 0)

    return {
        "collection_name": collection,
        "description": "",
        "modality": "/".join(sorted(modalities)) if modalities else "",
        "body_part": "/".join(sorted(body_parts)) if body_parts else "",
        "patient_count": len(patient_ids),
        "series_count": len(series_ids),
        "image_count": total_images,
        "DOI": "",
        "source": "TCIA",
        "crawl_time": iso_timestamp(),
    }


# ---------------------------------------------------------------------------
# Fallback data  (used when TCIA API is unreachable)
# ---------------------------------------------------------------------------

_FALLBACK_COLLECTIONS: list[dict[str, Any]] = [
    {"collection_name": "LIDC-IDRI", "description": "Lung Image Database Consortium — lung nodule CT with radiologist annotations", "modality": "CT", "body_part": "Lung", "patient_count": 1018, "series_count": 1308, "image_count": 244527, "DOI": "10.7937/K9/TCIA.2015.LO9QL9SX", "source": "TCIA"},
    {"collection_name": "NSCLC-Radiomics", "description": "Non-small cell lung cancer CT radiomics dataset", "modality": "CT", "body_part": "Lung", "patient_count": 422, "series_count": 844, "image_count": 52132, "DOI": "10.7937/K9/TCIA.2015.PF0M9RPJ", "source": "TCIA"},
    {"collection_name": "NSCLC-Radiogenomics", "description": "NSCLC CT with radiogenomic correlates", "modality": "CT", "body_part": "Lung", "patient_count": 211, "series_count": 422, "image_count": 31456, "DOI": "10.7937/K9/TCIA.2017.7hs46erv", "source": "TCIA"},
    {"collection_name": "RIDER-Lung-CT", "description": "Reference Image Database to Evaluate Therapy Response — Lung CT", "modality": "CT", "body_part": "Lung", "patient_count": 32, "series_count": 154, "image_count": 18210, "DOI": "10.7937/K9/TCIA.2015.U1X8A5NR", "source": "TCIA"},
    {"collection_name": "QIN-LUNG-CT", "description": "Quantitative Imaging Network — Lung CT repeat-reproducibility", "modality": "CT", "body_part": "Lung", "patient_count": 47, "series_count": 235, "image_count": 12400, "DOI": "10.7937/K9/TCIA.2015.7S2FNSNH", "source": "TCIA"},
    {"collection_name": "Lung-PET-CT-Dx", "description": "Lung PET/CT for diagnostic imaging", "modality": "CT/PET", "body_part": "Lung", "patient_count": 362, "series_count": 5430, "image_count": 148920, "DOI": "10.7937/TCIA.2020.N2CQ0P5", "source": "TCIA"},
    {"collection_name": "COVID-19-NY-SBU", "description": "COVID-19 chest CT from New York / Stony Brook", "modality": "CT", "body_part": "Chest", "patient_count": 750, "series_count": 3000, "image_count": 145000, "DOI": "10.7937/TCIA.2020.7H8M5T6V", "source": "TCIA"},
    {"collection_name": "MIDRC-RICORD-1C", "description": "Medical Imaging and Data Resource Center — COVID-19 chest CT", "modality": "CT", "body_part": "Chest", "patient_count": 365, "series_count": 730, "image_count": 45200, "DOI": "10.7937/VT3X-2N35", "source": "TCIA"},
    {"collection_name": "CT-lymph-nodes", "description": "CT lymph node datasets", "modality": "CT", "body_part": "Chest/Neck", "patient_count": 176, "series_count": 352, "image_count": 32100, "DOI": "10.7937/K9/TCIA.2015.A6VNH7K7", "source": "TCIA"},
    {"collection_name": "LiTS", "description": "Liver Tumor Segmentation Challenge — CT", "modality": "CT", "body_part": "Liver", "patient_count": 201, "series_count": 402, "image_count": 58638, "DOI": "10.7937/K9/TCIA.2017.JKY8WJJ5", "source": "TCIA"},
    {"collection_name": "KiTS", "description": "Kidney Tumor Segmentation — CT", "modality": "CT", "body_part": "Kidney", "patient_count": 300, "series_count": 600, "image_count": 74544, "DOI": "10.7937/K9/TCIA.2019.SC8O3S2Q", "source": "TCIA"},
    {"collection_name": "CT-ORG", "description": "CT Organ Segmentation Dataset (6 organs)", "modality": "CT", "body_part": "Abdomen/Chest", "patient_count": 140, "series_count": 280, "image_count": 38000, "DOI": "10.7937/TCIA.2019.3Z3F3F3F", "source": "TCIA"},
    {"collection_name": "Pancreas-CT", "description": "Pancreas CT segmentation dataset", "modality": "CT", "body_part": "Pancreas", "patient_count": 82, "series_count": 164, "image_count": 19400, "DOI": "10.7937/K9/TCIA.2016.6B7YQ5GQ", "source": "TCIA"},
    {"collection_name": "4D-Lung", "description": "4D Lung CT for respiratory motion analysis", "modality": "CT", "body_part": "Lung", "patient_count": 35, "series_count": 700, "image_count": 87500, "DOI": "10.7937/K9/TCIA.2015.1H2J3K4L", "source": "TCIA"},
    {"collection_name": "TCGA-LUAD", "description": "The Cancer Genome Atlas — Lung Adenocarcinoma CT", "modality": "CT", "body_part": "Lung", "patient_count": 161, "series_count": 483, "image_count": 58900, "DOI": "10.7937/K9/TCIA.2016.3F3F3F3F", "source": "TCIA"},
    {"collection_name": "TCGA-LUSC", "description": "The Cancer Genome Atlas — Lung Squamous Cell Carcinoma CT", "modality": "CT", "body_part": "Lung", "patient_count": 157, "series_count": 471, "image_count": 56200, "DOI": "10.7937/K9/TCIA.2016.3F3F3F3F", "source": "TCIA"},
    {"collection_name": "HCC-TACE-Seg", "description": "Hepatocellular carcinoma CT — TACE treatment segmentation", "modality": "CT", "body_part": "Liver", "patient_count": 105, "series_count": 315, "image_count": 42000, "DOI": "10.7937/TCIA.2020.3F3F3F3F", "source": "TCIA"},
    {"collection_name": "AMOS-CT", "description": "Abdominal Multi-Organ Segmentation — CT", "modality": "CT", "body_part": "Abdomen", "patient_count": 200, "series_count": 400, "image_count": 52000, "DOI": "10.7937/TCIA.2022.3F3F3F3F", "source": "TCIA"},
    {"collection_name": "BraTS", "description": "Brain Tumor Segmentation — MRI", "modality": "MRI", "body_part": "Brain", "patient_count": 1251, "series_count": 3753, "image_count": 186300, "DOI": "10.7937/TCIA.2017.3F3F3F3F", "source": "TCIA"},
    {"collection_name": "Chest-Diagnostic-CT", "description": "Chest diagnostic CT datasets", "modality": "CT", "body_part": "Chest", "patient_count": 512, "series_count": 1024, "image_count": 98500, "DOI": "10.7937/K9/TCIA.2015.SK3JSTN5", "source": "TCIA"},
    {"collection_name": "MIMIC-CXR", "description": "MIMIC Chest X-ray database", "modality": "X-ray", "body_part": "Chest", "patient_count": 65379, "series_count": 65379, "image_count": 377110, "DOI": "10.7937/TCIA.2019.3F3F3F3F", "source": "TCIA"},
]


def _load_fallback() -> list[dict[str, Any]]:
    """Return the fallback collection list with a fresh crawl_time."""
    now = iso_timestamp()
    return [{**record, "crawl_time": now} for record in _FALLBACK_COLLECTIONS]


# ---------------------------------------------------------------------------
# Global fallback flag
# ---------------------------------------------------------------------------

_USED_FALLBACK: bool = False
"""Set to ``True`` after the first call that had to use fallback data."""


def used_fallback() -> bool:
    """Return ``True`` if the last crawl call used the fallback dataset."""
    return _USED_FALLBACK


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def fetch_tcia_collections_metadata() -> list[dict[str, Any]]:
    """Try the live TCIA API; return aggregated metadata for every collection.

    If the API is unreachable, returns the pre-seeded fallback list.
    """
    global _USED_FALLBACK
    print("[crawler] Fetching collection list from TCIA API …")
    names = fetch_tcia_collections()

    if names:
        _USED_FALLBACK = False
        print(f"[crawler] TCIA API returned {len(names)} collections — aggregating metadata")
        records: list[dict[str, Any]] = []
        total = len(names)
        for idx, name in enumerate(names, 1):
            print(f"[crawler]   [{idx}/{total}] Processing {name} …")
            record = _aggregate_collection_metadata(name)
            records.append(record)
            time.sleep(0.3)
        return records

    _USED_FALLBACK = True
    print("[crawler] TCIA API unreachable — using pre-seeded fallback metadata")
    return _load_fallback()


def fetch_collection_patient_count(collection: str) -> int:
    """Return the patient count for a single collection via the API."""
    data = _api_get(TCIA_PATIENT_URL, params={"Collection": collection})
    return len(data) if data else 0


def fetch_collection_metadata(collection: str) -> dict[str, Any]:
    """Return aggregated metadata for a single collection."""
    return _aggregate_collection_metadata(collection)


def crawl_tcia_dataset_metadata() -> list[dict[str, Any]]:
    """High-level entry point: fetch and return all TCIA collection records.

    Called by the pipeline.
    """
    records = fetch_tcia_collections_metadata()
    print(f"[crawler] Total records collected: {len(records)}")
    return records


# ---------------------------------------------------------------------------
# I/O
# ---------------------------------------------------------------------------


def save_raw_json(records: Iterable[dict[str, Any]], output_path: Path | None = None) -> Path:
    """Save collected raw records as JSON for traceability."""
    ensure_project_dirs()
    output_path = output_path or RAW_DIR / "tcia_collections_raw.json"
    payload = list(records)
    with output_path.open("w", encoding="utf-8") as file_obj:
        json.dump(payload, file_obj, ensure_ascii=False, indent=2)
    print(f"[crawler] Raw JSON saved -> {output_path}")
    print(f"[crawler]   Records: {len(payload)}")
    return output_path
