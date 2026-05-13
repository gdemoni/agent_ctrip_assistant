<script setup lang="ts">
import { ref, watch } from 'vue'

const props = defineProps<{
  loading: boolean
}>()

const emit = defineEmits<{
  send: [content: string]
}>()

const input = ref('')

function handleSend() {
  const value = input.value.trim()
  if (!value) return
  emit('send', value)
  input.value = ''
}

watch(
  () => props.loading,
  (loading) => {
    if (!loading) return
  },
)
</script>

<template>
  <div class="assistant-card assistant-input">
    <div class="assistant-input__header">
      <div>
        <h3>发送新消息</h3>
        <p class="assistant-card__subtext">描述你的行程需求，系统会根据上下文继续处理。</p>
      </div>
      <el-tag type="info" effect="light">Ctrl + Enter</el-tag>
    </div>
    <el-input
      v-model="input"
      :disabled="loading"
      type="textarea"
      :rows="4"
      resize="none"
      placeholder="例如：帮我查一下我的航班，或者帮我改签到明天下午。"
      @keydown.ctrl.enter.prevent="handleSend"
    />
    <div class="assistant-input__actions">
      <span>支持连续会话与敏感操作确认</span>
      <el-button type="primary" :loading="loading" :disabled="loading" @click="handleSend">发送消息</el-button>
    </div>
  </div>
</template>
