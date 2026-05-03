# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

NeedAI is a needs/pain-point discovery tool for developers and entrepreneurs. It aggregates user discussions from mainstream platforms (Xiaohongshu, Weibo, etc.), uses AI to identify pain points, and generates startup/product recommendations.

**Core Flow**: User inputs keyword → Collect data from platforms → AI analyzes → Display hot topics + insights

## Tech Stack (Source of Truth: memory-bank/tech-stack.md)

| Layer | Technology |
|-------|------------|
| Frontend | React 18 + Vite + Tailwind CSS + shadcn/ui |
| Backend | FastAPI + SQLAlchemy 2.0 + aiosqlite |
| AI | anthropic SDK (Claude) |
| Scraping | httpx + BeautifulSoup (Playwright as fallback) |
| Database | SQLite |
| Task Queue | FastAPI BackgroundTasks |

## Key Architecture Decisions

- **Async-first**: All I/O operations (DB, HTTP, AI calls) must be async
- **Simple deployment**: 2 Docker containers max (frontend + backend), no Redis/Celery
- **Direct AI calls**: Use anthropic SDK directly, avoid LangChain/LiteLLM overhead
- **Lightweight scraping**: httpx + BS4 for 90% of cases, Playwright only when JS rendering required

## Development Commands

```bash
# Backend
cd backend && python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# Frontend
cd frontend && npm install && npm run dev

# Docker (production)
docker-compose up -d --build
```

## Important Files

- `memory-bank/design-document.md` — Product design with feature specs, API design, data models
- `memory-bank/tech-stack.md` — Tech stack decisions with detailed rationale
- `memory-bank/implementation-plan.md` — Step-by-step implementation guide

## When Implementing

1. Follow the directory structure defined in memory-bank/design-document.md (backend/app/, frontend/src/)
2. Use Pydantic v2 for all request/response validation on backend
3. AI prompts are defined in memory-bank/design-document.md — implement as reusable templates
4. Scrapers should follow the collector base class pattern (base.py → xhs.py/weibo.py)
5. API endpoints follow the pattern in memory-bank/design-document.md Section 4







```
写任何代码前必须完整阅读 memory-bank/@architecture.md
写任何代码前必须完整阅读 memory-bank/@design-document.md
每完成一个重大功能或里程碑后，必须更新 memory-bank/@architecture.md
```

