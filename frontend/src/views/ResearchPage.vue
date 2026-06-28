<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import {
  Monitor, DocumentCopy, DataAnalysis, PictureFilled, Aim,
} from '@element-plus/icons-vue'

import { useStore } from '../store/index'
import CapabilitiesGrid from '../components/CapabilitiesGrid.vue'
import SegmentationViewer from '../components/SegmentationViewer.vue'

const { API_BASE } = useStore()

const capabilities = [
  { icon: Monitor, title: 'CT 切片可视化', desc: '展示肺部 CT 扫描原始切片，支持滑动浏览不同切片位置，适配医学影像浏览习惯。' },
  { icon: Aim, title: '病灶区域分割（Mask）', desc: '基于预训练模型或手动标注，对 CT 图像中的肺结节、病灶区域进行分割与展示。' },
  { icon: DataAnalysis, title: '影像指标分析', desc: '计算病灶区域面积、Dice、IoU、Sensitivity、Specificity 等量化指标。' },
  { icon: PictureFilled, title: '科研可视化', desc: '提供 CT + Mask 叠加、误差分析图（TP/FP/FN 彩色标识）等高级可视化。' },
  { icon: DocumentCopy, title: '数据集管理', desc: '支持私有数据集上传、标注管理，与 TCIA 公开数据集形成互补。' },
]

const apiConnected = ref(true)
onMounted(async () => {
  try {
    await axios.get(`${API_BASE}/api/health`, { timeout: 3000 })
    apiConnected.value = true
  } catch {
    apiConnected.value = false
  }
})
</script>

<template>
  <div class="research-page">
    <div class="page-intro">
      <h2>科研拓展</h2>
      <p>基于原有肺 CT 科研平台的真实影像分割展示与指标分析</p>
      <div v-if="!apiConnected" class="api-warning">
        <el-alert title="后端未连接" type="warning" :closable="false" show-icon>
          <template #default>
            请在终端启动后端：<code>cd backend && uvicorn app.main:app --reload</code>
          </template>
        </el-alert>
      </div>
    </div>

    <CapabilitiesGrid :capabilities="capabilities" />
    <SegmentationViewer />

    <div class="glass-card api-card">
      <div class="api-header">科研 API 接口（已接入真实数据）</div>
      <p class="api-desc">以下接口均基于 <code>backend/data/ct/</code> 目录下的真实 NIfTI 文件提供服务：</p>
      <div class="api-list">
        <div class="api-item"><code>GET /api/cases</code><span>获取 CT 病例列表</span></div>
        <div class="api-item"><code>GET /api/cases/{id}/slice?ratio=0.5</code><span>获取 CT 切片图像（实时 PNG）</span></div>
        <div class="api-item"><code>GET /api/cases/{id}/mask?ratio=0.5</code><span>获取病灶 Mask 标注</span></div>
        <div class="api-item"><code>GET /api/cases/{id}/overlay?ratio=0.5</code><span>CT + Mask 叠加（红色）</span></div>
        <div class="api-item"><code>GET /api/cases/{id}/prediction-overlay</code><span>预测分割叠加（绿色）</span></div>
        <div class="api-item"><code>GET /api/cases/{id}/prediction-metrics?ratio=0.5</code><span>Dice/IoU/Sensitivity/Specificity</span></div>
        <div class="api-item"><code>GET /api/cases/{id}/error-map?ratio=0.5</code><span>误差分析图（TP绿/FP红/FN蓝）</span></div>
        <div class="api-item"><code>GET /api/health</code><span>各组件实时健康检查</span></div>
        <div class="api-item"><code>POST /api/auth/login</code><span>用户登录认证</span></div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.research-page { max-width: 1200px; margin: 0 auto; }
.page-intro { margin-bottom: 20px; }
.page-intro h2 { font-size: 20px; font-weight: 700; color: #e2e8f0; margin: 0 0 4px; }
.page-intro p { font-size: 14px; color: #94a3b8; margin: 0; }
.api-warning { margin-top: 10px; }
.api-warning code {
  background: var(--primary-subtle); padding: 1px 6px; border-radius: 4px;
  font-family: var(--font-mono); font-size: 11px; color: var(--primary);
}

.api-card { padding: 20px 24px; margin-top: 20px; }
.api-header { font-size: 14px; font-weight: 600; color: var(--text-primary); margin-bottom: 8px; }
.api-desc { font-size: 13px; color: var(--text-tertiary); margin: 0 0 14px; }
.api-desc code {
  background: var(--primary-subtle); padding: 1px 6px; border-radius: 4px;
  font-family: var(--font-mono); font-size: 11px; color: var(--primary);
}
.api-list { display: flex; flex-direction: column; gap: 8px; }
.api-item {
  display: flex; align-items: center; gap: 14px;
  padding: 8px 12px; background: rgba(79,70,229,0.03);
  border-radius: 8px; font-size: 13px;
}
.api-item code {
  font-family: var(--font-mono); font-size: 12px;
  background: var(--primary-subtle); padding: 2px 8px; border-radius: 4px;
  color: var(--primary); white-space: nowrap;
}
.api-item span { color: var(--text-secondary); }
</style>
