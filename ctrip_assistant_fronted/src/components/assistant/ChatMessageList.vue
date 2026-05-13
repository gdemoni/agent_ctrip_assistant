<script setup lang="ts">
import { nextTick, ref, watch } from 'vue'
import type { ChatMessage } from '../../types/chat'

const props = defineProps<{
  messages: ChatMessage[]
}>()

const containerRef = ref<HTMLElement | null>(null)

watch(
  () => props.messages.length,
  async () => {
    await nextTick()
    if (containerRef.value) {
      containerRef.value.scrollTop = containerRef.value.scrollHeight
    }
  },
)
</script>

<template>
  <div ref="containerRef" class="assistant-card assistant-messages">
    <div v-if="!props.messages.length" class="assistant-empty">
      <div class="assistant-empty__content">
        <span class="assistant-empty__badge">AI 助手已就绪</span>
        <h3>开始一段新的旅行会话</h3>
        <p>你可以直接提问航班、酒店、租车或旅行推荐需求，系统会保持上下文并在必要时请求确认。</p>
      </div>
    </div>
    <div
      v-for="message in props.messages"
      :key="message.id"
      class="assistant-message"
      :class="message.role === 'user' ? 'is-user' : 'is-assistant'"
    >
      <div class="assistant-message__meta">
        <span class="assistant-message__role">{{ message.role === 'user' ? '我' : 'AI 助手' }}</span>
        <span>{{ new Date(message.createdAt).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) }}</span>
      </div>
      <div class="assistant-message__bubble">{{ message.content }}</div>
    </div>
  </div>
</template>
