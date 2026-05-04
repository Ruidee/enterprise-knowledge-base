/**
 * 知问 KnowQuery — 前端路由与布局
 * 管理所有页面路由和全局布局
 */

import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuthStore } from './hooks/useAuth'
import Layout from './components/Layout'
import LoginPage from './routes/LoginPage'
import RegisterPage from './routes/RegisterPage'
import ChatPage from './routes/ChatPage'
import KnowledgePage from './routes/KnowledgePage'
import UploadPage from './routes/UploadPage'
import SearchPage from './routes/SearchPage'
import SettingsPage from './routes/SettingsPage'

/**
 * 登录态守卫组件
 * 未登录用户访问需要认证的页面时自动跳转到登录页
 */
function PrivateRoute({ children }: { children: React.ReactNode }) {
  const { isAuthenticated } = useAuthStore()

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />
  }

  return <>{children}</>
}

export default function App() {
  return (
    <Routes>
      {/* 公开路由（无需登录） */}
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />

      {/* 需要登录的路由 */}
      <Route
        path="/"
        element={
          <PrivateRoute>
            <Layout />
          </PrivateRoute>
        }
      >
        <Route index element={<ChatPage />} />
        <Route path="knowledge" element={<KnowledgePage />} />
        <Route path="knowledge/upload" element={<UploadPage />} />
        <Route path="search" element={<SearchPage />} />
        <Route path="settings" element={<SettingsPage />} />
      </Route>

      {/* 兜底：未匹配路由重定向到首页 */}
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}
