# Architecture

## 项目结构

```
NeedAI/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI 入口，CORS，路由注册
│   │   ├── core/               # 核心基础设施
│   │   │   ├── config.py       # 环境变量配置（Pydantic Settings）
│   │   │   └── database.py     # SQLite 异步连接（aiosqlite + SQLAlchemy）
│   │   ├── models/              # SQLAlchemy ORM 模型
│   │   │   ├── task.py         # 搜索任务（1:1 RawData, 1:1 AnalysisResult）
│   │   │   ├── raw_data.py     # 采集的原始数据
│   │   │   └── analysis_result.py  # AI 分析结果
│   │   ├── schemas/            # Pydantic 数据验证
│   │   │   ├── task.py         # TaskCreate/Response/Status + ErrorResponse
│   │   │   └── result.py       # 完整热榜结构（HotTopic/HotCategory/Summary/AIAnalysis）
│   │   ├── services/           # 业务逻辑（Phase 2+）
│   │   │   └── collector/      # 平台采集器
│   │   └── tasks/              # 异步任务（FastAPI BackgroundTasks）
│   ├── requirements.txt        # Python 依赖
│   └── Dockerfile              # 后端容器
├── frontend/                   # React 应用（Phase 4）
├── data/                      # SQLite 数据库文件
├── docker-compose.yml          # 容器编排
└── .env.example               # 环境变量模板
```

---

## 核心模块说明

### 1. 配置层 (`app/core/`)

**config.py**
- 使用 `pydantic-settings` 管理环境变量
- `DATABASE_URL`：SQLite 路径，默认 `sqlite+aiosqlite:///./data/needai.db`
- `ANTHROPIC_API_KEY`：Claude API 密钥（必填）
- `LOG_LEVEL`：日志级别，默认 INFO

**database.py**
- `create_async_engine()`：创建异步 SQLite 引擎
- `AsyncSessionLocal`：会话工厂，用于依赖注入
- `Base`：所有模型的 declarative base
- `get_db()`：FastAPI 依赖，生成异步数据库会话
- `init_db()`：启动时调用 `Base.metadata.create_all()` 创建表

**关键设计**：使用 `aiosqlite` 而非 `sqlite3`，所有 DB 操作都是 async/await，避免阻塞事件循环。

---

### 2. 模型层 (`app/models/`)

**Task 模型**
```
tasks
├── id (PK, UUID)
├── keyword (索引) - 搜索关键词
├── platforms (JSON) - 目标平台列表
├── status - pending/running/completed/failed
├── created_at
└── completed_at
```

**RawData 模型**
```
raw_data
├── id (PK, UUID)
├── task_id (FK → tasks.id, 索引)
├── platform - xhs/weibo/github
├── content - 原始内容
├── author - 作者
├── likes, comments, shares - 互动数据
├── publish_time - 发布时间
└── collected_at - 采集时间
```

**AnalysisResult 模型**
```
analysis_results
├── id (PK, UUID)
├── task_id (FK → tasks.id, 唯一索引)
├── category - 分类名称
├── hot_topics (JSON) - 热点列表
├── pain_points (JSON) - 痛点列表
├── suggestions (JSON) - 建议列表
└── created_at
```

**关系**：
- `Task.raw_data`：一对多（一个任务可采集多条数据）
- `Task.analysis_result`：一对一（一个任务只有一个分析结果）

---

### 3. Schema 层 (`app/schemas/`)

**task.py**
- `TaskCreate`：创建任务请求（keyword, platforms, options）
- `TaskResponse`：创建任务响应（task_id, status, created_at）
- `TaskStatus`：任务状态查询响应（包含 progress 字典）
- `ErrorResponse`：统一错误格式 `{code, message, detail}`

**result.py**
- `HotTopic`：热点 `{title, heat_score, heat_level, evidence_count, examples}`
- `HotCategory`：分类 `{name, hot_topics[]}`
- `Summary`：热榜摘要 `{total_posts, hot_categories[]}`
- `PainPoint`：痛点 `{title, evidence[], severity}`
- `Suggestion`：建议 `{title, target_user, business_model, feasibility, competition}`
- `AIAnalysis`：AI 分析结果 `{pain_points[], suggestions[]}`
- `ResultResponse`：完整报告结构
- `VisualizationResponse`：可视化数据结构

---

### 4. 入口层 (`app/main.py`)

- `FastAPI()`：创建应用实例
- `CORSMiddleware`：仅允许 `http://localhost:3000`
- `startup` 事件：调用 `init_db()` 创建所有表
- `/health`：健康检查
- `/`：根路径，返回 API 信息

---

## 技术决策

| 决策 | 理由 |
|------|------|
| aiosqlite 而非 sqlite3 | 异步非阻塞，与 FastAPI 原生异步完美配合 |
| Pydantic Settings | 类型安全、自动环境变量解析、IDE 支持好 |
| SQLAlchemy 2.0 | 成熟 ORM，支持异步，declarative base 风格 |
| create_all() 而非 Alembic | MVP 阶段表结构简单，不需要 migration |
| JSON 列存储 | SQLite 原生 JSON 支持，灵活存储动态结构 |

---

## 后续扩展

- **services/collector/**：各平台采集器（WeiboCollector, XiaohongshuCollector）
- **services/ai_service.py**：Claude API 调用封装
- **services/analysis_service.py**：热榜生成、痛点识别、建议生成
- **tasks/collector_task.py**：后台采集任务
- **api/v1/**：正式 API 路由注册
