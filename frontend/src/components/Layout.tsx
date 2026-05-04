/**
 * ============================================
 * 组件：Layout（布局组件）
 * 功能：应用的整体布局框架
 * 包含：顶部导航栏 + 侧边会话列表 + 右侧内容区
 * 使用 Ant Design Layout、Menu 组件实现
 * ============================================
 */
import { useState, useEffect } from 'react'
import { Outlet, useNavigate, useLocation } from 'react-router-dom'
import { Layout as AntLayout, Menu, Button, Dropdown, Avatar, Typography } from 'antd'
import {
  MessageOutlined,
  FolderOutlined,
  SearchOutlined,
  SettingOutlined,
  PlusOutlined,
  UserOutlined,
  LogoutOutlined,
  MenuFoldOutlined,
  MenuUnfoldOutlined,
} from '@ant-design/icons'
import { useAuthStore } from '../hooks/useAuth'
import { useChatStore } from '../hooks/useChat'

const { Header, Sider, Content } = AntLayout
const { Text } = Typography

/**
 * 顶部导航栏的导航项配置
 * 定义路由路径、显示名称和对应图标
 */
const navItems = [
  { key: '/', label: '首页', icon: <MessageOutlined /> },
  { key: '/knowledge', label: '知识库', icon: <FolderOutlined /> },
  { key: '/search', label: '搜索', icon: <SearchOutlined /> },
]

/**
 * Layout 组件 — 应用主布局
 * 包含顶部导航、左侧会话列表（首页时显示）、内容出口
 */
export default function Layout() {
  const navigate = useNavigate()
  const location = useLocation()

  // 认证状态
  const { user, logout } = useAuthStore()
  // 对话状态
  const { sessions, currentSessionId, loadSessions, createSession, selectSession } = useChatStore()

  // 侧边栏折叠状态（仅在首页对话页显示会话列表时可用）
  const [collapsed, setCollapsed] = useState(false)
  // 是否显示侧边栏（仅在首页路由时显示会话列表）
  const showSider = location.pathname === '/'

  /**
   * 加载会话列表
   */
  useEffect(() => {
    if (location.pathname === '/') {
      loadSessions()
    }
  }, [location.pathname, loadSessions])

  /**
   * 处理用户退出登录
   */
  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  /**
   * 下拉菜单项配置（用户头像点击后显示）
   */
  const userMenuItems = [
    {
      key: 'settings',
      icon: <SettingOutlined />,
      label: '设置',
      onClick: () => navigate('/settings'),
    },
    { type: 'divider' as const },
    {
      key: 'logout',
      icon: <LogoutOutlined />,
      label: '退出登录',
      onClick: handleLogout,
    },
  ]

  /**
   * 创建新的对话会话
   */
  const handleNewSession = async () => {
    try {
      await createSession()
      navigate('/')
    } catch {
      // 创建失败时静默处理
    }
  }

  /**
   * 格式化时间显示
   * 今天显示时间，昨天显示"昨天"，更早显示日期
   */
  const formatTime = (dateStr: string): string => {
    const date = new Date(dateStr)
    const now = new Date()
    const diffMs = now.getTime() - date.getTime()
    const diffHours = Math.floor(diffMs / (1000 * 60 * 60))

    if (diffHours < 1) return '刚刚'
    if (diffHours < 24) return `${diffHours} 小时前`
    if (diffHours < 48) return '昨天'
    return date.toLocaleDateString('zh-CN', { month: 'short', day: 'numeric' })
  }

  return (
    <AntLayout style={{ minHeight: '100vh', background: '#fff' }}>
      {/* ===== 顶部导航栏 ===== */}
      <Header
        style={{
          height: 56,
          padding: '0 24px',
          background: '#fff',
          borderBottom: '1px solid #e8e8e8',
          display: 'flex',
          alignItems: 'center',
          position: 'sticky',
          top: 0,
          zIndex: 100,
        }}
      >
        {/* 折叠按钮（仅在对话页显示） */}
        {showSider && (
          <Button
            type="text"
            icon={collapsed ? <MenuUnfoldOutlined /> : <MenuFoldOutlined />}
            onClick={() => setCollapsed(!collapsed)}
            style={{ marginRight: 16, fontSize: 16, color: '#666' }}
          />
        )}

        {/* 产品 Logo 和名称 */}
        <Text strong style={{ fontSize: 20, color: '#1a1a1a', marginRight: 40, cursor: 'pointer' }} onClick={() => navigate('/')}>
          知问
        </Text>

        {/* 主导航菜单 */}
        <Menu
          mode="horizontal"
          selectedKeys={[location.pathname]}
          items={navItems}
          onClick={({ key }) => navigate(key)}
          style={{ flex: 1, border: 'none', background: 'transparent', minWidth: 0 }}
        />

        {/* 用户头像和下拉菜单 */}
        <Dropdown menu={{ items: userMenuItems }} placement="bottomRight">
          <div style={{ cursor: 'pointer', display: 'flex', alignItems: 'center', gap: 8 }}>
            <Avatar
              size={32}
              icon={<UserOutlined />}
              style={{ backgroundColor: '#1677ff' }}
            >
              {user?.display_name?.charAt(0)}
            </Avatar>
            <Text style={{ color: '#666', fontSize: 14 }}>{user?.display_name || '用户'}</Text>
          </div>
        </Dropdown>
      </Header>

      <AntLayout style={{ background: '#fff' }}>
        {/* ===== 左侧会话列表（仅在首页显示） ===== */}
        {showSider && (
          <Sider
            width={280}
            collapsedWidth={0}
            collapsed={collapsed}
            trigger={null}
            style={{
              background: '#fafafa',
              borderRight: '1px solid #e8e8e8',
              overflow: 'auto',
            }}
          >
            {/* 新建会话按钮 */}
            <div style={{ padding: '16px 16px 12px' }}>
              <Button
                type="primary"
                block
                icon={<PlusOutlined />}
                onClick={handleNewSession}
                style={{ borderRadius: 6, height: 40 }}
              >
                新建对话
              </Button>
            </div>

            {/* 会话列表标题 */}
            <div style={{ padding: '0 16px 8px' }}>
              <Text type="secondary" style={{ fontSize: 12 }}>对话历史</Text>
            </div>

            {/* 会话列表 */}
            <div style={{ padding: '0 8px' }}>
              {sessions.map((session) => (
                <div
                  key={session.id}
                  onClick={() => selectSession(session.id)}
                  style={{
                    padding: '10px 12px',
                    borderRadius: 6,
                    cursor: 'pointer',
                    marginBottom: 2,
                    background: session.id === currentSessionId ? '#e6f4ff' : 'transparent',
                    transition: 'background 0.2s',
                  }}
                  onMouseEnter={(e) => {
                    if (session.id !== currentSessionId) {
                      e.currentTarget.style.background = '#f0f0f0'
                    }
                  }}
                  onMouseLeave={(e) => {
                    if (session.id !== currentSessionId) {
                      e.currentTarget.style.background = 'transparent'
                    }
                  }}
                >
                  <div style={{ fontSize: 14, color: '#333', fontWeight: session.id === currentSessionId ? 500 : 400, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                    {session.title || '新对话'}
                  </div>
                  <div style={{ fontSize: 12, color: '#999', marginTop: 2 }}>
                    {formatTime(session.updated_at || session.created_at)}
                  </div>
                </div>
              ))}

              {/* 无会话时的提示 */}
              {sessions.length === 0 && (
                <div style={{ textAlign: 'center', padding: 32, color: '#bbb', fontSize: 13 }}>
                  暂无对话记录
                </div>
              )}
            </div>
          </Sider>
        )}

        {/* ===== 主内容区 ===== */}
        <Content style={{ background: '#fff', overflow: 'auto' }}>
          <Outlet />
        </Content>
      </AntLayout>
    </AntLayout>
  )
}
