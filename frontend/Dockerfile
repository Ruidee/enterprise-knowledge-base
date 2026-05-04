# ============================================
# 知问 KnowQuery — 前端 Dockerfile
# 多阶段构建：构建阶段 + 生产运行阶段
# ============================================

# ---- 构建阶段 ----
FROM node:20-alpine AS build

WORKDIR /app

# 安装依赖
COPY package.json package-lock.json* ./
RUN npm ci

# 复制源码并构建
COPY . .
RUN npm run build

# ---- 生产运行阶段 ----
FROM nginx:stable-alpine

# 复制构建产物到 Nginx 静态目录
COPY --from=build /app/dist /usr/share/nginx/html

# 复制 Nginx 配置（如果存在）
# COPY nginx.conf /etc/nginx/conf.d/default.conf

# 健康检查
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD wget -qO- http://localhost:80/ || exit 1

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
