# Claude Code 项目优化需求文档

## 一、项目背景

当前项目是一个基于 Python Web 的肺 CT / 医学影像数据可视化平台，原始版本主要用于科研方向的肺 CT 影像展示与可视化分析。现在需要根据《Python 应用开发》课程综合实践任务书，将项目改造成一个可以提交的大作业项目。

课程要求项目体现完整的数据流：

数据采集 → 数据清洗 → 数据分析 → 数据可视化 → 报告输出 / Web 展示

当前项目已经有 FastAPI 后端、Vue 前端、数据分析模块和可视化模块，但数据采集部分目前偏向本地 HTML 示例数据，真实数据源不足。请帮我将项目升级为使用真实公开医学影像数据源的 Python Web 大作业项目。

---

## 二、最终项目定位

项目名称统一改为：

**基于 Python Web 的 TCIA 肺 CT 影像数据采集与可视化分析平台**

项目说明：

本项目基于 TCIA / NBIA 公开医学影像数据源，使用 Python 实现医学影像数据集元数据采集、数据清洗、统计分析、图表可视化和 Web 展示。系统通过公开接口采集医学影像 collection 信息，重点筛选与 CT、lung、chest 等肺部影像相关的数据集，并生成统计结果、可视化图表和分析报告。

---

## 三、必须完成的核心目标

### 1. 替换本地模拟数据源

当前项目如果存在 `sample_medical_datasets.html` 或本地模拟 HTML 数据源，请不要再把它作为主数据源。

需要新增或重构真实数据采集模块：

* 使用 TCIA / NBIA 公开 API 或 nbiatoolkit 获取公开医学影像 collection 元数据。
* 优先采集以下信息：

  * collection 名称
  * 数据集描述
  * modality / 影像模态
  * body part / 身体部位
  * patient_count / 病例数量
  * subject_count / 病例数量，如果 API 字段名称不同请统一转换
  * series_count / 序列数量，如能获取则保留
  * image_count / 图像数量，如能获取则保留
  * DOI / 数据集链接，如能获取则保留
  * source / 数据来源
  * crawl_time / 采集时间

如果某些字段接口无法直接获取，可以保留为空值，但要在清洗模块中处理缺失值。

---

### 2. 保留课程项目的数据流结构

请保持或优化以下模块结构：

```text
backend/
├── app/
│   ├── coursework/
│   │   ├── crawler.py
│   │   ├── cleaner.py
│   │   ├── analyzer.py
│   │   ├── visualizer.py
│   │   ├── reporter.py
│   │   ├── pipeline.py
│   │   └── settings.py
│   ├── web_routes.py
│   └── main.py
├── data/
│   ├── raw/
│   ├── processed/
│   ├── figures/
│   └── reports/
├── requirements.txt
└── run_coursework.py
```

如果当前目录结构不同，可以在不破坏现有功能的前提下适当调整。

---

### 3. 数据采集要求

请实现真实数据采集逻辑：

* 使用 `requests` 或 `nbiatoolkit` 获取公开数据。
* 不允许直接下载别人整理好的 CSV / Excel 当作原始数据。
* 允许把 API 返回的 JSON 保存为原始数据。
* 原始数据保存为：

```text
backend/data/raw/tcia_collections_raw.json
```

* 采集函数必须有清晰函数名，例如：

```python
fetch_tcia_collections()
fetch_collection_patient_count()
fetch_collection_metadata()
crawl_tcia_dataset_metadata()
```

* 网络请求必须有：

  * timeout
  * 异常处理
  * 日志输出或 print 提示
  * 失败后的友好报错

* 可以保留本地示例数据作为 fallback，但不能作为默认主数据源。只有网络失败时才使用 fallback，并且需要在报告中说明。

---

### 4. 数据清洗要求

请在 `cleaner.py` 中完成数据清洗：

* 读取原始 JSON。
* 使用 Pandas 转换为 DataFrame。
* 统一字段名。
* 处理缺失值。
* 去重。
* 将病例数、图像数等字段转换为数值类型。
* 增加派生字段，例如：

  * `is_ct`
  * `is_lung_related`
  * `body_part_category`
  * `scale_level`，可按病例数量分为 small / medium / large。
* 清洗后保存为：

```text
backend/data/processed/tcia_collections_clean.csv
```

注意：CSV 是清洗结果，不是直接下载的原始数据，所以符合课程要求。

---

### 5. 数据分析要求

请在 `analyzer.py` 中完成统计分析，至少包括：

1. 数据集总数量。
2. CT 相关 collection 数量。
3. lung / chest 相关 collection 数量。
4. 病例总数。
5. 平均病例数、中位数、标准差。
6. 病例数 Top10 collection。
7. 不同 modality 数量统计。
8. 不同 body part 数量统计。
9. 不同规模数据集数量统计。
10. 筛选出适合肺 CT 研究的数据集推荐列表。

分析结果保存为：

```text
backend/data/reports/analysis_result.json
```

---

### 6. 可视化要求

请在 `visualizer.py` 中用 Matplotlib 生成至少 4 张图，建议生成 5 张：

1. 病例数量 Top10 柱状图。
2. modality 分布饼图或柱状图。
3. body part 分布柱状图。
4. 数据集规模分布图。
5. 肺部相关数据集病例数量对比图。

图片保存到：

```text
backend/data/figures/
```

文件名建议：

```text
top10_patient_count.png
modality_distribution.png
body_part_distribution.png
scale_distribution.png
lung_related_collections.png
```

要求：

* 图表标题清晰。
* 横纵坐标有标签。
* 中文显示如果有问题，可以使用英文标题，避免乱码。
* 图片尺寸适合放进实验报告。

---

### 7. 报告生成要求

请在 `reporter.py` 中生成文字分析报告：

```text
backend/data/reports/analysis_report.txt
```

报告内容包括：

* 数据来源说明。
* 采集时间。
* 数据集总数。
* CT 相关数据集数量。
* 肺部相关数据集数量。
* Top10 数据集列表。
* 核心统计指标。
* 适合肺 CT 研究的数据集推荐。
* 项目总结。

报告语言使用中文。

---

### 8. Pipeline 一键运行要求

请优化 `pipeline.py` 和 `run_coursework.py`，实现一键运行完整流程：

```bash
python run_coursework.py
```

运行后依次完成：

```text
1. 数据采集
2. 原始数据保存
3. 数据清洗
4. 清洗数据保存
5. 数据分析
6. 图表生成
7. 文本报告生成
8. pipeline_result.json 输出
```

运行结束后在控制台输出清晰提示，例如：

```text
[OK] 数据采集完成
[OK] 数据清洗完成
[OK] 统计分析完成
[OK] 图表生成完成
[OK] 分析报告生成完成
```

---

### 9. Web 展示要求

请确保 FastAPI 后端提供课程项目相关接口：

```text
GET /api/coursework/summary
GET /api/coursework/datasets
GET /api/coursework/figures
GET /api/coursework/report
POST /api/coursework/run
```

前端 Vue 页面需要展示：

* 项目标题。
* 数据来源说明。
* 数据集统计卡片。
* 清洗后数据表格预览。
* Top10 数据集。
* Matplotlib 图表。
* 分析报告文本。
* 一键运行按钮。

如果前端已经有类似页面，请在现有页面基础上修改，不要重写成完全无关的新项目。

---

### 10. 保留原肺 CT 平台特色

如果项目中原来还有肺 CT 切片、mask、overlay、metrics 等功能，请不要随意删除。

可以将项目分成两个板块：

1. **课程大作业板块**：TCIA 数据采集、清洗、分析、可视化。
2. **科研拓展板块**：肺 CT 切片展示、分割结果展示、指标分析。

但本次提交和答辩重点放在课程大作业板块。

---

## 四、代码质量要求

请按以下标准优化代码：

* Python 代码符合 PEP8。
* 不要把所有逻辑写在一个大 `main()` 函数里。
* 关键函数写 docstring。
* 变量命名清晰。
* 网络请求、文件读写、数据清洗都要有异常处理。
* 不要硬编码大量数据。
* 配置项放入 `settings.py` 或配置文件中。
* 输出路径统一管理。
* 不要提交 `.venv`、`node_modules`、`__pycache__`。

请补充或优化 `.gitignore`，至少包含：

```text
.venv/
node_modules/
__pycache__/
*.pyc
.DS_Store
dist/
```

---

## 五、依赖与运行说明

请检查并完善：

```text
backend/requirements.txt
README.md
```

`requirements.txt` 至少包含项目实际使用的依赖，例如：

```text
fastapi
uvicorn
requests
beautifulsoup4
pandas
numpy
matplotlib
pillow
opencv-python
nibabel
python-multipart
```

如果使用 `nbiatoolkit`，也请加入依赖。

README 需要包含：

1. 项目简介。
2. 项目功能。
3. 技术栈。
4. 后端运行方式。
5. 前端运行方式。
6. 一键运行课程数据流方式。
7. 目录结构。
8. 输出文件说明。
9. 注意事项。

---

## 六、提交包整理要求

请增加一个提交前清理脚本或说明，确保最终提交包不包含：

```text
backend/.venv/
frontend/node_modules/
__pycache__/
.pytest_cache/
dist/
```

最终提交包结构建议为：

```text
学号_姓名_基于PythonWeb的TCIA肺CT影像数据采集与可视化分析平台.zip
├── backend/
├── frontend/
├── docs/
│   ├── 实验报告.pdf
│   └── 视频讲解说明.txt
├── README.md
└── 运行说明.txt
```

---

## 七、实验报告适配要求

请根据项目内容，帮助我更新或补充实验报告素材，至少输出以下内容到 `docs/report_materials.md`：

1. 项目背景与目标。
2. 技术选型与库说明。
3. 核心代码讲解。
4. 运行结果截图清单。
5. 遇到的困难与解决方法。
6. 总结与改进方向。
7. 答辩讲解提纲。

注意：报告中不要说“本地 HTML 模拟数据源是主要数据源”，而要说明项目使用 TCIA / NBIA 公开医学影像数据源进行真实采集。如果保留 fallback，要说明是为了网络异常时保证演示稳定。

---

## 八、验收标准

完成后请帮我运行并检查：

```bash
python run_coursework.py
```

确认生成：

```text
backend/data/raw/tcia_collections_raw.json
backend/data/processed/tcia_collections_clean.csv
backend/data/reports/analysis_result.json
backend/data/reports/analysis_report.txt
backend/data/figures/top10_patient_count.png
backend/data/figures/modality_distribution.png
backend/data/figures/body_part_distribution.png
backend/data/figures/scale_distribution.png
backend/data/figures/lung_related_collections.png
```

然后检查后端是否能启动：

```bash
uvicorn app.main:app --reload
```

再检查前端是否能启动：

```bash
npm install
npm run dev
```

最后请给我一个修改总结，说明：

1. 修改了哪些文件。
2. 新增了哪些功能。
3. 如何运行。
4. 还有哪些需要我手动完成
