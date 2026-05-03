# NeedAI 实施计划

本文档为 AI 开发者提供分步实施指令。每个步骤小而具体，包含验证方法。

---

## 阶段 1：基础框架搭建

### 步骤 1.1：初始化后端项目结构

**任务**：
- 创建目录结构 `backend/app/`，包含 `api/`、`core/`、`models/`、`schemas/`、`services/`、`tasks/` 子目录
- 在 `backend/` 创建 `requirements.txt`，内容来自 memory-bank/tech-stack.md 第 3.1 节
- 在 `backend/app/` 创建 `__init__.py` 空文件，在每个子目录创建 `__init__.py`

**验证方法**：
- 执行 `find backend -type d` 确认目录结构存在
- 执行 `pip install -r backend/requirements.txt` 确认依赖可安装
- 执行 `python -c "import fastapi, sqlalchemy, pydantic, httpx, anthropic"` 确认所有包可导入

---

### 步骤 1.2：创建 FastAPI 入口文件

**任务**：
- 创建 `backend/app/main.py`，包含：
  - FastAPI 实例创建
  - CORS 中间件配置（允许 localhost:3000）
  - `/health` 健康检查端点返回 `{"status": "ok"}`
  - API 路由注册（预留 `/api/v1/` 路径）

**验证方法**：
- 启动服务 `uvicorn app.main:app --port 8000`
- 访问 `http://localhost:8000/health` 返回 `{"status": "ok"}`
- 访问 `http://localhost:8000/docs` 显示 Swagger UI

---

### 步骤 1.3：配置 SQLite 数据库连接

**任务**：
- 创建 `backend/app/core/config.py`，包含：
  - `DATABASE_URL` 环境变量读取，默认 `sqlite+aiosqlite:///./data/needai.db`
  - `ANTHROPIC_API_KEY` 环境变量读取（必填）
  - `LOG_LEVEL` 环境变量读取，默认 `INFO`
- 创建 `backend/app/core/database.py`，包含：
  - 异步 SessionLocal 工厂函数
  - 异步 engine 创建
  - `get_db()` 依赖注入函数
- 在项目根目录创建 `data/` 目录

**验证方法**：
- 执行 `python -c "from app.core.config import settings; print(settings.DATABASE_URL)"` 输出数据库 URL
- 执行 `python -c "from app.core.database import engine; print(engine)"` 输出 engine 对象
- 启动应用后，访问 `data/` 目录确认 `needai.db` 文件被创建

---

### 步骤 1.4：定义数据模型

**任务**：
- 创建 `backend/app/models/task.py`，包含 Task 模型（字段：id, keyword, platforms, status, created_at, completed_at）
- 创建 `backend/app/models/raw_data.py`，包含 RawData 模型（字段：id, task_id, platform, content, author, likes, comments, publish_time, collected_at）
- 创建 `backend/app/models/analysis_result.py`，包含 AnalysisResult 模型（字段：id, task_id, category, hot_topics, pain_points, suggestions, created_at）
- 所有模型使用 SQLAlchemy 2.0 风格（ declarative base、relationship）
- 在 `database.py` 的 `init_db()` 函数中调用 `Base.metadata.create_all()` 创建所有表（MVP 阶段不使用 Alembic）

**验证方法**：
- 执行 `python -c "from app.models.task import Task; from app.models.raw_data import RawData; from app.models.analysis_result import AnalysisResult; print('Models imported successfully')"`
- 启动应用后，在数据库中执行 `.tables` 确认三张表存在
- 执行 `python -c "from app.core.database import get_db; import asyncio; asyncio.run(list(get_db()))"` 确认数据库连接正常

---

### 步骤 1.5：定义 Pydantic Schema

**任务**：
- 创建 `backend/app/schemas/task.py`，包含：
  - `TaskCreate`（keyword: str, platforms: list[str], options: dict 可选）
  - `TaskResponse`（task_id: str, status: str, created_at: datetime）
  - `TaskStatus`（task_id: str, status: str, progress: dict）
- 创建 `backend/app/schemas/result.py`，包含 `ResultResponse`（完整的热榜结构，对应 memory-bank/design-document.md 3.4.1 节的热榜 JSON 结构）

**验证方法**：
- 执行 `python -c "from app.schemas.task import TaskCreate, TaskResponse, TaskStatus; print('Schemas imported successfully')"`
- 实例化 `TaskCreate(keyword='test', platforms=['xhs'])` 验证字段校验

---

### 步骤 1.6：创建 Docker 配置

**任务**：
- 创建 `backend/Dockerfile`：
  - 基于 `python:3.11-slim`
  - 设置工作目录 `/app`
  - 复制 `requirements.txt` 并安装依赖
  - 复制应用代码
  - 暴露端口 8000
  - 启动命令 `uvicorn app.main:app --host 0.0.0.0 --port 8000`
- 创建 `docker-compose.yml`（项目根目录）：
  - `backend` 服务：构建 backend/ 目录，端口 8000:8000，环境变量挂载
  - `frontend` 服务：预留位置（后续步骤添加）
  - 数据卷挂载 `data/`

**验证方法**：
- 执行 `docker build ./backend` 确认镜像构建成功
- 执行 `docker-compose up -d` 确认服务启动
- 访问 `http://localhost:8000/health` 确认后端可访问

---

## 阶段 2：数据采集模块

### 步骤 2.1：实现采集器基类

**任务**：
- 创建 `backend/app/services/collector/base.py`，定义抽象基类 `BaseCollector`：
  - 属性：`platform_name`（平台名称）
  - 方法：`collect(keyword: str, limit: int) -> list[RawData]`（异步，返回原始数据列表）
  - 方法：`_parse_response()`（私有，子类实现解析逻辑）
  - 方法：`_validate_response()`（验证响应状态）
- 所有采集器必须实现请求间隔控制（2-5 秒随机延迟）

**验证方法**：
- 执行 `python -c "from app.services.collector.base import BaseCollector; print(issubclass(BaseCollector, ABC))"` 输出 `True`
- 实例化基类应抛出 `TypeError: Can't instantiate abstract class`

---

### 步骤 2.2：实现微博采集器

**任务**：
- 创建 `backend/app/services/collector/weibo.py`，继承 `BaseCollector`
- 实现 `collect()` 方法：
  - 使用 httpx 异步请求微博搜索页
  - 解析返回的 HTML/JSON（使用 BeautifulSoup）
  - 提取字段：内容、作者、点赞数、评论数、转发数、发布时间
  - 返回 `list[RawData]`
- 实现 User-Agent 轮换和请求限速

**验证方法**：
- 执行 `python -c "from app.services.collector.weibo import WeiboCollector; print('WeiboCollector imported')"`
- 创建实例 `collector = WeiboCollector()`，调用 `await collector.collect('在线教育', limit=10)`
- 验证返回列表长度不超过 limit，元素包含 `content`、`author`、`likes` 字段

---

### 步骤 2.3：实现小红书采集器

**任务**：
- 创建 `backend/app/services/collector/xhs.py`，继承 `BaseCollector`
- 实现 `collect()` 方法：
  - 使用 httpx 异步请求小红书搜索 API/页面
  - 解析返回数据（根据实际反爬情况选择 httpx 或 Playwright）
  - 提取字段：笔记标题、内容摘要、作者、点赞数、评论数、发布时间
  - 返回 `list[RawData]`
- 请求间隔 2-5 秒随机

**验证方法**：
- 执行 `python -c "from app.services.collector.xhs import XiaohongshuCollector; print('XiaohongshuCollector imported')"`
- 创建实例，调用 `await collector.collect('健身', limit=10)`
- 验证返回数据结构和字段完整性

---

### 步骤 2.4：实现 GitHub 采集器（后期平台）

**任务**：
- 创建 `backend/app/services/collector/github.py`，继承 `BaseCollector`
- 使用 GitHub REST API `GET /search/issues`
- 提取字段：issue 标题、内容、star 数、评论数、创建时间
- 实现分页处理（每页最多 100 条）

**验证方法**：
- 执行 `python -c "from app.services.collector.github import GitHubCollector; print('GitHubCollector imported')"`
- 调用 `await collector.collect('python', limit=20)`
- 验证返回数据包含 GitHub 特有字段（如 `repo_name`）

---

### 步骤 2.5：集成后台任务

**任务**：
- 创建 `backend/app/tasks/collector_task.py`：
  - 函数 `run_collection(task_id: str, keyword: str, platforms: list[str])`
  - 创建 Task 记录（状态=pending）
  - 依次调用各平台采集器
  - 更新 Task 状态为 running → completed/failed
  - 存储 RawData 到数据库
- 在 `main.py` 中使用 `BackgroundTasks` 注册任务

**验证方法**：
- 执行 `python -c "from app.tasks.collector_task import run_collection; print('Task function imported')"`
- 调用 `POST /api/v1/search/create` 创建任务
- 调用 `GET /api/v1/search/{task_id}/status` 查询状态
- 验证任务完成后数据库中有 RawData 记录

---

## 阶段 3：AI 分析模块

### 步骤 3.1：配置 Anthropic API 客户端

**任务**：
- 创建 `backend/app/services/ai_client.py`：
  - 类 `AnthropicClient`
  - 初始化时读取 `ANTHROPIC_API_KEY`
  - 方法 `async def call_claude(prompt: str, model: str = "claude-3-5-sonnet-20241022") -> str`
  - 包含超时处理（30 秒）和重试逻辑（最多 3 次）

**验证方法**：
- 执行 `python -c "from app.services.ai_client import AnthropicClient; print('AI client imported')"`
- 创建实例，设置 `ANTHROPIC_API_KEY` 环境变量
- 调用 `await client.call_claude("Say 'test passed' in one word")`
- 验证返回包含 "test passed"

---

### 步骤 3.2：创建 Prompt 模板

**任务**：
- 创建 `backend/app/services/prompts.py`：
  - `PAIN_POINT_PROMPT`（对应 memory-bank/design-document.md 3.3.2 痛点识别 Prompt）
  - `SUGGESTION_PROMPT`（对应 memory-bank/design-document.md 3.3.2 创业建议 Prompt）
  - 模板使用 f-string 占位符 `{user_data}` 和 `{pain_points}`
  - **必须要求 Claude 返回 JSON 格式**（Prompt 末尾添加：`请以 JSON 格式返回，格式如下：{"pain_points": [{"title": "...", "evidence": "...", "severity": "高/中/低"}]}`)
- 创建模板渲染函数 `render_pain_point_prompt(user_data: str) -> str`
- 创建模板渲染函数 `render_suggestion_prompt(pain_points: str) -> str`

**验证方法**：
- 执行 `python -c "from app.services.prompts import PAIN_POINT_PROMPT, SUGGESTION_PROMPT, render_pain_point_prompt; print(len(PAIN_POINT_PROMPT))"`
- 验证 `render_pain_point_prompt("test data")` 返回字符串包含 "test data" 和 Prompt 指令
- 验证 Prompt 末尾包含 JSON 格式要求

---

### 步骤 3.3：实现痛点识别分析

**任务**：
- 创建 `backend/app/services/analysis_service.py`：
  - 类 `AnalysisService`
  - 方法 `async def identify_pain_points(raw_data: list[RawData]) -> list[dict]`
  - 方法：将 RawData 列表格式化为文本输入
  - 方法：调用 `AnthropicClient.call_claude()` 执行分析
  - 方法：解析 JSON 返回结果（包含 pain_points 列表）
- **JSON 解析容错**：若解析失败，记录原始响应日志，返回降级结果（基础统计推断的痛点）
- **错误响应格式**：`{"code": "PARSE_ERROR", "message": "JSON解析失败", "detail": "原始响应..."}`

**验证方法**：
- 创建测试数据：`raw_data = [RawData(content="课程太贵了"), RawData(content="老师不专业")]`
- 调用 `await service.identify_pain_points(raw_data)`
- 验证返回列表，每个元素包含 `title`、`evidence`、`severity` 字段
- 模拟返回非 JSON，验证降级逻辑和错误日志

---

### 步骤 3.4：实现创业建议生成

**任务**：
- 在 `AnalysisService` 中添加方法：
  - `async def generate_suggestions(pain_points: list[dict]) -> list[dict]`
  - 接收痛点列表，调用 Claude 生成建议
  - 解析 JSON 返回结果（包含 suggestions 列表）

**验证方法**：
- 使用步骤 3.3 的痛点结果
- 调用 `await service.generate_suggestions(pain_points)`
- 验证返回列表，每个元素包含 `title`、`target_user`、`business_model`、`feasibility` 字段

---

### 步骤 3.5：实现热榜生成

**任务**：
- 在 `AnalysisService` 中添加方法：
  - `async def generate_hot_topics(raw_data: list[RawData]) -> dict`
  - 识别数据中的分类（使用关键词聚类或 AI 分类）
  - 计算每个分类下的热点话题及热度分
  - 返回热榜结构（对应 memory-bank/design-document.md 3.4.1 节）

**热度分计算规则**（两步走）：
1. **基础热度公式**：`heat_score = likes * 1 + comments * 2 + shares * 3`
2. **AI 多维增强**：调用 Claude 对基础热度进行加权分析，综合考虑：
   - 内容原创性（转发比例低 → 原创度高 → 加权）
   - 时间衰减（越新的内容权重越高）
   - 内容深度（评论长度、互动质量）
   - 平台差异（不同平台的传播系数不同）
   - 输出最终 `heat_score` 和 `heat_level`（高/中/低）

**验证方法**：
- 调用 `await service.generate_hot_topics(raw_data)`
- 验证返回包含 `total_posts`、`hot_categories` 字段
- 验证 `hot_categories` 列表中每个元素包含 `name`、`hot_topics`
- 验证每个 `hot_topics` 包含 `heat_score`、`heat_level`

---

## 阶段 4：前端开发

### 步骤 4.1：初始化前端项目

**任务**：
- 在 `frontend/` 目录初始化 Vite + React + TypeScript 项目
- 安装依赖：`react-router-dom`、`@tanstack/react-query`、`axios`、`recharts`、`lucide-react`、`clsx`、`tailwind-merge`
- 配置 Tailwind CSS（参考 memory-bank/tech-stack.md）
- 配置 `tsconfig.json`（路径别名 `@/` 指向 `src/`）

**验证方法**：
- 执行 `npm install` 无报错
- 执行 `npm run dev` 启动开发服务器
- 访问 `http://localhost:3000` 显示空白页面（无报错）

---

### 步骤 4.2：实现 API 请求模块

**任务**：
- 创建 `frontend/src/api/client.ts`：
  - 配置 axios 实例
  - 设置 `baseURL` 为 `http://localhost:8000`
  - 添加请求拦截器（可添加 loading 状态）
- 创建 `frontend/src/api/search.ts`：
  - `createTask(keyword, platforms)` → POST `/api/v1/search/create`
  - `getTaskStatus(taskId)` → GET `/api/v1/search/{task_id}/status`
  - `getReport(taskId)` → GET `/api/v1/report/{task_id}`

**验证方法**：
- 执行 `npx tsc --noEmit` 无类型错误
- 启动后端后，调用 `createTask('在线教育', ['xhs'])` 验证返回 task_id

---

### 步骤 4.3：实现搜索页面

**任务**：
- 创建 `frontend/src/pages/SearchPage.tsx`：
  - 关键词输入框（受控组件）
  - 平台选择器（复选框：xhs、weibo）
  - "开始分析"按钮（调用 createTask）
  - 任务创建后跳转到结果页

**验证方法**：
- 在页面填写表单，点击按钮
- 验证跳转到 `/results/{task_id}`
- 验证 URL 中的 task_id 非空

---

### 步骤 4.4：实现任务状态轮询

**任务**：
- 创建 `frontend/src/hooks/useTaskStatus.ts`：
  - 接收 task_id
  - 使用 `setInterval` 每 3 秒调用 `getTaskStatus`
  - 状态变化时停止轮询
  - 返回 `{ status, progress, isLoading }`
- **熔断降级策略**：
  - 最大轮询时长：5 分钟（300 秒），超时后停止轮询
  - 连续失败次数：5 次，触发熔断
  - 熔断后：调用 `getReport(task_id)` 尝试获取已有结果（部分完成也返回）
  - 若仍失败：返回 `{ status: 'unknown', partial_data: true }`，前端展示已有数据并提示"数据采集中，请稍后刷新"
- 在结果页使用此 Hook

**验证方法**：
- 创建任务后打开结果页
- 验证控制台显示轮询请求
- 任务完成后验证 isLoading 变为 false
- 模拟网络错误，验证熔断触发（5 次失败后停止）
- 模拟超时（5分钟），验证停止轮询并返回部分数据

---

### 步骤 4.5：实现热榜展示组件

**任务**：
- 创建 `frontend/src/components/HotTopicsList.tsx`：
  - 接收热榜数据（对应 memory-bank/design-document.md 3.4.1 结构）
  - 按分类分组展示
  - 每个热点显示标题、热度分、证据数量
- 创建 `frontend/src/components/HotTopicsCard.tsx`：
  - 单个热点卡片
  - 点击展开显示原始证据示例

**验证方法**：
- 使用 Mock 数据渲染组件
- 验证显示分类名称和热点列表
- 验证热度分排序正确（高→低）

---

### 步骤 4.6：实现 AI 分析结果展示

**任务**：
- 创建 `frontend/src/components/PainPointList.tsx`：
  - 展示痛点列表
  - 每个痛点显示标题、证据摘要、严重程度
- 创建 `frontend/src/components/SuggestionList.tsx`：
  - 展示创业建议
  - 每个建议显示标题、目标用户、商业模式、可行性评级

**验证方法**：
- 使用 Mock 数据渲染组件
- 验证数据结构完整性
- 验证样式可读性

---

### 步骤 4.7：实现可视化图表

**任务**：
- 创建 `frontend/src/components/PlatformPieChart.tsx`（饼图：各平台数据量分布）
- 创建 `frontend/src/components/HeatTrendChart.tsx`（折线图：热度趋势）
- 使用 `recharts` 库实现
- 数据来源为 `getReport()` 返回的 `visualization` 字段

**验证方法**：
- 使用 Mock 数据渲染图表
- 验证图表正确显示数据
- 验证响应式布局

---

### 步骤 4.8：添加前端 Docker 配置

**任务**：
- 创建 `frontend/Dockerfile`：
  - 基于 `node:18-alpine`
  - 构建 Vite 应用
  - 使用 `nginx:alpine` 作为运行时 serving 静态文件
  - 配置 nginx 代理 `/api` 请求到 `backend:8000`

**验证方法**：
- 执行 `docker build ./frontend` 确认镜像构建成功
- 在 `docker-compose.yml` 中启用 frontend 服务
- 执行 `docker-compose up -d`
- 访问 `http://localhost:3000` 验证完整应用

---

## 阶段 5：测试与部署

### 步骤 5.1：后端单元测试

**任务**：
- 安装测试依赖：`pytest`、`pytest-asyncio`、`pytest-cov`
- 创建项目根目录 `tests/` 目录（与 backend/ 平级）
- 为每个 service 创建测试文件：
  - `tests/test_collector_weibo.py`
  - `tests/test_analysis_service.py`
- 使用 `pytest.mark.asyncio` 标记异步测试

**验证方法**：
- 执行 `pytest tests/ -v` 运行所有测试
- 验证覆盖率报告生成（`--cov`）
- 所有关键函数有测试覆盖

---

### 步骤 5.2：API 端到端测试

**任务**：
- 创建 `tests/test_api.py`：
  - 使用 `httpx.AsyncClient` 测试所有 API 端点
  - 测试任务创建 → 状态查询 → 结果获取完整流程
- 测试错误处理（无效 task_id、无效参数）

**验证方法**：
- 执行 `pytest tests/test_api.py -v`
- 验证所有端点返回正确状态码
- 验证错误情况返回 4xx 状态码

---

### 步骤 5.3：错误处理与重试机制

**任务**：
- 为所有 HTTP 请求添加超时（10 秒）
- 为 AI 调用添加重试（最多 3 次，指数退避）
- 实现全局异常处理器 `app.exception_handler`
- 数据库操作添加事务回滚

**验证方法**：
- 模拟网络超时，验证触发重试
- 模拟 AI 返回错误，验证重试 3 次后抛出异常
- 调用无效端点，验证返回友好错误信息

---

### 步骤 5.4：Docker Compose 完整测试

**任务**：
- 更新 `docker-compose.yml`：
  - 包含 backend 和 frontend 两个服务
  - 配置数据卷 `data/`
  - 配置环境变量文件 `.env`
- 创建 `.env.example`（不包含真实 API key）
- 创建 `deploy.sh` 一键部署脚本

**验证方法**：
- 执行 `docker-compose down --volumes` 清理
- 执行 `./deploy.sh` 启动服务
- 验证 `http://localhost:3000` 可访问完整应用
- 验证 `http://localhost:8000/docs` 可访问 API 文档

---

### 步骤 5.5：文档完善

**任务**：
- 创建 `README.md`：
  - 项目简介
  - 功能特性
  - 环境要求
  - 快速开始步骤
  - API 文档链接
- 添加 `architecture.md` 到 memory-bank（参考 memory-bank/design-document.md 架构图）

**验证方法**：
- 验证 README 内容完整
- 验证新开发者可按照 README 从零启动项目

---

## 验收标准

完成所有步骤后，验证以下功能正常工作：

1. **后端服务**：`http://localhost:8000/docs` 显示完整 API 文档
2. **数据库**：SQLite 文件 `data/needai.db` 存在且包含三张表
3. **数据采集**：调用微博/小红书采集器返回非空数据列表
4. **AI 分析**：输入测试数据，返回痛点分析和创业建议
5. **前端页面**：搜索页 → 结果页完整流程可运行
6. **可视化**：饼图和折线图正确渲染
7. **Docker**：执行 `docker-compose up -d` 后完整应用可访问

---

*文档版本: v1.0*
*最后更新: 2026-05-03*
