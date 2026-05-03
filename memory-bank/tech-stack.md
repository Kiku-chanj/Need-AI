# NeedAI 技术栈推荐

## 核心理念

**简单优先，最小依赖** — 选择能够完成任务的、最轻量的技术方案，避免过度设计。

---

## 1. 技术栈总览

| 层级 | 推荐技术 | 备选 | 说明 |
|------|----------|------|------|
| **前端框架** | React 18 + Vite | Vue / Next.js | 上手简单，生态成熟 |
| **UI 组件库** | shadcn/ui + Tailwind CSS | Ant Design | 轻量、可定制、无依赖锁死 |
| **后端框架** | FastAPI | Flask | 异步优先、自动 API 文档 |
| **ORM** | SQLAlchemy 2.0 (aiosqlite) | raw SQL | 类型安全、异步支持 |
| **数据验证** | Pydantic v2 | - | FastAPI 内置，类型推导 |
| **爬虫** | httpx + BeautifulSoup | Playwright | 轻量快速，90% 场景够用 |
| **AI SDK** | anthropic SDK | - | 官方支持，稳定可靠 |
| **任务队列** | FastAPI BackgroundTasks | - | 无需额外服务 |
| **数据库** | SQLite | PostgreSQL | 零配置，适合个人项目 |

---

## 2. 详细选型理由

### 2.1 前端

```
React 18 + Vite + Tailwind CSS + shadcn/ui
```

**为什么不用 Next.js？**
- MVP 阶段不需要 SSR/SEO
- 单页面应用足够，后端 API 分离
- 减少学习成本和部署复杂度

**为什么用 shadcn/ui 而不是 Ant Design？**
- 组件代码直接复制到项目中，无第三方依赖
- Tailwind CSS 样式可控，不会有 Ant Design 的样式冲突
- 按需引入，不打包无用代码

### 2.2 后端

```
FastAPI + SQLAlchemy 2.0 + Pydantic v2 + aiosqlite
```

**FastAPI 优势：**
- 自动生成 OpenAPI/Swagger 文档，开发调试方便
- 原生异步支持，与 httpx、aiosqlite 完美配合
- 类型提示完整，IDE 支持好

**aiosqlite（异步 SQLite）：**
- 所有数据库操作非阻塞
- 不需要额外服务进程
- 数据量小于 10 万条记录时性能无压力

### 2.3 爬虫策略

```
httpx (异步 HTTP) + BeautifulSoup (HTML 解析)
```

**为什么不用 Playwright？**
- 安装依赖重（Chromium ~150MB）
- 资源消耗大（每个实例 ~100MB 内存）
- httpx + BS4 覆盖 90% 场景

**什么时候用 Playwright？**
- 目标站使用强反爬（JS 混淆、SPA 动态渲染）
- 小红书、微博在反爬加剧时作为降级方案

### 2.4 AI 集成

```
anthropic SDK (官方 Python 库)
```

**为什么不使用 LangChain / LiteLLM？**
- MVP 阶段功能简单，直接调用即可
- 减少抽象层，降低出问题时排查难度
- Token 消耗清晰可控

---

## 3. 最终依赖清单

### 3.1 后端 (Python 3.11+)

```txt
# requirements.txt
fastapi==0.115.*
uvicorn[standard]==0.30.*
sqlalchemy==2.0.*
aiosqlite==0.20.*
pydantic==2.9.*
pydantic-settings==2.5.*
httpx==0.27.*
beautifulsoup4==4.12.*
anthropic==0.38.*
python-multipart==0.0.9
```

### 3.2 前端 (Node 18+)

```json
// package.json
{
  "dependencies": {
    "react": "^18.3",
    "react-dom": "^18.3",
    "react-router-dom": "^6.26",
    "@tanstack/react-query": "^5.56",
    "axios": "^1.7",
    "recharts": "^2.12",
    "lucide-react": "^0.446",
    "clsx": "^2.1",
    "tailwind-merge": "^2.5"
  },
  "devDependencies": {
    "vite": "^5.4",
    "@vitejs/plugin-react": "^4.3",
    "tailwindcss": "^3.4",
    "autoprefixer": "^10.4",
    "postcss": "^8.4",
    "typescript": "^5.5",
    "@types/react": "^18.3",
    "@types/react-dom": "^18.3"
  }
}
```

---

## 4. 架构简化说明

### 4.1 不引入的技术

| 未采用 | 原因 |
|--------|------|
| Redis | 个人项目数据量小，SQLite 缓存足够 |
| Celery / RQ | FastAPI BackgroundTasks 满足异步需求 |
| Nginx | Docker Compose 直接暴露端口即可 |
| Docker 多阶段构建 | 单阶段构建足够简单 |
| CI/CD | 个人项目手动部署可接受 |

### 4.2 最终部署架构

```
                    ┌─────────────────┐
                    │   用户浏览器     │
                    └────────┬────────┘
                             │ HTTP
                             ▼
                    ┌─────────────────┐
                    │  Docker Compose  │
                    │                 │
                    │  ┌───────────┐  │
                    │  │  Frontend │  │ :3000
                    │  └─────┬─────┘  │
                    │        │         │
                    │        ▼         │
                    │  ┌───────────┐   │
                    │  │  Backend  │   │ :8000
                    │  └─────┬─────┘   │
                    │        │         │
                    │        ▼         │
                    │  ┌───────────┐   │
                    │  │  SQLite   │   │
                    │  │  needai.db│   │
                    │  └───────────┘   │
                    └─────────────────┘
```

**仅有 2 个容器**：
- `frontend`：React 构建产物（纯静态文件）
- `backend`：FastAPI 应用 + SQLite 数据库文件

---

## 5. 开发环境快速启动

```bash
# 克隆项目
git clone https://github.com/xxx/NeedAI.git
cd NeedAI

# 后端
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# 前端 (新终端)
cd frontend
npm install
npm run dev
```

---

## 6. 技术栈决策记录

| 日期 | 决策 | 理由 |
|------|------|------|
| 2026-05-03 | React + Vite | 成熟生态，快速开发 |
| 2026-05-03 | shadcn/ui + Tailwind | 轻量、可控、无锁死 |
| 2026-05-03 | FastAPI + aiosqlite | 异步优先，零配置 |
| 2026-05-03 | httpx + BeautifulSoup | 轻量爬虫，满足 MVP |
| 2026-05-03 | SQLite | 个人项目足够，无需运维 |

---

*文档版本: v1.0*
*最后更新: 2026-05-03*
