import { defineStore } from 'pinia'
import { executeGraph } from '../services/graph'
import type { ChatMessage, ChatSession, ChatStatus } from '../types/chat'
import { createId } from '../utils/id'
import { detectDomain, isConfirmText } from '../utils/graphTextParser'
import { readStorage, writeStorage } from '../utils/storage'

const SESSIONS_KEY = 'ctrip-assistant-sessions'
const ACTIVE_SESSION_KEY = 'ctrip-assistant-active-session'
const PASSENGER_KEY = 'ctrip-assistant-passenger-id'

interface ChatState {
  sessions: ChatSession[]
  activeSessionId: string
  passengerId: string
}

function createMessage(role: ChatMessage['role'], content: string): ChatMessage {
  return {
    id: createId(),
    role,
    content,
    createdAt: new Date().toISOString(),
  }
}

function createSession(passengerId: string): ChatSession {
  const now = new Date().toISOString()

  return {
    id: createId(),
    title: '新会话',
    threadId: createId(),
    passengerId,
    status: 'idle',
    domain: 'general',
    messages: [],
    createdAt: now,
    updatedAt: now,
  }
}

export const useChatStore = defineStore('chat', {
  state: (): ChatState => ({
    sessions: readStorage<ChatSession[]>(SESSIONS_KEY, []),
    activeSessionId: readStorage<string>(ACTIVE_SESSION_KEY, ''),
    passengerId: readStorage<string>(PASSENGER_KEY, '3442 587242'),
  }),
  getters: {
    activeSession(state) {
      return state.sessions.find((session) => session.id === state.activeSessionId) ?? null
    },
  },
  actions: {
    persist() {
      writeStorage(SESSIONS_KEY, this.sessions)
      writeStorage(ACTIVE_SESSION_KEY, this.activeSessionId)
      writeStorage(PASSENGER_KEY, this.passengerId)
    },
    ensureSession() {
      if (!this.sessions.length) {
        const session = createSession(this.passengerId)
        this.sessions = [session]
        this.activeSessionId = session.id
        this.persist()
      } else if (!this.activeSessionId) {
        this.activeSessionId = this.sessions[0].id
        this.persist()
      }
    },
    createSession() {
      const session = createSession(this.passengerId)
      this.sessions = [session, ...this.sessions]
      this.activeSessionId = session.id
      this.persist()
    },
    setActiveSession(sessionId: string) {
      this.activeSessionId = sessionId
      this.persist()
    },
    setPassengerId(passengerId: string) {
      this.passengerId = passengerId
      this.sessions = this.sessions.map((session) =>
        session.id === this.activeSessionId
          ? {
              ...session,
              passengerId,
              updatedAt: new Date().toISOString(),
            }
          : session,
      )
      this.persist()
    },
    updateSessionStatus(sessionId: string, status: ChatStatus, pendingConfirmText?: string) {
      this.sessions = this.sessions.map((session) =>
        session.id === sessionId
          ? {
              ...session,
              status,
              pendingConfirmText,
              updatedAt: new Date().toISOString(),
            }
          : session,
      )
      this.persist()
    },
    appendMessage(sessionId: string, message: ChatMessage) {
      this.sessions = this.sessions.map((session) => {
        if (session.id !== sessionId) return session

        const messages = [...session.messages, message]
        const title = session.title === '新会话' && message.role === 'user'
          ? message.content.slice(0, 18) || '新会话'
          : session.title

        return {
          ...session,
          title,
          messages,
          updatedAt: new Date().toISOString(),
        }
      })
      this.persist()
    },
    async sendMessage(content: string) {
      this.ensureSession()
      const session = this.activeSession
      if (!session || session.status === 'sending') return

      const message = content.trim()
      if (!message || !session.passengerId.trim()) {
        throw new Error('请输入有效的消息和 passenger_id')
      }

      this.appendMessage(session.id, createMessage('user', message))
      this.updateSessionStatus(session.id, 'sending')

      const data = await executeGraph({
        user_input: message,
        config: {
          configurable: {
            passenger_id: session.passengerId,
            thread_id: session.threadId,
          },
        },
      })

      this.appendMessage(session.id, createMessage('assistant', data.assistant))
      this.sessions = this.sessions.map((item) =>
        item.id === session.id
          ? {
              ...item,
              domain: detectDomain(`${message}\n${data.assistant}`),
            }
          : item,
      )

      if (isConfirmText(data.assistant)) {
        this.updateSessionStatus(session.id, 'awaitingConfirm', data.assistant)
      } else {
        this.updateSessionStatus(session.id, 'idle')
      }
    },
    async confirmAction() {
      const session = this.activeSession
      if (!session || session.status === 'sending') return

      this.updateSessionStatus(session.id, 'sending')
      const data = await executeGraph({
        user_input: 'y',
        config: {
          configurable: {
            passenger_id: session.passengerId,
            thread_id: session.threadId,
          },
        },
      })

      this.appendMessage(session.id, createMessage('user', 'y'))
      this.appendMessage(session.id, createMessage('assistant', data.assistant))

      if (isConfirmText(data.assistant)) {
        this.updateSessionStatus(session.id, 'awaitingConfirm', data.assistant)
      } else {
        this.updateSessionStatus(session.id, 'idle')
      }
    },
    cancelPending() {
      const session = this.activeSession
      if (!session) return
      this.updateSessionStatus(session.id, 'idle')
    },
  },
})
