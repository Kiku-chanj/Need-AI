# NeedAI 产品设计文档

## 1. 产品概述

### 1.1 产品定位

NeedAI 是一款面向个人开发者和创业者的需求挖掘工具，通过聚合主流平台用户讨论数据，结合 AI 分析能力，快速识别市场痛点和创业机会。

### 1.2 核心价值

- **快速验证想法**：输入关键词/竞品，5 分钟内获取该领域用户真实需求
- **数据驱动决策**：基于真实用户讨论，而非主观判断
- **AI 智能分析**：LLM 提炼痛点、生成可执行建议

### 1.3 MVP 范围

| 功能 | MVP | 后期 |
|------|-----|------|
| 平台支持 | 小红书、微博 | 淘宝、京东、拼多多、GitHub |
| 数据采集 | 基础爬虫/API | 增量更新、实时监控 |
| 输入方式 | 关键词搜索 | 类别分析、竞品类比 |
| 输出形式 | 热榜列表 + AI 分析 | 可视化图表、定期推送 |
| AI 能力 | Claude 3.5 Sonnet | 多模型切换、批量分析 |

---

## 2. 系统架构

### 2.1 整体架构

```
┌─────────────────────────────────────────────────────────────┐
│                        前端 (React)                          │
│   http://localhost:3000                                      │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                     API 服务 (Python/FastAPI)                │
│   http://localhost:8000                                     │
│                                                              │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │  搜索模块  │  │  数据采集  │  │  AI 分析  │  │  报告生成 │   │
│  │          │  │  模块     │  │  模块     │  │  模块     │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
                    ┌──────────────────┐
                    │     SQLite       │
                    │    (本地文件)     │
                    └──────────────────┘
```

### 2.2 技术栈

| 层级 | 技术选型 | 说明 |
|------|----------|------|
| 前端 | React + Vite + Tailwind CSS + shadcn/ui | 轻量、可定制、无依赖锁死 |
| 后端 | Python 3.11+ / FastAPI | 高性能异步 API |
| 数据库 | SQLite | 轻量级，零配置，适合个人/小规模部署 |
| AI | Anthropic Claude API | 支持 Claude 3.5 Sonnet/Opus |
| 爬虫 | httpx + BeautifulSoup | 轻量快速，90% 场景够用（Playwright 作降级方案） |
| 部署 | Docker + Docker Compose / 一键脚本 | 灵活选择 |

### 2.3 目录结构

```
NeedAI/
├── backend/                      # 后端服务
│   ├── app/
│   │   ├── api/                  # API 路由
│   │   │   ├── v1/
│   │   │   │   ├── search.py     # 搜索相关接口
│   │   │   │   ├── analyze.py    # AI 分析接口
│   │   │   │   └── report.py     # 报告生成接口
│   │   │   └── deps.py           # 依赖注入
│   │   ├── core/                 # 核心配置
│   │   │   ├── config.py         # 配置管理
│   │   │   ├── security.py       # 安全相关
│   │   │   └── database.py       # 数据库连接
│   │   ├── models/               # 数据模型 (SQLAlchemy)
│   │   │   ├── user.py
│   │   │   ├── task.py
│   │   │   └── result.py
│   │   ├── schemas/              # Pydantic 模型
│   │   │   ├── search.py
│   │   │   ├── analyze.py
│   │   │   └── report.py
│   │   ├── services/             # 业务逻辑
│   │   │   ├── search_service.py
│   │   │   ├── collector/        # 数据采集
│   │   │   │   ├── base.py       # 采集基类
│   │   │   │   ├── xhs.py        # 小红书
│   │   │   │   ├── weibo.py      # 微博
│   │   │   │   └── github.py     # GitHub
│   │   │   ├── ai_service.py     # AI 分析服务
│   │   │   └── report_service.py # 报告生成
│   │   ├── tasks/                # 异步任务 (FastAPI BackgroundTasks)
│   │   │   └── collector_task.py # 采集任务
│   │   └── main.py               # FastAPI 入口
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                     # 前端应用
│   ├── src/
│   │   ├── api/                  # API 调用
│   │   ├── components/           # 公共组件
│   │   ├── pages/                # 页面
│   │   │   ├── Search/           # 搜索页
│   │   │   ├── Results/          # 结果页
│   │   │   └── History/          # 历史记录
│   │   ├── hooks/                # 自定义 Hooks
│   │   ├── stores/               # 状态管理
│   │   ├── styles/               # 全局样式
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml            # 编排文件
├── .env.example                  # 环境变量示例
└── README.md
```

---

## 3. 功能模块设计

### 3.1 搜索模块

#### 3.1.1 输入形式

| 输入类型 | 说明 | 示例 |
|----------|------|------|
| 关键词 | 核心搜索词 | "在线教育"、"健身App" |
| 类别 | 预定义分类 | 电商、教育、社交、医疗 |
| 竞品/类似产品 | 类比分析 | 输入 "多邻国" 分析语言学习需求 |

#### 3.1.2 搜索流程

```
用户输入 → 参数校验 → 任务创建 → 异步采集 → AI 分析 → 结果存储 → 前端展示
```

### 3.2 数据采集模块

#### 3.2.1 小红书 (xhs)

| 项目 | 说明 |
|------|------|
| 采集方式 | Playwright 模拟搜索 |
| 数据字段 | 笔记标题、内容摘要、点赞数、评论数、发布时间 |
| 采集数量 | 每次任务 50-100 条 |
| 反爬策略 | 请求间隔 2-5s，IP 轮换 |

#### 3.2.2 微博 (weibo)

| 项目 | 说明 |
|------|------|
| 采集方式 | 微博搜索 API / 页面抓取 |
| 数据字段 | 微博内容、转发数、评论数、点赞数、发布时间 |
| 采集数量 | 每次任务 100-200 条 |
| 反爬策略 | Cookie 轮换、请求限速 |

#### 3.2.3 GitHub (后期)

| 项目 | 说明 |
|------|------|
| 采集方式 | GitHub API |
| 数据字段 | Issue 标题、内容、Star 数、评论数 |
| 采集数量 | 按关键词限制返回数量 |

### 3.3 AI 分析模块

#### 3.3.1 分析流程

```
原始数据 → 数据清洗 → 格式转换 → Prompt 构建 → Claude API → 解析结果 → 存储展示
```

#### 3.3.2 Prompt 设计

**痛点识别 Prompt (示例)**：

```
你是一个专业的市场分析师。请根据以下用户讨论数据，识别并总结用户的主要需求和痛点。

要求：
1. 提取 5-10 个高频痛点
2. 每个痛点附带 2-3 个原始证据（原文摘要）
3. 按痛点严重程度/出现频率排序
4. 用中文回答
5. **必须以 JSON 格式返回**，格式如下：
{
  "pain_points": [
    {"title": "痛点标题", "evidence": ["证据1", "证据2"], "severity": "高/中/低"}
  ]
}

数据：
{user_data}
```

**创业建议 Prompt (示例)**：

```
基于以下痛点分析，提供 3-5 个创业/产品方向建议。

要求：
1. 每个建议说明：解决的问题、目标用户、简单商业模式
2. 评估可行性和竞争程度（低/中/高）
3. 用中文回答，简洁明了
4. **必须以 JSON 格式返回**，格式如下：
{
  "suggestions": [
    {"title": "建议标题", "target_user": "目标用户", "business_model": "商业模式", "feasibility": "低/中/高", "competition": "低/中/高"}
  ]
}

痛点分析：
{pain_points}
```

#### 3.3.3 多模型支持

```python
# ai_service.py
class AIService:
    def __init__(self, model: str = "claude-3-5-sonnet-20241022"):
        self.model = model

    async def analyze(self, prompt: str) -> str:
        # 调用 Claude API
        pass

    async def batch_analyze(self, prompts: list) -> list:
        # 批量分析
        pass
```

### 3.4 热榜生成模块

#### 3.4.1 热榜结构

```json
{
  "task_id": "xxx",
  "created_at": "2026-05-03T10:00:00Z",
  "keyword": "在线教育",
  "platforms": ["xhs", "weibo"],
  "summary": {
    "total_posts": 1500,
    "hot_categories": [
      {
        "name": "课程质量",
        "hot_topics": [
          {
            "title": "师资水平参差不齐",
            "heat_score": 95,
            "heat_level": "高",
            "evidence_count": 320,
            "examples": ["原始数据示例1", "原始数据示例2"]
          }
        ]
      }
    ]
  },
  "ai_analysis": {
    "pain_points": [...],
    "suggestions": [...]
  }
}
```

#### 3.4.2 热度分计算规则

热度分计算采用**两步走**策略：

1. **基础热度公式**：
   ```
   heat_score = likes * 1 + comments * 2 + shares * 3
   ```

2. **AI 多维增强**：
   调用 Claude 对基础热度进行加权分析，综合考虑以下维度：
   - **内容原创性**：转发比例低的帖子加权更高
   - **时间衰减**：越新的内容权重越高（近期热点）
   - **内容深度**：评论长度、互动质量
   - **平台差异**：不同平台的传播系数（小红书 1.2、微博 1.0）

   输出：`heat_score`（0-100）和 `heat_level`（高/中/低）

### 3.5 可视化模块

| 图表类型 | 用途 |
|----------|------|
| 饼图 | 痛点类型分布 |
| 柱状图 | 各平台数据量对比 |
| 折线图 | 热度随时间变化趋势 |
| 词云图 | 高频关键词可视化 |
| 思维导图 | 需求分类结构化展示 |

---

## 4. API 设计

### 4.1 搜索任务接口

```
POST /api/v1/search/create
```

Request:
```json
{
  "keyword": "在线教育",
  "platforms": ["xhs", "weibo"],
  "options": {
    "days": 30,
    "limit": 100
  }
}
```

Response:
```json
{
  "task_id": "task_abc123",
  "status": "pending",
  "created_at": "2026-05-03T10:00:00Z"
}
```

### 4.2 任务状态查询

```
GET /api/v1/search/{task_id}/status
```

Response:
```json
{
  "task_id": "task_abc123",
  "status": "completed",
  "progress": {
    "xhs": {"collected": 80, "total": 100},
    "weibo": {"collected": 150, "total": 200}
  }
}
```

### 4.3 获取热榜结果

```
GET /api/v1/report/{task_id}
```

### 4.4 获取可视化数据

```
GET /api/v1/visualization/{task_id}
```

### 4.5 错误响应格式

所有 API 错误统一返回以下格式：

```json
{
  "code": "ERROR_CODE",
  "message": "错误信息描述",
  "detail": "详细信息（可选）"
}
```

**错误码规范**：

| HTTP 状态码 | code | 说明 |
|-------------|------|------|
| 400 | `INVALID_PARAM` | 参数错误 |
| 404 | `TASK_NOT_FOUND` | 任务不存在 |
| 422 | `VALIDATION_ERROR` | Pydantic 验证失败 |
| 500 | `INTERNAL_ERROR` | 服务器内部错误 |
| 503 | `SERVICE_UNAVAILABLE` | 服务不可用（外部 API 超时等） |

---

## 5. 数据模型

### 5.1 Task (搜索任务)

| 字段 | 类型 | 说明 |
|------|------|------|
| id | VARCHAR(36) | 主键 UUID |
| keyword | VARCHAR(255) | 搜索关键词 |
| platforms | JSON | 目标平台列表 |
| status | ENUM | pending/running/completed/failed |
| created_at | DATETIME | 创建时间 |
| completed_at | DATETIME | 完成时间 |

### 5.2 RawData (原始数据)

| 字段 | 类型 | 说明 |
|------|------|------|
| id | VARCHAR(36) | 主键 UUID |
| task_id | VARCHAR(36) | 关联任务 ID |
| platform | VARCHAR(20) | 平台标识 |
| content | TEXT | 原始内容 |
| author | VARCHAR(100) | 作者 |
| likes | INT | 点赞数 |
| comments | INT | 评论数 |
| publish_time | DATETIME | 发布时间 |
| collected_at | DATETIME | 采集时间 |

### 5.3 AnalysisResult (分析结果)

| 字段 | 类型 | 说明 |
|------|------|------|
| id | VARCHAR(36) | 主键 UUID |
| task_id | VARCHAR(36) | 关联任务 ID |
| category | VARCHAR(100) | 分类名称 |
| hot_topics | JSON | 热点列表 |
| pain_points | JSON | 痛点列表 |
| suggestions | JSON | 建议列表 |
| created_at | DATETIME | 创建时间 |

---

## 6. 用户界面设计

### 6.1 页面结构

```
┌─────────────────────────────────────────────────────────┐
│  Header: Logo + 导航 + 设置入口                          │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  ┌─────────────────────────────────────────────────────┐│
│  │            搜索区域                                  ││
│  │  [输入关键词...] [选择平台 ▼] [开始分析]              ││
│  └─────────────────────────────────────────────────────┘│
│                                                          │
│  ┌─────────────────────────────────────────────────────┐│
│  │            任务进度 (当任务运行时显示)                ││
│  │  ████████████░░░░  67%  小红书:80/100  微博:134/200  ││
│  └─────────────────────────────────────────────────────┘│
│                                                          │
│  ┌─────────────────────────────────────────────────────┐│
│  │            热榜展示区域                              ││
│  │                                                      ││
│  │  分类1 ────── 热点1 ★95                             ││
│  │           ────── 热点2 ★82                           ││
│  │           ────── 热点3 ★76                           ││
│  │                                                      ││
│  │  分类2 ────── 热点1 ★88                             ││
│  │           ...                                        ││
│  └─────────────────────────────────────────────────────┘│
│                                                          │
│  ┌─────────────────────────────────────────────────────┐│
│  │            AI 分析结果                               ││
│  │                                                      ││
│  │  💡 痛点1: 师资水平参差不齐                          ││
│  │     证据: 多名用户反映...                            ││
│  │                                                      ││
│  │  💡 创业建议: 开发师资审核工具...                    ││
│  └─────────────────────────────────────────────────────┘│
│                                                          │
│  ┌─────────────────────────────────────────────────────┐│
│  │            可视化图表                                ││
│  │  [平台分布饼图] [热度趋势折线图] [词云图]             ││
│  └─────────────────────────────────────────────────────┘│
│                                                          │
├─────────────────────────────────────────────────────────┤
│  Footer: 历史记录 | 导出报告 | 帮助                       │
└─────────────────────────────────────────────────────────┘
```

### 6.2 页面说明

| 页面 | 路由 | 说明 |
|------|------|------|
| 首页/搜索 | `/` | 关键词输入 + 平台选择 + 启动分析 |
| 结果页 | `/results/:task_id` | 热榜 + AI 分析 + 可视化 |
| 历史记录 | `/history` | 历史任务列表 + 重新加载 |

---

## 7. 部署方案

### 7.1 Docker Compose 配置 (轻量版)

```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=sqlite:///./data/needai.db
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
    volumes:
      - ./data:/app/data

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    depends_on:
      - backend

volumes:
  data:
```

### 7.2 环境变量

```bash
# .env
ANTHROPIC_API_KEY=sk-ant-xxxxx
DATABASE_URL=sqlite:///./data/needai.db
LOG_LEVEL=INFO
```

### 7.3 一键部署脚本

```bash
#!/bin/bash
# deploy.sh

set -e

# 1. 复制环境变量
cp .env.example .env

# 2. 创建数据目录
mkdir -p data

# 3. 启动服务
docker-compose up -d --build

echo "部署完成！访问 http://localhost:3000"
```

---

## 8. MVP 里程碑

### Phase 1: 基础框架 (预计 1 周)
- [ ] 项目脚手架搭建 (FastAPI + React)
- [ ] 数据库模型设计与迁移 (SQLite)
- [ ] Docker / Docker Compose 配置
- [ ] 基础 API 路由框架

### Phase 2: 数据采集 (预计 1 周)
- [ ] 小红书采集模块
- [ ] 微博采集模块
- [ ] 后台任务集成 (FastAPI BackgroundTasks)
- [ ] 数据存储与查询

### Phase 3: AI 分析 (预计 3-5 天)
- [ ] Anthropic Claude API 集成
- [ ] Prompt 模板设计
- [ ] 痛点识别流程实现
- [ ] 创业建议生成

### Phase 4: 前端展示 (预计 1 周)
- [ ] 搜索页面开发
- [ ] 结果展示页面
- [ ] 可视化图表集成
- [ ] 响应式布局适配

### Phase 5: 优化与测试 (预计 3 天)
- [ ] 反爬策略优化
- [ ] 错误处理与重试机制
- [ ] 基础性能优化
- [ ] 部署文档完善

---

## 9. 风险与应对

| 风险 | 级别 | 应对措施 |
|------|------|----------|
| 平台反爬加强 | 高 | 预留切换方案（Proxy/IP池），后期可考虑官方 API |
| API 成本超预期 | 中 | 设置调用上限，优化 Prompt 减少 token 消耗 |
| 数据质量问题 | 中 | 多源交叉验证，建立数据过滤规则 |
| Claude 响应不稳定 | 低 | 添加重试机制，支持降级策略 |

---

## 10. 后续迭代方向

| 优先级 | 功能 | 说明 |
|--------|------|------|
| P1 | 淘宝/京东支持 | 电商评论数据采集 |
| P1 | 定时任务 | 定期自动采集+推送 |
| P2 | GitHub 支持 | 技术社区需求挖掘 |
| P2 | 导出报告 | PDF/Word 格式导出 |
| P3 | 多模型切换 | OpenAI / 本地模型支持 |
| P3 | 趋势分析 | 需求热度时间序列预测 |

---

*文档版本: v1.0*
*最后更新: 2026-05-03*
