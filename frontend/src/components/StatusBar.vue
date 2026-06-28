<script setup>
import { computed } from 'vue'
import { CircleCheck, WarningFilled, Timer } from '@element-plus/icons-vue'

const props = defineProps({
  healthStatusItems: Array,
  now: String,
})

const items = computed(() =>
  (props.healthStatusItems || []).map(item => {
    const icon = (item.status === 'warning' || item.status === 'offline') ? WarningFilled : CircleCheck
    return {
      ...item,
      icon,
      text: item.label === '数据来源'
        ? (item.status === 'online' ? '实时采集' : '离线数据')
        : (item.status === 'online' ? '运行中' : '异常'),
    }
  })
)
</script>

<template>
  <div class="status-bar glass-card">
    <div v-for="item in items" :key="item.label" class="status-item">
      <span class="status-dot" :class="item.status" />
      <el-icon :size="14" class="status-icon"><component :is="item.icon" /></el-icon>
      <span class="status-label">{{ item.label }}</span>
      <span class="status-text" :class="item.status">{{ item.text }}</span>
    </div>
    <div class="status-divider" />
    <div class="status-item">
      <el-icon :size="14" style="color:#8b5cf6"><Timer /></el-icon>
      <span class="status-label">当前时间</span>
      <span class="status-text">{{ now }}</span>
    </div>
  </div>
</template>

<style scoped>
.status-bar {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 12px 20px;
  margin-bottom: 20px;
  border-radius: 12px;
  background: rgba(15, 25, 50, 0.65);
  backdrop-filter: blur(12px);
  border: 1px solid rgba(78, 167, 255, 0.15);
  flex-wrap: wrap;
}
.status-item { display: flex; align-items: center; gap: 6px; }
.status-dot { width: 7px; height: 7px; border-radius: 50%; }
.status-dot.online { background: #10b981; box-shadow: 0 0 6px rgba(16,185,129,0.4); }
.status-dot.warning { background: #f59e0b; box-shadow: 0 0 6px rgba(245,158,11,0.4); }
.status-dot.offline { background: #ef4444; }
.status-dot.unknown { background: #94a3b8; }
.status-icon { color: #94a3b8; }
.status-label { font-size: 12px; color: #94a3b8; }
.status-text { font-size: 12px; font-weight: 500; }
.status-text.online { color: #34d399; }
.status-text.warning { color: #f59e0b; }
.status-text.offline { color: #ef4444; }
.status-text.unknown { color: #94a3b8; }
.status-divider { width: 1px; height: 20px; background: rgba(148,163,184,0.25); }
</style>
