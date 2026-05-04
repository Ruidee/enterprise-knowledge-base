/**
 * ============================================
 * 文件作用：API 客户端（Axios 封装）
 * 集中管理所有后端 API 调用
 * 自动处理 JWT Token 注入和刷新
 * ============================================
 */

import axios, {
  AxiosError,
  InternalAxiosRequestConfig,
} from 'axios'

/**
 * 基础 API 客户端
 * baseURL 根据环境变量或相对路径自动切换
 */
const apiClient = axios.create({
  baseURL: '/api/v1',
  timeout: 60000,  // 60 秒超时（流式请求可能较长）
  headers: {
    'Content-Type': 'application/json',
  },
})

/**
 * 请求拦截器
 * 自动在请求头中注入 JWT Token
 */
apiClient.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    const token = localStorage.getItem('access_token')
    if (token && config.headers) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error),
)

/**
 * 响应拦截器
 * 处理 401 错误时自动刷新 Token
 * 若刷新失败则跳转到登录页
 */
apiClient.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const originalRequest = error.config as InternalAxiosRequestConfig & {
      _retry?: boolean
    }

    // 如果是 401 且没有重试过，尝试刷新 Token
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true

      try {
        const refreshToken = localStorage.getItem('refresh_token')
        if (!refreshToken) {
          throw new Error('No refresh token')
        }

        const response = await axios.post('/api/v1/auth/refresh', {
          refresh_token: refreshToken,
        })

        const { access_token, refresh_token: newRefreshToken } = response.data
        localStorage.setItem('access_token', access_token)
        localStorage.setItem('refresh_token', newRefreshToken)

        // 重试原始请求
        if (originalRequest.headers) {
          originalRequest.headers.Authorization = `Bearer ${access_token}`
        }
        return apiClient(originalRequest)
      } catch {
        // 刷新失败，清除 Token，跳转到登录页
        localStorage.removeItem('access_token')
        localStorage.removeItem('refresh_token')
        window.location.href = '/login'
      }
    }

    return Promise.reject(error)
  },
)

// ==================== API 方法 ====================

/**
 * 用户认证 API
 */
export const authApi = {
  register: (data: { email: string; password: string; display_name: string; department?: string }) =>
    apiClient.post('/auth/register', data),

  login: (data: { email: string; password: string }) =>
    apiClient.post('/auth/login', data),

  refresh: (refresh_token: string) =>
    apiClient.post('/auth/refresh', { refresh_token }),

  logout: () => apiClient.post('/auth/logout'),

  getMe: () => apiClient.get('/auth/me'),
}

/**
 * 文档管理 API
 */
export const documentApi = {
  upload: (file: File, department?: string) => {
    const formData = new FormData()
    formData.append('file', file)
    if (department) formData.append('department', department)
    return apiClient.post('/documents/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 120000, // 上传超时 120 秒
    })
  },

  list: (page = 1, pageSize = 20, status?: string) =>
    apiClient.get('/documents/', { params: { page, page_size: pageSize, status } }),

  get: (id: string) => apiClient.get(`/documents/${id}`),

  delete: (id: string) => apiClient.delete(`/documents/${id}`),
}

/**
 * 对话 API
 */
export const chatApi = {
  createSession: (title?: string) =>
    apiClient.post('/chat/sessions', { title }),

  listSessions: () =>
    apiClient.get('/chat/sessions'),

  /**
   * 流式提问（SSE）
   * 使用 fetch 而非 axios 以支持流式读取
   */
  askStream: (sessionId: string, query: string, onToken: (token: string) => void, onDone: () => void, onError: (error: string) => void) => {
    const token = localStorage.getItem('access_token')
    const controller = new AbortController()

    fetch('/api/v1/chat/ask', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({ session_id: sessionId, query }),
      signal: controller.signal,
    })
      .then(async (response) => {
        if (!response.ok) {
          const text = await response.text()
          onError(`请求失败: ${response.status} ${text}`)
          return
        }

        const reader = response.body?.getReader()
        if (!reader) {
          onError('无法读取响应流')
          return
        }

        const decoder = new TextDecoder()
        let buffer = ''

        while (true) {
          const { done, value } = await reader.read()
          if (done) break

          buffer += decoder.decode(value, { stream: true })
          const lines = buffer.split('\n')

          // 处理完整的 SSE 行
          for (let i = 0; i < lines.length - 1; i++) {
            const line = lines[i].trim()
            if (line.startsWith('data: ')) {
              try {
                const data = JSON.parse(line.slice(6))
                if (data.error) {
                  onError(data.error)
                  onDone()
                  return
                }
                if (data.done) {
                  onDone()
                  return
                }
                if (data.token) {
                  onToken(data.token)
                }
              } catch {
                // 跳过解析失败的行
              }
            }
          }
          buffer = lines[lines.length - 1]
        }

        onDone()
      })
      .catch((error) => {
        if (error.name !== 'AbortError') {
          onError(String(error))
        }
      })

    return controller
  },

  getHistory: (sessionId: string) =>
    apiClient.get('/chat/history', { params: { session_id: sessionId } }),
}

/**
 * 搜索 API
 */
export const searchApi = {
  search: (query: string, topK = 10) =>
    apiClient.post('/search/', { query, top_k: topK }),
}

export default apiClient
