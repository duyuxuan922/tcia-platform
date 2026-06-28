<script setup>
import { ref, reactive, watch, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import {
  InfoFilled, Connection, Timer, Brush, Setting,
  Check, RefreshRight, Link, CircleCheck, Close,
} from '@element-plus/icons-vue'
import { useTheme } from '../composables/useTheme'
import { useStore } from '../store/index'

const { loadHealth, health, healthLoading } = useStore()

const themeOptions = [
  { label: '科技蓝', value: 'blue' },
  { label: '医疗青', value: 'cyan' },
  { label: '深色模式', value: 'dark' },
]

const { currentTheme, setTheme, saveTheme, resetTheme } = useTheme()

// Load saved settings from localStorage
const savedSettings = JSON.parse(localStorage.getItem('tcia_settings') || '{}')

const form = reactive({
  platformName: savedSettings.platformName || 'TCIA 肺 CT 影像数据采集与可视化分析平台',
  currentVersion: 'v2.0.0',
  dataSource: savedSettings.dataSource || 'TCIA / NBIA API',
  backendUrl: savedSettings.backendUrl || import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000',
  enableApi: savedSettings.enableApi !== undefined ? savedSettings.enableApi : true,
  apiTimeout: savedSettings.apiTimeout || 30,
  cacheStatus: '检测中…',
  lastCollection: '检测中…',
  themeStyle: currentTheme.value,
  chartCount: savedSettings.chartCount || 10,
  showChartTitle: savedSettings.showChartTitle !== undefined ? savedSettings.showChartTitle : true,
})

// Real-time status from health check
const systemStatus = reactive({
  backend: { label: '后端服务', status: 'loading', text: '检测中…' },
  dataFiles: { label: '数据文件', status: 'loading', text: '检测中…' },
  figures: { label: '图表生成', status: 'loading', text: '检测中…' },
  dataSource: { label: '数据来源', status: 'loading', text: '检测中…' },
})

function updateStatusFromHealth() {
  const h = health.value
  if (!h) {
    Object.values(systemStatus).forEach(s => {
      s.status = 'offline'
      s.text = '后端未连接'
    })
    form.cacheStatus = '未知'
    form.lastCollection = '未知'
    return
  }

  const c = h.components || {}
  systemStatus.backend = { label: '后端服务', status: h.status === 'ok' ? 'online' : 'offline', text: h.status === 'ok' ? '运行中' : '异常' }
  systemStatus.dataFiles = {
    label: '数据文件',
    status: c.ct_data?.status === 'ok' ? 'online' : 'warning',
    text: c.ct_data?.file_count ? `CT ${c.ct_data.file_count} 文件 / Mask ${c.mask_data?.file_count || 0} 文件` : '未找到数据文件'
  }
  systemStatus.figures = {
    label: '图表生成',
    status: c.figures?.status === 'ok' ? 'online' : 'warning',
    text: c.figures?.count ? `正常 (${c.figures.count} 张)` : '未生成'
  }
  systemStatus.dataSource = {
    label: '数据来源',
    status: c.data_source?.status === 'ok' ? 'online' : 'warning',
    text: c.data_source?.status === 'fallback' ? '离线模式（预置数据）' : (c.data_source?.detail || '未知')
  }
  form.cacheStatus = c.ct_data?.file_count ? `正常 (${c.ct_data.file_count} 个文件)` : '未知'
  form.lastCollection = h.timestamp ? new Date(h.timestamp).toLocaleString('zh-CN') : '未知'
}

// Sync form.themeStyle on mount
onMounted(async () => {
  form.themeStyle = currentTheme.value
  await loadHealth()
  updateStatusFromHealth()
})

// Watch health changes
watch(health, () => {
  updateStatusFromHealth()
})

// Apply theme immediately when the radio button changes
watch(() => form.themeStyle, (val) => {
  setTheme(val)
})

function saveAllSettings() {
  // Save theme
  saveTheme()

  // Save all settings to localStorage
  const settings = {
    platformName: form.platformName,
    dataSource: form.dataSource,
    backendUrl: form.backendUrl,
    enableApi: form.enableApi,
    apiTimeout: form.apiTimeout,
    chartCount: form.chartCount,
    showChartTitle: form.showChartTitle,
  }
  localStorage.setItem('tcia_settings', JSON.stringify(settings))

  ElMessage.success('所有设置已保存')
}

function resetAllSettings() {
  resetTheme()
  form.themeStyle = 'blue'
  form.chartCount = 10
  form.showChartTitle = true
  form.enableApi = true
  form.apiTimeout = 30
  form.platformName = 'TCIA 肺 CT 影像数据采集与可视化分析平台'
  form.dataSource = 'TCIA / NBIA API'
  form.backendUrl = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'
  localStorage.removeItem('tcia_settings')
  ElMessage.success('已恢复所有默认设置')
}

async function testConnection() {
  ElMessage.info('正在测试后端连接…')
  try {
    await loadHealth()
    if (health.value?.status === 'ok') {
      ElMessage.success(`后端连接正常 (组件: ${Object.keys(health.value?.components || {}).length} 个)`)
    } else {
      ElMessage.warning('后端响应异常，请检查服务状态')
    }
  } catch {
    ElMessage.error('后端连接失败，请确认后端已启动')
  }
}

// Also expose chartCount and showChartTitle globally so AnalyticsPage can read them
window.__tciaSettings = {
  get chartCount() { return form.chartCount },
  get showChartTitle() { return form.showChartTitle },
}
</script>

<template>
  <div class="settings-page">
    <!-- Page Header -->
    <div class="page-header">
      <div class="page-intro">
        <h2>系统设置</h2>
        <p>平台配置、数据采集与可视化参数管理</p>
      </div>
      <div class="page-actions">
        <el-button type="primary" @click="saveAllSettings">
          <el-icon><Check /></el-icon>
          保存设置
        </el-button>
        <el-button @click="resetAllSettings">恢复默认</el-button>
      </div>
    </div>

    <div class="settings-grid">
      <!-- ============================================================== -->
      <!-- 平台信息设置                                                      -->
      <!-- ============================================================== -->
      <div class="glass-card setting-card">
        <div class="sc-header">
          <el-icon class="sc-header-icon" color="#4f46e5"><InfoFilled /></el-icon>
          <span>平台信息设置</span>
        </div>
        <div class="sc-body">
          <div class="sc-row">
            <label class="sc-label">平台名称</label>
            <el-input v-model="form.platformName" size="small" />
          </div>
          <div class="sc-row">
            <label class="sc-label">当前版本</label>
            <el-input v-model="form.currentVersion" size="small" disabled style="width:120px" />
          </div>
          <div class="sc-row">
            <label class="sc-label">数据源类型</label>
            <el-select v-model="form.dataSource" size="small" style="width:200px">
              <el-option label="TCIA / NBIA API" value="TCIA / NBIA API" />
              <el-option label="本地文件导入" value="本地文件导入" />
              <el-option label="自定义 API" value="自定义 API" />
            </el-select>
          </div>
          <div class="sc-row">
            <label class="sc-label">后端服务地址</label>
            <el-input v-model="form.backendUrl" size="small" style="width:320px" />
          </div>
        </div>
      </div>

      <!-- ============================================================== -->
      <!-- 数据采集设置                                                      -->
      <!-- ============================================================== -->
      <div class="glass-card setting-card">
        <div class="sc-header">
          <el-icon class="sc-header-icon" color="#0ea5e9"><Connection /></el-icon>
          <span>数据采集设置</span>
        </div>
        <div class="sc-body">
          <div class="sc-row">
            <label class="sc-label">启用真实 API 采集</label>
            <el-switch v-model="form.enableApi" size="small" />
          </div>
          <div class="sc-row">
            <label class="sc-label">API 超时时间 (秒)</label>
            <el-input-number v-model="form.apiTimeout" :min="5" :max="120" size="small" style="width:120px" />
          </div>
          <div class="sc-row">
            <label class="sc-label">采集缓存状态</label>
            <span class="sc-value">
              <el-tag v-if="health" size="small" :type="health.status === 'ok' ? 'success' : 'warning'" effect="plain">{{ form.cacheStatus }}</el-tag>
              <el-tag v-else size="small" type="info" effect="plain">检测中…</el-tag>
            </span>
          </div>
          <div class="sc-row">
            <label class="sc-label">最近一次采集</label>
            <span class="sc-value">
              <el-icon><Timer /></el-icon>
              {{ form.lastCollection }}
            </span>
          </div>
        </div>
      </div>

      <!-- ============================================================== -->
      <!-- 可视化设置                                                        -->
      <!-- ============================================================== -->
      <div class="glass-card setting-card">
        <div class="sc-header">
          <el-icon class="sc-header-icon" color="#8b5cf6"><Brush /></el-icon>
          <span>可视化设置</span>
        </div>
        <div class="sc-body">
          <div class="sc-row">
            <label class="sc-label">主题风格</label>
            <el-radio-group v-model="form.themeStyle" size="small">
              <el-radio-button
                v-for="opt in themeOptions"
                :key="opt.value"
                :value="opt.value"
              >{{ opt.label }}</el-radio-button>
            </el-radio-group>
          </div>
          <div class="sc-row">
            <label class="sc-label">图表显示数量</label>
            <el-input-number v-model="form.chartCount" :min="5" :max="50" :step="5" size="small" style="width:120px" />
          </div>
          <div class="sc-row">
            <label class="sc-label">显示图表标题</label>
            <el-switch v-model="form.showChartTitle" size="small" />
          </div>
        </div>
      </div>

      <!-- ============================================================== -->
      <!-- 系统状态（实时）                                                   -->
      <!-- ============================================================== -->
      <div class="glass-card setting-card">
        <div class="sc-header">
          <el-icon class="sc-header-icon" color="#10b981"><Setting /></el-icon>
          <span>系统状态（实时）</span>
        </div>
        <div class="sc-body">
          <div
            v-for="item in systemStatus"
            :key="item.label"
            class="sc-status-row"
          >
            <span class="sc-label">{{ item.label }}</span>
            <span class="sc-status-indicator">
              <span
                class="status-dot"
                :class="item.status"
              />
              <span :class="'status-text status-text--' + item.status">{{ item.text }}</span>
            </span>
          </div>
        </div>
        <div class="sc-footer">
          <el-button size="small" :loading="healthLoading" @click="testConnection">
            <el-icon><Link /></el-icon>
            测试连接
          </el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.settings-page {
  max-width: 1000px;
  margin: 0 auto;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 24px;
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

.settings-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 18px;
}

.glass-card {
  background: rgba(255,255,255,0.72);
  backdrop-filter: blur(12px);
  border: 1px solid rgba(255,255,255,0.50);
  border-radius: 14px;
  box-shadow: 0 4px 20px rgba(79,70,229,0.06);
  transition: transform 0.3s, box-shadow 0.3s;
}
.glass-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 35px rgba(79,70,229,0.10);
}

.setting-card {
  padding: 20px;
}

.sc-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 16px;
  padding-bottom: 10px;
  border-bottom: 1px solid rgba(79,70,229,0.06);
}
.sc-header-icon {
  font-size: 18px;
}

.sc-body {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.sc-row {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}
.sc-label {
  font-size: 13px;
  color: var(--text-secondary);
  min-width: 120px;
  flex-shrink: 0;
}
.sc-value {
  font-size: 13px;
  color: var(--text-primary);
  display: flex;
  align-items: center;
  gap: 6px;
}

.sc-status-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 6px 0;
}
.sc-status-row .sc-label {
  min-width: auto;
}

.sc-status-indicator {
  display: flex;
  align-items: center;
  gap: 8px;
}
.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}
.status-dot.online { background: #10b981; }
.status-dot.warning { background: #f59e0b; }
.status-dot.offline { background: #ef4444; }
.status-dot.loading { background: #94a3b8; animation: pulse 1.5s infinite; }
@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}

.status-text { font-size: 13px; }
.status-text--online { color: #10b981; }
.status-text--warning { color: #f59e0b; }
.status-text--offline { color: #ef4444; }
.status-text--loading { color: #94a3b8; }

.sc-footer {
  margin-top: 16px;
  padding-top: 12px;
  border-top: 1px solid rgba(79,70,229,0.06);
}

/* responsive */
@media (max-width: 820px) {
  .settings-grid {
    grid-template-columns: 1fr;
  }
}
</style>
