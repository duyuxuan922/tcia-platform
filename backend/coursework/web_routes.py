"""FastAPI routes that expose the Python course analysis module.

Route prefix: ``/api/coursework``

Endpoints
---------
POST /api/coursework/run          — run the full pipeline
GET  /api/coursework/summary      — pipeline result summary
GET  /api/coursework/datasets     — cleaned data table (JSON)
GET  /api/coursework/figures      — list of generated figure paths
GET  /api/coursework/figures/{filename} — serve a figure PNG
GET  /api/coursework/report       — serve the text report content
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse, PlainTextResponse

from .pipeline import run_pipeline
from .settings import FIGURE_DIR, PROCESSED_DIR, REPORT_DIR

router = APIRouter(prefix="/api/coursework", tags=["Python Course Project"])

PIPELINE_RESULT = REPORT_DIR / "pipeline_result.json"


def _ensure_result() -> dict:
    """Return the cached pipeline result, running once if missing."""
    if not PIPELINE_RESULT.exists():
        return run_pipeline()
    return json.loads(PIPELINE_RESULT.read_text(encoding="utf-8"))


@router.post("/run")
def run_course_project() -> dict:
    """Run the full data pipeline from the web API."""
    try:
        return run_pipeline()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.get("/summary")
def get_course_project_summary() -> dict:
    """Read the latest pipeline result; run once automatically if missing."""
    return _ensure_result()


@router.get("/datasets")
def get_datasets(limit: int = 50) -> dict:
    """Return cleaned dataset rows in JSON format."""
    csv_path = PROCESSED_DIR / "tcia_collections_clean.csv"
    if not csv_path.exists():
        _ensure_result()
    if not csv_path.exists():
        return {"count": 0, "rows": []}
    try:
        df = pd.read_csv(csv_path)
        rows = df.head(max(1, min(limit, 200))).to_dict(orient="records")
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    return {"count": len(rows), "rows": rows}


@router.get("/figures")
def list_figures() -> list[dict]:
    """Return a list of generated figure file names and URLs."""
    _ensure_result()
    figures: list[dict] = []
    if FIGURE_DIR.exists():
        for png in sorted(FIGURE_DIR.glob("*.png")):
            figures.append({"name": png.name, "url": f"/api/coursework/figures/{png.name}"})
    return figures


@router.get("/figures/{filename}")
def get_figure(filename: str):
    """Return a generated figure image."""
    figure_path = FIGURE_DIR / filename
    if not figure_path.exists() or figure_path.suffix.lower() != ".png":
        raise HTTPException(status_code=404, detail="Figure not found")
    return FileResponse(figure_path, media_type="image/png")


@router.get("/chart-data")
def get_chart_data() -> dict:
    """Return the detailed analysis data for interactive ECharts."""
    analysis_path = REPORT_DIR / "analysis_result.json"
    if analysis_path.exists():
        return json.loads(analysis_path.read_text(encoding="utf-8"))
    _ensure_result()
    if analysis_path.exists():
        return json.loads(analysis_path.read_text(encoding="utf-8"))
    return {}


@router.get("/report")
def get_report() -> PlainTextResponse:
    """Return the plain-text analysis report."""
    report_path = REPORT_DIR / "analysis_report.txt"
    if not report_path.exists():
        _ensure_result()
    if not report_path.exists():
        return PlainTextResponse("报告尚未生成，请先运行数据流水线。\n", media_type="text/plain; charset=utf-8")
    return PlainTextResponse(
        report_path.read_text(encoding="utf-8"),
        media_type="text/plain; charset=utf-8",
    )
