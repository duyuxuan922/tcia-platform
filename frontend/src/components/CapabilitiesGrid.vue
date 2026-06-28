<script setup>
defineProps({
  capabilities: Array,
})
</script>

<template>
  <div class="caps-grid">
    <div
      v-for="cap in capabilities"
      :key="cap.title"
      class="glass-card cap-card"
    >
      <div class="cap-icon">
        <el-icon :size="24"><component :is="cap.icon" /></el-icon>
      </div>
      <h3 class="cap-title">{{ cap.title }}</h3>
      <p class="cap-desc">{{ cap.desc }}</p>
    </div>
  </div>
</template>

<style scoped>
.caps-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
  margin-bottom: 28px;
}
.cap-card { padding: 24px 20px; text-align: center; border-radius: 16px; }
.cap-icon {
  width: 48px; height: 48px; border-radius: 12px;
  display: flex; align-items: center; justify-content: center;
  background: linear-gradient(135deg, rgba(15, 98, 254, 0.12), rgba(0, 150, 199, 0.08));
  color: var(--primary); margin: 0 auto 14px;
  box-shadow: 0 2px 8px rgba(15, 98, 254, 0.10);
}
.cap-title {
  font-size: 15px; font-weight: 700; color: var(--text-primary);
  margin: 0 0 8px;
}
.cap-desc {
  font-size: 13px; line-height: 1.6; color: var(--text-secondary); margin: 0;
}

@media (max-width: 820px) { .caps-grid { grid-template-columns: repeat(2, 1fr); } }
@media (max-width: 640px) { .caps-grid { grid-template-columns: 1fr; } }
</style>
