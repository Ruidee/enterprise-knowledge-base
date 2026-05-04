/**
 * ============================================
 * 页面：RegisterPage（注册页）
 * 路由：/register
 * 功能：新用户注册，支持邮箱、密码、姓名、部门信息
 * 包含：注册表单 + 登录入口链接
 * 使用 Ant Design Form、Input、Select、Button 组件
 * ============================================
 */
import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { Form, Input, Button, Card, Typography, message, Alert, Select } from 'antd'
import { MailOutlined, LockOutlined, UserOutlined, TeamOutlined } from '@ant-design/icons'
import { useAuthStore } from '../hooks/useAuth'

const { Title, Text } = Typography

/**
 * 注册表单数据类型
 */
interface RegisterFormValues {
  email: string
  password: string
  confirmPassword: string
  display_name: string
  department?: string
}

/**
 * 预定义的部门选项列表
 * 企业可根据实际情况调整
 */
const departmentOptions = [
  { value: '技术部', label: '技术部' },
  { value: '产品部', label: '产品部' },
  { value: '人事部', label: '人事部' },
  { value: '财务部', label: '财务部' },
  { value: '市场部', label: '市场部' },
  { value: '销售部', label: '销售部' },
  { value: '运营部', label: '运营部' },
  { value: '法务部', label: '法务部' },
  { value: '行政部', label: '行政部' },
  { value: '其他', label: '其他' },
]

/**
 * RegisterPage 组件 — 注册页面
 * 新用户填写注册信息，注册成功后自动登录并跳转到首页
 */
export default function RegisterPage() {
  const navigate = useNavigate()
  const { register, isAuthenticated } = useAuthStore()

  const [form] = Form.useForm<RegisterFormValues>()
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  /**
   * 如果已经登录，直接跳转到首页
   */
  if (isAuthenticated) {
    navigate('/', { replace: true })
    return null
  }

  /**
   * 提交注册表单
   * 调用注册 API，成功后提示并跳转到登录页
   */
  const handleSubmit = async (values: RegisterFormValues) => {
    setLoading(true)
    setError(null)

    try {
      await register({
        email: values.email,
        password: values.password,
        display_name: values.display_name,
        department: values.department,
      })
      message.success('注册成功！请使用您的账号登录。')
      navigate('/login', { replace: true })
    } catch (err: any) {
      const errorMsg = err?.response?.data?.detail || err?.message || '注册失败，请稍后重试'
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
          maxWidth: 440,
          borderRadius: 12,
          boxShadow: '0 2px 12px rgba(0,0,0,0.08)',
        }}
        bodyStyle={{ padding: 40 }}
      >
        {/* ===== Logo 和标题 ===== */}
        <div style={{ textAlign: 'center', marginBottom: 32 }}>
          <Title level={2} style={{ margin: 0, color: '#1a1a1a', fontSize: 28 }}>
            创建账号
          </Title>
          <Text type="secondary" style={{ marginTop: 8, display: 'block' }}>
            注册知问企业知识库账号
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

        {/* ===== 注册表单 ===== */}
        <Form
          form={form}
          layout="vertical"
          onFinish={handleSubmit}
          autoComplete="off"
          size="large"
        >
          {/* 姓名 */}
          <Form.Item
            name="display_name"
            label="姓名"
            rules={[{ required: true, message: '请输入您的姓名' }]}
          >
            <Input
              prefix={<UserOutlined style={{ color: '#bfbfbf' }} />}
              placeholder="请输入姓名"
              autoFocus
            />
          </Form.Item>

          {/* 企业邮箱 */}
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
            />
          </Form.Item>

          {/* 部门选择 */}
          <Form.Item name="department" label="部门">
            <Select
              placeholder="请选择部门（可选）"
              allowClear
              options={departmentOptions}
              prefix={<TeamOutlined style={{ color: '#bfbfbf' }} />}
            />
          </Form.Item>

          {/* 密码 */}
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
              placeholder="请输入密码（至少 6 位）"
            />
          </Form.Item>

          {/* 确认密码 */}
          <Form.Item
            name="confirmPassword"
            label="确认密码"
            dependencies={['password']}
            rules={[
              { required: true, message: '请再次输入密码' },
              ({ getFieldValue }) => ({
                validator(_, value) {
                  if (!value || getFieldValue('password') === value) {
                    return Promise.resolve()
                  }
                  return Promise.reject(new Error('两次输入的密码不一致'))
                },
              }),
            ]}
          >
            <Input.Password
              prefix={<LockOutlined style={{ color: '#bfbfbf' }} />}
              placeholder="请再次输入密码"
            />
          </Form.Item>

          {/* 注册按钮 */}
          <Form.Item style={{ marginBottom: 16 }}>
            <Button
              type="primary"
              htmlType="submit"
              loading={loading}
              block
              style={{ height: 48, fontSize: 16, borderRadius: 6 }}
            >
              注 册
            </Button>
          </Form.Item>
        </Form>

        {/* ===== 登录入口链接 ===== */}
        <div style={{ textAlign: 'center' }}>
          <Text style={{ fontSize: 14, color: '#666' }}>
            已有账号？{' '}
            <Link to="/login" style={{ color: '#1677ff' }}>
              立即登录
            </Link>
          </Text>
        </div>
      </Card>
    </div>
  )
}
