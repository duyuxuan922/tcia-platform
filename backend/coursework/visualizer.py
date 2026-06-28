"""Matplotlib visualizations for the TCIA course project.

Generates the 5 required charts:

  1. top10_patient_count.png   — bar chart of the 10 largest collections
  2. modality_distribution.png  — bar chart of dataset count per modality
  3. body_part_distribution.png — bar chart of total patients per body part
  4. scale_distribution.png     — pie/bar chart of collection scale levels
  5. lung_related_collections.png — bar chart of lung/chest CT collections
"""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

from .settings import FIGURE_DIR, ensure_project_dirs


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_COLORS = ["#4C72B0", "#55A868", "#C44E52", "#8172B2", "#CCB974", "#64B5CD"]
"""A small colour palette for consistent chart styling."""


def _save(path: Path) -> Path:
    plt.tight_layout()
    plt.savefig(path, dpi=180, bbox_inches="tight")
    plt.close()
    return path


# ---------------------------------------------------------------------------
# Chart 1: Top 10 collections by patient count
# ---------------------------------------------------------------------------


def plot_top10_patient_count(df: pd.DataFrame) -> Path:
    """Bar chart of the 10 largest TCIA collections by patient count."""
    ensure_project_dirs()
    top = df.nlargest(10, "patient_count")[["collection_name", "patient_count"]]
    top = top.sort_values("patient_count")

    plt.figure(figsize=(10, 5.5))
    bars = plt.barh(top["collection_name"], top["patient_count"], color=_COLORS[0])
    plt.bar_label(bars, fmt="%d", padding=2)
    plt.title("Top 10 TCIA Collections by Patient Count")
    plt.xlabel("Patient Count")
    plt.ylabel("Collection Name")
    plt.tight_layout()
    out = FIGURE_DIR / "top10_patient_count.png"
    return _save(out)


# ---------------------------------------------------------------------------
# Chart 2: Modality distribution
# ---------------------------------------------------------------------------


def plot_modality_distribution(df: pd.DataFrame) -> Path:
    """Bar chart of dataset count by imaging modality."""
    ensure_project_dirs()
    table = (
        df.groupby("modality", as_index=False)
        .agg(dataset_count=("collection_name", "count"))
        .sort_values("dataset_count", ascending=False)
    )
    plt.figure(figsize=(8, 5))
    colors = _COLORS[: len(table)]
    bars = plt.bar(table["modality"], table["dataset_count"], color=colors)
    plt.bar_label(bars, fmt="%d", padding=2)
    plt.title("Dataset Count by Imaging Modality")
    plt.xlabel("Modality")
    plt.ylabel("Number of Collections")
    out = FIGURE_DIR / "modality_distribution.png"
    return _save(out)


# ---------------------------------------------------------------------------
# Chart 3: Body-part distribution
# ---------------------------------------------------------------------------


def plot_body_part_distribution(df: pd.DataFrame) -> Path:
    """Horizontal bar chart of total patients by body part."""
    ensure_project_dirs()
    table = (
        df.groupby("body_part", as_index=False)
        .agg(dataset_count=("collection_name", "count"), total_patients=("patient_count", "sum"))
        .sort_values("total_patients", ascending=False)
        .head(10)
    )
    table = table.sort_values("total_patients")

    plt.figure(figsize=(10, 5.5))
    colors = _COLORS[: len(table)]
    bars = plt.barh(table["body_part"], table["total_patients"], color=colors)
    plt.bar_label(bars, fmt="%d", padding=2)
    plt.title("Total Patients by Body Part (Top 10)")
    plt.xlabel("Total Patients")
    plt.ylabel("Body Part")
    out = FIGURE_DIR / "body_part_distribution.png"
    return _save(out)


# ---------------------------------------------------------------------------
# Chart 4: Scale distribution
# ---------------------------------------------------------------------------


def plot_scale_distribution(df: pd.DataFrame) -> Path:
    """Bar chart showing how many collections fall into each scale level."""
    ensure_project_dirs()
    table = (
        df["scale_level"]
        .value_counts()
        .reindex(["small", "medium", "large", "very_large"], fill_value=0)
    )
    plt.figure(figsize=(7, 5))
    colors = [_COLORS[0], _COLORS[1], _COLORS[2], _COLORS[3]]
    bars = plt.bar(table.index, table.values, color=colors)
    plt.bar_label(bars, fmt="%d", padding=2)
    plt.title("Collection Size Distribution")
    plt.xlabel("Scale Level")
    plt.ylabel("Number of Collections")
    plt.grid(axis="y", alpha=0.3)
    out = FIGURE_DIR / "scale_distribution.png"
    return _save(out)


# ---------------------------------------------------------------------------
# Chart 5: Lung-related collections
# ---------------------------------------------------------------------------


def plot_lung_related_collections(df: pd.DataFrame) -> Path:
    """Bar chart of lung / chest CT collections sorted by patient count."""
    ensure_project_dirs()
    lung = df[df["is_lung_related"] & df["is_ct"]].copy()
    if lung.empty:
        lung = df[df["is_lung_related"]].copy()
    if lung.empty:
        lung = df.head(5).copy()

    lung = lung.sort_values("patient_count")
    labels = lung["collection_name"] + " (" + lung["modality"] + ")"
    colors = [_COLORS[1] if "CT" in m.upper() else _COLORS[0] for m in lung["modality"]]

    plt.figure(figsize=(10, 5))
    bars = plt.barh(labels, lung["patient_count"], color=colors)
    plt.bar_label(bars, fmt="%d", padding=2)
    plt.title("Lung / Chest Related CT Collections")
    plt.xlabel("Patient Count")
    plt.ylabel("Collection (Modality)")
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor=_COLORS[1], label="CT"),
        Patch(facecolor=_COLORS[0], label="Other"),
    ]
    plt.legend(handles=legend_elements, loc="lower right")
    out = FIGURE_DIR / "lung_related_collections.png"
    return _save(out)


# ---------------------------------------------------------------------------
# Batch entry point
# ---------------------------------------------------------------------------


def create_all_figures(df: pd.DataFrame) -> list[Path]:
    """Generate all 5 figures required by the course spec.

    Returns
    -------
    list[Path]
        Paths to the 5 generated PNG files.
    """
    return [
        plot_top10_patient_count(df),
        plot_modality_distribution(df),
        plot_body_part_distribution(df),
        plot_scale_distribution(df),
        plot_lung_related_collections(df),
    ]
