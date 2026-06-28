import sys
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from typing import Optional
from urllib.parse import quote

import cv2
try:
    import nibabel as nib
except ImportError:  # nibabel is only required when reading .nii.gz CT volumes
    nib = None
import numpy as np
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from PIL import Image

# ── ensure backend/ is on sys.path so ``coursework`` can always be found ──
_backend_dir = Path(__file__).resolve().parents[1]
if str(_backend_dir) not in sys.path:
    sys.path.insert(0, str(_backend_dir))

from coursework.web_routes import router as course_project_router
from .auth import router as auth_router

app = FastAPI(
    title="Lung CT Segmentation API",
    description="用于肺 CT 图像读取、切片预览和后续分割分析的后端服务",
    version="0.1.0"
)

# 允许前端 Vue 访问后端 FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        # 本地开发
        "http://127.0.0.1:5173",
        "http://localhost:5173",
        "http://127.0.0.1:8081",
        "http://localhost:8081",
        # 生产服务器
        "http://111.229.151.88:8081",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Python 课程大作业模块：数据采集 -> 清洗 -> 分析 -> 可视化
app.include_router(course_project_router)

# 真实认证模块（JWT 风格 HMAC 签名 Token）
app.include_router(auth_router)

# 当前文件位置：backend/app/main.py
# parents[1] 表示 backend 目录
BASE_DIR = Path(__file__).resolve().parents[1]
CT_DIR = BASE_DIR / "data" / "ct"
MASK_DIR = BASE_DIR / "data" / "mask"
RESULTS_DIR = BASE_DIR / "data" / "results"


def load_nifti_volume(file_path: Path) -> np.ndarray:
    """
    读取 NIfTI 文件，并压缩多余维度。
    NIfTI：Neuroimaging Informatics Technology Initiative，常见医学影像体数据格式。
    """
    if nib is None:
        raise RuntimeError("nibabel 未安装，请先运行 pip install -r requirements.txt")
    volume = np.squeeze(nib.load(str(file_path)).get_fdata())
    return volume


def normalize_ct_slice(slice_2d: np.ndarray) -> np.ndarray:
    """
    将 CT 单层切片归一化为 0-255 灰度图。
    使用 1% 和 99% 分位数，减少极端灰度值影响。
    """
    p1 = np.percentile(slice_2d, 1)
    p99 = np.percentile(slice_2d, 99)

    if p99 <= p1:
        return np.zeros_like(slice_2d, dtype=np.uint8)

    image_norm = (slice_2d - p1) / (p99 - p1)
    image_norm = np.clip(image_norm, 0, 1)
    image_u8 = (image_norm * 255).astype(np.uint8)
    return image_u8


def array_to_png_response(image_array: np.ndarray, mode: str = "L") -> StreamingResponse:
    """
    把 NumPy 图像数组转换为 PNG 响应。
    mode="L" 表示灰度图，mode="RGB" 表示彩色图。
    """
    image = Image.fromarray(image_array, mode=mode)
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    buffer.seek(0)
    return StreamingResponse(buffer, media_type="image/png")


def get_slice_index(depth: int, slice_index: Optional[int], ratio: float) -> int:
    """
    根据 slice_index 或 ratio 计算实际切片索引。
    slice_index 优先；如果没有传 slice_index，就用 ratio 换算。
    """
    if slice_index is None:
        slice_index = int(round((depth - 1) * ratio))

    return max(0, min(depth - 1, slice_index))


@app.get("/")
def root():
    return {
        "status": "ok",
        "message": "Lung CT backend is running",
        "docs": "/docs",
        "health": "/api/health",
        "cases": "/api/cases"
    }


@app.get("/api/health")
def health_check():
    """Real health check — report status of each component."""
    # Check CT data directory
    ct_dir_ok = CT_DIR.exists()
    ct_file_count = len(list(CT_DIR.glob("*.nii.gz"))) if ct_dir_ok else 0

    # Check mask directory
    mask_dir_ok = MASK_DIR.exists()
    mask_file_count = len(list(MASK_DIR.glob("*.nii.gz"))) if mask_dir_ok else 0

    # Check pipeline results
    from coursework.settings import REPORT_DIR
    pipeline_result = REPORT_DIR / "pipeline_result.json"
    pipeline_ok = pipeline_result.exists()

    # Check figures
    from coursework.settings import FIGURE_DIR
    figure_count = len(list(FIGURE_DIR.glob("*.png"))) if FIGURE_DIR.exists() else 0

    # Check if crawler used fallback
    used_fallback = False
    if pipeline_result.exists():
        import json as _json
        try:
            result = _json.loads(pipeline_result.read_text(encoding="utf-8"))
            used_fallback = result.get("used_fallback", False)
        except Exception:
            pass

    overall = all([ct_dir_ok, mask_dir_ok]) if any([ct_file_count, mask_file_count]) else True

    return {
        "status": "ok" if overall else "degraded",
        "message": "后端服务运行中",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "components": {
            "ct_data": {
                "status": "ok" if ct_dir_ok else "offline",
                "file_count": ct_file_count,
                "detail": f"{ct_file_count} 个 NIfTI 文件" if ct_dir_ok else "CT 数据目录不存在"
            },
            "mask_data": {
                "status": "ok" if mask_dir_ok else "offline",
                "file_count": mask_file_count,
                "detail": f"{mask_file_count} 个 NIfTI 文件" if mask_dir_ok else "Mask 数据目录不存在"
            },
            "pipeline": {
                "status": "ok" if pipeline_ok else "offline",
                "detail": "数据流水线结果存在" if pipeline_ok else "请先运行数据流水线"
            },
            "figures": {
                "status": "ok" if figure_count > 0 else "offline",
                "count": figure_count,
                "detail": f"已生成 {figure_count} 张图表" if figure_count > 0 else "图表尚未生成"
            },
            "data_source": {
                "status": "fallback" if used_fallback else "ok",
                "detail": "使用预置数据（离线模式）" if used_fallback else "通过 TCIA API 实时采集"
            }
        }
    }


@app.get("/api/cases")
def list_cases():
    """
    读取 data/ct 目录下的 .nii.gz 肺 CT 文件列表。
    """
    CT_DIR.mkdir(parents=True, exist_ok=True)

    case_files = sorted(CT_DIR.glob("*.nii.gz"))

    cases = []
    for file_path in case_files:
        cases.append({
            "case_name": file_path.name,
            "file_path": str(file_path),
            "file_size_mb": round(file_path.stat().st_size / 1024 / 1024, 2)
        })

    return {
        "count": len(cases),
        "ct_dir": str(CT_DIR),
        "cases": cases
    }


@app.get("/api/cases/{case_name}/info")
def get_case_info(case_name: str):
    """
    查看某个 NIfTI CT 文件的基本信息。
    """
    case_path = CT_DIR / case_name

    if not case_path.exists():
        raise HTTPException(status_code=404, detail=f"CT file not found: {case_name}")

    try:
        volume = load_nifti_volume(case_path)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to read NIfTI file: {exc}")

    return {
        "case_name": case_name,
        "shape": list(volume.shape),
        "ndim": int(volume.ndim),
        "min_value": float(np.nanmin(volume)),
        "max_value": float(np.nanmax(volume)),
        "mean_value": float(np.nanmean(volume)),
        "file_size_mb": round(case_path.stat().st_size / 1024 / 1024, 2)
    }


@app.get("/api/cases/{case_name}/slice")
def get_case_slice(
    case_name: str,
    slice_index: Optional[int] = Query(default=None, description="切片索引，从 0 开始"),
    ratio: float = Query(default=0.5, ge=0.0, le=1.0, description="按比例选择切片")
):
    """
    读取某个 CT 体数据中的一层切片，并转换为 PNG 图片返回。
    """
    case_path = CT_DIR / case_name

    if not case_path.exists():
        raise HTTPException(status_code=404, detail=f"CT file not found: {case_name}")

    try:
        volume = load_nifti_volume(case_path)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to read NIfTI file: {exc}")

    if volume.ndim != 3:
        raise HTTPException(status_code=400, detail=f"Expected 3D volume, got shape: {volume.shape}")

    height, width, depth = volume.shape
    idx = get_slice_index(depth, slice_index, ratio)

    slice_2d = volume[:, :, idx]
    image_u8 = normalize_ct_slice(slice_2d)
    image_u8 = np.flipud(image_u8)

    return array_to_png_response(image_u8, mode="L")


@app.get("/api/cases/{case_name}/mask")
def get_case_mask(
    case_name: str,
    slice_index: Optional[int] = Query(default=None, description="切片索引，从 0 开始"),
    ratio: float = Query(default=0.5, ge=0.0, le=1.0, description="按比例选择切片")
):
    """
    读取某个病例对应的 GT Mask，并返回指定切片的 PNG 图片。
    GT Mask：Ground Truth Mask，人工标注或标准真值掩膜。
    """
    mask_path = MASK_DIR / case_name

    if not mask_path.exists():
        raise HTTPException(status_code=404, detail=f"Mask file not found: {case_name}")

    try:
        mask_volume = load_nifti_volume(mask_path)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to read Mask file: {exc}")

    if mask_volume.ndim != 3:
        raise HTTPException(status_code=400, detail=f"Expected 3D mask volume, got shape: {mask_volume.shape}")

    height, width, depth = mask_volume.shape
    idx = get_slice_index(depth, slice_index, ratio)

    mask_2d = mask_volume[:, :, idx]
    mask_u8 = (mask_2d > 0).astype(np.uint8) * 255
    mask_u8 = np.flipud(mask_u8)

    return array_to_png_response(mask_u8, mode="L")


@app.get("/api/cases/{case_name}/overlay")
def get_case_overlay(
    case_name: str,
    slice_index: Optional[int] = Query(default=None, description="切片索引，从 0 开始"),
    ratio: float = Query(default=0.5, ge=0.0, le=1.0, description="按比例选择切片")
):
    """
    返回 CT 切片与 GT Mask 的叠加图。
    """
    case_path = CT_DIR / case_name
    mask_path = MASK_DIR / case_name

    if not case_path.exists():
        raise HTTPException(status_code=404, detail=f"CT file not found: {case_name}")

    if not mask_path.exists():
        raise HTTPException(status_code=404, detail=f"Mask file not found: {case_name}")

    try:
        ct_volume = load_nifti_volume(case_path)
        mask_volume = load_nifti_volume(mask_path)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to read NIfTI file: {exc}")

    if ct_volume.ndim != 3:
        raise HTTPException(status_code=400, detail=f"Expected 3D CT volume, got shape: {ct_volume.shape}")

    if mask_volume.ndim != 3:
        raise HTTPException(status_code=400, detail=f"Expected 3D mask volume, got shape: {mask_volume.shape}")

    if ct_volume.shape != mask_volume.shape:
        raise HTTPException(
            status_code=400,
            detail=f"CT and Mask shape mismatch: CT={ct_volume.shape}, Mask={mask_volume.shape}"
        )

    height, width, depth = ct_volume.shape
    idx = get_slice_index(depth, slice_index, ratio)

    ct_2d = ct_volume[:, :, idx]
    mask_2d = mask_volume[:, :, idx] > 0

    ct_u8 = normalize_ct_slice(ct_2d)

    ct_u8 = np.flipud(ct_u8)
    mask_2d = np.flipud(mask_2d)

    rgb = np.stack([ct_u8, ct_u8, ct_u8], axis=-1).astype(np.float32)

    alpha = 0.45
    overlay_rgb = np.array([255, 0, 0], dtype=np.float32)

    rgb[mask_2d] = (1 - alpha) * rgb[mask_2d] + alpha * overlay_rgb
    rgb = np.clip(rgb, 0, 255).astype(np.uint8)

    return array_to_png_response(rgb, mode="RGB")


@app.get("/api/cases/{case_name}/slice-stats")
def get_case_slice_stats(
    case_name: str,
    slice_index: Optional[int] = Query(default=None, description="切片索引，从 0 开始"),
    ratio: float = Query(default=0.5, ge=0.0, le=1.0, description="按比例选择切片")
):
    """
    返回当前切片的统计信息：
    1. 实际切片索引
    2. Mask 肺区面积
    3. 肺区面积占比
    4. 低比例困难切片风险判断
    """
    case_path = CT_DIR / case_name
    mask_path = MASK_DIR / case_name

    if not case_path.exists():
        raise HTTPException(status_code=404, detail=f"CT file not found: {case_name}")

    if not mask_path.exists():
        raise HTTPException(status_code=404, detail=f"Mask file not found: {case_name}")

    try:
        ct_volume = load_nifti_volume(case_path)
        mask_volume = load_nifti_volume(mask_path)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to read NIfTI file: {exc}")

    if ct_volume.ndim != 3:
        raise HTTPException(status_code=400, detail=f"Expected 3D CT volume, got shape: {ct_volume.shape}")

    if mask_volume.ndim != 3:
        raise HTTPException(status_code=400, detail=f"Expected 3D mask volume, got shape: {mask_volume.shape}")

    if ct_volume.shape != mask_volume.shape:
        raise HTTPException(
            status_code=400,
            detail=f"CT and Mask shape mismatch: CT={ct_volume.shape}, Mask={mask_volume.shape}"
        )

    height, width, depth = ct_volume.shape
    idx = get_slice_index(depth, slice_index, ratio)

    ct_2d = ct_volume[:, :, idx]
    mask_2d = mask_volume[:, :, idx] > 0

    image_area = int(height * width)
    lung_area = int(mask_2d.sum())
    lung_ratio = float(lung_area / max(image_area, 1))

    # 这里的阈值是网页演示用的经验判断：
    # 肺区面积占比越低，越可能是低比例边缘困难切片。
    if lung_ratio < 0.035:
        risk_level = "high"
        risk_text = "高风险低比例切片"
    elif lung_ratio < 0.06:
        risk_level = "medium"
        risk_text = "中风险边缘切片"
    else:
        risk_level = "normal"
        risk_text = "普通切片"

    return {
        "case_name": case_name,
        "shape": [height, width, depth],
        "slice_index": idx,
        "input_ratio": ratio,
        "image_area": image_area,
        "lung_area": lung_area,
        "lung_ratio": lung_ratio,
        "lung_ratio_percent": round(lung_ratio * 100, 3),
        "risk_level": risk_level,
        "risk_text": risk_text,
        "ct_min": float(np.nanmin(ct_2d)),
        "ct_max": float(np.nanmax(ct_2d)),
        "ct_mean": float(np.nanmean(ct_2d))
    }

def fill_binary_holes(mask: np.ndarray) -> np.ndarray:
    """
    填充二值 Mask 内部孔洞。
    mask: bool 类型或 0/1 类型二维数组。
    """
    mask_u8 = mask.astype(np.uint8)

    h, w = mask_u8.shape
    flood = mask_u8.copy()
    flood_mask = np.zeros((h + 2, w + 2), dtype=np.uint8)

    cv2.floodFill(flood, flood_mask, (0, 0), 1)

    flood_inv = 1 - flood
    filled = mask_u8 | flood_inv

    return filled.astype(bool)


def segment_lung_baseline_slice(ct_2d: np.ndarray) -> np.ndarray:
    """
    临时肺区预测 Mask 生成函数。

    说明：
    这是网页开发阶段的临时基线算法，不是论文最终算法。
    它主要用于打通：
    CT 输入 -> PredMask 预测 -> 指标计算 -> 前端展示 这条链路。

    基本思路：
    1. 利用肺部区域在 CT 中灰度较低的特点，做粗阈值筛选。
    2. 去除贴边的大背景空气区域。
    3. 保留面积较大的肺部候选连通域。
    4. 做形态学开闭运算和孔洞填充。
    """
    # 肺实质在 HU 值中通常偏低，这里先用 -350 做临时阈值。
    candidate = ct_2d < -350

    candidate_u8 = candidate.astype(np.uint8)

    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(candidate_u8, connectivity=8)

    h, w = candidate_u8.shape
    keep = np.zeros_like(candidate_u8, dtype=np.uint8)

    components = []

    for label_id in range(1, num_labels):
        x = stats[label_id, cv2.CC_STAT_LEFT]
        y = stats[label_id, cv2.CC_STAT_TOP]
        cw = stats[label_id, cv2.CC_STAT_WIDTH]
        ch = stats[label_id, cv2.CC_STAT_HEIGHT]
        area = stats[label_id, cv2.CC_STAT_AREA]

        touches_border = (
            x <= 0 or
            y <= 0 or
            x + cw >= w - 1 or
            y + ch >= h - 1
        )

        # 去除贴边背景空气，保留非边界的大候选区域
        if (not touches_border) and area >= 80:
            components.append((area, label_id))

    # 保留面积最大的 2-3 个候选区域，兼容左右肺连接或局部断裂
    components = sorted(components, reverse=True)[:3]

    for _, label_id in components:
        keep[labels == label_id] = 1

    kernel_open = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    kernel_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))

    keep = cv2.morphologyEx(keep, cv2.MORPH_OPEN, kernel_open)
    keep = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, kernel_close)

    pred_mask = fill_binary_holes(keep > 0)

    return pred_mask


def calculate_binary_metrics(pred_mask: np.ndarray, gt_mask: np.ndarray) -> dict:
    """
    计算二值分割指标：
    Dice、IoU、Sensitivity、Specificity。
    """
    pred = pred_mask.astype(bool)
    gt = gt_mask.astype(bool)

    tp = np.logical_and(pred, gt).sum()
    fp = np.logical_and(pred, ~gt).sum()
    fn = np.logical_and(~pred, gt).sum()
    tn = np.logical_and(~pred, ~gt).sum()

    eps = 1e-8

    dice = (2 * tp) / (2 * tp + fp + fn + eps)
    iou = tp / (tp + fp + fn + eps)
    sensitivity = tp / (tp + fn + eps)
    specificity = tn / (tn + fp + eps)

    return {
        "dice": round(float(dice), 6),
        "iou": round(float(iou), 6),
        "sensitivity": round(float(sensitivity), 6),
        "specificity": round(float(specificity), 6),
        "tp": int(tp),
        "fp": int(fp),
        "fn": int(fn),
        "tn": int(tn)
    }


@app.get("/api/cases/{case_name}/pred-mask")
def get_pred_mask(
    case_name: str,
    slice_index: Optional[int] = Query(default=None, description="切片索引，从 0 开始"),
    ratio: float = Query(default=0.5, ge=0.0, le=1.0, description="按比例选择切片")
):
    """
    返回临时预测肺部 Mask。
    注意：这是开发阶段临时基线，不是论文最终算法。
    """
    case_path = CT_DIR / case_name

    if not case_path.exists():
        raise HTTPException(status_code=404, detail=f"CT file not found: {case_name}")

    try:
        ct_volume = load_nifti_volume(case_path)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to read CT file: {exc}")

    if ct_volume.ndim != 3:
        raise HTTPException(status_code=400, detail=f"Expected 3D CT volume, got shape: {ct_volume.shape}")

    height, width, depth = ct_volume.shape
    idx = get_slice_index(depth, slice_index, ratio)

    ct_2d = ct_volume[:, :, idx]
    pred_mask = segment_lung_baseline_slice(ct_2d)

    pred_u8 = pred_mask.astype(np.uint8) * 255
    pred_u8 = np.flipud(pred_u8)

    return array_to_png_response(pred_u8, mode="L")


@app.get("/api/cases/{case_name}/pred-overlay")
def get_pred_overlay(
    case_name: str,
    slice_index: Optional[int] = Query(default=None, description="切片索引，从 0 开始"),
    ratio: float = Query(default=0.5, ge=0.0, le=1.0, description="按比例选择切片")
):
    """
    返回 CT + 临时预测 Mask 的叠加图。
    """
    case_path = CT_DIR / case_name

    if not case_path.exists():
        raise HTTPException(status_code=404, detail=f"CT file not found: {case_name}")

    try:
        ct_volume = load_nifti_volume(case_path)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to read CT file: {exc}")

    if ct_volume.ndim != 3:
        raise HTTPException(status_code=400, detail=f"Expected 3D CT volume, got shape: {ct_volume.shape}")

    height, width, depth = ct_volume.shape
    idx = get_slice_index(depth, slice_index, ratio)

    ct_2d = ct_volume[:, :, idx]
    pred_mask = segment_lung_baseline_slice(ct_2d)

    ct_u8 = normalize_ct_slice(ct_2d)

    ct_u8 = np.flipud(ct_u8)
    pred_mask = np.flipud(pred_mask)

    rgb = np.stack([ct_u8, ct_u8, ct_u8], axis=-1).astype(np.float32)

    alpha = 0.45
    overlay_rgb = np.array([0, 255, 0], dtype=np.float32)

    rgb[pred_mask] = (1 - alpha) * rgb[pred_mask] + alpha * overlay_rgb
    rgb = np.clip(rgb, 0, 255).astype(np.uint8)

    return array_to_png_response(rgb, mode="RGB")


@app.get("/api/cases/{case_name}/metrics")
def get_pred_metrics(
    case_name: str,
    slice_index: Optional[int] = Query(default=None, description="切片索引，从 0 开始"),
    ratio: float = Query(default=0.5, ge=0.0, le=1.0, description="按比例选择切片")
):
    """
    计算临时预测 Mask 与 GT Mask 的分割指标。
    """
    case_path = CT_DIR / case_name
    mask_path = MASK_DIR / case_name

    if not case_path.exists():
        raise HTTPException(status_code=404, detail=f"CT file not found: {case_name}")

    if not mask_path.exists():
        raise HTTPException(status_code=404, detail=f"Mask file not found: {case_name}")

    try:
        ct_volume = load_nifti_volume(case_path)
        gt_volume = load_nifti_volume(mask_path)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to read NIfTI file: {exc}")

    if ct_volume.ndim != 3:
        raise HTTPException(status_code=400, detail=f"Expected 3D CT volume, got shape: {ct_volume.shape}")

    if gt_volume.ndim != 3:
        raise HTTPException(status_code=400, detail=f"Expected 3D GT volume, got shape: {gt_volume.shape}")

    if ct_volume.shape != gt_volume.shape:
        raise HTTPException(
            status_code=400,
            detail=f"CT and GT shape mismatch: CT={ct_volume.shape}, GT={gt_volume.shape}"
        )

    height, width, depth = ct_volume.shape
    idx = get_slice_index(depth, slice_index, ratio)

    ct_2d = ct_volume[:, :, idx]
    gt_2d = gt_volume[:, :, idx] > 0

    pred_mask = segment_lung_baseline_slice(ct_2d)

    metrics = calculate_binary_metrics(pred_mask, gt_2d)

    metrics.update({
        "case_name": case_name,
        "slice_index": idx,
        "input_ratio": ratio,
        "algorithm": "Temporary HU-threshold baseline",
        "note": "当前指标来自临时 Python 基线预测，不代表论文最终 QRG-HHO 正式算法。"
    })

    return metrics
def get_prediction_mask_by_algorithm(
    case_name: str,
    ct_2d: np.ndarray,
    slice_index: int,
    algorithm: str = "baseline"
) -> tuple[np.ndarray, str, str]:
    """
    返回预测 Mask。

    当前仅支持 baseline 模式：基于 HU 阈值的快速肺区分割。
    这是一个简易基线算法，用于打通 CT 输入 -> 分割 -> 指标计算链路。
    """
    pred_mask = segment_lung_baseline_slice(ct_2d)
    return pred_mask, "baseline", "HU-threshold baseline"
@app.get("/api/cases/{case_name}/prediction-mask")
def get_prediction_mask(
    case_name: str,
    slice_index: Optional[int] = Query(default=None, description="切片索引，从 0 开始"),
    ratio: float = Query(default=0.5, ge=0.0, le=1.0, description="按比例选择切片")
):
    """
    返回预测肺部 Mask（基于 HU 阈值基线的快速分割）。
    """
    case_path = CT_DIR / case_name

    if not case_path.exists():
        raise HTTPException(status_code=404, detail=f"CT file not found: {case_name}")

    try:
        ct_volume = load_nifti_volume(case_path)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to read CT file: {exc}")

    if ct_volume.ndim != 3:
        raise HTTPException(status_code=400, detail=f"Expected 3D CT volume, got shape: {ct_volume.shape}")

    height, width, depth = ct_volume.shape
    idx = get_slice_index(depth, slice_index, ratio)

    ct_2d = ct_volume[:, :, idx]
    pred_mask, _, _ = get_prediction_mask_by_algorithm(
        case_name=case_name,
        ct_2d=ct_2d,
        slice_index=idx
    )

    pred_u8 = pred_mask.astype(np.uint8) * 255
    pred_u8 = np.flipud(pred_u8)

    return array_to_png_response(pred_u8, mode="L")


@app.get("/api/cases/{case_name}/prediction-overlay")
def get_prediction_overlay(
    case_name: str,
    slice_index: Optional[int] = Query(default=None, description="切片索引，从 0 开始"),
    ratio: float = Query(default=0.5, ge=0.0, le=1.0, description="按比例选择切片")
):
    """
    返回 CT + 预测 Mask 的叠加图（绿色半透明）。
    """
    case_path = CT_DIR / case_name

    if not case_path.exists():
        raise HTTPException(status_code=404, detail=f"CT file not found: {case_name}")

    try:
        ct_volume = load_nifti_volume(case_path)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to read CT file: {exc}")

    if ct_volume.ndim != 3:
        raise HTTPException(status_code=400, detail=f"Expected 3D CT volume, got shape: {ct_volume.shape}")

    height, width, depth = ct_volume.shape
    idx = get_slice_index(depth, slice_index, ratio)

    ct_2d = ct_volume[:, :, idx]
    pred_mask, _, _ = get_prediction_mask_by_algorithm(
        case_name=case_name,
        ct_2d=ct_2d,
        slice_index=idx
    )

    ct_u8 = normalize_ct_slice(ct_2d)

    ct_u8 = np.flipud(ct_u8)
    pred_mask = np.flipud(pred_mask)

    rgb = np.stack([ct_u8, ct_u8, ct_u8], axis=-1).astype(np.float32)

    alpha = 0.45
    overlay_rgb = np.array([0, 255, 0], dtype=np.float32)

    rgb[pred_mask] = (1 - alpha) * rgb[pred_mask] + alpha * overlay_rgb
    rgb = np.clip(rgb, 0, 255).astype(np.uint8)

    return array_to_png_response(rgb, mode="RGB")


@app.get("/api/cases/{case_name}/prediction-metrics")
def get_prediction_metrics(
    case_name: str,
    slice_index: Optional[int] = Query(default=None, description="切片索引，从 0 开始"),
    ratio: float = Query(default=0.5, ge=0.0, le=1.0, description="按比例选择切片")
):
    """
    计算预测 Mask 与 GT Mask 的 Dice、IoU、Sensitivity、Specificity。
    """
    case_path = CT_DIR / case_name
    mask_path = MASK_DIR / case_name

    if not case_path.exists():
        raise HTTPException(status_code=404, detail=f"CT file not found: {case_name}")

    if not mask_path.exists():
        raise HTTPException(status_code=404, detail=f"Mask file not found: {case_name}")

    try:
        ct_volume = load_nifti_volume(case_path)
        gt_volume = load_nifti_volume(mask_path)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to read NIfTI file: {exc}")

    if ct_volume.ndim != 3:
        raise HTTPException(status_code=400, detail=f"Expected 3D CT volume, got shape: {ct_volume.shape}")

    if gt_volume.ndim != 3:
        raise HTTPException(status_code=400, detail=f"Expected 3D GT volume, got shape: {gt_volume.shape}")

    if ct_volume.shape != gt_volume.shape:
        raise HTTPException(
            status_code=400,
            detail=f"CT and GT shape mismatch: CT={ct_volume.shape}, GT={gt_volume.shape}"
        )

    height, width, depth = ct_volume.shape
    idx = get_slice_index(depth, slice_index, ratio)

    ct_2d = ct_volume[:, :, idx]
    gt_2d = gt_volume[:, :, idx] > 0

    pred_mask, algorithm_used, algorithm_name = get_prediction_mask_by_algorithm(
        case_name=case_name,
        ct_2d=ct_2d,
        slice_index=idx
    )

    metrics = calculate_binary_metrics(pred_mask, gt_2d)

    metrics.update({
        "case_name": case_name,
        "slice_index": idx,
        "input_ratio": ratio,
        "algorithm": algorithm_name,
        "note": "基于 HU 阈值基线的快速肺区分割，非正式临床算法。"
    })

    return metrics

# ==============================================================
# 实验报告导出接口
# ==============================================================
@app.get("/api/reports/export")
def export_report():
    """
    导出实验报告 PDF。
    优先返回 docs/实验报告.pdf，若不存在则返回 analysis_report.txt。
    """
    # 尝试 PDF
    pdf_path = BASE_DIR / ".." / "docs" / "实验报告.pdf"
    pdf_path = pdf_path.resolve()
    if not pdf_path.exists():
        # 回退方案：返回 txt 报告
        txt_path = BASE_DIR / "data" / "reports" / "analysis_report.txt"
        if txt_path.exists():
            return StreamingResponse(
                open(txt_path, "rb"),
                media_type="text/plain; charset=utf-8",
                headers={"Content-Disposition": "attachment; filename=analysis_report.txt"}
            )
        raise HTTPException(status_code=404, detail="报告文件不存在")

    filename = "TCIA_Experiment_Report.pdf"
    disposition = f"attachment; filename=\"{filename}\"; filename*=UTF-8''{quote('TCIA实验报告.pdf')}"
    return StreamingResponse(
        open(pdf_path, "rb"),
        media_type="application/pdf",
        headers={"Content-Disposition": disposition}
    )


@app.get("/api/reports/file-sizes")
def get_report_file_sizes():
    """Real file sizes from the filesystem."""
    from coursework.settings import RAW_DIR, PROCESSED_DIR, FIGURE_DIR, REPORT_DIR
    files = []

    # Raw JSON
    raw_path = RAW_DIR / "tcia_collections_raw.json"
    if raw_path.exists():
        files.append({
            "path": str(raw_path.relative_to(BASE_DIR)),
            "label": "原始采集数据（JSON）",
            "size_bytes": raw_path.stat().st_size,
            "size_display": _fmt_size(raw_path.stat().st_size)
        })

    # Clean CSV
    csv_path = PROCESSED_DIR / "tcia_collections_clean.csv"
    if csv_path.exists():
        files.append({
            "path": str(csv_path.relative_to(BASE_DIR)),
            "label": "清洗后数据（CSV）",
            "size_bytes": csv_path.stat().st_size,
            "size_display": _fmt_size(csv_path.stat().st_size)
        })

    # Analysis JSON
    analysis_path = REPORT_DIR / "analysis_result.json"
    if analysis_path.exists():
        files.append({
            "path": str(analysis_path.relative_to(BASE_DIR)),
            "label": "统计分析结果（JSON）",
            "size_bytes": analysis_path.stat().st_size,
            "size_display": _fmt_size(analysis_path.stat().st_size)
        })

    # Report TXT
    txt_path = REPORT_DIR / "analysis_report.txt"
    if txt_path.exists():
        files.append({
            "path": str(txt_path.relative_to(BASE_DIR)),
            "label": "分析报告（TXT）",
            "size_bytes": txt_path.stat().st_size,
            "size_display": _fmt_size(txt_path.stat().st_size)
        })

    # Figures
    if FIGURE_DIR.exists():
        pngs = sorted(FIGURE_DIR.glob("*.png"))
        total_bytes = sum(p.stat().st_size for p in pngs)
        files.append({
            "path": str(FIGURE_DIR.relative_to(BASE_DIR)) + "/",
            "label": f"可视化图表（PNG × {len(pngs)}）",
            "size_bytes": total_bytes,
            "size_display": _fmt_size(total_bytes)
        })

    return {"files": files, "count": len(files)}


def _fmt_size(bytes_val: int) -> str:
    """Format byte count to human-readable string."""
    if bytes_val >= 1024 * 1024:
        return f"{bytes_val / 1024 / 1024:.1f} MB"
    elif bytes_val >= 1024:
        return f"{bytes_val / 1024:.1f} KB"
    return f"{bytes_val} B"


@app.get("/api/cases/{case_name}/error-map")
def get_error_map(
    case_name: str,
    slice_index: Optional[int] = Query(default=None, description="切片索引，从 0 开始"),
    ratio: float = Query(default=0.5, ge=0.0, le=1.0, description="按比例选择切片")
):
    """
    返回 GT Mask 与 Pred Mask 的误差分析图。

    TP: True Positive，预测正确的肺区。
    FP: False Positive，错误预测成肺区的区域。
    FN: False Negative，漏掉的肺区区域。
    """
    case_path = CT_DIR / case_name
    mask_path = MASK_DIR / case_name

    if not case_path.exists():
        raise HTTPException(status_code=404, detail=f"CT file not found: {case_name}")

    if not mask_path.exists():
        raise HTTPException(status_code=404, detail=f"Mask file not found: {case_name}")

    try:
        ct_volume = load_nifti_volume(case_path)
        gt_volume = load_nifti_volume(mask_path)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to read NIfTI file: {exc}")

    if ct_volume.ndim != 3:
        raise HTTPException(status_code=400, detail=f"Expected 3D CT volume, got shape: {ct_volume.shape}")

    if gt_volume.ndim != 3:
        raise HTTPException(status_code=400, detail=f"Expected 3D GT volume, got shape: {gt_volume.shape}")

    if ct_volume.shape != gt_volume.shape:
        raise HTTPException(
            status_code=400,
            detail=f"CT and GT shape mismatch: CT={ct_volume.shape}, GT={gt_volume.shape}"
        )

    height, width, depth = ct_volume.shape
    idx = get_slice_index(depth, slice_index, ratio)

    ct_2d = ct_volume[:, :, idx]
    gt_mask = gt_volume[:, :, idx] > 0

    pred_mask, _, _ = get_prediction_mask_by_algorithm(
        case_name=case_name,
        ct_2d=ct_2d,
        slice_index=idx
    )

    ct_u8 = normalize_ct_slice(ct_2d)

    tp = np.logical_and(pred_mask, gt_mask)
    fp = np.logical_and(pred_mask, ~gt_mask)
    fn = np.logical_and(~pred_mask, gt_mask)

    ct_u8 = np.flipud(ct_u8)
    tp = np.flipud(tp)
    fp = np.flipud(fp)
    fn = np.flipud(fn)

    rgb = np.stack([ct_u8, ct_u8, ct_u8], axis=-1).astype(np.float32)

    alpha = 0.68

    tp_rgb = np.array([46, 204, 113], dtype=np.float32)
    fp_rgb = np.array([231, 76, 60], dtype=np.float32)
    fn_rgb = np.array([52, 152, 219], dtype=np.float32)

    rgb[tp] = (1 - alpha) * rgb[tp] + alpha * tp_rgb
    rgb[fp] = (1 - alpha) * rgb[fp] + alpha * fp_rgb
    rgb[fn] = (1 - alpha) * rgb[fn] + alpha * fn_rgb

    rgb = np.clip(rgb, 0, 255).astype(np.uint8)

    return array_to_png_response(rgb, mode="RGB")