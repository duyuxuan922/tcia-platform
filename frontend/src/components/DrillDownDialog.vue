<script setup>
defineProps({
  visible: Boolean,
  title: String,
  columns: Array,
  data: Array,
})
const emit = defineEmits(['update:visible', 'close'])
</script>

<template>
  <el-dialog
    :model-value="visible"
    :title="title"
    width="65%"
    top="5vh"
    class="drilldown-dialog"
    destroy-on-close
    @update:model-value="emit('update:visible', $event)"
  >
    <el-table
      :data="data"
      size="small"
      border
      stripe
      height="360"
      class="drilldown-table"
    >
      <el-table-column
        v-for="col in columns"
        :key="col.key"
        :prop="col.key"
        :label="col.label"
        min-width="120"
        sortable
      />
    </el-table>
    <template #footer>
      <el-button @click="emit('close')">关闭</el-button>
    </template>
  </el-dialog>
</template>

<style scoped>
.drilldown-dialog :deep(.el-dialog) {
  background: rgba(13, 24, 48, 0.96);
  backdrop-filter: blur(20px);
  border-radius: 16px;
  border: 1px solid rgba(78, 167, 255, 0.15);
}
.drilldown-dialog :deep(.el-dialog__title) {
  color: #e2e8f0;
  font-size: 16px;
}
.drilldown-dialog :deep(.el-dialog__headerbtn .el-dialog__close) {
  color: rgba(255,255,255,0.70);
}
.drilldown-dialog :deep(.el-dialog__body) {
  padding: 10px 20px;
}
.drilldown-table {
  border-radius: 8px;
}
.drilldown-table :deep(th.el-table__cell) {
  background: linear-gradient(135deg, rgba(99,102,241,0.12), rgba(15, 98, 254, 0.04)) !important;
  color: #cbd5e1 !important;
  font-weight: 600;
  font-size: 12px;
}
.drilldown-table :deep(.el-table__body tr:hover > td) {
  background: rgba(99,102,241,0.06) !important;
}
</style>
