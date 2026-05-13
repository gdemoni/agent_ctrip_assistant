import { defineStore } from 'pinia'
import type { UserInfo } from '../types/auth'
import { login as loginRequest, register as registerRequest } from '../services/auth'
import { readStorage, removeStorage, writeStorage } from '../utils/storage'

const TOKEN_KEY = 'ctrip-assistant-token'
const USER_KEY = 'ctrip-assistant-user'

interface AuthState {
  token: string
  user: UserInfo | null
}

export const useAuthStore = defineStore('auth', {
  state: (): AuthState => ({
    token: readStorage<string>(TOKEN_KEY, ''),
    user: readStorage<UserInfo | null>(USER_KEY, null),
  }),
  getters: {
    isLoggedIn: (state) => Boolean(state.token),
  },
  actions: {
    async login(payload: { username: string; password: string }) {
      const data = await loginRequest(payload)
      this.token = data.token ?? ''
      this.user = data
      writeStorage(TOKEN_KEY, this.token)
      writeStorage(USER_KEY, this.user)
    },
    async register(payload: {
      username: string
      password?: string
      phone?: string | null
      email?: string | null
      real_name?: string | null
      icon?: string | null
      dept_id?: number
      roles?: number[]
    }) {
      return registerRequest(payload)
    },
    logout() {
      this.token = ''
      this.user = null
      removeStorage(TOKEN_KEY)
      removeStorage(USER_KEY)
    },
  },
})
