"""Pandas and NumPy analysis logic for TCIA collection metadata.

Provides the 10 required statistics:

 1. Dataset total count
 2. CT-related collection count
 3. Lung / chest related collection count
 4. Total patient count
 5. Mean / median / std of patient counts
 6. Top 10 collections by patient count
 7. Modality distribution
 8. Body-part distribution
 9. Scale-level distribution
10. Lung-CT recommendation list
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from .settings import REPORT_DIR, ensure_project_dirs


# ---------------------------------------------------------------------------
# Statistics helpers
# ---------------------------------------------------------------------------


def build_full_analysis(df: pd.DataFrame) -> dict:
    """Return a dict with all 10 required analysis items.

    Parameters
    ----------
    df : pd.DataFrame
        Cleaned DataFrame from *cleaner.clean_dataset_records()*.

    Returns
    -------
    dict
        Nested dictionary suitable for JSON serialisation.
    """
    if df.empty:
        return _empty_result()

    cases = df["patient_count"].to_numpy(dtype=float)

    result = {
        # 1. Total dataset count
        "total_collections": int(len(df)),
        # 2. CT related collection count
        "ct_collections": int(df["is_ct"].sum()),
        "ct_collections_pct": round(float(df["is_ct"].mean() * 100), 2),
        # 3. Lung / chest related collection count
        "lung_related_collections": int(df["is_lung_related"].sum()),
        "lung_related_pct": round(float(df["is_lung_related"].mean() * 100), 2),
        # 4. Total patient count
        "total_patients": int(df["patient_count"].sum()),
        # 5. Central tendency of patient counts
        "patient_count_mean": round(float(np.mean(cases)), 2),
        "patient_count_median": round(float(np.median(cases)), 2),
        "patient_count_std": round(float(np.std(cases, ddof=0)), 2),
        "patient_count_min": int(np.min(cases)),
        "patient_count_max": int(np.max(cases)),
        # 6. Top 10 by patient count
        "top10_collections": _top_n_list(df, "patient_count", 10),
        # 7. Modality distribution
        "modality_distribution": _group_list(df, "modality", "patient_count"),
        # 8. Body part distribution
        "body_part_distribution": _group_list(df, "body_part", "patient_count"),
        # 9. Scale level distribution
        "scale_distribution": _group_list(df, "scale_level", "patient_count"),
        # 10. Lung CT recommendation list
        "lung_ct_recommendations": _lung_ct_recommendations(df),
        # 11-12. Detail maps for drill-down interaction
        "modality_detail": _build_detail_map(df, "modality"),
        "body_part_detail": _build_detail_map(df, "body_part"),
        # Metadata
        "column_names": list(df.columns),
    }
    return result


def _empty_result() -> dict:
    return {
        "total_collections": 0,
        "ct_collections": 0,
        "ct_collections_pct": 0.0,
        "lung_related_collections": 0,
        "lung_related_pct": 0.0,
        "total_patients": 0,
        "patient_count_mean": 0.0,
        "patient_count_median": 0.0,
        "patient_count_std": 0.0,
        "patient_count_min": 0,
        "patient_count_max": 0,
        "top10_collections": [],
        "modality_distribution": [],
        "body_part_distribution": [],
        "scale_distribution": [],
        "lung_ct_recommendations": [],
        "modality_detail": {},
        "body_part_detail": {},
        "column_names": [],
    }


def _top_n_list(df: pd.DataFrame, col: str, n: int) -> list[dict]:
    """Return the top *n* rows sorted by *col* as a list of dicts."""
    cols = [
        "collection_name",
        "modality",
        "body_part",
        "patient_count",
        "series_count",
        "image_count",
    ]
    # Deduplicate in case col is already patient_count
    cols = list(dict.fromkeys(cols))
    top = df.sort_values(col, ascending=False).head(n)[cols]
    return top.to_dict(orient="records")


def _group_list(df: pd.DataFrame, group_col: str, value_col: str) -> list[dict]:
    """Group by *group_col* and return count + sum of *value_col*."""
    grouped = (
        df.groupby(group_col, as_index=False)
        .agg(
            dataset_count=("collection_name", "count"),
            total_patients=(value_col, "sum"),
        )
        .sort_values("total_patients", ascending=False)
    )
    return grouped.to_dict(orient="records")


def _build_detail_map(df: pd.DataFrame, group_col: str) -> dict[str, list[dict]]:
    """Build a detail map grouped by *group_col* for drill-down interaction.

    Returns a dict where each key is a group value and the value is a list
    of dicts with collection-level details.
    """
    detail_cols = [
        "collection_name",
        "modality",
        "body_part",
        "patient_count",
        "series_count",
        "image_count",
    ]
    result = {}
    for group_val in df[group_col].unique():
        subset = df[df[group_col] == group_val].sort_values("patient_count", ascending=False)
        result[str(group_val)] = subset[detail_cols].to_dict(orient="records")
    return result


def _lung_ct_recommendations(df: pd.DataFrame) -> list[dict]:
    """Return collections that match both CT modality and lung/chest body part."""
    mask = df["is_ct"] & df["is_lung_related"]
    subset = df[mask].sort_values("patient_count", ascending=False)
    cols = [
        "collection_name",
        "modality",
        "body_part",
        "patient_count",
        "series_count",
        "image_count",
        "DOI",
    ]
    return subset[cols].to_dict(orient="records")


# ---------------------------------------------------------------------------
# Legacy alias for backward compatibility
# ---------------------------------------------------------------------------


def build_summary(df: pd.DataFrame) -> dict:
    """Legacy: return a flat summary dict (subset of full analysis)."""
    full = build_full_analysis(df)
    return {
        "dataset_count": full["total_collections"],
        "total_cases": full["total_patients"],
        "mean_cases": full["patient_count_mean"],
        "median_cases": full["patient_count_median"],
        "std_cases": full["patient_count_std"],
        "top_modality": full["modality_distribution"][0]["body_part"] if full["modality_distribution"] else "-",
        "top_organ": full["body_part_distribution"][0]["body_part"] if full["body_part_distribution"] else "-",
    }


# ---------------------------------------------------------------------------
# I/O
# ---------------------------------------------------------------------------


def save_analysis_result(full_analysis: dict, output_path: Path | None = None) -> Path:
    """Save the full analysis dictionary as JSON."""
    ensure_project_dirs()
    output_path = output_path or REPORT_DIR / "analysis_result.json"
    with output_path.open("w", encoding="utf-8") as file_obj:
        json.dump(full_analysis, file_obj, ensure_ascii=False, indent=2)
    print(f"[analyzer] Analysis result saved -> {output_path}")
    return output_path
