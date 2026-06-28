import { reactive, computed, toRefs } from 'vue'
import axios from 'axios'
import { ElMessage } from 'element-plus'
import {
  DataBoard, Monitor, TrendCharts, UserFilled,
  Histogram, DataLine,
} from '@element-plus/icons-vue'

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'

// Create axios instance with auth interceptor
const api = axios.create({ baseURL: API_BASE })

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('auth_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (res) => res,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('auth_token')
      localStorage.removeItem('auth_username')
      // Only redirect if not already on login page
      if (!window.location.hash.includes('/login')) {
        window.location.href = '/login'
      }
    }
    return Promise.reject(error)
  }
)

// ---------------------------------------------------------------------------
// Singleton reactive state — shared across all pages
// ---------------------------------------------------------------------------
const state = reactive({
  summary: null,
  datasetRows: [],
  figureList: [],
  reportText: '',
  loading: false,
  running: false,
  // Real health status
  health: null,
  healthLoading: false,
  // Real file sizes
  fileSizes: [],
  fileSizesLoading: false,
})

const refs = toRefs(state)

// ---------------------------------------------------------------------------
// Derived data (computed)
// ---------------------------------------------------------------------------
const summaryCards = computed(() => {
  const s = state.summary?.summary || {}
  return [
    { label: 'Collection 总数', value: s.total_collections ?? '-', icon: DataBoard },
    { label: 'CT 相关',         value: s.ct_collections ?? '-',     icon: Monitor },
    { label: '肺/胸部相关',     value: s.lung_related_collections ?? '-', icon: TrendCharts },
    { label: '总病例数',        value: s.total_patients ?? '-',     icon: UserFilled },
    { label: '平均病例数',      value: s.mean_patients ?? '-',      icon: Histogram },
    { label: '中位数病例数',    value: s.median_patients ?? '-',    icon: DataLine },
  ]
})

const dataSourceText = computed(() => {
  if (!state.summary) return ''
  return state.summary?.used_fallback
    ? '当前使用 TCIA 预置真实集合元数据（API 不可达时回退）'
    : '通过 TCIA REST API 实时采集'
})

const databaseStatsText = computed(() => {
  const s = state.summary?.summary || {}
  const total = s.total_collections ?? 0
  const ct = s.ct_collections ?? 0
  const lung = s.lung_related_collections ?? 0
  const pts = s.total_patients ?? 0
  return { total, ct, lung, pts }
})

// Real health status as derived display data
const healthStatusItems = computed(() => {
  const h = state.health?.components
  if (!h) return []
  return [
    { label: '后端服务', key: 'backend', status: state.health.status === 'ok' ? 'online' : 'offline', text: state.health.status === 'ok' ? '运行中' : '异常' },
    { label: 'CT 数据', key: 'ct_data', status: h.ct_data?.status || 'offline', text: h.ct_data?.detail || '未知' },
    { label: 'Mask 数据', key: 'mask_data', status: h.mask_data?.status || 'offline', text: h.mask_data?.detail || '未知' },
    { label: '数据流水线', key: 'pipeline', status: h.pipeline?.status || 'offline', text: h.pipeline?.detail || '未知' },
    { label: '图表生成', key: 'figures', status: h.figures?.status || 'offline', text: h.figures?.detail || '未知' },
    { label: '数据来源', key: 'data_source', status: h.data_source?.status === 'ok' ? 'online' : 'warning', text: h.data_source?.detail || '未知' },
  ]
})

// ---------------------------------------------------------------------------
// Auth actions
// ---------------------------------------------------------------------------
async function login(username, password) {
  const res = await api.post('/api/auth/login', { username, password })
  const data = res.data
  localStorage.setItem('auth_token', data.token)
  localStorage.setItem('auth_username', data.username)
  return data
}

function logout() {
  localStorage.removeItem('auth_token')
  localStorage.removeItem('auth_username')
}

function isLoggedIn() {
  return !!localStorage.getItem('auth_token')
}

function getUsername() {
  return localStorage.getItem('auth_username') || 'Admin'
}

// ---------------------------------------------------------------------------
// Health check
// ---------------------------------------------------------------------------
async function loadHealth() {
  state.healthLoading = true
  try {
    const res = await api.get('/api/health')
    state.health = res.data
  } catch (error) {
    console.error('Health check failed:', error)
    state.health = null
  } finally {
    state.healthLoading = false
  }
}

// ---------------------------------------------------------------------------
// File sizes
// ---------------------------------------------------------------------------
async function loadFileSizes() {
  state.fileSizesLoading = true
  try {
    const res = await api.get('/api/reports/file-sizes')
    state.fileSizes = res.data.files || []
  } catch (error) {
    console.error('File sizes load failed:', error)
    state.fileSizes = []
  } finally {
    state.fileSizesLoading = false
  }
}

// ---------------------------------------------------------------------------
// Pipeline actions
// ---------------------------------------------------------------------------
async function loadSummary() {
  state.loading = true
  try {
    const res = await api.get('/api/coursework/summary')
    state.summary = res.data
  } catch (error) {
    console.error(error)
    ElMessage.error('统计结果加载失败，请先启动后端')
  } finally {
    state.loading = false
  }
}

async function loadDatasets() {
  try {
    const res = await api.get('/api/coursework/datasets', {
      params: { limit: 50 }
    })
    state.datasetRows = res.data.rows || []
  } catch (error) {
    console.error(error)
    state.datasetRows = []
  }
}

async function loadFigures() {
  try {
    const res = await api.get('/api/coursework/figures')
    state.figureList = res.data || []
  } catch (error) {
    console.error(error)
    state.figureList = []
  }
}

async function loadReport() {
  try {
    const res = await api.get('/api/coursework/report', {
      responseType: 'text'
    })
    state.reportText = res.data || ''
  } catch (error) {
    console.error(error)
    state.reportText = ''
  }
}

async function loadAll() {
  await Promise.all([loadSummary(), loadDatasets(), loadFigures(), loadReport(), loadHealth()])
}

async function runPipeline() {
  state.running = true
  try {
    const res = await api.post('/api/coursework/run')
    state.summary = res.data
    await Promise.all([loadDatasets(), loadFigures(), loadReport(), loadHealth()])
    ElMessage.success('数据采集、清洗、分析和可视化已重新运行')
  } catch (error) {
    console.error(error)
    ElMessage.error('运行失败，请检查后端控制台')
  } finally {
    state.running = false
  }
}

// ---------------------------------------------------------------------------
// Export
// ---------------------------------------------------------------------------
export function useStore() {
  return {
    ...refs,
    summaryCards,
    dataSourceText,
    databaseStatsText,
    healthStatusItems,
    API_BASE,
    api,
    // Auth
    login,
    logout,
    isLoggedIn,
    getUsername,
    // Data
    loadSummary,
    loadDatasets,
    loadFigures,
    loadReport,
    loadAll,
    loadHealth,
    loadFileSizes,
    runPipeline,
  }
}
