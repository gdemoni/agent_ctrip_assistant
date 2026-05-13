<script setup lang="ts">
import { computed, nextTick, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { useRoute } from 'vue-router'
import ChatSessionList from '../../components/assistant/ChatSessionList.vue'
import ChatMessageList from '../../components/assistant/ChatMessageList.vue'
import ChatInputBox from '../../components/assistant/ChatInputBox.vue'
import ActionConfirmCard from '../../components/assistant/ActionConfirmCard.vue'
import AssistantContextPanel from '../../components/assistant/AssistantContextPanel.vue'
import { useAuthStore } from '../../stores/auth'
import { useChatStore } from '../../stores/chat'

const authStore = useAuthStore()
const chatStore = useChatStore()
const route = useRoute()

const quickQuestions = [
  '帮我查一下我的航班',
  '我想改签到明天下午',
  '帮我订一间苏黎世的酒店',
  '我需要在机场租车',
  '给我推荐卢塞恩附近的游览项目',
]

const demoMode = computed(() => route.query.demo === '1')
const activeSession = computed(() => chatStore.activeSession)
const loading = computed(() => activeSession.value?.status === 'sending')
const contextUser = computed(() => {
  if (authStore.user) return authStore.user
  if (!demoMode.value) return null

  return {
    id: 0,
    username: 'demo_user',
  }
})

onMounted(() => {
  chatStore.ensureSession()

  if (demoMode.value && !activeSession.value?.messages.length) {
    ElMessage.success('已进入演示模式，可直接体验当前助手页面。')
  }
})

function getReadableError(error: any, fallback: string) {
  if (error?.response?.data?.detail) {
    return error.response.data.detail
  }

  if (error?.message?.includes('Network Error')) {
    return '后端接口暂时不可用，请确认 127.0.0.1:8000 服务已启动。'
  }

  return error?.message || fallback
}

async function handleSend(content: string) {
  try {
    await chatStore.sendMessage(content)
  } catch (error: any) {
    ElMessage.error(getReadableError(error, '消息发送失败'))
    chatStore.cancelPending()
  }
}

async function handleConfirm() {
  try {
    await chatStore.confirmAction()
  } catch (error: any) {
    ElMessage.error(getReadableError(error, '确认执行失败'))
    chatStore.cancelPending()
  }
}

async function handleRevise() {
  ElMessage.info('请在下方输入框补充你的修改要求。')
  await nextTick()
}

function handleCancel() {
  chatStore.cancelPending()
  ElMessage.success('已取消当前待确认状态。')
}
</script>

<template>
  <section class="assistant-workbench">
    <div class="assistant-workbench__left">
      <ChatSessionList
        :sessions="chatStore.sessions"
        :active-session-id="chatStore.activeSessionId"
        @create="chatStore.createSession()"
        @select="chatStore.setActiveSession"
      />
    </div>

    <div class="assistant-workbench__center">
      <div v-if="demoMode" class="assistant-card assistant-demo-banner">
        <div>
          <h3>当前为演示入口</h3>
          <p class="assistant-card__subtext">此页面复用现有助手工作台，并尽量联调后端接口。可直接尝试下方快捷问题。</p>
        </div>
        <el-tag type="warning" effect="light">demo=1</el-tag>
      </div>

      <div class="assistant-status-bar">
        <div>
          <span class="assistant-status-bar__label">当前会话</span>
          <strong>{{ activeSession?.title || '新会话' }}</strong>
        </div>
        <el-tag type="primary" effect="light">{{ activeSession?.status || 'idle' }}</el-tag>
      </div>

      <ChatMessageList :messages="activeSession?.messages || []" />

      <ActionConfirmCard
        v-if="activeSession?.status === 'awaitingConfirm' && activeSession.pendingConfirmText"
        :content="activeSession.pendingConfirmText"
        :loading="loading"
        @confirm="handleConfirm"
        @revise="handleRevise"
        @cancel="handleCancel"
      />

      <div class="assistant-card assistant-quick-questions">
        <div class="assistant-card__header">
          <div>
            <h3>快捷问题</h3>
            <p class="assistant-card__subtext">快速体验航班、酒店、租车和游览推荐相关能力。</p>
          </div>
          <el-tag type="success" effect="light">推荐</el-tag>
        </div>
        <div class="assistant-quick-questions__list">
          <el-button
            v-for="question in quickQuestions"
            :key="question"
            round
            :disabled="loading"
            @click="handleSend(question)"
          >
            {{ question }}
          </el-button>
        </div>
      </div>

      <ChatInputBox :loading="loading" @send="handleSend" />
    </div>

    <div class="assistant-workbench__right">
      <AssistantContextPanel
        :user="contextUser"
        :passenger-id="chatStore.passengerId"
        :session="activeSession"
        @update-passenger="chatStore.setPassengerId"
      />
    </div>
  </section>
</template>
