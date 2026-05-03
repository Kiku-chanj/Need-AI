from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import engine, Base

# Create FastAPI app
app = FastAPI(
    title="NeedAI API",
    description="智能需求挖掘工具 API",
    version="0.1.0",
)

# CORS middleware - allow localhost:3000
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup():
    # Create database tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


@app.get("/health")
async def health_check():
    return {"status": "ok"}


@app.get("/")
async def root():
    return {"message": "NeedAI API", "docs": "/docs"}


# API routes import - will be registered in step 1.5
@app.get("/api/v1/search/test")
async def test_api():
    return {"message": "API v1 working"}
