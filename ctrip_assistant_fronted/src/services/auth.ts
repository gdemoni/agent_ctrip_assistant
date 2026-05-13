import { http } from './http'
import type { LoginPayload, RegisterPayload, UserInfo } from '../types/auth'

export async function login(payload: LoginPayload) {
  const { data } = await http.post<UserInfo>('/api/login/', payload)
  return data
}

export async function register(payload: RegisterPayload) {
  const { data } = await http.post<UserInfo>('/api/register/', payload)
  return data
}
