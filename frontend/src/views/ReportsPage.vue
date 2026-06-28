<script setup>
import { onMounted, computed, ref } from 'vue'
import { useStore } from '../store/index'
import { Document, Download, Timer, Refresh } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const { reportText, API_BASE, loadReport, runPipeline, running, summary, loadFileSizes, fileSizes } = useStore()

const currentTime = ref(new Date().toLocaleString('zh-CN'))

onMounted(() => {
  if (!reportText.value) loadReport()
  // Load real file sizes from backend
  loadFileSizes()
})

// Dynamic file items from backend API
const fileItems = computed(() => {
  const files = fileSizes.value
  if (!files.length) {
    // Fallback while loading
    return [
      { path: 'backend/data/raw/tcia_collections_raw.json', label: '原始采集数据（JSON）', size_display: '加载中…' },
      { path: 'backend/data/processed/tcia_collections_clean.csv', label: '清洗后数据（CSV）', size_display: '加载中…' },
      { path: 'backend/data/reports/analysis_result.json', label: '统计分析结果（JSON）', size_display: '加载中…' },
      { path: 'backend/data/reports/analysis_report.txt', label: '分析报告（TXT）', size_display: '加载中…' },
      { path: 'backend/data/figures/', label: '可视化图表（PNG）', size_display: '加载中…' },
    ]
  }
  return files.map(f => ({
    path: f.path,
    label: f.label,
    size_display: f.size_display,
  }))
})

const reportSummary = computed(() => {
  const s = summary.value?.summary || {}
  return {
    collections: s.total_collections || '-',
    patients: s.total_patients || '-',
    ctRelated: s.ct_collections || '-',
    lungRelated: s.lung_related_collections || '-',
  }
})

function exportPDF() {
  const a = document.createElement('a')
  a.href = `${API_BASE}/api/reports/export`
  a.download = 'TCIA实验报告.pdf'
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  ElMessage.success('正在下载报告')
}

function regenerate() {
  runPipeline().then(() => {
    currentTime.value = new Date().toLocaleString('zh-CN')
    loadFileSizes()
  })
}
</script>

<template>
  <div class="reports-page">
    <!-- Page Header -->
    <div class="page-header">
      <div class="page-intro">
        <h2>分析报告</h2>
        <p>数据采集、清洗、统计分析与可视化全流程中文报告</p>
      </div>
      <div class="page-actions">
        <el-button type="primary" :loading="running" @click="regenerate">
          <el-icon><Refresh /></el-icon>
          {{ running ? '重新生成中…' : '重新生成报告' }}
        </el-button>
      </div>
    </div>

    <!-- Report Summary Cards -->
    <div class="summary-row">
      <div class="glass-card rs-card">
        <div class="rs-value">{{ reportSummary.collections }}</div>
        <div class="rs-label">数据集总数</div>
      </div>
      <div class="glass-card rs-card">
        <div class="rs-value">{{ reportSummary.patients }}</div>
        <div class="rs-label">总病例数</div>
      </div>
      <div class="glass-card rs-card">
        <div class="rs-value">{{ reportSummary.ctRelated }}</div>
        <div class="rs-label">CT 相关</div>
      </div>
      <div class="glass-card rs-card">
        <div class="rs-value">{{ reportSummary.lungRelated }}</div>
        <div class="rs-label">肺/胸部相关</div>
      </div>
      <div class="glass-card rs-card rs-card--time">
        <el-icon><Timer /></el-icon>
        <div class="rs-label">当前时间</div>
        <div class="rs-time">{{ currentTime }}</div>
      </div>
    </div>

    <!-- Main Layout: Report + Sidebar -->
    <div class="report-layout">
      <!-- Report Text -->
      <section class="report-main">
        <div class="glass-card report-card">
          <div class="rc-header">
            <span>数据分析报告</span>
            <span class="rc-meta">{{ currentTime }}</span>
          </div>
          <pre v-if="reportText" class="report-text">{{ reportText }}</pre>
          <el-empty v-else description="暂无报告数据，请先运行数据流水线" />
        </div>
      </section>

      <!-- Sidebar -->
      <aside class="report-sidebar">
        <!-- File List (dynamic sizes) -->
        <div class="glass-card file-card">
          <div class="fc-header">生成文件清单</div>
          <ul class="file-list">
            <li v-for="item in fileItems" :key="item.path">
              <el-icon><Document /></el-icon>
              <div class="file-info">
                <span class="file-label">{{ item.label }}</span>
                <span class="file-path">{{ item.path }}</span>
              </div>
              <span class="file-size">{{ item.size_display }}</span>
            </li>
          </ul>
        </div>

        <!-- Export -->
        <div class="glass-card export-card">
          <div class="fc-header">导出操作</div>
          <p class="export-hint">报告文件位于项目目录中，可直接复制使用。</p>
          <el-button class="export-btn" @click="exportPDF">
            <el-icon><Download /></el-icon>
            导出报告
          </el-button>
          <p class="export-note">导出当前可用报告文件（PDF 或 TXT）</p>
        </div>
      </aside>
    </div>
  </div>
</template>

<style scoped>
.reports-page {
  max-width: 1200px;
  margin: 0 auto;
}
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 18px;
  flex-wrap: wrap;
  gap: 12px;
}
.page-intro h2 {
  font-size: 20px;
  font-weight: 700;
  color: #e2e8f0;
  margin: 0 0 4px;
}
.page-intro p {
  font-size: 14px;
  color: #94a3b8;
  margin: 0;
}

/* Summary Row */
.summary-row {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 12px;
  margin-bottom: 20px;
}
.glass-card {
  background: rgba(255,255,255,0.72);
  backdrop-filter: blur(12px);
  border: 1px solid rgba(255,255,255,0.50);
  border-radius: 14px;
  box-shadow: 0 4px 20px rgba(79,70,229,0.06);
}
.rs-card {
  padding: 16px 12px;
  text-align: center;
  transition: transform 0.3s, box-shadow 0.3s;
}
.rs-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 30px rgba(79,70,229,0.10);
}
.rs-value {
  font-size: 28px;
  font-weight: 800;
  color: var(--primary);
  line-height: 1.2;
  margin-bottom: 4px;
}
.rs-label {
  font-size: 11px;
  color: #64748b;
}
.rs-card--time {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  justify-content: center;
}
.rs-card--time .el-icon {
  font-size: 20px;
  color: var(--primary);
}
.rs-time {
  font-size: 11px;
  color: #94a3b8;
}

/* Report Layout */
.report-layout {
  display: grid;
  grid-template-columns: 1fr 300px;
  gap: 20px;
  align-items: start;
}

/* Report */
.report-card {
  padding: 0;
  overflow: hidden;
}
.rc-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 14px 18px;
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  border-bottom: 1px solid rgba(79,70,229,0.06);
}
.rc-meta {
  font-size: 11px;
  font-weight: 400;
  color: #94a3b8;
}
.report-text {
  white-space: pre-wrap;
  font-size: 13px;
  line-height: 1.8;
  max-height: 620px;
  overflow-y: auto;
  padding: 18px 20px;
  margin: 0;
  color: var(--text-secondary);
  background: transparent;
}

/* Sidebar */
.report-sidebar {
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.file-card,
.export-card {
  padding: 16px 18px;
}
.fc-header {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 1px solid rgba(79,70,229,0.06);
}
.file-list {
  list-style: none;
  margin: 0;
  padding: 0;
}
.file-list li {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  padding: 8px 0;
  border-bottom: 1px solid rgba(79,70,229,0.04);
  line-height: 1.4;
}
.file-list li:last-child { border-bottom: none; }
.file-list li .el-icon {
  color: var(--primary);
  flex-shrink: 0;
  margin-top: 2px;
}
.file-info {
  flex: 1;
  min-width: 0;
}
.file-label {
  display: block;
  font-size: 12px;
  color: var(--text-secondary);
}
.file-path {
  display: block;
  font-size: 10px;
  color: #94a3b8;
  font-family: var(--font-mono);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.file-size {
  font-size: 10px;
  color: #94a3b8;
  white-space: nowrap;
  flex-shrink: 0;
  margin-top: 2px;
}

.export-hint {
  font-size: 12px;
  color: #94a3b8;
  margin: 0 0 12px;
  line-height: 1.5;
}
.export-btn {
  width: 100%;
  margin-bottom: 8px;
}
.export-note {
  font-size: 11px;
  color: #cbd5e1;
  margin: 0;
  text-align: center;
}

/* Responsive */
@media (max-width: 900px) {
  .summary-row {
    grid-template-columns: repeat(3, 1fr);
  }
}
@media (max-width: 820px) {
  .report-layout {
    grid-template-columns: 1fr;
  }
  .summary-row {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
