/**
 * ============================================
 * 页面：SettingsPage（设置页）
 * 路由：/settings
 * 功能：用户个人设置，包含个人信息编辑、API Key 配置、偏好设置
 * 包含：个人信息卡片、API Key 管理、系统偏好、关于信息
 * 使用 Ant Design Card、Form、Input、Switch、Button、Divider 组件
 * ============================================
 */
import { useState, useEffect } from 'react'
import {
  Card,
  Form,
  Input,
  Button,
  Switch,
  Divider,
  Typography,
  message,
  Space,
  Descriptions,
  Tag,
  Avatar,
  Tabs,
  InputNumber,
  Select,
  Tooltip,
} from 'antd'
import {
  UserOutlined,
  KeyOutlined,
  SettingOutlined,
  InfoCircleOutlined,
  SaveOutlined,
  EyeInvisibleOutlined,
} from '@ant-design/icons'
import { useAuthStore } from '../hooks/useAuth'

const { Title, Text, Paragraph } = Typography

/**
 * SettingsPage 组件 — 用户设置页面
 * 提供个人信息编辑、API Key 管理、系统偏好配置等功能
 */
export default function SettingsPage() {
  const { user, loadUser } = useAuthStore()

  // 个人信息表单
  const [profileForm] = Form.useForm()
  // API Key 表单
  const [apiKeyForm] = Form.useForm()

  // 保存中状态
  const [savingProfile, setSavingProfile] = useState(false)
  const [savingApiKey, setSavingApiKey] = useState(false)

  // API Key 是否可见
  const [apiKeyVisible, setApiKeyVisible] = useState(false)

  /**
   * 加载用户信息到表单
   */
  useEffect(() => {
    if (user) {
      profileForm.setFieldsValue({
        display_name: user.display_name,
        email: user.email,
        department: user.department || '',
      })
    }
  }, [user, profileForm])

  /**
   * 保存个人信息
   */
  const handleSaveProfile = async (values: any) => {
    setSavingProfile(true)
    try {
      // TODO: 调用更新用户信息的 API
      // await authApi.updateProfile(values)
      message.success('个人信息已更新')
      await loadUser()
    } catch {
      message.error('更新个人信息失败')
    } finally {
      setSavingProfile(false)
    }
  }

  /**
   * 保存 API Key
   */
  const handleSaveApiKey = async (values: any) => {
    setSavingApiKey(true)
    try {
      // TODO: 调用保存 API Key 的接口
      message.success('API Key 已保存')
      apiKeyForm.resetFields(['api_key'])
    } catch {
      message.error('保存 API Key 失败')
    } finally {
      setSavingApiKey(false)
    }
  }

  /**
   * 生成随机 API Key
   */
  const handleGenerateApiKey = () => {
    const chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'
    let result = 'kq-'
    for (let i = 0; i < 40; i++) {
      result += chars.charAt(Math.floor(Math.random() * chars.length))
    }
    apiKeyForm.setFieldsValue({ api_key: result })
    message.info('已生成新的 API Key，请及时保存')
  }

  /**
   * 获取角色中文名称
   */
  const getRoleLabel = (role: string): string => {
    const roleMap: Record<string, string> = {
      user: '普通用户',
      admin: '管理员',
      super_admin: '超级管理员',
    }
    return roleMap[role] || role
  }

  /**
   * 获取角色对应的标签颜色
   */
  const getRoleColor = (role: string): string => {
    const colorMap: Record<string, string> = {
      user: 'default',
      admin: 'blue',
      super_admin: 'red',
    }
    return colorMap[role] || 'default'
  }

  return (
    <div style={{ padding: 24, maxWidth: 800, margin: '0 auto' }}>
      <Title level={4} style={{ marginBottom: 24 }}>设置</Title>

      <Tabs
        defaultActiveKey="profile"
        items={[
          // ===== 个人信息选项卡 =====
          {
            key: 'profile',
            label: (
              <span>
                <UserOutlined style={{ marginRight: 6 }} />
                个人信息
              </span>
            ),
            children: (
              <Space direction="vertical" size={16} style={{ width: '100%' }}>
                {/* 用户信息卡片 */}
                <Card style={{ borderRadius: 8 }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
                    <Avatar
                      size={64}
                      icon={<UserOutlined />}
                      style={{ backgroundColor: '#1677ff', fontSize: 28 }}
                    >
                      {user?.display_name?.charAt(0)}
                    </Avatar>
                    <div>
                      <Title level={5} style={{ margin: 0 }}>
                        {user?.display_name || '未知用户'}
                      </Title>
                      <Space>
                        <Text type="secondary">{user?.email}</Text>
                        <Tag color={getRoleColor(user?.role || 'user')}>
                          {getRoleLabel(user?.role || 'user')}
                        </Tag>
                      </Space>
                    </div>
                  </div>
                </Card>

                {/* 编辑个人信息表单 */}
                <Card title="编辑个人信息" style={{ borderRadius: 8 }}>
                  <Form
                    form={profileForm}
                    layout="vertical"
                    onFinish={handleSaveProfile}
                    style={{ maxWidth: 480 }}
                  >
                    <Form.Item
                      name="display_name"
                      label="姓名"
                      rules={[{ required: true, message: '请输入姓名' }]}
                    >
                      <Input placeholder="请输入姓名" />
                    </Form.Item>

                    <Form.Item name="email" label="企业邮箱">
                      <Input disabled style={{ background: '#f5f5f5' }} />
                      <Text type="secondary" style={{ fontSize: 12, marginTop: 4, display: 'block' }}>
                        邮箱不可修改，如需更换请联系管理员
                      </Text>
                    </Form.Item>

                    <Form.Item name="department" label="部门">
                      <Input placeholder="请输入所属部门" />
                    </Form.Item>

                    <Form.Item>
                      <Button
                        type="primary"
                        htmlType="submit"
                        loading={savingProfile}
                        icon={<SaveOutlined />}
                        style={{ borderRadius: 6 }}
                      >
                        保存修改
                      </Button>
                    </Form.Item>
                  </Form>
                </Card>
              </Space>
            ),
          },

          // ===== API Key 选项卡 =====
          {
            key: 'apiKey',
            label: (
              <span>
                <KeyOutlined style={{ marginRight: 6 }} />
                API Key
              </span>
            ),
            children: (
              <Space direction="vertical" size={16} style={{ width: '100%' }}>
                <Card
                  title="API Key 管理"
                  style={{ borderRadius: 8 }}
                  extra={
                    <Button type="link" onClick={handleGenerateApiKey}>
                      生成新 Key
                    </Button>
                  }
                >
                  <Form
                    form={apiKeyForm}
                    layout="vertical"
                    onFinish={handleSaveApiKey}
                    style={{ maxWidth: 560 }}
                  >
                    <Form.Item
                      name="api_key"
                      label="API Key"
                      extra="用于第三方系统集成时调用知识库 API"
                    >
                      <Input
                        type={apiKeyVisible ? 'text' : 'password'}
                        placeholder="点击「生成新 Key」创建 API Key"
                        suffix={
                          <Tooltip title={apiKeyVisible ? '隐藏' : '显示'}>
                            <Button
                              type="text"
                              size="small"
                              icon={<EyeInvisibleOutlined />}
                              onClick={() => setApiKeyVisible(!apiKeyVisible)}
                            />
                          </Tooltip>
                        }
                      />
                    </Form.Item>

                    <Form.Item>
                      <Space>
                        <Button
                          type="primary"
                          htmlType="submit"
                          loading={savingApiKey}
                          icon={<SaveOutlined />}
                          style={{ borderRadius: 6 }}
                        >
                          保存 API Key
                        </Button>
                        <Button onClick={handleGenerateApiKey}>
                          生成新的 Key
                        </Button>
                      </Space>
                    </Form.Item>
                  </Form>
                </Card>

                {/* 使用说明 */}
                <Card title="API 使用说明" style={{ borderRadius: 8 }}>
                  <Paragraph>
                    <Text strong>API 端点：</Text>
                    <code style={{ background: '#f5f5f5', padding: '2px 8px', borderRadius: 4 }}>
                      POST /api/v1/search/
                    </code>
                  </Paragraph>
                  <Paragraph>
                    <Text strong>请求示例：</Text>
                  </Paragraph>
                  <pre
                    style={{
                      background: '#f5f5f5',
                      padding: 12,
                      borderRadius: 6,
                      fontSize: 13,
                      overflow: 'auto',
                    }}
                  >
{`curl -X POST https://your-domain.com/api/v1/search/ \\
  -H "Authorization: Bearer YOUR_API_KEY" \\
  -H "Content-Type: application/json" \\
  -d '{"query": "公司年假政策", "top_k": 5}'`}
                  </pre>
                </Card>
              </Space>
            ),
          },

          // ===== 偏好设置选项卡 =====
          {
            key: 'preferences',
            label: (
              <span>
                <SettingOutlined style={{ marginRight: 6 }} />
                偏好设置
              </span>
            ),
            children: (
              <Card title="系统偏好" style={{ borderRadius: 8 }}>
                <Space direction="vertical" size={16} style={{ width: '100%' }}>
                  {/* 对话偏好 */}
                  <div style={{ maxWidth: 480 }}>
                    <Divider orientation="left" plain>对话偏好</Divider>

                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
                      <div>
                        <Text>上下文轮数</Text>
                        <br />
                        <Text type="secondary" style={{ fontSize: 12 }}>
                          对话中保留的最近消息轮数
                        </Text>
                      </div>
                      <InputNumber min={1} max={20} defaultValue={5} style={{ width: 80 }} />
                    </div>

                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
                      <div>
                        <Text>检索结果数量</Text>
                        <br />
                        <Text type="secondary" style={{ fontSize: 12 }}>
                          每次检索返回的相关文档块数量
                        </Text>
                      </div>
                      <InputNumber min={3} max={50} defaultValue={10} style={{ width: 80 }} />
                    </div>

                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <div>
                        <Text>显示来源标注</Text>
                        <br />
                        <Text type="secondary" style={{ fontSize: 12 }}>
                          在回答中显示引用的文档来源
                        </Text>
                      </div>
                      <Switch defaultChecked />
                    </div>
                  </div>

                  {/* 界面偏好 */}
                  <div style={{ maxWidth: 480 }}>
                    <Divider orientation="left" plain>界面偏好</Divider>

                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <div>
                        <Text>消息 Enter 发送</Text>
                        <br />
                        <Text type="secondary" style={{ fontSize: 12 }}>
                          按 Enter 键发送消息（关闭后使用 Ctrl+Enter）
                        </Text>
                      </div>
                      <Switch defaultChecked />
                    </div>
                  </div>
                </Space>
              </Card>
            ),
          },

          // ===== 关于选项卡 =====
          {
            key: 'about',
            label: (
              <span>
                <InfoCircleOutlined style={{ marginRight: 6 }} />
                关于
              </span>
            ),
            children: (
              <Card style={{ borderRadius: 8 }}>
                <div style={{ textAlign: 'center', padding: '20px 0' }}>
                  <Title level={3} style={{ margin: 0 }}>
                    知问 KnowQuery
                  </Title>
                  <Text type="secondary" style={{ fontSize: 16 }}>
                    企业智能知识库
                  </Text>
                </div>

                <Divider />

                <Descriptions column={1} size="small" style={{ maxWidth: 400, margin: '0 auto' }}>
                  <Descriptions.Item label="版本号">v0.1.0 (MVP)</Descriptions.Item>
                  <Descriptions.Item label="技术栈">React + Ant Design + Vite</Descriptions.Item>
                  <Descriptions.Item label="RAG 引擎">BGE Embedding + DeepSeek-V3</Descriptions.Item>
                  <Descriptions.Item label="向量数据库">pgvector (PostgreSQL)</Descriptions.Item>
                  <Descriptions.Item label="部署方式">私有化部署 / Docker</Descriptions.Item>
                </Descriptions>

                <Divider />

                <div style={{ textAlign: 'center', color: '#bbb', fontSize: 12 }}>
                  <Paragraph type="secondary" style={{ fontSize: 12 }}>
                    知问基于 RAG（检索增强生成）技术，将企业文档智能索引后，
                    <br />
                    通过自然语言对话的方式为您提供准确、及时的答案。
                  </Paragraph>
                  <Text type="secondary" style={{ fontSize: 12 }}>
                    © 2026 知问 · 企业知识库 &mdash; All Rights Reserved
                  </Text>
                </div>
              </Card>
            ),
          },
        ]}
      />
    </div>
  )
}
