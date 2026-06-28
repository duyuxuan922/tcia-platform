# 基于 Python Web 的 TCIA 肺 CT 影像数据采集与可视化分析平台

> 《Python 应用开发》综合实践课程大作业

---

## 项目简介

本项目基于 **TCIA (The Cancer Imaging Archive) / NBIA 公开医学影像数据源**，使用 Python
实现医学影像数据集元数据 **采集 → 清洗 → 分析 → 可视化 → Web 展示**的完整数据流。

项目保留了原有肺 CT 科研平台（切片展示、Mask 分割、指标分析等），与课程大作业板块
共存于同一系统中。

---

## 项目功能

| 模块 | 说明 |
|------|------|
| **数据采集** | 通过 TCIA REST API 获取公开医学影像 Collection 元数据；网络不可达时自动回退到预置真实数据 |
| **数据清洗** | Pandas 处理缺失值、类型转换、去重、派生字段（is_ct、is_lung_related、scale_level 等） |
| **统计分析** | 10 项统计（总数、CT 相关、肺相关、均值、中位数、标准差、Top10、模态/部位/规模分布、推荐列表） |
| **可视化** | Matplotlib 生成 5 张标准图表（Top10、模态分布、部位分布、规模分布、肺相关对比） |
| **报告输出** | 全中文分析报告，包含数据来源说明、统计指标、推荐数据集 |
| **Web 展示** | FastAPI + Vue 3 + Element Plus 前端展示统计卡片、数据表、图表、报告 |
| **肺 CT 科研** | NIfTI 切片浏览、Mask 叠加、分割指标计算（保留原平台功能） |

---

## 技术栈

**后端**
- Python 3.10+ / FastAPI / Uvicorn
- Pandas / NumPy / Matplotlib
- Requests / BeautifulSoup4
- nibabel / OpenCV / Pillow

**前端**
- Vue 3 / Vite
- Element Plus / Axios

---

## 快速开始

### 1. 后端安装与运行

```bash
cd backend
pip install -r requirements.txt

# 一键运行完整数据流水线（采集 → 清洗 → 分析 → 可视化 → 报告）
python run_coursework.py

# 启动 Web 后端
uvicorn app.main:app --reload
```

打开 http://127.0.0.1:8000/docs 查看 API 文档。

### 2. 前端安装与运行

```bash
cd frontend
npm install
npm run dev
```

前端默认运行在 http://127.0.0.1:5173。

---

## 一键运行课程数据流

```bash
cd backend
python run_coursework.py
```

运行后依次完成：
1. TCIA 数据采集 → `backend/data/raw/tcia_collections_raw.json`
2. 数据清洗 → `backend/data/processed/tcia_collections_clean.csv`
3. 统计分析 → `backend/data/reports/analysis_result.json`
4. 图表生成 → `backend/data/figures/*.png`
5. 报告生成 → `backend/data/reports/analysis_report.txt`
6. 汇总输出 → `backend/data/reports/pipeline_result.json`

---

## 目录结构

```
├── backend/
│   ├── app/
│   │   └── main.py              # FastAPI 主程序（含肺 CT 科研功能）
│   ├── config/
│   │   └── sources.json          # TCIA 数据源配置
│   ├── coursework/
│   │   ├── crawler.py            # TCIA 数据采集
│   │   ├── cleaner.py            # 数据清洗
│   │   ├── analyzer.py           # 统计分析
│   │   ├── visualizer.py         # Matplotlib 可视化
│   │   ├── reporter.py           # 分析报告生成
│   │   ├── pipeline.py           # 流水线编排
│   │   ├── settings.py           # 路径与配置
│   │   ├── web_routes.py         # FastAPI 路由（/api/coursework/*）
│   │   └── cli.py                # 命令行入口
│   ├── data/
│   │   ├── raw/                  # 原始 JSON（API 采集数据）
│   │   ├── processed/            # 清洗后 CSV
│   │   ├── figures/              # Matplotlib 图表 PNG
│   │   ├── reports/              # 分析结果 JSON + 文字报告
│   │   ├── ct/                   # NIfTI 肺 CT 体数据
│   │   └── mask/                 # GT Mask / 分割结果
│   ├── tools/
│   ├── requirements.txt
│   └── run_coursework.py
├── frontend/
│   └── src/
│       └── App.vue               # 课程大作业展示页面
├── docs/                         # 实验报告素材
├── README.md
└── .gitignore
```

---

## 输出文件说明

| 文件 | 说明 |
|------|------|
| `backend/data/raw/tcia_collections_raw.json` | TCIA API 采集的原始 JSON |
| `backend/data/processed/tcia_collections_clean.csv` | 清洗后的结构化数据 |
| `backend/data/reports/analysis_result.json` | 完整统计分析结果 |
| `backend/data/reports/analysis_report.txt` | 中文分析报告 |
| `backend/data/figures/top10_patient_count.png` | Top10 病例数柱状图 |
| `backend/data/figures/modality_distribution.png` | 模态分布图 |
| `backend/data/figures/body_part_distribution.png` | 身体部位分布图 |
| `backend/data/figures/scale_distribution.png` | 数据集规模分布图 |
| `backend/data/figures/lung_related_collections.png` | 肺相关 CT 集合对比图 |

---

## API 接口

### 课程大作业接口（`/api/coursework`）

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/coursework/summary` | 获取流水线运行结果摘要 |
| GET | `/api/coursework/datasets` | 获取清洗后数据表 |
| GET | `/api/coursework/figures` | 获取图表文件列表 |
| GET | `/api/coursework/figures/{name}` | 获取图表图片 |
| GET | `/api/coursework/report` | 获取分析报告文本 |
| POST | `/api/coursework/run` | 重新运行完整数据流水线 |

### 肺 CT 科研接口（保留原功能）

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/cases` | 病例列表 |
| GET | `/api/cases/{name}/slice` | 获取 CT 切片 |
| GET | `/api/cases/{name}/mask` | 获取 GT Mask |
| GET | `/api/cases/{name}/overlay` | CT + Mask 叠加图 |
| GET | `/api/cases/{name}/metrics` | 分割指标计算 |

---

## 注意事项

1. **网络要求**：TCIA API 需要可以访问外网。如果无法访问，程序会自动使用预置的真实
   Collection 元数据回退，并在报告中注明。
2. **数据提交**：生成的 `backend/data/` 下文件（raw、processed、figures、reports）是
   运行产物，已在 `.gitignore` 中忽略，提交前可清理后重新生成。
3. **中文显示**：Matplotlib 图表使用英文标题，避免中文乱码问题。
4. **前端跨域**：FastAPI 已配置 CORS，允许 `localhost:5173` 和 `127.0.0.1:5173` 访问。
