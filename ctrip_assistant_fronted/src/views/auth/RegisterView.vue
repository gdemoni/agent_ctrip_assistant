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
  phone: '',
  email: '',
  real_name: '',
  dept_id: 1,
  roles: [] as number[],
})

async function handleSubmit() {
  loading.value = true
  try {
    await authStore.register({
      ...form,
      phone: form.phone || null,
      email: form.email || null,
      real_name: form.real_name || null,
    })
    ElMessage.success('注册成功，请登录')
    router.push({ name: 'login' })
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '注册失败')
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <el-card class="auth-card" shadow="never">
    <template #header>
      <div class="auth-card__header">
        <span class="auth-card__eyebrow">创建账号</span>
        <h2>注册旅行工作台</h2>
        <p>完成账号创建后，即可进入 AI 旅行助手工作台。</p>
      </div>
    </template>

    <el-form class="auth-form" label-position="top" @submit.prevent="handleSubmit">
      <div class="auth-form__section">
        <span class="auth-form__section-title">账号信息</span>
        <el-form-item label="用户名">
          <el-input v-model="form.username" placeholder="请输入用户名" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input v-model="form.password" type="password" show-password placeholder="请输入密码" />
        </el-form-item>
      </div>

      <div class="auth-form__section">
        <span class="auth-form__section-title">联系信息</span>
        <el-form-item label="真实姓名">
          <el-input v-model="form.real_name" placeholder="请输入真实姓名" />
        </el-form-item>
        <el-form-item label="手机号">
          <el-input v-model="form.phone" placeholder="请输入手机号" />
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="form.email" placeholder="请输入邮箱" />
        </el-form-item>
      </div>

      <el-button type="primary" :loading="loading" class="auth-card__button" @click="handleSubmit">
        完成注册
      </el-button>
      <div class="auth-card__footer">
        <span>已经有账号？</span>
        <el-button link @click="router.push({ name: 'login' })">去登录</el-button>
      </div>
    </el-form>
  </el-card>
</template>
