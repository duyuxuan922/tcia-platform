"""Plain-text report writer for the TCIA course project.

Generates a Chinese-language analysis report (analysis_report.txt) that
documents the data source, collection statistics, top-10 list, and lung-CT
recommendations.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from . import analyzer
from .settings import REPORT_DIR, ensure_project_dirs


def _fmt(val: object) -> str:
    """Format a value for the report, handling None / missing."""
    if val is None:
        return "—"
    if isinstance(val, float):
        return f"{val:.2f}"
    return str(val)


def _fmt_list(items: list[dict], keys: list[str], header: str | None = None) -> str:
    """Format a list of dicts as a plain-text table."""
    if not items:
        return "    无数据\n"

    lines: list[str] = []
    if header:
        lines.append(f"    {header}")
        lines.append("    " + "-" * len(header))

    for i, item in enumerate(items, 1):
        parts = [f"  {i:>2}."]
        for k in keys:
            parts.append(_fmt(item.get(k, "")))
        lines.append("  ".join(parts))
    return "\n".join(lines)


def _data_source_section(used_fallback: bool, crawl_time: str) -> str:
    """Return the data-source description section."""
    if used_fallback:
        source_note = (
            "由于当前网络环境无法直接访问 TCIA API，本次运行使用了预置的 TCIA 公开 Collection "
            "元数据作为回退数据源。这些数据来源于 TCIA 官方网站公开信息，包含真实 Collection "
            "的名称、病例数、模态等字段。在可以访问外网的环境下，程序会自动切换到实时 API 采集。"
        )
    else:
        source_note = "本次运行通过 TCIA REST API 实时采集了公开医学影像 Collection 元数据。"

    return f"""一、数据来源说明
    数据源：TCIA (The Cancer Imaging Archive) / NBIA REST API
    采集时间：{crawl_time}
    API 端点：https://services.cancerimagingarchive.net/services/v3/
    {source_note}
    """


def write_text_report(
    df: pd.DataFrame,
    analysis: dict | None = None,
    used_fallback: bool = False,
    crawl_time: str = "",
    output_path: Path | None = None,
) -> Path:
    """Write a Chinese-language analysis report.

    Parameters
    ----------
    df : pd.DataFrame
        Cleaned DataFrame.
    analysis : dict, optional
        Pre-computed analysis dict.  Computed on the fly if omitted.
    used_fallback : bool
        Whether the crawler fell back to pre-seeded data.
    crawl_time : str
        ISO-8601 timestamp of data collection.
    output_path : Path, optional
        Output file path (defaults to ``REPORT_DIR / analysis_report.txt``).
    """
    ensure_project_dirs()
    output_path = output_path or REPORT_DIR / "analysis_report.txt"

    if analysis is None:
        analysis = analyzer.build_full_analysis(df)

    # Derive useful sub-tables
    top10 = analysis.get("top10_collections", [])
    modality_dist = analysis.get("modality_distribution", [])
    body_part_dist = analysis.get("body_part_distribution", [])
    scale_dist = analysis.get("scale_distribution", [])
    recommendations = analysis.get("lung_ct_recommendations", [])

    tc = analysis["total_collections"]
    ct_count = analysis["ct_collections"]
    lung_count = analysis["lung_related_collections"]

    content = f"""================================================================================
  TCIA 肺 CT 影像数据采集与可视化分析报告
  《Python 应用开发》综合实践课程大作业
================================================================================

{_data_source_section(used_fallback, crawl_time)}

二、核心统计
    数据集总数：{tc}
    CT 相关 Collection 数量：{ct_count}（占比 {analysis['ct_collections_pct']}%）
    肺部/胸部相关 Collection 数量：{lung_count}（占比 {analysis['lung_related_pct']}%）
    病例总数：{analysis['total_patients']}
    平均病例数：{_fmt(analysis['patient_count_mean'])}
    中位数病例数：{_fmt(analysis['patient_count_median'])}
    标准差：{_fmt(analysis['patient_count_std'])}
    最少病例数：{analysis['patient_count_min']}
    最多病例数：{analysis['patient_count_max']}

三、病例数 Top10 Collection
{"    " + "排名  名称                         模态       部位          病例数"}
{"    " + "-" * 72}
{_fmt_list(top10, ["collection_name", "modality", "body_part", "patient_count"])}

四、不同影像模态统计
{"    " + "模态               数据集数    总病例数"}
{"    " + "-" * 48}
{_fmt_list(modality_dist, ["modality", "dataset_count", "total_patients"])}

五、不同身体部位统计
{"    " + "部位               数据集数    总病例数"}
{"    " + "-" * 48}
{_fmt_list(body_part_dist, ["body_part", "dataset_count", "total_patients"])}

六、数据集规模分布
{"    " + "规模等级       数据集数    总病例数"}
{"    " + "-" * 48}
{_fmt_list(scale_dist, ["dataset_count", "total_patients"], header="body_part")}

    规模划分标准：
      small      : 病例数 <= 50
      medium     : 51 <= 病例数 <= 500
      large      : 501 <= 病例数 <= 5000
      very_large : 病例数 > 5000

七、适合肺 CT 研究的数据集推荐列表
    以下为同时满足 CT 模态和肺部/胸部部位的数据集，适合作为肺 CT 科研平台的数据源：
{_fmt_list(recommendations, ["collection_name", "patient_count", "series_count", "image_count", "DOI"]) if recommendations else "    暂无可推荐数据集。\n"}

八、项目总结
    本项目基于《Python 应用开发》课程要求，围绕 TCIA 公开医学影像数据源，实现了完整
    的数据处理流程：

      数据采集（TCIA REST API / 回退预置数据）
        -> 数据清洗（Pandas 缺失值处理、类型转换、去重、派生字段）
        -> 统计分析（总量、均值、中位数、标准差、分组统计、Top10）
        -> 数据可视化（Matplotlib 5 张图表）
        -> Web 展示（FastAPI + Vue 前端接口）
        -> 报告输出（本文字报告）

    本平台保留了原有肺 CT 科研板块（切片展示、Mask 分割、指标分析等），与课程大作业
    板块共存于同一系统中。

================================================================================
报告生成时间：{crawl_time}
================================================================================
"""

    output_path.write_text(content, encoding="utf-8")
    print(f"[reporter] Text report saved -> {output_path}")
    return output_path
