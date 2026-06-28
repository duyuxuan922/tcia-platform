<script setup>
import { Refresh } from '@element-plus/icons-vue'

defineProps({
  running: Boolean,
  databaseStatsText: Object,
  dataSourceText: String,
})
const emit = defineEmits(['navigate', 'runPipeline'])
</script>

<template>
  <section class="dash-hero">
    <div class="hero-bg-decor" aria-hidden="true" />
    <div class="hero-ct-scan" aria-hidden="true" />

    <div class="hero-main">
      <div class="hero-text">
        <div class="hero-tag">
          <span class="hero-tag-dot" />
          Python 应用开发 · 综合实践
        </div>
        <h1 class="hero-title">TCIA 肺 CT 影像<br/>数据采集与可视化分析平台</h1>
        <p class="hero-desc">
          基于 TCIA / NBIA 公开医学影像数据源，使用 Python 实现医学影像数据集
          元数据采集、数据清洗、统计分析、图表可视化和 Web 展示。
        </p>
        <div class="hero-techs">
          <span v-for="t in ['Python','FastAPI','Vue 3','Pandas','NumPy','Matplotlib','TCIA API']" :key="t" class="tech-pill">{{ t }}</span>
        </div>
        <div class="hero-actions">
          <el-button type="primary" size="large" class="hero-btn-primary" @click="emit('navigate', '/datasets')">
            进入数据中心
          </el-button>
          <el-button size="large" class="hero-btn-ghost" @click="emit('navigate', '/analytics')">
            查看分析结果
          </el-button>
          <el-button
            text size="large" class="hero-btn-ghost"
            :loading="running" @click="emit('runPipeline')"
          >
            <el-icon style="margin-right:4px"><Refresh /></el-icon>
            {{ running ? '运行中…' : '刷新数据' }}
          </el-button>
        </div>
      </div>

      <div class="hero-highlight">
        <div class="highlight-card">
          <div class="hc-header">平台数据总览</div>
          <div class="hc-body">
            <div class="hc-row">
              <span class="hc-label">数据集总数</span>
              <span class="hc-value">{{ databaseStatsText.total || '-' }}</span>
            </div>
            <div class="hc-row">
              <span class="hc-label">CT 相关</span>
              <span class="hc-value">{{ databaseStatsText.ct || '-' }}</span>
            </div>
            <div class="hc-row">
              <span class="hc-label">肺/胸部相关</span>
              <span class="hc-value">{{ databaseStatsText.lung || '-' }}</span>
            </div>
            <div class="hc-row">
              <span class="hc-label">总病例数</span>
              <span class="hc-value">{{ databaseStatsText.pts?.toLocaleString() || '-' }}</span>
            </div>
          </div>
          <div class="hc-footer" v-if="dataSourceText">
            <span class="hc-source">{{ dataSourceText }}</span>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.dash-hero {
  position: relative;
  padding: 36px 40px;
  border-radius: 20px;
  background: var(--hero-gradient);
  color: #fff;
  box-shadow: 0 18px 50px rgba(0, 10, 30, 0.40);
  overflow: hidden;
  margin-bottom: 18px;
}
.hero-bg-decor {
  position: absolute;
  inset: 0;
  pointer-events: none;
}
.hero-bg-decor::before {
  content: '';
  position: absolute;
  width: 500px; height: 500px;
  background: radial-gradient(circle, rgba(78, 167, 255, 0.10), transparent 70%);
  top: -180px; right: -80px;
  animation: heroOrb 14s ease-in-out infinite alternate;
}
.hero-bg-decor::after {
  content: '';
  position: absolute;
  width: 400px; height: 400px;
  background: radial-gradient(circle, rgba(0, 180, 216, 0.06), transparent 70%);
  bottom: -150px; left: -100px;
  animation: heroOrb 18s ease-in-out infinite alternate-reverse;
}
@keyframes heroOrb {
  from { transform: translate(0,0) scale(1); }
  to   { transform: translate(25px,-20px) scale(1.12); }
}
.hero-ct-scan {
  position: absolute;
  right: 60px;
  top: 50%;
  transform: translateY(-50%);
  width: 160px; height: 160px;
  opacity: 0.12;
  pointer-events: none;
  background: url('../assets/hero.png') no-repeat center/contain;
  filter: brightness(1.4) drop-shadow(0 0 20px rgba(78, 167, 255, 0.3));
  animation: ctPulse 4s ease-in-out infinite;
}
@keyframes ctPulse {
  0%, 100% { opacity: 0.10; }
  50% { opacity: 0.18; }
}
.hero-main {
  display: flex;
  gap: 32px;
  align-items: stretch;
  position: relative;
  z-index: 1;
}
.hero-text { flex: 1.4; min-width: 0; }
.hero-tag {
  display: inline-flex; align-items: center; gap: 8px;
  padding: 5px 14px; border-radius: 999px;
  background: rgba(255,255,255,0.14);
  font-size: 12px; letter-spacing: 0.04em; margin-bottom: 14px;
}
.hero-tag-dot { width: 6px; height: 6px; border-radius: 50%; background: #4ade80; }
.hero-title {
  font-size: 30px; font-weight: 800; line-height: 1.3;
  margin: 0 0 12px; letter-spacing: -0.01em;
}
.hero-desc {
  font-size: 14px; line-height: 1.7; max-width: 560px;
  margin: 0 0 16px; opacity: 0.88;
}
.hero-techs { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 20px; }
.tech-pill {
  padding: 3px 10px; border-radius: 999px;
  background: rgba(255,255,255,0.12); font-size: 11px; backdrop-filter: blur(4px);
}
.hero-actions { display: flex; flex-wrap: wrap; gap: 10px; }
.hero-btn-primary { font-weight: 600; box-shadow: 0 4px 14px rgba(0,0,0,0.15); }
.hero-btn-ghost {
  background: rgba(255,255,255,0.14) !important;
  border: 1px solid rgba(255,255,255,0.25) !important; color: #fff !important;
}
.hero-btn-ghost:hover { background: rgba(255,255,255,0.24) !important; }
.hero-highlight { flex: 0.8; min-width: 220px; display: flex; }
.highlight-card {
  width: 100%;
  background: rgba(255,255,255,0.12); backdrop-filter: blur(12px);
  border: 1px solid rgba(255,255,255,0.20); border-radius: 16px;
  padding: 18px 20px; display: flex; flex-direction: column;
  box-shadow: 0 8px 32px rgba(0,0,0,0.08);
}
.hc-header {
  font-size: 13px; font-weight: 600; opacity: 0.85;
  margin-bottom: 14px; padding-bottom: 10px;
  border-bottom: 1px solid rgba(255,255,255,0.12);
}
.hc-body { flex: 1; display: flex; flex-direction: column; gap: 10px; }
.hc-row { display: flex; justify-content: space-between; align-items: center; }
.hc-label { font-size: 13px; opacity: 0.78; }
.hc-value { font-size: 16px; font-weight: 700; }
.hc-footer { margin-top: 12px; padding-top: 10px; border-top: 1px solid rgba(255,255,255,0.10); }
.hc-source { font-size: 10px; opacity: 0.60; line-height: 1.4; display: block; }

@media (max-width: 820px) {
  .hero-main { flex-direction: column; }
  .hero-highlight { flex: none; }
  .hero-title { font-size: 24px; }
}
</style>
