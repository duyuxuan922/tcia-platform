<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useStore } from '../store/index'
import {
  Monitor, DataBoard, TrendCharts, Document,
  Search, Setting, Bell, SwitchButton,
} from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()
const { logout: doLogout, getUsername } = useStore()

const pageTitle = computed(() => {
  const map = {
    Dashboard: '平台总览',
    Datasets: '数据集中心',
    Analytics: '可视化分析',
    Reports: '报告中心',
    Research: '科研拓展',
    Settings: '系统设置',
  }
  return map[route.name] || '平台总览'
})

const username = computed(() => getUsername())

function logout() {
  doLogout()
  router.push('/login')
}
</script>

<template>
  <div class="app-layout">
    <!-- ============================================================== -->
    <!-- Sidebar                                                        -->
    <!-- ============================================================== -->
    <aside class="sidebar">
      <div class="sidebar-header">
        <div class="sidebar-logo">
          <span class="logo-icon">🫁</span>
          <span class="logo-text">TCIA 肺 CT 平台</span>
        </div>
      </div>

      <el-menu
        :default-active="route.path"
        router
        class="sidebar-menu"
        background-color="#0b1424"
        text-color="#94a3b8"
        active-text-color="#4ea7ff"
      >
        <el-menu-item index="/dashboard">
          <el-icon><Monitor /></el-icon>
          <span>平台总览</span>
        </el-menu-item>
        <el-menu-item index="/datasets">
          <el-icon><DataBoard /></el-icon>
          <span>数据集中心</span>
        </el-menu-item>
        <el-menu-item index="/analytics">
          <el-icon><TrendCharts /></el-icon>
          <span>可视化分析</span>
        </el-menu-item>
        <el-menu-item index="/reports">
          <el-icon><Document /></el-icon>
          <span>报告中心</span>
        </el-menu-item>
        <el-menu-item index="/research">
          <el-icon><Search /></el-icon>
          <span>科研拓展</span>
        </el-menu-item>
        <el-menu-item index="/settings">
          <el-icon><Setting /></el-icon>
          <span>系统设置</span>
        </el-menu-item>
      </el-menu>

      <div class="sidebar-footer">
        <span class="sidebar-version">v1.0.0</span>
      </div>
    </aside>

    <!-- ============================================================== -->
    <!-- Main Area                                                      -->
    <!-- ============================================================== -->
    <div class="main-area">
      <!-- TopBar -->
      <header class="topbar">
        <div class="topbar-left">
          <h2 class="topbar-title">{{ pageTitle }}</h2>
        </div>
        <div class="topbar-right">
          <div class="user-info">
            <span class="user-name">{{ username }}</span>
          </div>

          <el-tooltip content="退出登录" placement="bottom">
            <el-button text circle class="logout-btn" @click="logout">
              <el-icon><SwitchButton /></el-icon>
            </el-button>
          </el-tooltip>
        </div>
      </header>

      <!-- Content -->
      <main class="content-area">
        <router-view v-slot="{ Component }">
          <transition name="page-fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </main>
    </div>
  </div>
</template>

<style scoped>
.app-layout {
  display: flex;
  height: 100vh;
  width: 100vw;
  overflow: hidden;
}

/* ---- Sidebar ---- */
.sidebar {
  width: 220px;
  flex-shrink: 0;
  background: #0b1424;
  display: flex;
  flex-direction: column;
  border-right: 1px solid rgba(255, 255, 255, 0.06);
  z-index: 10;
}

.sidebar-header {
  padding: 18px 18px 14px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.06);
}

.sidebar-logo {
  display: flex;
  align-items: center;
  gap: 10px;
}

.logo-icon {
  font-size: 24px;
  line-height: 1;
}

.logo-text {
  font-size: 15px;
  font-weight: 700;
  color: #e2e8f0;
  white-space: nowrap;
}

.sidebar-menu {
  flex: 1;
  border-right: none !important;
  overflow-y: auto;
  padding: 6px 0;
}

.sidebar-menu .el-menu-item {
  margin: 2px 8px;
  border-radius: 8px;
  height: 38px;
  line-height: 38px;
  font-size: 13px;
}

.sidebar-menu .el-menu-item:hover {
  background: rgba(255, 255, 255, 0.06) !important;
}

.sidebar-footer {
  padding: 12px 20px;
  border-top: 1px solid rgba(255, 255, 255, 0.06);
  text-align: center;
}

.sidebar-version {
  font-size: 11px;
  color: #475569;
}

/* ---- Main Area ---- */
.main-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  position: relative;
  background: transparent;
}

/* ---- TopBar ---- */
.topbar {
  height: 48px;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  background: rgba(10, 22, 40, 0.75);
  backdrop-filter: blur(14px);
  -webkit-backdrop-filter: blur(14px);
  border-bottom: 1px solid rgba(78, 167, 255, 0.10);
  z-index: 5;
}

.topbar-title {
  font-size: 17px;
  font-weight: 700;
  margin: 0;
  color: #e2e8f0;
  font-family: var(--font-display);
  letter-spacing: -0.01em;
}

.topbar-right {
  display: flex;
  align-items: center;
  gap: 18px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.user-name {
  font-size: 13px;
  color: #cbd5e1;
  font-weight: 500;
}

.logout-btn {
  color: #94a3b8 !important;
  font-size: 18px;
}

.logout-btn:hover {
  color: #ef4444 !important;
  background: rgba(239, 68, 68, 0.08) !important;
}

/* ---- Content ---- */
.content-area {
  flex: 1;
  overflow-y: auto;
  padding: 16px 20px 32px;
  position: relative;
  z-index: 1;
}

/* ---- Page transition ---- */
.page-fade-enter-active,
.page-fade-leave-active {
  transition: opacity 0.25s ease, transform 0.25s ease;
}

.page-fade-enter-from {
  opacity: 0;
  transform: translateY(8px);
}

.page-fade-leave-to {
  opacity: 0;
  transform: translateY(-4px);
}

/* ---- Responsive ---- */
@media (max-width: 768px) {
  .sidebar {
    width: 60px;
  }
  .logo-text,
  .sidebar-version,
  .sidebar-menu .el-menu-item span {
    display: none;
  }
  .sidebar-menu .el-menu-item {
    justify-content: center;
    padding: 0 !important;
  }
  .topbar {
    padding: 0 14px;
  }
  .content-area {
    padding: 12px 14px 24px;
  }
  .user-name {
    display: none;
  }
}
</style>
