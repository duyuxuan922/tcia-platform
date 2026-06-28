<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import {
  Monitor, Aim, DataAnalysis, PictureFilled,
  Download, Refresh,
} from '@element-plus/icons-vue'
import axios from 'axios'
import { useStore } from '../store/index'

const { API_BASE } = useStore()

const caseList = ref([])
const selectedCase = ref('')
const sliceRatio = ref(50)
const segLoading = ref(false)
const caseLoading = ref(true)
const metricsData = ref(null)
const metricsLoading = ref(false)
const imageLoadCount = ref(0)
const totalImages = 6

const ratioDecimal = computed(() => sliceRatio.value / 100)

const imageUrls = computed(() => {
  const name = selectedCase.value
  const r = ratioDecimal.value
  if (!name) return { slice: '', mask: '', overlay: '', predOverlay: '', predMask: '', errorMap: '' }
  return {
    slice: `${API_BASE}/api/cases/${name}/slice?ratio=${r}`,
    mask: `${API_BASE}/api/cases/${name}/mask?ratio=${r}`,
    overlay: `${API_BASE}/api/cases/${name}/overlay?ratio=${r}`,
    predMask: `${API_BASE}/api/cases/${name}/prediction-mask?ratio=${r}`,
    predOverlay: `${API_BASE}/api/cases/${name}/prediction-overlay?ratio=${r}`,
    errorMap: `${API_BASE}/api/cases/${name}/error-map?ratio=${r}`,
  }
})

onMounted(async () => {
  try {
    const res = await axios.get(`${API_BASE}/api/cases`)
    const cases = res.data.cases || []
    caseList.value = cases.map(c => ({
      id: c.case_name,
      label: c.case_name.replace('.nii.gz', '').replace(/_/g, ' '),
      fileSize: c.file_size_mb,
    }))
    if (caseList.value.length > 0) selectedCase.value = caseList.value[0].id
    caseLoading.value = false
  } catch {
    const fallback = ['coronacases_001.nii.gz', 'coronacases_002.nii.gz', 'coronacases_003.nii.gz', 'coronacases_004.nii.gz']
    caseList.value = fallback.map(id => ({ id, label: id.replace('.nii.gz', '').replace(/_/g, ' ') }))
    selectedCase.value = fallback[0]
    caseLoading.value = false
  }
})

function fetchMetrics() {
  const name = selectedCase.value
  const r = ratioDecimal.value
  if (!name) return
  metricsLoading.value = true
  axios.get(`${API_BASE}/api/cases/${name}/prediction-metrics?ratio=${r}`)
    .then(res => { metricsData.value = res.data; metricsLoading.value = false })
    .catch(() => { metricsData.value = null; metricsLoading.value = false; ElMessage.warning('指标接口暂不可用') })
}

function runSegmentation() {
  if (!selectedCase.value) { ElMessage.warning('请先选择一个病例'); return }
  segLoading.value = true
  imageLoadCount.value = 0
  metricsData.value = null
  ElMessage.info(`正在加载 ${selectedCase.value.replace('.nii.gz', '')} 的 CT 影像…`)
  fetchMetrics()
}

function onImageLoaded() {
  imageLoadCount.value++
  if (imageLoadCount.value >= totalImages) {
    segLoading.value = false
    ElMessage.success('影像加载完成')
  }
}

function downloadImage(url, filename, e) {
  e?.stopPropagation()
  if (!url) { ElMessage.warning('请先查看分割结果'); return }
  const a = document.createElement('a')
  a.href = url; a.download = filename; a.click()
  ElMessage.success(`正在下载: ${filename}`)
}

const formatCaseName = (name) => name ? name.replace('.nii.gz', '').replace(/_/g, ' ') : '未选择'
</script>

<template>
  <section class="seg-section">
    <div class="seg-header">
      <h2>
        <el-icon :size="22" style="color:#0f62fe; vertical-align:middle; margin-right:8px"><Aim /></el-icon>
        肺 CT 影像分割可视化
      </h2>
      <p>展示基于真实 NIfTI CT 数据的原始切片、肺区 Mask、预测结果与叠加分析。</p>
    </div>

    <div class="seg-controls glass-card">
      <div class="ctrl-group">
        <label class="ctrl-label">选择病例</label>
        <el-select v-model="selectedCase" size="small" style="width:260px" :loading="caseLoading">
          <el-option v-for="c in caseList" :key="c.id" :label="c.label" :value="c.id" />
        </el-select>
      </div>
      <div class="ctrl-group">
        <label class="ctrl-label">切片比例: {{ sliceRatio }}%</label>
        <el-slider v-model="sliceRatio" :min="1" :max="100" size="small" style="width:180px" class="slice-slider" />
      </div>
      <el-button type="primary" :loading="segLoading" @click="runSegmentation" class="seg-run-btn">
        <el-icon v-if="!segLoading"><Refresh /></el-icon>
        {{ segLoading ? '加载中…' : '查看分割结果' }}
      </el-button>
    </div>

    <div class="seg-grid">
      <!-- CT Slice -->
      <div class="glass-card seg-card">
        <div class="seg-card-header">
          <span>原始 CT 切片</span>
          <el-tooltip content="下载图片" placement="top">
            <el-button text circle size="small" class="seg-dl-btn" @click="downloadImage(imageUrls.slice, 'ct_slice.png', $event)">
              <el-icon><Download /></el-icon>
            </el-button>
          </el-tooltip>
        </div>
        <div class="seg-card-img-wrap">
          <img v-if="imageUrls.slice && !segLoading" :src="imageUrls.slice" alt="CT Slice" class="seg-real-img" @load="onImageLoaded" />
          <div v-else class="seg-img-placeholder">
            <el-icon :size="36" color="#64748b"><Monitor /></el-icon>
            <span>{{ segLoading ? '加载中…' : '点击上方按钮加载' }}</span>
          </div>
        </div>
        <div class="seg-card-footer">真实 CT 切片 · 从 NIfTI 体数据读取</div>
      </div>

      <!-- Lung Mask -->
      <div class="glass-card seg-card">
        <div class="seg-card-header">
          <span>肺部真实 Mask</span>
          <el-tooltip content="下载图片" placement="top">
            <el-button text circle size="small" class="seg-dl-btn" @click="downloadImage(imageUrls.mask, 'lung_mask.png', $event)">
              <el-icon><Download /></el-icon>
            </el-button>
          </el-tooltip>
        </div>
        <div class="seg-card-img-wrap">
          <img v-if="imageUrls.mask && !segLoading" :src="imageUrls.mask" alt="Lung Mask" class="seg-real-img" @load="onImageLoaded" />
          <div v-else class="seg-img-placeholder">
            <el-icon :size="36" color="#64748b"><Aim /></el-icon>
            <span>{{ segLoading ? '加载中…' : '点击上方按钮加载' }}</span>
          </div>
        </div>
        <div class="seg-card-footer">真实 Mask · 专家标注 Ground Truth</div>
      </div>

      <!-- CT + Mask Overlay -->
      <div class="glass-card seg-card">
        <div class="seg-card-header">
          <span>CT + Mask 叠加图</span>
          <el-tooltip content="下载图片" placement="top">
            <el-button text circle size="small" class="seg-dl-btn" @click="downloadImage(imageUrls.overlay, 'ct_mask_overlay.png', $event)">
              <el-icon><Download /></el-icon>
            </el-button>
          </el-tooltip>
        </div>
        <div class="seg-card-img-wrap">
          <img v-if="imageUrls.overlay && !segLoading" :src="imageUrls.overlay" alt="CT + Mask Overlay" class="seg-real-img" @load="onImageLoaded" />
          <div v-else class="seg-img-placeholder">
            <el-icon :size="36" color="#64748b"><PictureFilled /></el-icon>
            <span>{{ segLoading ? '加载中…' : '点击上方按钮加载' }}</span>
          </div>
        </div>
        <div class="seg-card-footer">CT + GT Mask 半透明叠加 · <span style="color:#ff3333">红色=Mask</span></div>
      </div>

      <!-- Prediction Overlay -->
      <div class="glass-card seg-card">
        <div class="seg-card-header">
          <span>预测分割结果</span>
          <el-tooltip content="下载图片" placement="top">
            <el-button text circle size="small" class="seg-dl-btn" @click="downloadImage(imageUrls.predOverlay, 'prediction_overlay.png', $event)">
              <el-icon><Download /></el-icon>
            </el-button>
          </el-tooltip>
        </div>
        <div class="seg-card-img-wrap">
          <img v-if="imageUrls.predOverlay && !segLoading" :src="imageUrls.predOverlay" alt="Prediction Overlay" class="seg-real-img" @load="onImageLoaded" />
          <div v-else class="seg-img-placeholder">
            <el-icon :size="36" color="#64748b"><DataAnalysis /></el-icon>
            <span>{{ segLoading ? '加载中…' : '点击上方按钮加载' }}</span>
          </div>
        </div>
        <div class="seg-card-footer">CT + 预测分割（HU阈值基线 · <span style="color:#00cc66">绿色=预测</span>）</div>
      </div>
    </div>

    <!-- Metrics -->
    <div class="metrics-row">
      <div class="glass-card metric-card metric-dice">
        <div class="metric-value">{{ metricsData?.dice ?? '—' }}</div>
        <div class="metric-label">Dice</div>
      </div>
      <div class="glass-card metric-card metric-iou">
        <div class="metric-value">{{ metricsData?.iou ?? '—' }}</div>
        <div class="metric-label">IoU</div>
      </div>
      <div class="glass-card metric-card metric-sens">
        <div class="metric-value">{{ metricsData?.sensitivity ?? '—' }}</div>
        <div class="metric-label">Sensitivity</div>
      </div>
      <div class="glass-card metric-card metric-spec">
        <div class="metric-value">{{ metricsData?.specificity ?? '—' }}</div>
        <div class="metric-label">Specificity</div>
      </div>
      <div class="glass-card metric-card metric-case">
        <div class="metric-value" style="font-size:13px">{{ formatCaseName(selectedCase) }}</div>
        <div class="metric-label">当前病例</div>
      </div>
      <div class="glass-card metric-card metric-slice">
        <div class="metric-value">{{ metricsData?.slice_index ?? sliceRatio + '%' }}</div>
        <div class="metric-label">切片索引</div>
      </div>
    </div>

    <div class="seg-notice">
      <el-alert title="真实 CT 影像数据" type="success" :closable="false" show-icon>
        <template #default>
          当前展示的图像来自 <code>backend/data/ct/*.nii.gz</code> 的 COVID-19 肺部 CT 体数据，
          通过后端 API 实时读取并渲染。
          <span v-if="metricsData">算法: <strong>{{ metricsData.algorithm || 'HU-threshold baseline' }}</strong></span>
        </template>
      </el-alert>
    </div>
  </section>
</template>

<style scoped>
.seg-section { margin-bottom: 28px; }
.seg-header { margin-bottom: 16px; }
.seg-header h2 {
  font-size: 20px; font-weight: 700; color: var(--text-primary); margin: 0 0 4px;
}
.seg-header p { font-size: 14px; color: var(--text-tertiary); margin: 0; }

.seg-controls {
  display: flex; align-items: center; gap: 20px;
  padding: 12px 20px; margin-bottom: 20px; border-radius: 10px; flex-wrap: wrap;
  background: rgba(8, 14, 30, 0.75); backdrop-filter: blur(12px);
  border: 1px solid rgba(78, 167, 255, 0.12);
}
.ctrl-group { display: flex; align-items: center; gap: 8px; }
.ctrl-label {
  font-size: 11px; font-weight: 500; color: #94a3b8;
  white-space: nowrap; letter-spacing: 0.03em; text-transform: uppercase;
}
.seg-run-btn { margin-left: auto; }

.seg-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-bottom: 20px; }
.seg-card { overflow: hidden; border-radius: 12px; }
.seg-card-header {
  display: flex; align-items: center; justify-content: space-between;
  padding: 10px 14px; font-size: 12px; font-weight: 600;
  color: var(--text-primary); border-bottom: 1px solid rgba(79,70,229,0.06);
}
.seg-dl-btn { color: var(--text-tertiary) !important; font-size: 13px; }
.seg-dl-btn:hover { color: var(--primary) !important; background: var(--primary-subtle) !important; }
.seg-card-img-wrap {
  width: 100%; aspect-ratio: 400 / 360;
  background: #080e1e; position: relative; overflow: hidden;
  box-shadow: inset 0 0 30px rgba(0,0,0,0.30);
}
.seg-real-img {
  width: 100%; height: 100%; object-fit: contain; display: block;
  cursor: pointer; transition: transform 0.3s;
}
.seg-real-img:hover { transform: scale(1.03); }
.seg-img-placeholder {
  width: 100%; height: 100%;
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  gap: 10px; color: var(--text-tertiary); font-size: 12px; background: rgba(10,22,40,0.6);
}
.seg-card-footer {
  padding: 8px 14px; font-size: 10px; font-family: var(--font-mono);
  color: #64748b; border-top: 1px solid rgba(78,167,255,0.08);
}

.metrics-row {
  display: grid; grid-template-columns: repeat(6, 1fr); gap: 12px; margin-bottom: 16px;
}
.metric-card { padding: 14px 10px; text-align: center; border-radius: 12px; }
.metric-value { font-size: 22px; font-weight: 800; margin-bottom: 4px; }
.metric-label { font-size: 11px; color: var(--text-tertiary); }
.metric-dice .metric-value { color: var(--primary); }
.metric-iou .metric-value { color: #0ea5e9; }
.metric-sens .metric-value { color: #10b981; }
.metric-spec .metric-value { color: #f59e0b; }
.metric-case .metric-value { color: var(--primary-light); }
.metric-slice .metric-value { color: #ef4444; }

.seg-notice { margin-bottom: 12px; }
.seg-notice :deep(.el-alert) {
  background: rgba(16,185,129,0.06);
  border: 1px solid rgba(16,185,129,0.18); border-radius: 10px;
}
.seg-notice code {
  background: var(--primary-subtle); padding: 1px 6px; border-radius: 4px;
  font-family: var(--font-mono); font-size: 11px; color: var(--primary);
}

@media (max-width: 1024px) {
  .seg-grid { grid-template-columns: repeat(2, 1fr); }
  .metrics-row { grid-template-columns: repeat(3, 1fr); }
}
@media (max-width: 640px) {
  .seg-grid { grid-template-columns: 1fr; }
  .metrics-row { grid-template-columns: repeat(2, 1fr); }
  .seg-controls { flex-direction: column; align-items: stretch; }
  .seg-run-btn { margin-left: 0; }
}
</style>
