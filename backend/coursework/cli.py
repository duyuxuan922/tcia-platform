"""Command line interface for the Python course project."""

from __future__ import annotations

import argparse
from pathlib import Path

from .pipeline import run_pipeline


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser."""
    parser = argparse.ArgumentParser(
        description="肺CT影像公开数据集采集、清洗、分析与可视化程序"
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=None,
        help="数据源配置 JSON 路径，默认使用 backend/config/sources.json",
    )
    return parser


def main() -> None:
    """Run the end-to-end pipeline from terminal."""
    parser = build_parser()
    args = parser.parse_args()
    # run_pipeline now uses the internal TCIA configuration
    result = run_pipeline()

    print(f"项目名称：{result['project_name']}")
    print(f"原始数据：{result['raw_json']}")
    print(f"清洗数据：{result['clean_csv']}")
    print(f"分析报告：{result['text_report']}")
    print("图表文件：")
    for figure in result["figures"]:
        print(f"- {figure}")
    print("核心统计：")
    for key, value in result["summary"].items():
        print(f"- {key}: {value}")


if __name__ == "__main__":
    main()
