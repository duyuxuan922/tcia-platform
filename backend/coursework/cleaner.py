"""Data cleaning functions for the TCIA medical imaging dataset project.

Reads the raw JSON from the crawler, normalises field names, handles missing
values, deduplicates, adds derived fields (is_ct, is_lung_related, etc.) and
saves the result as a clean CSV.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from .settings import PROCESSED_DIR, ensure_project_dirs

TEXT_COLUMNS = ["collection_name", "description", "modality", "body_part", "DOI"]
NUMERIC_COLUMNS = ["patient_count", "series_count", "image_count"]

# ---------------------------------------------------------------------------
# Derived-field helpers
# ---------------------------------------------------------------------------

CT_KEYWORDS = ["CT", "PET/CT"]
"""Modalities considered CT (or CT-related hybrid)."""

LUNG_KEYWORDS = ["lung", "chest"]
"""Body-part keywords that indicate lung / chest relevance."""


def _flag_is_ct(df: pd.DataFrame) -> pd.Series:
    """Flag rows whose modality contains CT (including PET/CT)."""
    return df["modality"].str.upper().str.contains("CT", na=False)


def _flag_lung_related(df: pd.DataFrame) -> pd.Series:
    """Flag rows whose body_part mentions lung or chest."""
    bp_lower = df["body_part"].str.lower()
    return bp_lower.str.contains("|".join(LUNG_KEYWORDS), na=False, regex=True)


def _categorise_body_part(df: pd.DataFrame) -> pd.Series:
    """Map body_part into broad categories."""
    bp_lower = df["body_part"].str.lower()

    def _cat(val: str) -> str:
        if "lung" in val or "chest" in val:
            return "Thorax (Lung/Chest)"
        if "liver" in val:
            return "Abdomen (Liver)"
        if "kidney" in val:
            return "Abdomen (Kidney)"
        if "pancreas" in val:
            return "Abdomen (Pancreas)"
        if "abdomen" in val:
            return "Abdomen (General)"
        if "brain" in val:
            return "Head (Brain)"
        if "breast" in val:
            return "Breast"
        if "neck" in val or "head" in val:
            return "Head/Neck"
        return "Other / Multi-organ"

    return bp_lower.apply(_cat)


def _scale_level(series: pd.Series) -> pd.Series:
    """Categorise collections by patient count into small / medium / large."""
    return pd.cut(
        series,
        bins=[-1, 50, 500, 5000, float("inf")],
        labels=["small", "medium", "large", "very_large"],
    ).astype(str)


# ---------------------------------------------------------------------------
# Main cleaning function
# ---------------------------------------------------------------------------


def clean_dataset_records(records: list[dict]) -> pd.DataFrame:
    """Convert raw TCIA records into a clean Pandas DataFrame.

    Parameters
    ----------
    records : list[dict]
        Raw records as returned by *crawler.crawl_tcia_dataset_metadata()*.

    Returns
    -------
    pd.DataFrame
        Cleaned DataFrame with standardised columns and derived fields.
    """
    df = pd.DataFrame(records)

    if df.empty:
        return pd.DataFrame(
            columns=[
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
                "is_ct",
                "is_lung_related",
                "body_part_category",
                "scale_level",
            ]
        )

    # --- text columns: fill missing, strip, normalise ---
    for col in TEXT_COLUMNS:
        if col in df.columns:
            df[col] = (
                df[col]
                .fillna("")
                .astype(str)
                .str.strip()
            )
        else:
            df[col] = ""

    # --- numeric columns: coerce, fill, convert ---
    for col in NUMERIC_COLUMNS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(int)
        else:
            df[col] = 0

    # --- source / crawl_time ---
    if "source" not in df.columns:
        df["source"] = "TCIA"
    if "crawl_time" not in df.columns:
        df["crawl_time"] = ""

    # --- deduplicate ---
    df = df.drop_duplicates(subset=["collection_name"]).reset_index(drop=True)

    # --- derived fields ---
    df["is_ct"] = _flag_is_ct(df)
    df["is_lung_related"] = _flag_lung_related(df)
    df["body_part_category"] = _categorise_body_part(df)
    df["scale_level"] = _scale_level(df["patient_count"])

    return df


# ---------------------------------------------------------------------------
# I/O
# ---------------------------------------------------------------------------


def save_clean_data(df: pd.DataFrame, output_path: Path | None = None) -> Path:
    """Save the cleaned DataFrame as CSV."""
    ensure_project_dirs()
    output_path = output_path or PROCESSED_DIR / "tcia_collections_clean.csv"
    df.to_csv(output_path, index=False, encoding="utf-8-sig")
    print(f"[cleaner] Clean CSV saved -> {output_path}")
    print(f"[cleaner]   Rows: {len(df)},  Columns: {list(df.columns)}")
    return output_path
