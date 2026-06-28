<script setup>
defineProps({
  loading: Boolean,
  cards: Array,
})
</script>

<template>
  <section class="dash-section">
    <div class="section-header">
      <h2>核心统计</h2>
      <p>TCIA 公开数据集元数据概览</p>
    </div>

    <div v-if="loading" class="stats-grid">
      <div v-for="n in 6" :key="'sk' + n" class="glass-card stat-card sk-card">
        <div class="stat-body">
          <div class="sk-circle" />
          <div class="sk-line" style="width:55%" />
          <div class="sk-line sk-value" style="width:35%" />
        </div>
      </div>
    </div>

    <div v-else class="stats-grid">
      <div
        v-for="item in cards"
        :key="item.label"
        class="glass-card stat-card"
      >
        <div class="stat-body">
          <div class="stat-icon" :style="{ background: item.color + '18', color: item.color }">
            <el-icon :size="20"><component :is="item.icon" /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-label">{{ item.label }}</div>
            <div class="stat-value count-up-text">
              <slot name="value" :item="item">{{ item.displayValue ?? item.value }}</slot>
            </div>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.dash-section { margin-bottom: 20px; }
.section-header { margin-bottom: 12px; }
.section-header h2 {
  font-size: 18px; font-weight: 700; color: #e2e8f0;
  margin: 0 0 2px;
}
.section-header p { font-size: 13px; color: #94a3b8; margin: 0; }
.stats-grid {
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: 14px;
}
.stat-card {
  text-align: center; cursor: default;
  padding: 18px 8px; border-radius: 14px;
  background: var(--surface); backdrop-filter: blur(16px);
  border: 1px solid var(--glass-border); box-shadow: var(--glass-shadow);
  transition: transform 0.3s, box-shadow 0.3s;
}
.stat-card:hover {
  transform: translateY(-3px); box-shadow: var(--glass-shadow-hover);
}
.stat-body { display: flex; flex-direction: column; align-items: center; gap: 8px; }
.stat-icon {
  width: 38px; height: 38px; border-radius: 10px;
  display: flex; align-items: center; justify-content: center;
}
.stat-label { font-size: 11px; color: var(--text-tertiary); }
.stat-value {
  font-size: 24px; font-weight: 800; color: var(--text-primary); line-height: 1.2;
}
.sk-card { pointer-events: none; }
.sk-circle {
  width: 38px; height: 38px; border-radius: 10px;
  background: linear-gradient(90deg, #e0ecf9 25%, #f0f7ff 50%, #e0ecf9 75%);
  background-size: 200% 100%; animation: skShimmer 1.5s ease infinite;
}
.sk-line {
  height: 12px; border-radius: 4px;
  background: linear-gradient(90deg, #e0ecf9 25%, #f0f7ff 50%, #e0ecf9 75%);
  background-size: 200% 100%; animation: skShimmer 1.5s ease infinite;
}
.sk-line.sk-value { height: 22px; }
@keyframes skShimmer {
  0%   { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}
@media (max-width: 1024px) { .stats-grid { grid-template-columns: repeat(3, 1fr); } }
@media (max-width: 640px) { .stats-grid { grid-template-columns: repeat(2, 1fr); } }
</style>
