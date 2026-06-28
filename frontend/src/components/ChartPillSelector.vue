<script setup>
defineProps({
  chartTypes: Array,
  activeType: String,
})
const emit = defineEmits(['select'])
</script>

<template>
  <div class="chart-pill-grid">
    <div
      v-for="ct in chartTypes"
      :key="ct.value"
      class="chart-type-pill"
      :class="{ active: activeType === ct.value }"
      @click="emit('select', ct.value)"
    >
      <span class="ct-icon">{{ ct.icon }}</span>
      <span class="ct-label">{{ ct.label }}</span>
    </div>
  </div>
</template>

<style scoped>
.chart-pill-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 18px;
}
.chart-type-pill {
  display: flex;
  align-items: center;
  gap: 5px;
  padding: 5px 12px;
  border-radius: 999px;
  background: rgba(15, 23, 42, 0.50);
  border: 1px solid rgba(78, 167, 255, 0.08);
  color: #94a3b8;
  font-size: 12px;
  cursor: pointer;
  transition: all 0.2s ease;
  user-select: none;
}
.chart-type-pill:hover {
  background: rgba(15, 98, 254, 0.10);
  border-color: rgba(15, 98, 254, 0.20);
  color: #e2e8f0;
}
.chart-type-pill.active {
  background: rgba(15, 98, 254, 0.15);
  border-color: rgba(15, 98, 254, 0.35);
  color: #818cf8;
  font-weight: 600;
  box-shadow: 0 0 12px rgba(15, 98, 254, 0.10);
}
.ct-icon { font-size: 14px; line-height: 1; }
.ct-label { font-family: var(--font-body); font-size: 12px; }
</style>
