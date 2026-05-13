<script setup lang="ts">
import type { ChatSession } from '../../types/chat'

const props = defineProps<{
  sessions: ChatSession[]
  activeSessionId: string
}>()

const emit = defineEmits<{
  create: []
  select: [sessionId: string]
}>()

function formatStatus(status: ChatSession['status']) {
  if (status === 'awaitingConfirm') return '待确认'
  if (status === 'sending') return '发送中'
  return '空闲'
}
</script>

<template>
  <div class="assistant-card assistant-sessions">
    <div class="assistant-card__header assistant-card__header--stacked">
      <div>
        <h3>会话列表</h3>
        <p class="assistant-card__subtext">切换当前 thread_id 对应的会话上下文。</p>
      </div>
      <el-button type="primary" plain size="small" @click="emit('create')">新建会话</el-button>
    </div>

    <div class="assistant-sessions__list">
      <button
        v-for="session in props.sessions"
        :key="session.id"
        type="button"
        class="assistant-sessions__item"
        :class="{ 'is-active': session.id === props.activeSessionId }"
        @click="emit('select', session.id)"
      >
        <div class="assistant-sessions__content">
          <strong>{{ session.title }}</strong>
          <span>thread: {{ session.threadId.slice(0, 8) }}</span>
        </div>
        <el-tag size="small" :type="session.status === 'awaitingConfirm' ? 'warning' : session.status === 'sending' ? 'primary' : 'info'">
          {{ formatStatus(session.status) }}
        </el-tag>
      </button>
    </div>
  </div>
</template>
