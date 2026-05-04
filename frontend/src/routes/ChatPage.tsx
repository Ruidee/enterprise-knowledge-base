/**
 * ============================================
 * 页面：ChatPage（对话页）
 * 路由：/
 * 功能：核心对话页面，用户在此提问、获取 AI 回答
 * 包含：消息列表（用户消息 + AI 回答 + 来源引用）+ 底部输入框
 * 使用 Ant Design 组件，配合 useChatStore 管理对话状态
 * ============================================
 */
import { useEffect, useRef, useState, KeyboardEvent, useCallback } from 'react'
import { Input, Button, Typography, Spin, Tag, Empty, Tooltip } from 'antd'
import { SendOutlined, CopyOutlined, LikeOutlined, DislikeOutlined, FileTextOutlined } from '@ant-design/icons'
import { useChatStore, Message } from '../hooks/useChat'

const { Text } = Typography

/**
 * ChatPage 组件 — 对话交互页面
 * 支持流式输出、来源标注、消息复制、点赞/点踩反馈
 */
export default function ChatPage() {
  const {
    messages,
    isStreaming,
    error,
    currentSessionId,
    sendMessage,
    clearError,
    loadSessions,
  } = useChatStore()

  // 输入框内容
  const [inputValue, setInputValue] = useState('')
  // 消息列表容器的 ref，用于自动滚动到底部
  const messagesEndRef = useRef<HTMLDivElement>(null)
  // 输入框 ref
  const inputRef = useRef<any>(null)

  /**
   * 新消息到达时自动滚动到最底部
   */
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  /**
   * 加载会话列表（确保侧边栏有数据）
   */
  useEffect(() => {
    loadSessions()
  }, [loadSessions])

  /**
   * 自动聚焦输入框
   */
  useEffect(() => {
    inputRef.current?.focus()
  }, [currentSessionId])

  /**
   * 发送消息
   */
  const handleSend = useCallback(async () => {
    const query = inputValue.trim()
    if (!query || isStreaming) return

    setInputValue('')
    await sendMessage(query)
  }, [inputValue, isStreaming, sendMessage])

  /**
   * 按 Enter 键发送（Shift+Enter 换行）
   */
  const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  /**
   * 复制消息内容到剪贴板
   */
  const handleCopy = (content: string) => {
    navigator.clipboard.writeText(content).then(() => {
      // 复制成功提示（可考虑使用 message.success）
    })
  }

  /**
   * 渲染消息列表
   * 用户消息显示在右侧，AI 消息显示在左侧
   */
  const renderMessages = () => {
    if (messages.length === 0) {
      return (
        <div
          style={{
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            height: '100%',
            padding: 40,
          }}
        >
          <Empty
            image={Empty.PRESENTED_IMAGE_SIMPLE}
            description={
              <div style={{ textAlign: 'center' }}>
                <Text strong style={{ fontSize: 18, color: '#1a1a1a' }}>
                  欢迎使用知问
                </Text>
                <br />
                <Text type="secondary" style={{ marginTop: 8, display: 'block' }}>
                  您可以问我关于公司制度、流程、技术文档等方面的问题
                </Text>
              </div>
            }
          />
        </div>
      )
    }

    return messages.map((msg, index) => (
      <div key={msg.id || index} style={{ marginBottom: 24 }}>
        {/* ===== 用户消息（靠右显示） ===== */}
        {msg.role === 'user' && (
          <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
            <div style={{ maxWidth: '70%' }}>
              <div
                style={{
                  background: '#1677ff',
                  color: '#fff',
                  padding: '12px 16px',
                  borderRadius: '12px 12px 4px 12px',
                  fontSize: 14,
                  lineHeight: 1.6,
                  whiteSpace: 'pre-wrap',
                  wordBreak: 'break-word',
                }}
              >
                {msg.content}
              </div>
              {msg.created_at && (
                <div style={{ fontSize: 12, color: '#999', marginTop: 4, textAlign: 'right' }}>
                  {new Date(msg.created_at).toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })}
                </div>
              )}
            </div>
          </div>
        )}

        {/* ===== AI 消息（靠左显示） ===== */}
        {msg.role === 'assistant' && (
          <div style={{ display: 'flex' }}>
            <div style={{ maxWidth: '70%' }}>
              <div
                style={{
                  background: '#f5f5f5',
                  padding: '12px 16px',
                  borderRadius: '12px 12px 12px 4px',
                  fontSize: 14,
                  lineHeight: 1.8,
                  whiteSpace: 'pre-wrap',
                  wordBreak: 'break-word',
                }}
              >
                {/* 流式输出中显示打字动画 */}
                {msg.isStreaming && !msg.content ? (
                  <Text type="secondary">
                    <Spin size="small" style={{ marginRight: 8 }} />
                    正在思考...
                  </Text>
                ) : (
                  <div className="message-content">{msg.content}</div>
                )}
              </div>

              {/* ===== 来源引用区块 ===== */}
              {(msg as any).sources && (msg as any).sources.length > 0 && !msg.isStreaming && (
                <div
                  style={{
                    marginTop: 8,
                    background: '#fafafa',
                    border: '1px solid #e8e8e8',
                    borderRadius: 6,
                    padding: '8px 12px',
                  }}
                >
                  <div style={{ fontSize: 12, color: '#999', marginBottom: 4 }}>
                    <FileTextOutlined style={{ marginRight: 4 }} />
                    来源
                  </div>
                  {(msg as any).sources.map((source: any, i: number) => (
                    <div
                      key={i}
                      style={{
                        fontSize: 13,
                        color: '#1677ff',
                        cursor: 'pointer',
                        marginBottom: 2,
                      }}
                      onClick={() => {
                        // 点击来源跳转到文档详情页
                        if (source.doc_id) {
                          window.open(`/knowledge/${source.doc_id}`, '_blank')
                        }
                      }}
                    >
                      {source.title || '来源文档'} — {source.section_title || `第 ${source.page_number || '?'} 页`}
                    </div>
                  ))}
                </div>
              )}

              {/* ===== 消息操作：时间、复制、点赞/点踩 ===== */}
              {!msg.isStreaming && (
                <div
                  style={{
                    fontSize: 12,
                    color: '#999',
                    marginTop: 4,
                    display: 'flex',
                    alignItems: 'center',
                    gap: 12,
                  }}
                >
                  {msg.created_at && (
                    <span>
                      {new Date(msg.created_at).toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })}
                    </span>
                  )}
                  <Tooltip title="复制">
                    <CopyOutlined
                      style={{ cursor: 'pointer' }}
                      onClick={() => handleCopy(msg.content)}
                    />
                  </Tooltip>
                  <Tooltip title="有用">
                    <LikeOutlined style={{ cursor: 'pointer' }} />
                  </Tooltip>
                  <Tooltip title="无用">
                    <DislikeOutlined style={{ cursor: 'pointer' }} />
                  </Tooltip>
                </div>
              )}
            </div>
          </div>
        )}

        {/* ===== 系统消息 ===== */}
        {msg.role === 'system' && (
          <div style={{ display: 'flex', justifyContent: 'center' }}>
            <Tag color="default" style={{ fontSize: 12 }}>
              {msg.content}
            </Tag>
          </div>
        )}
      </div>
    ))
  }

  return (
    <div
      style={{
        display: 'flex',
        flexDirection: 'column',
        height: 'calc(100vh - 56px)', // 减去顶部导航栏高度
      }}
    >
      {/* ===== 错误提示 ===== */}
      {error && (
        <div
          style={{
            padding: '8px 16px',
            background: '#fff2f0',
            borderBottom: '1px solid #ffccc7',
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
          }}
        >
          <Text type="danger" style={{ fontSize: 13 }}>{error}</Text>
          <Button type="link" size="small" onClick={clearError} style={{ color: '#999' }}>
            关闭
          </Button>
        </div>
      )}

      {/* ===== 消息列表（可滚动区域） ===== */}
      <div
        style={{
          flex: 1,
          overflowY: 'auto',
          padding: '24px 32px',
        }}
      >
        {renderMessages()}
        {/* 用于自动滚动的锚点 */}
        <div ref={messagesEndRef} />
      </div>

      {/* ===== 底部输入区域 ===== */}
      <div
        style={{
          borderTop: '1px solid #e8e8e8',
          padding: '16px 32px',
          background: '#fff',
        }}
      >
        <div style={{ display: 'flex', gap: 12, maxWidth: 900, margin: '0 auto' }}>
          <Input.TextArea
            ref={inputRef}
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="请输入您的问题，如「公司的年假政策是什么？」"
            autoSize={{ minRows: 1, maxRows: 4 }}
            style={{
              flex: 1,
              borderRadius: 8,
              fontSize: 14,
              border: '1px solid #d9d9d9',
            }}
            disabled={isStreaming}
          />
          <Button
            type="primary"
            icon={<SendOutlined />}
            onClick={handleSend}
            loading={isStreaming}
            disabled={!inputValue.trim()}
            style={{
              height: 'auto',
              borderRadius: 8,
              padding: '0 24px',
              fontSize: 15,
            }}
          >
            发送
          </Button>
        </div>
        <div
          style={{
            fontSize: 12,
            color: '#bbb',
            marginTop: 8,
            textAlign: 'center',
          }}
        >
          知问基于 RAG 技术生成回答，请核对关键信息
        </div>
      </div>
    </div>
  )
}
