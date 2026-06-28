"""End-to-end pipeline: crawl -> clean -> analyze -> visualize -> report.

Usage:
    python -m coursework.pipeline
    python run_coursework.py
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from . import analyzer, visualizer
from .cleaner import clean_dataset_records, save_clean_data
from .crawler import crawl_tcia_dataset_metadata, save_raw_json, used_fallback as crawler_used_fallback
from .reporter import write_text_report
from .settings import REPORT_DIR, ensure_project_dirs, iso_timestamp


def run_pipeline() -> dict[str, Any]:
    """Run the complete course project pipeline.

    Steps
    -----
    1. Data collection  (TCIA API / fallback)
    2. Save raw JSON
    3. Data cleaning
    4. Save clean CSV
    5. Statistical analysis
    6. Chart generation
    7. Text report generation
    8. pipeline_result.json output
    """
    ensure_project_dirs()
    print()
    print("=" * 60)
    print("  基于 Python Web 的 TCIA 肺 CT 影像数据采集与可视化分析平台")
    print("  《Python 应用开发》综合实践课程大作业")
    print("=" * 60)
    print()

    # ------------------------------------------------------------------
    # Step 1 & 2: Crawl + save raw JSON
    # ------------------------------------------------------------------
    print("[1/8] 数据采集 …")
    raw_records = crawl_tcia_dataset_metadata()
    raw_path = save_raw_json(raw_records)
    used_fallback = crawler_used_fallback()
    print("[OK] 数据采集完成")

    # ------------------------------------------------------------------
    # Step 3 & 4: Clean + save CSV
    # ------------------------------------------------------------------
    print()
    print("[2/8] 数据清洗 …")
    clean_df = clean_dataset_records(raw_records)
    clean_csv_path = save_clean_data(clean_df)
    print("[OK] 数据清洗完成")

    # ------------------------------------------------------------------
    # Step 5: Statistical analysis + save JSON
    # ------------------------------------------------------------------
    print()
    print("[3/8] 统计分析 …")
    full_analysis = analyzer.build_full_analysis(clean_df)
    analysis_json_path = analyzer.save_analysis_result(full_analysis)
    print("[OK] 统计分析完成")

    # ------------------------------------------------------------------
    # Step 6: Generate charts
    # ------------------------------------------------------------------
    print()
    print("[4/8] 图表生成 …")
    figure_paths = visualizer.create_all_figures(clean_df)
    print(f"   Generated {len(figure_paths)} figures:")
    for fp in figure_paths:
        print(f"    - {fp.name}")
    print("[OK] 图表生成完成")

    # ------------------------------------------------------------------
    # Step 7: Text report
    # ------------------------------------------------------------------
    print()
    print("[5/8] 分析报告生成 …")
    crawl_time = raw_records[0].get("crawl_time", iso_timestamp()) if raw_records else iso_timestamp()
    report_path = write_text_report(
        clean_df,
        analysis=full_analysis,
        used_fallback=used_fallback,
        crawl_time=crawl_time,
    )
    print("[OK] 分析报告生成完成")

    # ------------------------------------------------------------------
    # Step 8: Combine results into pipeline_result.json
    # ------------------------------------------------------------------
    print()
    print("[6/8] 汇总结果输出 …")
    result = {
        "project_name": "TCIA肺CT影像数据采集与可视化分析平台",
        "crawl_time": crawl_time,
        "used_fallback": used_fallback,
        "summary": {
            "total_collections": full_analysis["total_collections"],
            "ct_collections": full_analysis["ct_collections"],
            "lung_related_collections": full_analysis["lung_related_collections"],
            "total_patients": full_analysis["total_patients"],
            "mean_patients": full_analysis["patient_count_mean"],
            "median_patients": full_analysis["patient_count_median"],
            "std_patients": full_analysis["patient_count_std"],
        },
        "raw_json": str(raw_path),
        "clean_csv": str(clean_csv_path),
        "analysis_json": str(analysis_json_path),
        "text_report": str(report_path),
        "figures": [str(p) for p in figure_paths],
    }

    pipeline_json_path = REPORT_DIR / "pipeline_result.json"
    with pipeline_json_path.open("w", encoding="utf-8") as file_obj:
        json.dump(result, file_obj, ensure_ascii=False, indent=2)
    print(f"[OK] 汇总结果写入 -> {pipeline_json_path}")
    print()

    # ---- Final summary ----
    print("=" * 60)
    print("  全部流程运行完毕！")
    print("=" * 60)
    print(f"  [OK] 数据采集完成     -> {raw_path.name}")
    print(f"  [OK] 数据清洗完成     -> {clean_csv_path.name}")
    print(f"  [OK] 统计分析完成     -> {analysis_json_path.name}")
    print(f"  [OK] 图表生成完成     -> {len(figure_paths)} figures")
    print(f"  [OK] 分析报告生成完成 -> {report_path.name}")
    print()

    return result
