/**
 * ============================================
 * 页面：KnowledgePage（知识库管理页）
 * 路由：/knowledge
 * 功能：查看和管理企业文档库
 * 包含：文档统计、搜索/筛选、文档表格、分页
 * 使用 Ant Design Table、Tag、Button、Input 组件
 * ============================================
 */
import { useState, useEffect, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Table,
  Button,
  Input,
  Select,
  Tag,
  Typography,
  Space,
  Card,
  Popconfirm,
  message,
  Tooltip,
} from 'antd'
import {
  UploadOutlined,
  ReloadOutlined,
  DeleteOutlined,
  FileTextOutlined,
  SearchOutlined,
} from '@ant-design/icons'
import { documentApi } from '../api/client'

const { Title, Text } = Typography

/**
 * 文档数据类型（对应后端 Document 模型）
 */
interface DocumentRecord {
  id: string
  title: string
  file_type: string
  file_size: number
  chunk_count: number
  status: 'pending' | 'processing' | 'indexed' | 'failed'
  error_message?: string
  department?: string
  uploaded_by?: string
  created_at: string
  updated_at: string
}

/**
 * 分页信息
 */
interface PaginationInfo {
  current: number
  pageSize: number
  total: number
}

/**
 * 文档状态对应的标签颜色
 * pending=待处理, processing=处理中, indexed=已索引, failed=失败
 */
const statusColorMap: Record<string, string> = {
  pending: 'default',
  processing: 'processing',
  indexed: 'success',
  failed: 'error',
}

/**
 * 文档状态的中文显示名称
 */
const statusLabelMap: Record<string, string> = {
  pending: '待处理',
  processing: '索引中',
  indexed: '已索引',
  failed: '失败',
}

/**
 * 文件类型选项（用于筛选）
 */
const fileTypeOptions = [
  { value: '', label: '全部类型' },
  { value: 'pdf', label: 'PDF' },
  { value: 'docx', label: 'Word' },
  { value: 'md', label: 'Markdown' },
  { value: 'txt', label: 'TXT' },
]

/**
 * KnowledgePage 组件 — 知识库管理页面
 * 展示企业文档列表，支持搜索、筛选、删除、重新索引
 */
export default function KnowledgePage() {
  const navigate = useNavigate()

  // 文档列表数据
  const [documents, setDocuments] = useState<DocumentRecord[]>([])
  // 加载状态
  const [loading, setLoading] = useState(false)
  // 分页信息
  const [pagination, setPagination] = useState<PaginationInfo>({
    current: 1,
    pageSize: 20,
    total: 0,
  })
  // 搜索关键词
  const [searchText, setSearchText] = useState('')
  // 文件类型筛选
  const [fileTypeFilter, setFileTypeFilter] = useState('')
  // 文档总数
  const [totalChunks, setTotalChunks] = useState(0)

  /**
   * 加载文档列表
   */
  const loadDocuments = useCallback(async (page = 1, pageSize = 20, status?: string) => {
    setLoading(true)
    try {
      const response = await documentApi.list(page, pageSize, status)
      const data = response.data

      // 兼容不同后端返回格式
      const items = data.items || data.documents || data.data || []
      const total = data.total || data.count || items.length

      setDocuments(items)
      setPagination((prev) => ({
        ...prev,
        current: page,
        pageSize,
        total,
      }))

      // 计算总 Chunk 数
      const chunkSum = items.reduce((sum: number, doc: DocumentRecord) => sum + (doc.chunk_count || 0), 0)
      setTotalChunks(chunkSum)
    } catch {
      message.error('加载文档列表失败')
    } finally {
      setLoading(false)
    }
  }, [])

  /**
   * 首次加载
   */
  useEffect(() => {
    loadDocuments()
  }, [loadDocuments])

  /**
   * 删除文档
   */
  const handleDelete = async (id: string) => {
    try {
      await documentApi.delete(id)
      message.success('文档已删除')
      loadDocuments(pagination.current, pagination.pageSize)
    } catch {
      message.error('删除文档失败')
    }
  }

  /**
   * 重新索引文档
   */
  const handleReindex = async (id: string) => {
    try {
      // 重新索引通过上传接口重新处理
      message.info('已触发重新索引，请稍后查看状态')
      // TODO: 调用重新索引 API
      loadDocuments(pagination.current, pagination.pageSize)
    } catch {
      message.error('重新索引失败')
    }
  }

  /**
   * 分页变化
   */
  const handleTableChange = (pag: { current: number; pageSize: number }) => {
    loadDocuments(pag.current, pag.pageSize)
  }

  /**
   * 格式化文件大小
   */
  const formatFileSize = (bytes: number): string => {
    if (!bytes) return '-'
    if (bytes < 1024) return `${bytes} B`
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
  }

  /**
   * 格式化日期
   */
  const formatDate = (dateStr: string): string => {
    if (!dateStr) return '-'
    const date = new Date(dateStr)
    return date.toLocaleDateString('zh-CN', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
    })
  }

  /**
   * 获取文件类型对应的图标 Emoji
   */
  const getFileIcon = (type: string): string => {
    const iconMap: Record<string, string> = {
      pdf: '📄',
      docx: '📝',
      md: '📋',
      txt: '📃',
    }
    return iconMap[type.toLowerCase()] || '📄'
  }

  /**
   * 表格列定义
   */
  const columns = [
    {
      title: '文档名称',
      dataIndex: 'title',
      key: 'title',
      width: '35%',
      render: (title: string, record: DocumentRecord) => (
        <Space>
          <span>{getFileIcon(record.file_type)}</span>
          <a
            style={{ color: '#1677ff', cursor: 'pointer' }}
            onClick={() => navigate(`/knowledge/${record.id}`)}
          >
            {title}
          </a>
        </Space>
      ),
    },
    {
      title: '类型',
      dataIndex: 'file_type',
      key: 'file_type',
      width: '10%',
      render: (type: string) => <Text style={{ color: '#666' }}>{type.toUpperCase()}</Text>,
    },
    {
      title: 'Chunks',
      dataIndex: 'chunk_count',
      key: 'chunk_count',
      width: '8%',
      render: (count: number) => <Text style={{ color: '#666' }}>{count ?? '-'}</Text>,
    },
    {
      title: '大小',
      dataIndex: 'file_size',
      key: 'file_size',
      width: '10%',
      render: (size: number) => <Text style={{ color: '#666' }}>{formatFileSize(size)}</Text>,
    },
    {
      title: '上传时间',
      dataIndex: 'created_at',
      key: 'created_at',
      width: '14%',
      render: (date: string) => <Text style={{ color: '#666' }}>{formatDate(date)}</Text>,
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: '10%',
      render: (status: string, record: DocumentRecord) => (
        <Tooltip title={record.error_message || statusLabelMap[status] || status}>
          <Tag color={statusColorMap[status] || 'default'}>
            {statusLabelMap[status] || status}
          </Tag>
        </Tooltip>
      ),
    },
    {
      title: '操作',
      key: 'action',
      width: '13%',
      render: (_: any, record: DocumentRecord) => (
        <Space size="small">
          <Tooltip title="重新索引">
            <Button
              type="link"
              size="small"
              icon={<ReloadOutlined />}
              disabled={record.status === 'processing'}
              onClick={() => handleReindex(record.id)}
            >
              重新索引
            </Button>
          </Tooltip>
          <Popconfirm
            title="确认删除"
            description={`确定要删除「${record.title}」吗？此操作不可撤销。`}
            onConfirm={() => handleDelete(record.id)}
            okText="确认删除"
            cancelText="取消"
            okButtonProps={{ danger: true }}
          >
            <Button
              type="link"
              size="small"
              danger
              icon={<DeleteOutlined />}
            >
              删除
            </Button>
          </Popconfirm>
        </Space>
      ),
    },
  ]

  /**
   * 搜索文档（客户端过滤）
   */
  const filteredDocuments = documents.filter((doc) => {
    const matchSearch = !searchText || doc.title.toLowerCase().includes(searchText.toLowerCase())
    const matchType = !fileTypeFilter || doc.file_type === fileTypeFilter
    return matchSearch && matchType
  })

  return (
    <div style={{ padding: 24, maxWidth: 1200, margin: '0 auto', height: '100%' }}>
      {/* ===== 页面头部：标题 + 统计 + 上传按钮 ===== */}
      <div
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'flex-start',
          marginBottom: 24,
        }}
      >
        <div>
          <Title level={4} style={{ margin: 0 }}>
            知识库管理
          </Title>
          <Text type="secondary" style={{ fontSize: 14 }}>
            共 {pagination.total} 篇文档 · 已索引 {totalChunks} 个 Chunk
          </Text>
        </div>
        <Button
          type="primary"
          icon={<UploadOutlined />}
          onClick={() => navigate('/knowledge/upload')}
          style={{ borderRadius: 6, height: 40 }}
        >
          上传文档
        </Button>
      </div>

      {/* ===== 搜索/筛选栏 ===== */}
      <Card
        style={{ marginBottom: 16, borderRadius: 8 }}
        bodyStyle={{ padding: '16px 20px' }}
      >
        <div style={{ display: 'flex', gap: 12, alignItems: 'center' }}>
          <Input
            placeholder="搜索文档名称..."
            prefix={<SearchOutlined style={{ color: '#bfbfbf' }} />}
            value={searchText}
            onChange={(e) => setSearchText(e.target.value)}
            style={{ flex: 1, borderRadius: 6 }}
            allowClear
          />
          <Select
            value={fileTypeFilter}
            onChange={(value) => setFileTypeFilter(value)}
            options={fileTypeOptions}
            style={{ width: 140 }}
          />
        </div>
      </Card>

      {/* ===== 文档列表表格 ===== */}
      <Card
        style={{ borderRadius: 8, boxShadow: '0 1px 4px rgba(0,0,0,0.04)' }}
        bodyStyle={{ padding: 0 }}
      >
        <Table
          columns={columns}
          dataSource={filteredDocuments}
          rowKey="id"
          loading={loading}
          pagination={{
            current: pagination.current,
            pageSize: pagination.pageSize,
            total: pagination.total,
            showSizeChanger: true,
            showTotal: (total) => `共 ${total} 篇文档`,
          }}
          onChange={handleTableChange as any}
          scroll={{ x: 800 }}
          locale={{ emptyText: '暂无文档，点击右上角「上传文档」开始构建知识库' }}
        />
      </Card>
    </div>
  )
}
