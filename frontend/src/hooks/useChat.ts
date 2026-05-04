/**
 * ============================================
 * 文件作用：对话状态管理（Zustand Store）
 * 管理对话会话、消息、流式读取
 * ============================================
 */

import { create } from 'zustand'
import { chatApi } from '../api/client'

export interface Message {
  id?: string
  role: 'user' | 'assistant' | 'system'
  content: string
  created_at?: string
  isStreaming?: boolean
  sources?: Array<{ doc_id: string; title?: string; section_title?: string; page_number?: number }>
}

interface Session {
  id: string
  title?: string
  message_count: number
  created_at: string
  updated_at: string
}

interface ChatState {
  sessions: Session[]
  currentSessionId: string | null
  messages: Message[]
  isStreaming: boolean
  error: string | null

  loadSessions: () => Promise<void>
  createSession: () => Promise<string>
  selectSession: (sessionId: string) => Promise<void>
  sendMessage: (query: string) => Promise<void>
  clearError: () => void
}

export const useChatStore = create<ChatState>((set, get) => ({
  sessions: [],
  currentSessionId: null,
  messages: [],
  isStreaming: false,
  error: null,

  loadSessions: async () => {
    try {
      const response = await chatApi.listSessions()
      set({ sessions: response.data })
    } catch {
      // 静默处理
    }
  },

  createSession: async () => {
    const response = await chatApi.createSession()
    const session = response.data
    set((state) => ({
      sessions: [session, ...state.sessions],
      currentSessionId: session.id,
      messages: [],
    }))
    return session.id
  },

  selectSession: async (sessionId: string) => {
    set({ currentSessionId: sessionId, messages: [], error: null })
    try {
      const response = await chatApi.getHistory(sessionId)
      set({ messages: response.data.messages || [] })
    } catch {
      set({ error: '获取对话历史失败' })
    }
  },

  sendMessage: async (query: string) => {
    const state = get()
    let sessionId = state.currentSessionId

    // 如果当前没有会话，创建一个
    if (!sessionId) {
      sessionId = await get().createSession()
    }

    // 添加用户消息
    const userMessage: Message = {
      role: 'user',
      content: query,
    }

    // 添加空的 AI 消息（流式填充）
    const aiMessage: Message = {
      role: 'assistant',
      content: '',
      isStreaming: true,
    }

    set((state) => ({
      messages: [...state.messages, userMessage, aiMessage],
      isStreaming: true,
      error: null,
    }))

    // 发起流式请求
    chatApi.askStream(
      sessionId,
      query,
      // onToken: 逐 token 追加
      (token) => {
        set((state) => {
          const messages = [...state.messages]
          const lastMsg = messages[messages.length - 1]
          if (lastMsg && lastMsg.role === 'assistant') {
            lastMsg.content += token
          }
          return { messages }
        })
      },
      // onDone: 流式结束
      () => {
        set((state) => {
          const messages = [...state.messages]
          const lastMsg = messages[messages.length - 1]
          if (lastMsg) {
            lastMsg.isStreaming = false
          }
          return { messages, isStreaming: false }
        })
        // 刷新会话列表
        get().loadSessions()
      },
      // onError: 错误处理
      (error) => {
        set((state) => ({
          isStreaming: false,
          error,
          messages: state.messages.map((m) =>
            m.isStreaming ? { ...m, isStreaming: false } : m,
          ),
        }))
      },
    )
  },

  clearError: () => set({ error: null }),
}))
