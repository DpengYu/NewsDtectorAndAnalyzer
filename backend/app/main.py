from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.v1 import auth, platform, content, ai, task

app = FastAPI(
    title="NewsDetector API",
    description="AI-powered viral content detection platform",
    version="1.0.0"
)

# Set up CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual frontend origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(platform.router, prefix="/api/v1/platforms", tags=["platforms"])
app.include_router(content.router, prefix="/api/v1/contents", tags=["contents"])
app.include_router(ai.router, prefix="/api/v1/ai", tags=["ai"])
app.include_router(task.router, prefix="/api/v1/tasks", tags=["tasks"])


@app.get("/")
def read_root():
    return {
        "message": "NewsDetector API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "Service is running"
    }