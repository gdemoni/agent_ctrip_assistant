export interface LoginPayload {
  username: string
  password: string
}

export interface RegisterPayload {
  username: string
  password?: string
  phone?: string | null
  email?: string | null
  real_name?: string | null
  icon?: string | null
  dept_id?: number
  roles?: number[]
}

export interface UserInfo {
  id: number
  username: string
  phone?: string | null
  email?: string | null
  real_name?: string | null
  icon?: string | null
  dept_id?: number
  create_time?: string | null
  token?: string
}
