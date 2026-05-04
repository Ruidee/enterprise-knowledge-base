/**
 * ============================================
 * 页面：LoginPage（登录页）
 * 路由：/login
 * 功能：用户登录入口，支持邮箱+密码认证
 * 包含：Logo + 登录表单 + 注册入口链接
 * 使用 Ant Design Form、Input、Button 组件
 * ============================================
 */
import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { Form, Input, Button, Card, Typography, message, Alert } from 'antd'
import { MailOutlined, LockOutlined } from '@ant-design/icons'
import { useAuthStore } from '../hooks/useAuth'

const { Title, Text } = Typography

/**
 * 登录表单数据类型
 */
interface LoginFormValues {
  email: string
  password: string
}

/**
 * LoginPage 组件 — 登录页面
 * 提供企业邮箱和密码输入，登录成功后跳转到首页
 */
export default function LoginPage() {
  const navigate = useNavigate()
  const { login, isAuthenticated } = useAuthStore()

  // 表单实例
  const [form] = Form.useForm<LoginFormValues>()
  // 加载状态
  const [loading, setLoading] = useState(false)
  // 错误信息
  const [error, setError] = useState<string | null>(null)

  /**
   * 如果已经登录，直接跳转到首页
   */
  if (isAuthenticated) {
    navigate('/', { replace: true })
    return null
  }

  /**
   * 提交登录表单
   * 调用认证 API，成功后跳转到首页
   */
  const handleSubmit = async (values: LoginFormValues) => {
    setLoading(true)
    setError(null)

    try {
      await login(values.email, values.password)
      message.success('登录成功，欢迎回来！')
      navigate('/', { replace: true })
    } catch (err: any) {
      // 解析后端返回的错误信息
      const errorMsg = err?.response?.data?.detail || err?.message || '登录失败，请检查邮箱和密码'
      setError(errorMsg)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div
      style={{
        minHeight: '100vh',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        background: '#f5f5f5',
        padding: 24,
      }}
    >
      <Card
        style={{
          width: '100%',
          maxWidth: 400,
          borderRadius: 12,
          boxShadow: '0 2px 12px rgba(0,0,0,0.08)',
        }}
        bodyStyle={{ padding: 40 }}
      >
        {/* ===== Logo 和标题 ===== */}
        <div style={{ textAlign: 'center', marginBottom: 32 }}>
          <Title level={2} style={{ margin: 0, color: '#1a1a1a', fontSize: 28 }}>
            知问
          </Title>
          <Text type="secondary" style={{ marginTop: 8, display: 'block' }}>
            企业智能知识库
          </Text>
        </div>

        {/* ===== 错误提示 ===== */}
        {error && (
          <Alert
            message={error}
            type="error"
            showIcon
            closable
            onClose={() => setError(null)}
            style={{ marginBottom: 16, borderRadius: 6 }}
          />
        )}

        {/* ===== 登录表单 ===== */}
        <Form
          form={form}
          layout="vertical"
          onFinish={handleSubmit}
          autoComplete="off"
          size="large"
        >
          {/* 邮箱输入 */}
          <Form.Item
            name="email"
            label="企业邮箱"
            rules={[
              { required: true, message: '请输入企业邮箱' },
              { type: 'email', message: '请输入有效的邮箱地址' },
            ]}
          >
            <Input
              prefix={<MailOutlined style={{ color: '#bfbfbf' }} />}
              placeholder="name@company.com"
              autoFocus
            />
          </Form.Item>

          {/* 密码输入 */}
          <Form.Item
            name="password"
            label="密码"
            rules={[
              { required: true, message: '请输入密码' },
              { min: 6, message: '密码长度至少 6 位' },
            ]}
          >
            <Input.Password
              prefix={<LockOutlined style={{ color: '#bfbfbf' }} />}
              placeholder="请输入密码"
            />
          </Form.Item>

          {/* 登录按钮 */}
          <Form.Item style={{ marginBottom: 16 }}>
            <Button
              type="primary"
              htmlType="submit"
              loading={loading}
              block
              style={{ height: 48, fontSize: 16, borderRadius: 6 }}
            >
              登 录
            </Button>
          </Form.Item>
        </Form>

        {/* ===== 注册链接 ===== */}
        <div style={{ textAlign: 'center' }}>
          <Link to="/register" style={{ color: '#1677ff', fontSize: 14 }}>
            还没有账号？立即注册
          </Link>
        </div>

        {/* ===== SSO 提示 ===== */}
        <div style={{ textAlign: 'center', marginTop: 12 }}>
          <Text type="secondary" style={{ fontSize: 13 }}>
            企业 SSO 登录将在后续版本支持
          </Text>
        </div>

        {/* ===== 底部版权 ===== */}
        <div style={{ textAlign: 'center', marginTop: 32 }}>
          <Text type="secondary" style={{ fontSize: 12, color: '#bbb' }}>
            © 2026 知问 · 企业知识库
          </Text>
        </div>
      </Card>
    </div>
  )
}
