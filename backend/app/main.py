from fastapi import FastAPI

from app.api.analysis import router as analysis_router
from app.api.graph import router as graph_router


app = FastAPI(
    title="CodeTwin AI",
    description="AI-Powered Software Architecture and Code Impact Analysis",
    version="1.0.0"
)


app.include_router(
    analysis_router,
    prefix="/api/v1",
    tags=["Code Analysis"]
)


app.include_router(
    graph_router,
    prefix="/api/v1",
    tags=["Dependency Graph"]
)


@app.get("/")
def home():
    return {
        "project": "CodeTwin AI",
        "message": "Welcome to CodeTwin AI",
        "status": "Running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "CodeTwin AI Backend"
    }