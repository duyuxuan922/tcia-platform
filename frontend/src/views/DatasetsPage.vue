<script setup>
import { onMounted, ref, computed } from 'vue'
import { useStore } from '../store/index'
import {
  Refresh, Link, Search, Filter,
} from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const {
  datasetRows, dataSourceText, running, API_BASE,
  health, healthStatusItems,
  loadDatasets, loadSummary, runPipeline, loadAll, loadHealth,
} = useStore()

const searchQuery = ref('')
const selectedModality = ref('')
const lungOnly = ref(false)

const modalities = computed(() => {
  const set = new Set()
  datasetRows.value.forEach(r => r.modality && set.add(r.modality))
  return Array.from(set).sort()
})

const filteredRows = computed(() => {
  let rows = datasetRows.value

  // keyword search
  const q = searchQuery.value.toLowerCase()
  if (q) {
    rows = rows.filter(r =>
      (r.collection_name || '').toLowerCase().includes(q) ||
      (r.modality || '').toLowerCase().includes(q) ||
      (r.body_part || '').toLowerCase().includes(q)
    )
  }

  // modality filter
  if (selectedModality.value) {
    rows = rows.filter(r => r.modality === selectedModality.value)
  }

  // lung related filter
  if (lungOnly.value) {
    rows = rows.filter(r => r.is_lung_related === true || r.is_lung_related === 'true')
  }

  return rows
})

// Dynamic connection status from health check
const connectionStatus = computed(() => {
  const h = health.value
  if (!h) return { status: 'unknown', text: '检测中…', dot: 'unknown' }

  const ds = h.components?.data_source
  if (ds?.status === 'ok') return { status: 'online', text: 'API 连接正常', dot: 'online' }
  if (ds?.status === 'fallback') return { status: 'warning', text: '离线模式（预置数据）', dot: 'warning' }
  return { status: 'offline', text: '后端未连接', dot: 'offline' }
})

const pipelineStatus = computed(() => {
  const h = health.value
  if (!h) return '加载中…'
  const pipe = h.components?.pipeline
  const fig = h.components?.figures
  if (pipe?.status === 'ok') {
    return `流水线就绪 | ${fig?.count || 0} 张图表`
  }
  return '请运行数据流水线'
})

const currentDateTime = computed(() => {
  return new Date().toLocaleString('zh-CN')
})

onMounted(async () => {
  if (!datasetRows.value.length) await loadAll()
  // Also refresh health check
  loadHealth()
})

function clearFilters() {
  searchQuery.value = ''
  selectedModality.value = ''
  lungOnly.value = false
}

function refreshData() {
  loadDatasets()
  loadHealth()
  ElMessage.success('数据集列表已刷新')
}
</script>

<template>
  <div class="datasets-page">
    <!-- ============================================================== -->
    <!-- Info Grid — Dynamic Source + Operations                        -->
    <!-- ============================================================== -->
    <div class="info-grid">
      <div class="glass-card info-card">
        <div class="ic-header">
          <el-icon><Link /></el-icon>
          <span>数据来源</span>
        </div>
        <div class="ic-body">
          <div class="ic-row">
            <el-tag type="success" effect="dark" size="small">TCIA / NBIA</el-tag>
            <span class="ic-text">{{ dataSourceText || '加载中…' }}</span>
          </div>
          <div class="ic-endpoint">
            API：<code>https://services.cancerimagingarchive.net/services/v3/</code>
          </div>
          <!-- Dynamic connection status -->
          <div class="ic-connect-status" :class="connectionStatus.status">
            <span class="status-indicator" :class="connectionStatus.dot" />
            <span>{{ connectionStatus.text }}</span>
          </div>
        </div>
      </div>

      <div class="glass-card info-card">
        <div class="ic-header">
          <el-icon><Refresh /></el-icon>
          <span>数据操作</span>
        </div>
        <div class="ic-body">
          <div class="ic-actions">
            <el-button type="primary" size="small" :loading="running" @click="runPipeline">
              {{ running ? '运行中…' : '运行数据流水线' }}
            </el-button>
            <el-button size="small" @click="refreshData">
              刷新列表
            </el-button>
          </div>
          <p class="ic-hint">
            数据集总数 <strong>{{ datasetRows.length }}</strong> 个
            ｜{{ pipelineStatus }}
            ｜{{ currentDateTime }}
          </p>
        </div>
      </div>
    </div>

    <!-- ============================================================== -->
    <!-- Filters                                                         -->
    <!-- ============================================================== -->
    <section class="filters-section">
      <div class="glass-card filters-card">
        <div class="filters-row">
          <div class="filter-group">
            <el-icon><Search /></el-icon>
            <el-input
              v-model="searchQuery"
              placeholder="搜索名称/模态/部位…"
              size="small"
              clearable
              class="filter-input"
            />
          </div>
          <div class="filter-group">
            <el-icon><Filter /></el-icon>
            <el-select
              v-model="selectedModality"
              placeholder="模态筛选"
              size="small"
              clearable
              class="filter-select"
            >
              <el-option label="全部模态" value="" />
              <el-option v-for="m in modalities" :key="m" :label="m" :value="m" />
            </el-select>
          </div>
          <div class="filter-group">
            <el-checkbox v-model="lungOnly" size="small">
              仅肺/胸部相关
            </el-checkbox>
          </div>
          <div class="filter-actions">
            <el-button size="small" text @click="clearFilters">清除筛选</el-button>
            <span class="filter-count">{{ filteredRows.length }} / {{ datasetRows.length }}</span>
          </div>
        </div>
      </div>
    </section>

    <!-- ============================================================== -->
    <!-- Clean Data Table                                               -->
    <!-- ============================================================== -->
    <section class="table-section">
      <div class="section-header">
        <h2>清洗后数据集</h2>
        <p>TCIA 公开影像数据集元数据</p>
      </div>

      <div class="glass-card table-card">
        <el-table
          v-if="filteredRows.length"
          :data="filteredRows"
          height="460"
          size="small"
          border
          class="clean-table"
        >
          <el-table-column prop="collection_name" label="Collection 名称" min-width="200" sortable show-overflow-tooltip />
          <el-table-column prop="modality" label="模态" width="80" sortable>
            <template #default="{ row }">
              <el-tag :type="row.modality === 'CT' ? 'primary' : ''" size="small" effect="plain">
                {{ row.modality }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="body_part" label="身体部位" width="110" sortable />
          <el-table-column prop="patient_count" label="病例数" width="90" sortable align="right" />
          <el-table-column prop="series_count" label="序列数" width="80" sortable align="right" />
          <el-table-column prop="image_count" label="图像数" width="90" sortable align="right" />
          <el-table-column prop="is_ct" label="CT?" width="55" align="center">
            <template #default="{ row }">
              <el-tag v-if="row.is_ct === true || row.is_ct === 'true'" type="success" size="small">是</el-tag>
              <span v-else class="table-na">-</span>
            </template>
          </el-table-column>
          <el-table-column prop="is_lung_related" label="肺/胸部?" width="75" align="center">
            <template #default="{ row }">
              <el-tag v-if="row.is_lung_related === true || row.is_lung_related === 'true'" type="warning" size="small">是</el-tag>
              <span v-else class="table-na">-</span>
            </template>
          </el-table-column>
          <el-table-column prop="scale_level" label="规模" width="75" sortable />
        </el-table>

        <el-empty v-else description="暂无数据，请先运行数据流水线或调整筛选条件" />
      </div>
    </section>
  </div>
</template>

<style scoped>
.datasets-page {
  max-width: 1200px;
  margin: 0 auto;
}

/* ---- Info Grid ---- */
.info-grid {
  display: grid;
  grid-template-columns: 1.6fr 1fr;
  gap: 16px;
  margin-bottom: 18px;
}
.glass-card {
  /* inherits from global .glass-card in coursework-theme.css */
}
.info-card {
  padding: 18px 20px;
}
.ic-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
  font-size: 14px;
  color: var(--text-primary);
  margin-bottom: 12px;
  padding-bottom: 10px;
  border-bottom: 1px solid rgba(79,70,229,0.06);
}
.ic-body {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.ic-row {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}
.ic-text {
  font-size: 13px;
  color: var(--text-secondary);
}
.ic-endpoint {
  font-size: 12px;
  color: var(--text-tertiary);
}
.ic-endpoint code {
  background: var(--primary-subtle);
  padding: 1px 6px;
  border-radius: 4px;
  font-family: var(--font-mono);
  font-size: 11px;
}
.ic-connect-status {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
}
.ic-connect-status.online { color: #10b981; }
.ic-connect-status.warning { color: #f59e0b; }
.ic-connect-status.offline { color: #ef4444; }
.ic-connect-status.unknown { color: #94a3b8; }

.status-indicator {
  width: 7px; height: 7px;
  border-radius: 50%;
}
.status-indicator.online { background: #10b981; box-shadow: 0 0 6px rgba(16,185,129,0.4); }
.status-indicator.warning { background: #f59e0b; box-shadow: 0 0 6px rgba(245,158,11,0.4); }
.status-indicator.offline { background: #ef4444; }
.status-indicator.unknown { background: #94a3b8; }

.ic-actions {
  display: flex;
  gap: 8px;
  margin-bottom: 8px;
}
.ic-hint {
  font-size: 12px;
  color: var(--text-tertiary);
  margin: 0;
}

/* ---- Filters ---- */
.filters-section {
  margin-bottom: 16px;
}
.filters-card {
  padding: 12px 16px;
  border-radius: 12px;
}
.filters-row {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}
.filter-group {
  display: flex;
  align-items: center;
  gap: 6px;
}
.filter-group .el-icon {
  color: var(--text-tertiary);
  font-size: 14px;
}
.filter-input {
  width: 220px;
}
.filter-select {
  width: 140px;
}
.filter-actions {
  margin-left: auto;
  display: flex;
  align-items: center;
  gap: 8px;
}
.filter-count {
  font-size: 12px;
  color: var(--text-tertiary);
  white-space: nowrap;
}

/* ---- Table ---- */
.table-section {
  margin-bottom: 24px;
}
.table-card {
  padding: 16px;
}
.section-header {
  margin-bottom: 14px;
}
.section-header h2 {
  font-size: 18px;
  font-weight: 700;
  color: #e2e8f0;
  margin: 0 0 2px;
}
.section-header p {
  font-size: 13px;
  color: #94a3b8;
  margin: 0;
}
.clean-table {
  border-radius: 8px;
}
.clean-table :deep(th.el-table__cell) {
  background: linear-gradient(135deg, var(--primary-subtle), rgba(15, 98, 254, 0.04)) !important;
  color: var(--text-primary) !important;
  font-weight: 600;
  font-size: 12px;
}
.clean-table :deep(.el-table__body tr:hover > td) {
  background: var(--primary-subtle) !important;
}
.table-na {
  color: #cbd5e1;
}

/* ---- Responsive ---- */
@media (max-width: 820px) {
  .info-grid {
    grid-template-columns: 1fr;
  }
  .filter-input {
    width: 160px;
  }
}
</style>
