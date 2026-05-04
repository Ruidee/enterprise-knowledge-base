/**
 * ============================================
 * 页面：UploadPage（文档上传页）
 * 路由：/knowledge/upload
 * 功能：上传文档到知识库，支持拖拽和点击选择
 * 包含：拖拽上传区域、文件列表、上传进度、上传结果
 * 使用 Ant Design Upload、Progress、Card 组件
 * ============================================
 */
import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Upload,
  Button,
  Card,
  Typography,
  Progress,
  Tag,
  message,
  Alert,
  Space,
  List,
} from 'antd'
import {
  InboxOutlined,
  ArrowLeftOutlined,
  CheckCircleOutlined,
  CloseCircleOutlined,
} from '@ant-design/icons'
import { documentApi } from '../api/client'

const { Title, Text, Paragraph } = Typography
const { Dragger } = Upload

/**
 * 上传文件的状态信息
 */
interface UploadFileInfo {
  name: string
  size: number
  status: 'pending' | 'uploading' | 'success' | 'error'
  progress: number
  error?: string
  documentId?: string
}

/**
 * 支持的文档格式列表（用于前端校验）
 */
const ACCEPTED_FILE_TYPES = [
  'application/pdf',
  'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
  'text/markdown',
  'text/plain',
]
const ACCEPTED_EXTENSIONS = '.pdf,.docx,.md,.txt,.markdown'
const MAX_FILE_SIZE = 50 * 1024 * 1024 // 50MB

/**
 * UploadPage 组件 — 文档上传页面
 * 支持拖拽或点击选择文件，显示上传进度，上传成功后跳转
 */
export default function UploadPage() {
  const navigate = useNavigate()

  // 上传文件列表
  const [fileList, setFileList] = useState<UploadFileInfo[]>([])
  // 是否正在上传
  const [uploading, setUploading] = useState(false)
  // 上传成功数量
  const [successCount, setSuccessCount] = useState(0)
  // 上传失败数量
  const [errorCount, setErrorCount] = useState(0)

  /**
   * 校验文件是否合规
   * 检查格式和大小
   */
  const validateFile = (file: File): string | null => {
    // 检查文件格式
    const isAccepted = ACCEPTED_FILE_TYPES.includes(file.type) ||
      ACCEPTED_EXTENSIONS.includes('.' + file.name.split('.').pop()?.toLowerCase() || '')
    if (!isAccepted) {
      return `不支持的文件格式「${file.name.split('.').pop()}」，请上传 PDF/Word/Markdown/TXT 文件`
    }

    // 检查文件大小
    if (file.size > MAX_FILE_SIZE) {
      return `文件「${file.name}」超过 50MB 大小限制`
    }

    return null
  }

  /**
   * 上传单个文件到后端
   */
  const uploadFile = async (file: File): Promise<UploadFileInfo> => {
    const fileInfo: UploadFileInfo = {
      name: file.name,
      size: file.size,
      status: 'uploading',
      progress: 0,
    }

    try {
      // 调用上传 API
      const response = await documentApi.upload(file)

      fileInfo.status = 'success'
      fileInfo.progress = 100
      fileInfo.documentId = response.data?.id || response.data?.document_id

      return fileInfo
    } catch (err: any) {
      const errorMsg = err?.response?.data?.detail || err?.message || '上传失败'
      fileInfo.status = 'error'
      fileInfo.error = errorMsg
      return fileInfo
    }
  }

  /**
   * 处理文件选择事件
   * 校验并启动上传
   */
  const handleFileSelect = async (file: File): Promise<boolean> => {
    // 校验文件
    const validationError = validateFile(file)
    if (validationError) {
      message.error(validationError)
      // 返回 false 阻止 Upload 组件自动处理
      return false
    }

    // 添加到文件列表
    const pendingFile: UploadFileInfo = {
      name: file.name,
      size: file.size,
      status: 'pending',
      progress: 0,
    }

    setFileList((prev) => [...prev, pendingFile])
    setUploading(true)

    // 上传文件
    const result = await uploadFile(file)

    // 更新文件列表中的状态
    setFileList((prev) =>
      prev.map((f) => (f.name === file.name ? result : f))
    )

    if (result.status === 'success') {
      setSuccessCount((prev) => prev + 1)
      message.success(`「${file.name}」上传成功！`)
    } else {
      setErrorCount((prev) => prev + 1)
      message.error(`「${file.name}」上传失败：${result.error}`)
    }

    setUploading(false)

    // 返回 false 阻止 Upload 组件默认上传行为（我们自己处理）
    return false
  }

  /**
   * 格式化文件大小
   */
  const formatFileSize = (bytes: number): string => {
    if (bytes < 1024) return `${bytes} B`
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
  }

  return (
    <div style={{ padding: 24, maxWidth: 800, margin: '0 auto' }}>
      {/* ===== 页面头部：返回按钮 + 标题 ===== */}
      <div style={{ marginBottom: 24 }}>
        <Space>
          <Button
            type="text"
            icon={<ArrowLeftOutlined />}
            onClick={() => navigate('/knowledge')}
            style={{ color: '#666' }}
          />
          <div>
            <Title level={4} style={{ margin: 0 }}>
              上传文档
            </Title>
            <Text type="secondary" style={{ fontSize: 14 }}>
              支持 PDF、Word、Markdown、TXT 格式，单文件最大 50MB
            </Text>
          </div>
        </Space>
      </div>

      {/* ===== 拖拽上传区域 ===== */}
      <Card
        style={{
          borderRadius: 12,
          border: '2px dashed #d9d9d9',
          background: '#fff',
        }}
        bodyStyle={{ padding: '48px 24px', textAlign: 'center' }}
      >
        <Dragger
          multiple
          accept={ACCEPTED_EXTENSIONS}
          beforeUpload={(file) => {
            handleFileSelect(file)
            return false
          }}
          showUploadList={false}
          style={{ background: 'transparent', border: 'none' }}
        >
          <div style={{ padding: 20 }}>
            <div style={{ fontSize: 48, color: '#1677ff', marginBottom: 16 }}>
              <InboxOutlined />
            </div>
            <Paragraph style={{ fontSize: 16, color: '#333', margin: '16px 0 8px' }}>
              点击或拖拽文件到此区域上传
            </Paragraph>
            <Paragraph style={{ fontSize: 13, color: '#999' }}>
              支持 PDF / Word / Markdown / TXT
            </Paragraph>
          </div>
        </Dragger>
      </Card>

      {/* ===== 上传成功提示 ===== */}
      {successCount > 0 && (
        <Alert
          message={
            <Space>
              <CheckCircleOutlined style={{ color: '#52c41a' }} />
              <span>
                已成功上传 {successCount} 篇文档，文档已进入索引队列，预计 1-2 分钟完成索引。
              </span>
            </Space>
          }
          type="success"
          showIcon={false}
          closable
          style={{ marginTop: 16, borderRadius: 8 }}
        />
      )}

      {/* ===== 上传失败提示 ===== */}
      {errorCount > 0 && (
        <Alert
          message={
            <Space>
              <CloseCircleOutlined style={{ color: '#ff4d4f' }} />
              <span>
                {errorCount} 篇文档上传失败，请检查文件格式后重试。
              </span>
            </Space>
          }
          type="error"
          showIcon={false}
          closable
          style={{ marginTop: 16, borderRadius: 8 }}
        />
      )}

      {/* ===== 文件上传列表 ===== */}
      {fileList.length > 0 && (
        <Card
          title="上传文件列表"
          style={{ marginTop: 24, borderRadius: 8 }}
          bodyStyle={{ padding: 0 }}
        >
          <List
            dataSource={fileList}
            renderItem={(item) => (
              <List.Item
                style={{ padding: '12px 16px' }}
                extra={
                  item.status === 'uploading' ? (
                    <Text style={{ color: '#1677ff', fontSize: 13 }}>上传中...</Text>
                  ) : item.status === 'success' ? (
                    <Tag color="success" icon={<CheckCircleOutlined />}>上传成功</Tag>
                  ) : item.status === 'error' ? (
                    <Tag color="error" icon={<CloseCircleOutlined />}>上传失败</Tag>
                  ) : (
                    <Tag>等待上传</Tag>
                  )
                }
              >
                <List.Item.Meta
                  title={<Text style={{ fontSize: 14 }}>{item.name}</Text>}
                  description={
                    <Space direction="vertical" size={2} style={{ width: '100%' }}>
                      <Text style={{ fontSize: 12, color: '#999' }}>
                        {formatFileSize(item.size)}
                      </Text>
                      {/* 上传进度条 */}
                      {(item.status === 'uploading' || item.status === 'pending') && (
                        <Progress
                          percent={item.progress}
                          size="small"
                          status={item.status === 'pending' ? 'active' : 'normal'}
                          style={{ marginTop: 4 }}
                        />
                      )}
                      {/* 错误信息 */}
                      {item.status === 'error' && item.error && (
                        <Text style={{ fontSize: 12, color: '#ff4d4f' }}>
                          {item.error}
                        </Text>
                      )}
                    </Space>
                  }
                />
              </List.Item>
            )}
          />
        </Card>
      )}

      {/* ===== 操作按钮 ===== */}
      <div style={{ marginTop: 24, textAlign: 'center' }}>
        <Space size={16}>
          <Button onClick={() => navigate('/knowledge')}>
            返回知识库
          </Button>
          <Button
            type="primary"
            onClick={() => navigate('/')}
            style={{ borderRadius: 6 }}
          >
            去首页提问
          </Button>
        </Space>
      </div>
    </div>
  )
}
