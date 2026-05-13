<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '../../stores/auth'

const router = useRouter()
const authStore = useAuthStore()
const loading = ref(false)
const form = reactive({
  username: '',
  password: '',
})

async function handleSubmit() {
  loading.value = true
  try {
    await authStore.login(form)
    ElMessage.success('登录成功')
    router.push({ name: 'assistant' })
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '登录失败')
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <el-card class="auth-card" shadow="never">
    <template #header>
      <div class="auth-card__header">
        <span class="auth-card__eyebrow">欢迎回来</span>
        <h2>登录 AI 旅行助手</h2>
        <p>登录后继续使用聊天、确认执行与会话上下文能力。</p>
      </div>
    </template>

    <el-form class="auth-form" label-position="top" @submit.prevent="handleSubmit">
      <el-form-item label="用户名">
        <el-input v-model="form.username" placeholder="请输入用户名" />
      </el-form-item>
      <el-form-item label="密码">
        <el-input v-model="form.password" type="password" show-password placeholder="请输入密码" />
      </el-form-item>
      <el-button type="primary" :loading="loading" class="auth-card__button" @click="handleSubmit">
        进入工作台
      </el-button>
      <div class="auth-card__footer">
        <span>还没有账号？</span>
        <el-button link @click="router.push({ name: 'register' })">立即注册</el-button>
      </div>
    </el-form>
  </el-card>
</template>
