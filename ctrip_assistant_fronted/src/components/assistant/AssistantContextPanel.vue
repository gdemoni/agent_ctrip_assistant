<script setup lang="ts">
import type { UserInfo } from '../../types/auth'
import type { ChatSession } from '../../types/chat'

const props = defineProps<{
  user: UserInfo | null
  passengerId: string
  session: ChatSession | null
}>()

const emit = defineEmits<{
  updatePassenger: [value: string]
}>()
</script>

<template>
  <div class="assistant-card assistant-context">
    <div class="assistant-card__header">
      <div>
        <h3>当前上下文</h3>
        <p class="assistant-card__subtext">查看当前用户、会话状态与 passenger_id。</p>
      </div>
      <el-tag effect="light">{{ props.session?.domain || 'general' }}</el-tag>
    </div>

    <div class="assistant-context__section">
      <span class="assistant-context__section-title">会话状态</span>
      <el-descriptions :column="1" border size="small">
        <el-descriptions-item label="当前用户">{{ props.user?.username || '-' }}</el-descriptions-item>
        <el-descriptions-item label="会话状态">{{ props.session?.status || '-' }}</el-descriptions-item>
        <el-descriptions-item label="thread_id">{{ props.session?.threadId || '-' }}</el-descriptions-item>
      </el-descriptions>
    </div>

    <div class="assistant-context__section assistant-context__field">
      <span class="assistant-context__section-title">旅客上下文</span>
      <el-input
        :model-value="props.passengerId"
        placeholder="请输入 passenger_id"
        @update:model-value="emit('updatePassenger', $event)"
      />
      <p class="assistant-context__hint">新的会话会默认继承当前 passenger_id。</p>
    </div>
  </div>
</template>
