/**
 * ============================================
 * 文件作用：认证状态管理（Zustand Store）
 * 管理用户登录状态、Token、用户信息
 * ============================================
 */

import { create } from 'zustand'
import { authApi } from '../api/client'

interface User {
  id: string
  email: string
  display_name: string
  role: string
  department?: string
}

interface AuthState {
  user: User | null
  isAuthenticated: boolean
  isLoading: boolean

  login: (email: string, password: string) => Promise<void>
  register: (data: {
    email: string
    password: string
    display_name: string
    department?: string
  }) => Promise<void>
  logout: () => void
  loadUser: () => Promise<void>
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  isAuthenticated: !!localStorage.getItem('access_token'),
  isLoading: false,

  login: async (email: string, password: string) => {
    const response = await authApi.login({ email, password })
    const { access_token, refresh_token } = response.data

    localStorage.setItem('access_token', access_token)
    localStorage.setItem('refresh_token', refresh_token)

    set({ isAuthenticated: true })

    // 获取用户信息
    await useAuthStore.getState().loadUser()
  },

  register: async (data) => {
    await authApi.register(data)
  },

  logout: () => {
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    set({ user: null, isAuthenticated: false })
  },

  loadUser: async () => {
    try {
      set({ isLoading: true })
      const response = await authApi.getMe()
      set({ user: response.data, isLoading: false })
    } catch {
      set({ user: null, isAuthenticated: false, isLoading: false })
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
    }
  },
}))
