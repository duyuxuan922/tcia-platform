<script setup>
import { onMounted, ref, computed, watch, nextTick, onUnmounted } from 'vue'
import { useStore } from '../store/index'
import { Download, Timer, TrendCharts } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'
import axios from 'axios'

import { chartTypes } from '../composables/chartTypes'
import { chartBuilderMap } from '../composables/chartBuilders'
import DrillDownDialog from '../components/DrillDownDialog.vue'

const { API_BASE } = useStore()

/* ── Shared ECharts dark theme ── */
const ECHARTS_DARK_BG = '#0b1628'

/* ── Tab configuration ── */
const tabs = [
  { key: 'overview',  label: '数据总览', icon: '📊', main: 'gauge',   subs: ['funnel'],             desc: '核心指标总览——CT 相关数据集占比 90.5%，肺/胸部相关占比 71.4%，含数据流水线漏斗图。点击仪表盘中心查看总数。' },
  { key: 'disease',   label: '疾病分布', icon: '📈', main: 'modality', subs: ['rose', 'pareto'],     desc: '按影像模态（CT / X-ray / MRI / CT-PET）查看数据集分布。环形图展示占比，玫瑰图展示比例关系，帕累托图分析病例集中度。' },
  { key: 'bodypart',  label: '部位分析', icon: '🫁', main: 'bodypart', subs: ['treemap'],             desc: '按身体部位（Chest / Lung / Brain / Liver 等）分组展示数据集数量。水平柱状图排名 + 矩形树图直观显示各部位数据规模。' },
  { key: 'cases',     label: '病例研究', icon: '🏆', main: 'top10',    subs: ['scatter', 'boxplot'], desc: '病例数量 Top10 数据集排名，散点气泡图展示病例数 × 序列数 × 影像数多维分布，箱线图显示统计特征与异常值。' },
  { key: 'heatmap',   label: '热力分析', icon: '🔥', main: 'heatmap',  subs: ['sankey'],             desc: '模态 × 身体部位交叉热力图展示数据集分布密度，桑基图展示数据从模态到部位的流向关系。颜色越深表示该交叉区域数据集越多。' },
  { key: 'radar',     label: '多维画像', icon: '🕸️', main: 'radar',   subs: [],                     desc: '对 Top 5 数据集进行多维度（病例数、序列数、影像数）雷达图对比，面积越大表示综合数据规模越大。' },
]

const activeTab = ref('overview')

/* ── Chart type derivation ── */
const mainChartType = computed(() => tabs.find(t => t.key === activeTab.value)?.main || 'gauge')
const subChartTypes = computed(() => tabs.find(t => t.key === activeTab.value)?.subs || [])
const chartDesc = computed(() => tabs.find(t => t.key === activeTab.value)?.desc || '')

/** Map a chart type key to its human-readable Chinese label */
function getChartLabel(typeKey) {
  const found = chartTypes.find(ct => ct.value === typeKey)
  if (found) return found.label
  // Fallback mapping for keys not in chartTypes
  const fallback = {
    gauge: '核心指标仪表盘', funnel: '数据漏斗图', modality: '模态分布环形图',
    rose: '模态玫瑰图', pareto: '病例帕累托图', bodypart: '部位分布柱状图',
    treemap: '部位矩形树图', top10: '病例 Top10 排名', scatter: '多维散点气泡图',
    boxplot: '统计箱线图', heatmap: '模态×部位热力图', sankey: '数据流向桑基图',
    radar: '多维雷达图', lung: '肺部研究推荐',
  }
  return fallback[typeKey] || typeKey
}

/* ── Data loading ── */
const chartData = ref(null)
const chartLoading = ref(false)
const hasError = ref(false)
const updateTime = ref(new Date().toLocaleString('zh-CN'))

async function loadChartData() {
  chartLoading.value = true
  hasError.value = false
  try {
    const res = await axios.get(`${API_BASE}/api/coursework/chart-data`, { timeout: 8000 })
    chartData.value = res.data
    updateTime.value = new Date().toLocaleString('zh-CN')
  } catch (e) {
    console.error('Chart data load failed:', e)
    hasError.value = true
    ElMessage.error('图表数据加载失败，请检查后端接口')
  } finally {
    chartLoading.value = false
  }
}

/* ── Metric Cards (from chart data) ── */
const metricCards = computed(() => {
  const d = chartData.value
  if (!d) return []
  return [
    { label: '总病例数', value: (d.total_patients ?? 0).toLocaleString() + ' 例', color: '#6366f1', icon: '🧑‍⚕️', sub: '21 个数据集合计' },
    { label: '数据类别', value: `${d.modality_distribution?.length ?? 0} 种模态`, color: '#0ea5e9', icon: '📋', sub: `CT 占比 ${d.ct_collections_pct ?? 0}%` },
    { label: '肺/胸部相关', value: `${d.lung_related_collections ?? 0} 个数据集`, color: '#10b981', icon: '🫁', sub: `占比 ${d.lung_related_pct ?? 0}%` },
    { label: '平均病例数', value: `${(d.patient_count_mean ?? 0).toLocaleString()} 例`, color: '#f59e0b', icon: '📐', sub: `中位数 ${(d.patient_count_median ?? 0).toLocaleString()} 例` },
  ]
})

/* ── Chart helper ── */
function getOptionForType(type) {
  if (!chartData.value || !type) return {}
  const builder = chartBuilderMap[type]
  if (!builder) return {}
  const opt = builder(chartData.value)
  // Inject dark background for all charts
  if (opt && Object.keys(opt).length > 0) {
    if (!opt.backgroundColor) opt.backgroundColor = ECHARTS_DARK_BG
  }
  return opt
}

/* ── Chart instance management ── */
const chartMainRef = ref(null)
const chartSub1Ref = ref(null)
const chartSub2Ref = ref(null)
const chartSub3Ref = ref(null)
const subRefEls = [chartSub1Ref, chartSub2Ref, chartSub3Ref]

function setSubRef(i) {
  return (el) => { if (subRefEls[i]) subRefEls[i].value = el }
}

let mainChart = null
const subCharts = [null, null, null]

function initAllCharts() {
  destroyAllCharts()

  const mainType = mainChartType.value
  if (chartMainRef.value && mainType) {
    mainChart = echarts.init(chartMainRef.value)
    const opt = getOptionForType(mainType)
    if (opt && Object.keys(opt).length) {
      mainChart.setOption(opt, true)
      mainChart.on('click', handleChartClick)
    }
  }

  const types = subChartTypes.value
  types.forEach((type, i) => {
    const ref = subRefEls[i]
    if (ref?.value && type) {
      const chart = echarts.init(ref.value)
      const opt = getOptionForType(type)
      if (opt && Object.keys(opt).length) {
        chart.setOption(opt, true)
        chart.on('click', handleChartClick)
      }
      subCharts[i] = chart
    }
  })

  // Delayed resize to ensure containers have their final dimensions after CSS transitions
  nextTick(() => {
    setTimeout(() => resizeAllCharts(), 100)
  })
}

function destroyAllCharts() {
  const all = [mainChart, ...subCharts]
  all.forEach(chart => {
    if (chart) {
      chart.off('click', handleChartClick)
      chart.dispose()
    }
  })
  mainChart = null
  subCharts.forEach((_, i) => { subCharts[i] = null })
}

function resizeAllCharts() {
  mainChart?.resize()
  subCharts.forEach(c => c?.resize())
}

// Collect all chart types for current tab (used for click handling)
const allChartTypes = computed(() => [mainChartType.value, ...subChartTypes.value])

/* ── Drill-down state ── */
const drillDownTitle = ref('')
const drillDownVisible = ref(false)
const drillDownColumns = ref([])
const drillDownData = ref([])

function handleChartClick(params) {
  if (!chartData.value || !params?.name) return
  const d = chartData.value
  const mainType = mainChartType.value

  // Drill-down for modality charts
  if ((mainType === 'modality' || mainType === 'rose') && params.name) {
    const collections = d.modality_detail?.[params.name]
    if (collections?.length) {
      drillDownTitle.value = `模态「${params.name}」的数据集详情`
      drillDownColumns.value = [
        { label: '数据集名称', key: 'collection_name' },
        { label: '病例数', key: 'patient_count' },
        { label: '序列数', key: 'series_count' },
        { label: '影像数', key: 'image_count' },
      ]
      drillDownData.value = collections.slice(0, 30)
      drillDownVisible.value = true
    }
  }
  // Drill-down for body part charts
  else if ((mainType === 'bodypart' || mainType === 'treemap') && params.name) {
    const collections = d.body_part_detail?.[params.name]
    if (collections?.length) {
      drillDownTitle.value = `部位「${params.name}」的数据集详情`
      drillDownColumns.value = [
        { label: '数据集名称', key: 'collection_name' },
        { label: '模态', key: 'modality' },
        { label: '病例数', key: 'patient_count' },
      ]
      drillDownData.value = collections.slice(0, 30)
      drillDownVisible.value = true
    }
  }
}

/* ── CSV Export ── */
function exportChartData() {
  if (!chartData.value) { ElMessage.warning('暂无数据可导出'); return }
  const d = chartData.value
  const mainType = mainChartType.value
  let csv = '', filename = ''

  switch (mainType) {
    case 'modality': {
      csv = '模态,数据集数,病例总数\n' + (d.modality_distribution || []).map(x => `${x.modality},${x.dataset_count},${x.total_patients}`).join('\n')
      filename = 'modal_distribution'; break
    }
    case 'bodypart':
    case 'treemap': {
      csv = '身体部位,数据集数,病例总数\n' + (d.body_part_distribution || []).map(x => `${x.body_part},${x.dataset_count},${x.total_patients}`).join('\n')
      filename = 'body_part_distribution'; break
    }
    case 'top10':
    case 'scatter':
    case 'radar':
    case 'pareto':
    case 'boxplot': {
      csv = '数据集名称,病例数,模态,身体部位,序列数,影像数\n' +
        (d.top10_collections || []).map(x => `${x.collection_name},${x.patient_count},${x.modality},${x.body_part},${x.series_count ?? 0},${x.image_count ?? 0}`).join('\n')
      filename = 'top_collections'; break
    }
    case 'gauge': {
      csv = `指标,值\nCT占比,${d.ct_collections_pct ?? 0}%\n肺部相关占比,${d.lung_related_pct ?? 0}%\n数据集总数,${d.total_collections ?? 0}\n病例总数,${d.total_patients ?? 0}`
      filename = 'overview_metrics'; break
    }
    case 'rose': {
      csv = '模态,数据集数,病例总数\n' + (d.modality_distribution || []).map(x => `${x.modality},${x.dataset_count},${x.total_patients}`).join('\n')
      filename = 'rose_modal'; break
    }
    case 'heatmap':
    case 'sankey': {
      csv = '数据集名称,模态,身体部位,病例数,序列数,影像数\n' + (d.top10_collections || []).map(x => `${x.collection_name},${x.modality},${x.body_part},${x.patient_count},${x.series_count ?? 0},${x.image_count ?? 0}`).join('\n')
      filename = 'cross_matrix'; break
    }
    case 'funnel': {
      csv = `指标,值\n全部数据集,${d.total_collections}\nCT相关,${d.ct_collections}\n肺/胸部相关,${d.lung_related_collections}\n总病例数,${d.total_patients}`
      filename = 'pipeline_funnel'; break
    }
    default: {
      csv = '数据集名称,病例数,模态,身体部位\n' + (d.top10_collections || []).map(x => `${x.collection_name},${x.patient_count},${x.modality},${x.body_part}`).join('\n')
      filename = 'chart_data'; break
    }
  }

  if (!csv) { ElMessage.warning('暂无可导出数据'); return }
  const blob = new Blob(['﻿' + csv], { type: 'text/csv;charset=utf-8' })
  const a = document.createElement('a')
  a.href = URL.createObjectURL(blob)
  a.download = `chart_${filename}_${new Date().toISOString().slice(0, 10)}.csv`
  a.click()
  URL.revokeObjectURL(a.href)
  ElMessage.success('图表数据已导出为 CSV')
}

/* ── Watchers & Lifecycle ── */
watch(activeTab, () => {
  nextTick(() => {
    initAllCharts()
  })
})

onMounted(() => {
  loadChartData().then(() => {
    nextTick(() => {
      initAllCharts()
    })
  })
  window.addEventListener('resize', resizeAllCharts)
  setInterval(() => { updateTime.value = new Date().toLocaleString('zh-CN') }, 30000)
})

onUnmounted(() => {
  destroyAllCharts()
  window.removeEventListener('resize', resizeAllCharts)
})
</script>

<template>
  <div class="analytics-page">
    <!-- ── Title ── -->
    <div class="page-header">
      <div class="page-header-left">
        <h2 class="page-title">可视化分析</h2>
        <p class="page-subtitle">TCIA 肺 CT 数据集多维统计分析面板 · 共 21 个数据集，71,906 例病例</p>
      </div>
      <div class="page-header-right">
        <span class="update-badge">
          <el-icon :size="13"><Timer /></el-icon>
          <span>更新于 {{ updateTime }}</span>
        </span>
        <button class="refresh-btn" title="刷新数据" @click="loadChartData().then(() => nextTick(() => initAllCharts()))">
          🔄 刷新
        </button>
      </div>
    </div>

    <!-- ── Metric Cards ── -->
    <div v-if="chartData && !chartLoading" class="metric-row">
      <div v-for="card in metricCards" :key="card.label" class="metric-card" :style="{ '--card-accent': card.color }">
        <div class="metric-icon-wrap" :style="{ background: card.color + '18' }">
          <span class="metric-icon">{{ card.icon }}</span>
        </div>
        <div class="metric-body">
          <div class="metric-value" :style="{ color: card.color }">{{ card.value }}</div>
          <div class="metric-label">{{ card.label }}</div>
          <div class="metric-sub">{{ card.sub }}</div>
        </div>
      </div>
    </div>

    <!-- Loading skeleton for metrics -->
    <div v-else-if="chartLoading" class="metric-row">
      <div v-for="n in 4" :key="n" class="metric-card metric-card--skeleton">
        <div class="skeleton-icon" />
        <div class="metric-body">
          <div class="skeleton-line skeleton-line--lg" />
          <div class="skeleton-line skeleton-line--sm" />
        </div>
      </div>
    </div>

    <!-- ── Tab Bar ── -->
    <div class="tab-bar">
      <button
        v-for="tab in tabs"
        :key="tab.key"
        class="tab-btn"
        :class="{ active: activeTab === tab.key }"
        @click="activeTab = tab.key"
      >
        <span class="tab-icon">{{ tab.icon }}</span>
        <span class="tab-label">{{ tab.label }}</span>
      </button>
    </div>

    <!-- ── Chart Area ── -->
    <div class="chart-area">
      <!-- Error state -->
      <div v-if="hasError" class="chart-state-box">
        <div class="state-icon">⚠️</div>
        <div class="state-title">数据加载失败</div>
        <div class="state-desc">请确认后端已启动：<code>uvicorn app.main:app --reload</code></div>
        <button class="state-btn" @click="loadChartData().then(() => nextTick(() => initAllCharts()))">🔄 重新加载</button>
      </div>

      <!-- Loading state -->
      <div v-else-if="chartLoading" class="chart-state-box">
        <div class="loader-ring" />
        <div class="state-title">图表数据加载中…</div>
        <div class="state-desc">正在从后端获取分析数据，预计需要 1—2 秒</div>
      </div>

      <!-- Empty state -->
      <div v-else-if="!chartData" class="chart-state-box">
        <div class="state-icon">📭</div>
        <div class="state-title">暂无数据</div>
        <div class="state-desc">请先运行数据流水线：<code>python run_coursework.py</code>，或在后端启动后刷新页面</div>
        <button class="state-btn" @click="loadChartData().then(() => nextTick(() => initAllCharts()))">🔄 重新加载</button>
      </div>

      <!-- Charts -->
      <template v-else>
        <!-- Main Chart -->
        <div class="chart-main-card">
          <div class="chart-card-header">
            <div class="chart-card-header-left">
              <span class="chart-card-icon">{{ tabs.find(t => t.key === activeTab)?.icon || '📊' }}</span>
              <span class="chart-card-title">{{ getChartLabel(mainChartType) }}</span>
            </div>
            <div class="chart-card-actions">
              <button class="chart-action-btn" title="导出当前图表数据为 CSV" @click="exportChartData">
                <el-icon :size="13"><Download /></el-icon>
                <span>导出 CSV</span>
              </button>
            </div>
          </div>
          <div ref="chartMainRef" class="chart-canvas-main" />
        </div>

        <!-- Sub Charts Grid -->
        <div v-if="subChartTypes.length" class="sub-charts-grid" :class="`cols-${Math.min(subChartTypes.length, 3)}`">
          <div v-for="(type, i) in subChartTypes" :key="type" class="chart-sub-card">
            <div class="chart-card-header">
              <span class="chart-card-title">{{ getChartLabel(type) }}</span>
            </div>
            <div :ref="setSubRef(i)" class="chart-canvas-sub" />
          </div>
        </div>

        <!-- Chart Description -->
        <div class="chart-desc-card">
          <div class="chart-desc-icon">
            <el-icon :size="18"><TrendCharts /></el-icon>
          </div>
          <div class="chart-desc-text">
            <div class="chart-desc-label">📋 图表说明</div>
            <div class="chart-desc-body">{{ chartDesc }}</div>
          </div>
          <div v-if="activeTab === 'overview' || activeTab === 'disease' || activeTab === 'bodypart'" class="chart-desc-hint">
            💡 点击图表可下钻查看详情
          </div>
        </div>
      </template>
    </div>

    <!-- ── Drill Down Dialog ── -->
    <DrillDownDialog
      :visible="drillDownVisible"
      :title="drillDownTitle"
      :columns="drillDownColumns"
      :data="drillDownData"
      @update:visible="drillDownVisible = $event"
      @close="drillDownVisible = false; drillDownData = []"
    />
  </div>
</template>

<style scoped>
/* ==================================================================
   TCIA Visual Analytics — Design Token System
   Medical Imaging Dark Room palette
   ================================================================== */
.analytics-page {
  /* Surfaces */
  --anal-bg-abyss:     #060f1f;
  --anal-bg-surface:   #0a1628;
  --anal-bg-card:      rgba(10, 22, 40, 0.55);
  --anal-bg-elevated:  rgba(15, 29, 51, 0.65);
  --anal-bg-header:    rgba(6, 15, 31, 0.50);

  /* Borders */
  --anal-border-card:   rgba(56, 189, 248, 0.06);
  --anal-border-hover:  rgba(56, 189, 248, 0.14);
  --anal-border-active: rgba(56, 189, 248, 0.22);
  --anal-border-divider: rgba(56, 189, 248, 0.05);

  /* Accents — medical imaging inspired */
  --anal-iodine:     #38bdf8;   /* CT contrast cyan */
  --anal-indigo:     #818cf8;   /* data highlight */
  --anal-lung:       #10b981;   /* lung/positive stat */
  --anal-amber:      #f59e0b;   /* alert / extreme values */
  --anal-violet:     #a78bfa;   /* chart series */

  /* Text */
  --anal-text-heading:   #e2e8f0;
  --anal-text-body:      #94a3b8;
  --anal-text-muted:     #64748b;
  --anal-text-accent:    #a5b4fc;

  /* Layout */
  --anal-radius-sm:   8px;
  --anal-radius-md:  12px;
  --anal-radius-lg:  14px;
  --anal-gap:         16px;
  --anal-section-gap: 20px;

  max-width: 1500px;
  margin: 0 auto;
  padding: 0 6px;
}

/* ── Page Header ── */
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: var(--anal-section-gap);
  gap: 16px;
}
.page-header-left { flex: 1; min-width: 0; }
.page-title {
  font-size: 22px;
  font-weight: 700;
  color: var(--anal-text-heading);
  margin: 0 0 4px;
  font-family: var(--font-display);
  letter-spacing: -0.01em;
}
.page-subtitle {
  font-size: 12px;
  color: var(--anal-text-muted);
  margin: 0;
  line-height: 1.5;
}
.page-header-right {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}
.update-badge {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 10px;
  color: var(--anal-text-muted);
  white-space: nowrap;
  background: rgba(15, 23, 42, 0.50);
  padding: 4px 10px;
  border-radius: 999px;
  border: 1px solid var(--anal-border-card);
  font-family: var(--font-mono);
  letter-spacing: 0.02em;
}
.refresh-btn {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 5px 14px;
  border: 1px solid var(--anal-border-hover);
  border-radius: var(--anal-radius-sm);
  background: rgba(56, 189, 248, 0.05);
  color: var(--anal-iodine);
  cursor: pointer;
  font-size: 11px;
  font-family: inherit;
  font-weight: 500;
  white-space: nowrap;
  transition: all 0.2s ease;
}
.refresh-btn:hover {
  background: rgba(56, 189, 248, 0.10);
  border-color: var(--anal-border-active);
  box-shadow: 0 0 12px rgba(56, 189, 248, 0.08);
}

/* ==================================================================
   Metric Cards — "Medical Monitor Readout" aesthetic
   This is the page's signature element.
   ================================================================== */
.metric-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: var(--anal-gap);
  margin-bottom: var(--anal-section-gap);
  position: relative;
}
/* Subtle ambient glow behind metric row (lung-imaging reference) */
.metric-row::before {
  content: '';
  position: absolute;
  inset: -30px -10px;
  background:
    radial-gradient(ellipse 400px 120px at 25% 50%, rgba(56, 189, 248, 0.03) 0%, transparent 70%),
    radial-gradient(ellipse 300px 100px at 75% 50%, rgba(129, 140, 248, 0.02) 0%, transparent 70%);
  pointer-events: none;
  z-index: 0;
}

.metric-card {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 20px 22px;
  border-radius: var(--anal-radius-lg);
  background: var(--anal-bg-card);
  backdrop-filter: blur(10px);
  border: 1px solid var(--anal-border-card);
  border-left: 3px solid var(--card-accent, var(--anal-indigo));
  position: relative;
  z-index: 1;
  transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease;
  cursor: default;
  overflow: hidden;
}
/* Subtle inner glow on the accent edge */
.metric-card::after {
  content: '';
  position: absolute;
  left: -1px; top: 20%; bottom: 20%; width: 3px;
  background: var(--card-accent, var(--anal-indigo));
  filter: blur(6px);
  opacity: 0.30;
  border-radius: 2px;
  transition: opacity 0.25s ease;
}
.metric-card:hover { transform: translateY(-2px); }
.metric-card:hover::after { opacity: 0.55; }
.metric-card:hover {
  box-shadow:
    0 8px 32px rgba(0, 0, 0, 0.35),
    0 0 0 1px var(--anal-border-hover) inset;
  border-color: var(--anal-border-hover);
}

.metric-icon-wrap {
  width: 46px;
  height: 46px;
  border-radius: 11px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.metric-icon { font-size: 22px; line-height: 1; }

.metric-body { min-width: 0; flex: 1; }
.metric-value {
  font-size: 26px;
  font-weight: 700;
  font-family: var(--font-display);
  line-height: 1.15;
  white-space: nowrap;
  letter-spacing: -0.02em;
}
.metric-label {
  font-size: 12px;
  color: var(--anal-text-body);
  margin-top: 2px;
  font-weight: 500;
  letter-spacing: 0.01em;
}
.metric-sub {
  font-size: 10px;
  color: var(--anal-text-muted);
  margin-top: 1px;
  font-family: var(--font-mono);
  letter-spacing: 0.02em;
}

/* Metric skeleton loading */
.metric-card--skeleton {
  border-left-color: var(--anal-border-card) !important;
  pointer-events: none;
}
.skeleton-icon {
  width: 46px; height: 46px;
  border-radius: 11px;
  background: rgba(56, 189, 248, 0.04);
  flex-shrink: 0;
  animation: shimmer-bg 1.5s ease infinite;
}
.skeleton-line {
  height: 13px;
  border-radius: 4px;
  background: rgba(56, 189, 248, 0.04);
  animation: shimmer-bg 1.5s ease infinite;
}
.skeleton-line--lg { width: 75%; margin-bottom: 8px; }
.skeleton-line--sm { width: 45%; }
@keyframes shimmer-bg {
  0%, 100% { opacity: 0.4; }
  50% { opacity: 1; }
}

/* ==================================================================
   Tab Bar — Workstation control panel
   ================================================================== */
.tab-bar {
  display: flex;
  gap: 2px;
  margin-bottom: var(--anal-section-gap);
  background: rgba(6, 15, 31, 0.70);
  padding: 4px;
  border-radius: 10px;
  border: 1px solid var(--anal-border-card);
  overflow-x: auto;
  backdrop-filter: blur(8px);
}
.tab-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 16px;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-size: 12px;
  color: var(--anal-text-body);
  background: transparent;
  white-space: nowrap;
  transition: all 0.2s ease;
  font-family: inherit;
  font-weight: 500;
}
.tab-btn:hover {
  color: var(--anal-text-heading);
  background: rgba(56, 189, 248, 0.05);
}
.tab-btn.active {
  color: #fff;
  background: linear-gradient(135deg, rgba(56, 189, 248, 0.18), rgba(129, 140, 248, 0.12));
  box-shadow:
    0 1px 4px rgba(0, 0, 0, 0.25),
    0 0 0 1px var(--anal-border-active) inset;
}
.tab-icon { font-size: 15px; line-height: 1; }
.tab-label { font-weight: 500; }

/* ==================================================================
   Chart Area
   ================================================================== */
.chart-area { margin-bottom: var(--anal-section-gap); }

/* State boxes (error/loading/empty) */
.chart-state-box {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 20px;
  background: var(--anal-bg-card);
  border-radius: var(--anal-radius-lg);
  border: 1px solid var(--anal-border-card);
  gap: 10px;
}
.state-icon { font-size: 44px; line-height: 1; }
.state-title { font-size: 15px; font-weight: 600; color: var(--anal-text-heading); }
.state-desc {
  font-size: 12px;
  color: var(--anal-text-muted);
  text-align: center;
  max-width: 420px;
  line-height: 1.6;
}
.state-desc code {
  background: rgba(56, 189, 248, 0.08);
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 11px;
  color: var(--anal-iodine);
  font-family: var(--font-mono);
}
.state-btn {
  margin-top: 8px;
  padding: 7px 22px;
  border: 1px solid var(--anal-border-hover);
  border-radius: var(--anal-radius-sm);
  background: rgba(56, 189, 248, 0.06);
  color: var(--anal-iodine);
  cursor: pointer;
  font-size: 12px;
  font-weight: 500;
  transition: all 0.2s ease;
  font-family: inherit;
}
.state-btn:hover {
  background: rgba(56, 189, 248, 0.12);
  border-color: var(--anal-border-active);
}

.loader-ring {
  width: 34px; height: 34px;
  border: 3px solid var(--anal-border-card);
  border-top-color: var(--anal-iodine);
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }

/* ==================================================================
   Chart Cards — Top rim-light treatment
   ================================================================== */
.chart-main-card {
  background: var(--anal-bg-card);
  backdrop-filter: blur(10px);
  border: 1px solid var(--anal-border-card);
  border-radius: var(--anal-radius-lg);
  overflow: hidden;
  margin-bottom: var(--anal-gap);
  box-shadow: 0 2px 16px rgba(0, 4, 16, 0.30);
  /* Subtle top-edge glow */
  border-top: 1px solid rgba(56, 189, 248, 0.10);
}
.chart-card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 11px 18px;
  border-bottom: 1px solid var(--anal-border-divider);
  background: var(--anal-bg-header);
}
.chart-card-header-left {
  display: flex;
  align-items: center;
  gap: 8px;
}
.chart-card-icon { font-size: 15px; line-height: 1; }
.chart-card-title {
  font-size: 13px;
  font-weight: 600;
  color: var(--anal-text-heading);
  letter-spacing: 0.01em;
}
.chart-card-actions { display: flex; gap: 6px; }
.chart-action-btn {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 4px 12px;
  border: 1px solid var(--anal-border-card);
  border-radius: 6px;
  background: rgba(15, 23, 42, 0.40);
  color: var(--anal-text-muted);
  cursor: pointer;
  font-size: 11px;
  font-weight: 500;
  transition: all 0.2s ease;
  font-family: inherit;
  white-space: nowrap;
}
.chart-action-btn:hover {
  color: var(--anal-iodine);
  background: rgba(56, 189, 248, 0.06);
  border-color: var(--anal-border-hover);
}

.chart-canvas-main { width: 100%; height: 480px; }

/* ── Sub charts grid ── */
.sub-charts-grid {
  display: grid;
  gap: var(--anal-gap);
  margin-bottom: var(--anal-gap);
}
.sub-charts-grid.cols-3 { grid-template-columns: repeat(3, 1fr); }
.sub-charts-grid.cols-2 { grid-template-columns: repeat(2, 1fr); }
.sub-charts-grid.cols-1 { grid-template-columns: 1fr; }

.chart-sub-card {
  background: var(--anal-bg-card);
  backdrop-filter: blur(8px);
  border: 1px solid var(--anal-border-card);
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 1px 10px rgba(0, 4, 14, 0.25);
}
.chart-sub-card .chart-card-header {
  padding: 9px 14px;
  background: rgba(6, 15, 31, 0.30);
  border-bottom: 1px solid var(--anal-border-divider);
}
.chart-sub-card .chart-card-title { font-size: 12px; }
.chart-canvas-sub { width: 100%; height: 300px; }

/* ── Chart description card ── */
.chart-desc-card {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 12px 16px;
  background: rgba(56, 189, 248, 0.02);
  border: 1px solid rgba(56, 189, 248, 0.05);
  border-radius: 10px;
}
.chart-desc-icon {
  margin-top: 1px;
  flex-shrink: 0;
  color: var(--anal-iodine);
  opacity: 0.7;
}
.chart-desc-text { flex: 1; min-width: 0; }
.chart-desc-label {
  font-size: 10px;
  font-weight: 700;
  color: var(--anal-iodine);
  text-transform: uppercase;
  letter-spacing: 0.07em;
  margin-bottom: 3px;
  opacity: 0.8;
}
.chart-desc-body {
  font-size: 12px;
  color: var(--anal-text-muted);
  line-height: 1.6;
}
.chart-desc-hint {
  flex-shrink: 0;
  font-size: 10px;
  color: var(--anal-text-muted);
  background: rgba(6, 15, 31, 0.50);
  padding: 4px 12px;
  border-radius: 999px;
  white-space: nowrap;
  align-self: center;
  border: 1px solid var(--anal-border-card);
}

/* ==================================================================
   Responsive
   ================================================================== */
@media (max-width: 1280px) {
  .metric-row { gap: 12px; }
  .metric-card { padding: 16px 18px; }
  .metric-value { font-size: 22px; }
}
@media (max-width: 1024px) {
  .metric-row { grid-template-columns: repeat(2, 1fr); }
  .sub-charts-grid.cols-3 { grid-template-columns: repeat(2, 1fr); }
  .chart-canvas-main { height: 400px; }
}
@media (max-width: 768px) {
  .page-header { flex-direction: column; gap: 8px; }
  .page-header-right { width: 100%; justify-content: flex-start; }
  .metric-row { grid-template-columns: repeat(2, 1fr); }
  .metric-value { font-size: 20px; }
  .metric-card { padding: 14px 16px; gap: 10px; }
  .tab-btn { padding: 7px 12px; font-size: 11px; }
  .chart-canvas-main { height: 340px; }
  .chart-canvas-sub { height: 260px; }
  .sub-charts-grid.cols-3 { grid-template-columns: 1fr; }
  .chart-desc-hint { display: none; }
}
@media (max-width: 480px) {
  .metric-row { grid-template-columns: 1fr; }
  .tab-bar { gap: 1px; }
  .tab-btn { padding: 6px 10px; font-size: 10px; }
}
</style>
