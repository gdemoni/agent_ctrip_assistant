<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const demoMode = computed(() => route.query.demo === '1')
const statusTagType = computed(() => (authStore.isLoggedIn ? 'success' : demoMode.value ? 'warning' : 'info'))
const statusText = computed(() => {
  if (authStore.isLoggedIn) return '已登录'
  if (demoMode.value) return '演示模式'
  return '未登录'
})

function handleLogout() {
  authStore.logout()
  router.push({ name: 'login' })
}
</script>

<template>
  <div class="app-shell">
    <header class="app-shell__header">
      <div class="app-shell__brand">
        <div class="app-shell__logo">AI</div>
        <div class="app-shell__brand-copy">
          <span class="app-shell__badge">Travel Workspace</span>
          <h1>AI 旅行助手工作台</h1>
          <p>连续会话、关键操作确认、旅游场景任务执行。</p>
        </div>
      </div>
      <div class="app-shell__actions">
        <el-tag :type="statusTagType" effect="light">{{ statusText }}</el-tag>
        <el-tag type="info" effect="light">{{ authStore.user?.username || (demoMode ? 'demo_user' : '未登录') }}</el-tag>
        <el-button v-if="authStore.isLoggedIn" plain @click="handleLogout">退出登录</el-button>
      </div>
    </header>
    <main class="app-shell__body">
      <router-view />
    </main>
  </div>
</template>
