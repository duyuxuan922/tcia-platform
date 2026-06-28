<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { User, Lock } from '@element-plus/icons-vue'
import { useStore } from '../store/index'

const router = useRouter()
const { login } = useStore()

const username = ref('admin')
const password = ref('123456')
const logging = ref(false)

async function handleLogin() {
  if (!username.value || !password.value) {
    ElMessage.warning('请输入用户名和密码')
    return
  }
  logging.value = true
  try {
    await login(username.value, password.value)
    ElMessage.success('登录成功')
    router.push('/dashboard')
  } catch (error) {
    const msg = error.response?.data?.detail || '登录失败，请检查用户名和密码'
    ElMessage.error(msg)
  } finally {
    logging.value = false
  }
}
</script>

<template>
  <div class="login-page">
    <!-- Floating spots (reuse global .floating-spots via CSS) -->
    <div class="login-spots" aria-hidden="true">
      <div class="ls ls-1" />
      <div class="ls ls-2" />
      <div class="ls ls-3" />
    </div>

    <div class="login-container">
      <!-- Left: Brand panel -->
      <div class="login-brand">
        <div class="brand-content">
          <span class="brand-icon">🫁</span>
          <h1>TCIA 肺 CT 影像<br/>数据分析平台</h1>
          <p class="brand-desc">
            基于 Python Web 的医学影像数据采集、清洗、<br/>
            统计分析与可视化平台
          </p>
          <div class="brand-tags">
            <span>Python</span><span>FastAPI</span><span>Vue 3</span>
            <span>Pandas</span><span>NumPy</span><span>Matplotlib</span>
          </div>
          <p class="brand-footer">《Python 应用开发》综合实践 · 2026</p>
        </div>
      </div>

      <!-- Right: Login card -->
      <div class="login-card-wrap">
        <div class="login-card">
          <h2 class="login-title">系统登录</h2>
          <p class="login-subtitle">请输入账号密码进入平台</p>

          <el-form @submit.prevent="handleLogin" class="login-form">
            <el-form-item>
              <el-input
                v-model="username"
                placeholder="用户名"
                :prefix-icon="User"
                size="large"
              />
            </el-form-item>
            <el-form-item>
              <el-input
                v-model="password"
                type="password"
                placeholder="密码"
                :prefix-icon="Lock"
                size="large"
                show-password
              />
            </el-form-item>
            <el-form-item>
              <el-button
                type="primary"
                size="large"
                :loading="logging"
                class="login-btn"
                native-type="submit"
              >
                {{ logging ? '登录中…' : '登 录' }}
              </el-button>
            </el-form-item>
          </el-form>

          <p class="login-hint">
            默认账号：admin / 123456
          </p>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.login-page {
  width: 100vw;
  height: 100vh;
  overflow: hidden;
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(-45deg, #0a1628, #0f1f3a, #142d4a, #0a1628);
  background-size: 400% 400%;
  animation: loginBgShift 20s ease infinite;
}

@keyframes loginBgShift {
  0%   { background-position: 0% 50%; }
  50%  { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}

/* Floating spots for login */
.login-spots {
  position: absolute;
  inset: 0;
  pointer-events: none;
  overflow: hidden;
}

.ls {
  position: absolute;
  border-radius: 50%;
  filter: blur(80px);
  opacity: 0.30;
}

.ls-1 {
  width: 600px; height: 600px;
  background: radial-gradient(circle, rgba(15, 98, 254, 0.20), transparent);
  top: -200px; right: -150px;
  animation: lsFloat 25s ease-in-out infinite;
}

.ls-2 {
  width: 500px; height: 500px;
  background: radial-gradient(circle, rgba(0, 180, 216, 0.15), transparent);
  bottom: -180px; left: -100px;
  animation: lsFloat 20s ease-in-out infinite reverse;
}

.ls-3 {
  width: 350px; height: 350px;
  background: radial-gradient(circle, rgba(78, 167, 255, 0.12), transparent);
  top: 40%; left: 30%;
  animation: lsFloat 30s ease-in-out infinite;
}

@keyframes lsFloat {
  0%, 100% { transform: translate(0, 0) scale(1); }
  33%      { transform: translate(30px, -40px) scale(1.08); }
  66%      { transform: translate(-20px, 20px) scale(0.95); }
}

/* ---- Container ---- */
.login-container {
  display: flex;
  width: 900px;
  max-width: 94vw;
  height: 560px;
  max-height: 90vh;
  border-radius: 24px;
  overflow: hidden;
  box-shadow: 0 25px 80px rgba(0, 0, 0, 0.40);
  position: relative;
  z-index: 1;
}

/* ---- Brand panel (left) ---- */
.login-brand {
  flex: 1.1;
  background: var(--hero-gradient);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px;
  position: relative;
  overflow: hidden;
}

.login-brand::after {
  content: '';
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(rgba(255,255,255,0.05) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255,255,255,0.05) 1px, transparent 1px);
  background-size: 40px 40px;
  pointer-events: none;
}

.brand-content {
  position: relative;
  z-index: 1;
  color: #fff;
}

.brand-icon {
  font-size: 48px;
  display: block;
  margin-bottom: 16px;
}

.brand-content h1 {
  font-size: 28px;
  font-weight: 800;
  line-height: 1.3;
  margin: 0 0 16px;
}

.brand-desc {
  font-size: 14px;
  line-height: 1.7;
  opacity: 0.85;
  margin: 0 0 20px;
}

.brand-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 30px;
}

.brand-tags span {
  padding: 4px 12px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.14);
  font-size: 12px;
  backdrop-filter: blur(4px);
}

.brand-footer {
  font-size: 12px;
  opacity: 0.60;
  margin: 0;
}

/* ---- Login card (right) ---- */
.login-card-wrap {
  flex: 0.9;
  background: rgba(13, 24, 48, 0.88);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px;
}

.login-card {
  width: 100%;
  max-width: 340px;
}

.login-title {
  font-size: 24px;
  font-weight: 700;
  color: #e2e8f0;
  margin: 0 0 6px;
}

.login-subtitle {
  font-size: 14px;
  color: #94a3b8;
  margin: 0 0 28px;
}

.login-form .el-form-item {
  margin-bottom: 20px;
}

.login-btn {
  width: 100%;
  height: 44px;
  font-size: 15px;
  font-weight: 600;
  letter-spacing: 0.05em;
}

.login-hint {
  text-align: center;
  font-size: 12px;
  color: #64748b;
  margin: 16px 0 0;
}

/* ---- Responsive ---- */
@media (max-width: 720px) {
  .login-container {
    flex-direction: column;
    height: auto;
    max-height: none;
  }
  .login-brand {
    padding: 32px 24px;
  }
  .brand-content h1 {
    font-size: 22px;
  }
  .login-card-wrap {
    padding: 32px 24px;
  }
}
</style>
