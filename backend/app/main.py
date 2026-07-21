from fastapi import FastAPI

from app.database import engine
from app.models import Base
from app.routes import router

# Create all database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="CodeForge AI",
    description="AI-Powered Code Review Platform",
    version="1.0.0"
)

# Include all routes
app.include_router(router)


# Root Endpoint
@app.get("/")
def root():
    return {
        "message": "🚀 Welcome to CodeForge AI Backend",
        "status": "Running Successfully"
    }


# Health Check Endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "database": "connected"
    }