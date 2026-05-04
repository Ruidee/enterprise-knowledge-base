/**
 * ============================================
 * 页面：SearchPage（搜索页）
 * 路由：/search
 * 功能：独立搜索页面，全文检索知识库文档
 * 包含：搜索输入框、搜索结果列表（含来源和摘要）、时间统计
 * 使用 Ant Design Card、Input、Button、Typography、Tag、Spin 组件
 * ============================================
 */
import { useState, useRef, useEffect, KeyboardEvent } from 'react'
import { Input, Button, Card, Typography, Spin, Tag, Space, Empty, Divider } from 'antd'
import { SearchOutlined, FileTextOutlined, ClockCircleOutlined } from '@ant-design/icons'
import { searchApi } from '../api/client'

const { Title, Text, Paragraph } = Typography

/**
 * 单个搜索结果的数据结构
 */
interface SearchResult {
  chunk_id?: string
  doc_id: string
  text: string
  title?: string
  section_title?: string
  page_number?: number
  score: number
  file_type?: string
  doc_created_at?: string
}

/**
 * 搜索响应数据结构
 */
interface SearchResponse {
  results: SearchResult[]
  total: number
  latency_ms?: number
  query?: string
}

/**
 * SearchPage 组件 — 知识库搜索页面
 * 输入查询关键词，展示语义搜索结果及来源文档信息
 */
export default function SearchPage() {
  // 搜索查询文本
  const [query, setQuery] = useState('')
  // 搜索结果
  const [results, setResults] = useState<SearchResult[]>([])
  // 结果总数
  const [totalResults, setTotalResults] = useState(0)
  // 搜索耗时（毫秒）
  const [latency, setLatency] = useState<number | null>(null)
  // 加载状态
  const [loading, setLoading] = useState(false)
  // 是否已经执行过搜索
  const [searched, setSearched] = useState(false)
  // 输入框 ref
  const inputRef = useRef<any>(null)

  /**
   * 自动聚焦输入框
   */
  useEffect(() => {
    inputRef.current?.focus()
  }, [])

  /**
   * 执行搜索
   * 调用后端搜索 API，展示结果
   */
  const handleSearch = async (searchQuery?: string) => {
    const q = (searchQuery || query).trim()
    if (!q) return

    setLoading(true)
    setSearched(true)

    const startTime = Date.now()

    try {
      const response = await searchApi.search(q, 10)
      const data = response.data as SearchResponse

      setResults(data.results || [])
      setTotalResults(data.total || data.results?.length || 0)
      setLatency(data.latency_ms || (Date.now() - startTime))
    } catch {
      setResults([])
      setTotalResults(0)
      setLatency(Date.now() - startTime)
    } finally {
      setLoading(false)
    }
  }

  /**
   * 按 Enter 触发搜索
   */
  const handleKeyDown = (e: KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter') {
      handleSearch()
    }
  }

  /**
   * 将 0~1 的相似度分数转换为百分比显示
   */
  const formatScore = (score: number): string => {
    // 如果分数是距离（越小越相似），转换为相似度百分比
    if (score <= 1) {
      return `${Math.round((1 - score) * 100)}%`
    }
    return `${Math.round(score * 100)}%`
  }

  /**
   * 高亮搜索结果中的关键词
   * 将匹配的文本片段用蓝色背景标记
   */
  const highlightText = (text: string, keyword: string): React.ReactNode => {
    if (!keyword.trim()) return text

    const escapedKeyword = keyword.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
    const parts = text.split(new RegExp(`(${escapedKeyword})`, 'gi'))

    return (
      <>
        {parts.map((part, i) =>
          part.toLowerCase() === keyword.toLowerCase() ? (
            <span key={i} style={{ color: '#1677ff', background: '#e6f4ff' }}>
              {part}
            </span>
          ) : (
            part
          )
        )}
      </>
    )
  }

  return (
    <div style={{ padding: 24, maxWidth: 900, margin: '0 auto' }}>
      {/* ===== 搜索输入框 ===== */}
      <div style={{ marginBottom: 24 }}>
        <Input.Search
          ref={inputRef as any}
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onSearch={handleSearch}
          onKeyDown={handleKeyDown}
          placeholder="搜索知识库中的文档内容..."
          size="large"
          enterButton={
            <Button
              type="primary"
              icon={<SearchOutlined />}
              loading={loading}
              style={{ height: '100%', borderRadius: 8 }}
            >
              搜索
            </Button>
          }
          style={{ borderRadius: 8 }}
        />
      </div>

      {/* ===== 搜索结果统计 ===== */}
      {searched && !loading && (
        <div style={{ marginBottom: 16 }}>
          <Text type="secondary" style={{ fontSize: 14 }}>
            {totalResults > 0 ? (
              <>
                找到 <Text strong>{totalResults}</Text> 个相关结果
                {latency !== null && (
                  <>
                    <Divider type="vertical" />
                    <ClockCircleOutlined style={{ marginRight: 4 }} />
                    耗时 {latency < 1000 ? `${latency} 毫秒` : `${(latency / 1000).toFixed(2)} 秒`}
                  </>
                )}
              </>
            ) : (
              '未找到相关结果，请尝试其他关键词'
            )}
          </Text>
        </div>
      )}

      {/* ===== 加载中状态 ===== */}
      {loading && (
        <div style={{ textAlign: 'center', padding: 60 }}>
          <Spin size="large" />
          <div style={{ marginTop: 16 }}>
            <Text type="secondary">正在搜索知识库...</Text>
          </div>
        </div>
      )}

      {/* ===== 搜索结果列表 ===== */}
      {!loading && searched && (
        <>
          {results.length === 0 ? (
            <Card style={{ borderRadius: 8 }}>
              <Empty
                image={Empty.PRESENTED_IMAGE_SIMPLE}
                description="未找到相关结果"
              />
            </Card>
          ) : (
            <Card
              style={{ borderRadius: 8, boxShadow: '0 1px 4px rgba(0,0,0,0.04)' }}
              bodyStyle={{ padding: 0 }}
            >
              {results.map((result, index) => (
                <div
                  key={result.chunk_id || result.doc_id + '-' + index}
                  style={{
                    padding: '16px 20px',
                    borderBottom: index < results.length - 1 ? '1px solid #f0f0f0' : 'none',
                  }}
                >
                  {/* 结果标题（可点击跳转到文档） */}
                  <div style={{ marginBottom: 4 }}>
                    <a
                      style={{
                        fontSize: 16,
                        color: '#1677ff',
                        fontWeight: 500,
                        cursor: 'pointer',
                      }}
                      onClick={() => window.open(`/knowledge/${result.doc_id}`, '_blank')}
                    >
                      {highlightText(
                        result.section_title || result.title || '文档内容片段',
                        query
                      )}
                    </a>
                  </div>

                  {/* 结果摘要片段 */}
                  <Paragraph
                    style={{
                      fontSize: 14,
                      color: '#666',
                      lineHeight: 1.6,
                      margin: '4px 0 8px',
                    }}
                    ellipsis={{ rows: 3, expandable: true, symbol: '展开' }}
                  >
                    {highlightText(result.text, query)}
                  </Paragraph>

                  {/* 来源和元数据 */}
                  <div
                    style={{
                      fontSize: 12,
                      color: '#999',
                      display: 'flex',
                      alignItems: 'center',
                      gap: 12,
                    }}
                  >
                    <Space>
                      <FileTextOutlined />
                      <span>
                        来自：
                        <span
                          style={{ color: '#1677ff', cursor: 'pointer' }}
                          onClick={() => window.open(`/knowledge/${result.doc_id}`, '_blank')}
                        >
                          {result.title || '来源文档'}
                        </span>
                      </span>
                    </Space>

                    {result.section_title && (
                      <Tag style={{ fontSize: 11, marginRight: 0 }}>第 {result.section_title} 节</Tag>
                    )}

                    {result.page_number && (
                      <Tag style={{ fontSize: 11, marginRight: 0 }}>第 {result.page_number} 页</Tag>
                    )}

                    <Tag color="blue" style={{ fontSize: 11, marginRight: 0 }}>
                      相关度 {formatScore(result.score)}
                    </Tag>
                  </div>
                </div>
              ))}
            </Card>
          )}
        </>
      )}

      {/* ===== 初始状态（未搜索时的引导提示） ===== */}
      {!searched && !loading && (
        <div
          style={{
            textAlign: 'center',
            padding: 80,
            color: '#bbb',
          }}
        >
          <SearchOutlined style={{ fontSize: 64, color: '#e8e8e8', marginBottom: 24 }} />
          <Title level={5} type="secondary" style={{ fontWeight: 400 }}>
            输入关键词搜索企业知识库
          </Title>
          <Text type="secondary">
            支持语义搜索，可以搜索文档内容中的任意信息
          </Text>
        </div>
      )}
    </div>
  )
}
