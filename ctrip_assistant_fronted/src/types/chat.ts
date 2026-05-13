import type { ChatDomain } from './graph'

export type ChatStatus = 'idle' | 'sending' | 'awaitingConfirm'
export type MessageRole = 'user' | 'assistant'

export interface ChatMessage {
  id: string
  role: MessageRole
  content: string
  createdAt: string
}

export interface ChatSession {
  id: string
  title: string
  threadId: string
  passengerId: string
  status: ChatStatus
  domain: ChatDomain
  pendingConfirmText?: string
  messages: ChatMessage[]
  createdAt: string
  updatedAt: string
}
