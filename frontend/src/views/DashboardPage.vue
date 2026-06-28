<script setup>
import { onMounted, computed, ref, watch, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useStore } from '../store/index'
import {
  Upload, EditPen, DataAnalysis, PictureFilled, Document,
  Aim, CircleCheck, Timer, Refresh,
} from '@element-plus/icons-vue'

import { useCountUp } from '../composables/useCountUp'
import DashHero from '../components/DashHero.vue'
import StatusBar from '../components/StatusBar.vue'
import StatsGrid from '../components/StatsGrid.vue'

const router = useRouter()
const {
  summary, summaryCards, databaseStatsText, dataSourceText,
  figureList, loading, running,
  health, healthStatusItems, healthLoading,
  loadAll, runPipeline, API_BASE,
} = useStore()

const now = ref(new Date().toLocaleString('zh-CN'))

/* Count-up animation */
const { startCountUp, formatAnimatedValue } = useCountUp()

watch(summaryCards, (cards) => {
  if (cards.length) startCountUp()
})

let clockTimer = null
onMounted(() => {
  loadAll()
  clockTimer = setInterval(() => { now.value = new Date().toLocaleString('zh-CN') }, 30000)
})
onUnmounted(() => { if (clockTimer) clearInterval(clockTimer) })

const previewFigures = computed(() => {
  const figs = figureList.value || []
  return figs.slice(0, 2).map(f => ({ name: f.name, file: f.url.replace('/api/coursework/figures/', '') }))
})

const flowSteps = [
  { label: '数据采集', sub: 'TCIA API', icon: Upload },
  { label: '数据清洗', sub: 'Pandas', icon: EditPen },
  { label: '统计分析', sub: 'NumPy', icon: DataAnalysis },
  { label: '可视化', sub: 'Matplotlib', icon: PictureFilled },
  { label: '报告生成', sub: '中文报告', icon: Document },
]

/* Color mapping for stat cards */
const statColors = ['#4f46e5', '#0ea5e9', '#8b5cf6', '#f59e0b', '#10b981', '#ef4444']

const coloredStatCards = computed(() =>
  summaryCards.value.map((card, i) => ({
    ...card,
    color: statColors[i % statColors.length],
  }))
)
</script>

<template>
  <div class="dashboard-page">
    <DashHero
      :running="running"
      :database-stats-text="databaseStatsText"
      :data-source-text="dataSourceText"
      @navigate="router.push"
      @run-pipeline="runPipeline"
    />

    <StatusBar :health-status-items="healthStatusItems" :now="now" />

    <StatsGrid :loading="loading" :cards="coloredStatCards">
      <template #value="{ item }">
        {{ formatAnimatedValue(item) }}
      </template>
    </StatsGrid>

    <!-- Bottom: Flow Steps + Chart Preview -->
    <div class="dash-bottom-grid">
      <div class="dash-bottom-left">
        <section class="dash-section">
          <div class="section-header">
            <h2>数据处理流程</h2>
            <p>端到端数据流水线</p>
          </div>
          <div class="glass-card flow-card">
            <div class="flow-steps">
              <div v-for="(step, i) in flowSteps" :key="step.label" class="flow-step">
                <div class="step-circle">
                  <el-icon :size="18"><component :is="step.icon" /></el-icon>
                </div>
                <div class="step-label">{{ step.label }}</div>
                <div class="step-sub">{{ step.sub }}</div>
                <div v-if="i < 4" class="flow-connector" />
              </div>
            </div>
          </div>
        </section>

        <section class="dash-section">
          <div class="section-header">
            <h2>组件状态</h2>
            <p>各模块运行状况（来自 /api/health）</p>
          </div>
          <div class="glass-card tasks-card">
            <div v-if="healthLoading" class="task-loading">加载中…</div>
            <div v-for="item in healthStatusItems" :key="item.key" class="task-item">
              <div class="task-dot" :class="item.status" />
              <span class="task-name">{{ item.label }}</span>
              <span class="task-text">{{ item.text }}</span>
            </div>
            <div v-if="!health && !healthLoading" class="task-empty">后端未连接，请先启动后端服务</div>
          </div>
        </section>
      </div>

      <div class="dash-bottom-right">
        <section class="dash-section">
          <div class="section-header">
            <h2>图表预览</h2>
            <p>最新生成的可视化图表</p>
          </div>
          <div class="preview-grid">
            <div v-for="fig in previewFigures" :key="fig.name" class="glass-card preview-card" @click="router.push('/analytics')">
              <div class="preview-label">{{ fig.name }}</div>
              <img v-if="figureList.length" :src="API_BASE + '/api/coursework/figures/' + fig.file" :alt="fig.name" loading="lazy" />
              <div v-else class="preview-placeholder">
                <el-icon :size="32"><PictureFilled /></el-icon>
                <span>暂无图表</span>
              </div>
            </div>
          </div>
        </section>

        <section class="dash-section">
          <div class="glass-card research-entry" @click="router.push('/research')">
            <div class="re-icon">
              <el-icon :size="28"><Aim /></el-icon>
            </div>
            <div class="re-text">
              <div class="re-title">肺 CT 分割展示</div>
              <div class="re-desc">查看原始 CT 切片、肺区 Mask 与预测结果</div>
            </div>
            <el-icon class="re-arrow"><Refresh style="transform:rotate(180deg)" /></el-icon>
          </div>
        </section>
      </div>
    </div>
  </div>
</template>

<style scoped>
.dashboard-page { max-width: 1200px; margin: 0 auto; }
.dash-section { margin-bottom: 20px; }
.section-header { margin-bottom: 12px; }
.section-header h2 { font-size: 18px; font-weight: 700; color: #e2e8f0; margin: 0 0 2px; }
.section-header p { font-size: 13px; color: #94a3b8; margin: 0; }

.dash-bottom-grid { display: grid; grid-template-columns: 1.3fr 1fr; gap: 20px; align-items: start; }
.dash-bottom-left, .dash-bottom-right { display: flex; flex-direction: column; gap: 4px; }

/* Flow Steps */
.flow-card { padding: 18px 14px; border-radius: 14px; background: var(--surface); backdrop-filter: blur(16px); border: 1px solid var(--glass-border); }
.flow-steps { display: flex; align-items: flex-start; justify-content: space-around; gap: 4px; position: relative; }
.flow-step { display: flex; flex-direction: column; align-items: center; text-align: center; gap: 6px; flex: 1; position: relative; }
.step-circle {
  width: 40px; height: 40px; border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  color: #fff; background: linear-gradient(135deg, var(--primary), var(--primary-light));
  box-shadow: 0 4px 12px rgba(0,0,0,0.15); transition: transform 0.3s, box-shadow 0.3s;
}
.flow-step:hover .step-circle { transform: scale(1.10); box-shadow: 0 6px 20px var(--primary-glow); }
.step-label { font-size: 12px; font-weight: 600; color: var(--text-primary); }
.step-sub { font-size: 10px; color: #94a3b8; }
.flow-connector {
  position: absolute; right: -50%; top: 20px;
  width: calc(100% - 40px); height: 2px;
  background: linear-gradient(90deg, var(--primary), transparent); pointer-events: none;
}

/* Tasks */
.tasks-card { padding: 12px 16px; border-radius: 14px; background: var(--surface); backdrop-filter: blur(16px); border: 1px solid var(--glass-border); }
.task-item { display: flex; align-items: center; gap: 10px; padding: 8px 0; border-bottom: 1px solid rgba(79,70,229,0.04); }
.task-item:last-child { border-bottom: none; }
.task-dot { width: 6px; height: 6px; border-radius: 50%; flex-shrink: 0; }
.task-dot.online { background: #10b981; }
.task-dot.warning { background: #f59e0b; }
.task-dot.offline { background: #ef4444; }
.task-name { flex: 1; font-size: 12px; color: var(--text-secondary); }
.task-text { font-size: 11px; color: var(--text-tertiary); }
.task-loading, .task-empty { padding: 12px; text-align: center; font-size: 12px; color: var(--text-tertiary); }

/* Chart Preview */
.preview-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.preview-card { border-radius: 12px; overflow: hidden; cursor: pointer; transition: transform 0.3s, box-shadow 0.3s; background: var(--surface); backdrop-filter: blur(16px); border: 1px solid var(--glass-border); }
.preview-card:hover { transform: translateY(-3px); box-shadow: var(--glass-shadow-hover); }
.preview-label { padding: 10px 12px; font-size: 12px; font-weight: 600; color: var(--text-primary); border-bottom: 1px solid rgba(79,70,229,0.06); }
.preview-card img { width: 100%; display: block; }
.preview-placeholder { padding: 30px; display: flex; flex-direction: column; align-items: center; gap: 8px; color: #94a3b8; font-size: 12px; }

/* Research Entry */
.research-entry {
  display: flex; align-items: center; gap: 14px; padding: 16px 20px; border-radius: 14px;
  cursor: pointer; background: var(--surface); backdrop-filter: blur(16px);
  border: 1px solid rgba(78, 167, 255, 0.20); transition: transform 0.3s, box-shadow 0.3s;
}
.research-entry:hover { transform: translateY(-2px); box-shadow: 0 8px 30px rgba(0, 10, 30, 0.15); }
.re-icon {
  width: 44px; height: 44px; border-radius: 12px;
  display: flex; align-items: center; justify-content: center;
  background: linear-gradient(135deg, rgba(15, 98, 254, 0.12), rgba(0, 150, 199, 0.12));
  color: #0f62fe; flex-shrink: 0;
}
.re-text { flex: 1; }
.re-title { font-size: 14px; font-weight: 600; color: var(--text-primary); margin-bottom: 2px; }
.re-desc { font-size: 12px; color: var(--text-secondary); }
.re-arrow { color: #94a3b8; font-size: 16px; }

@media (max-width: 820px) { .dash-bottom-grid { grid-template-columns: 1fr; } }
@media (max-width: 640px) { .preview-grid { grid-template-columns: 1fr; } }
</style>
