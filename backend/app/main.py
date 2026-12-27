from app.api.repository import router as repository_router
import os

from fastapi import FastAPI, Request, Depends
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from app.core.security import limiter, PUBLIC_MODE
from app.core.auth import require_authenticated_user

from app.api.impact import router as impact_router
from app.api.analysis import router as analysis_router
from app.api.graph import router as graph_router
from app.api.intelligent import router as intelligent_router


app = FastAPI(
    title="CodeTrace",
    description="AI-Powered Software Architecture and Code Impact Analysis",
    version="1.0.0"
)


# Register rate limiter
app.state.limiter = limiter

app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler
)

app.add_middleware(SlowAPIMiddleware)


# Limit request body size in public mode
@app.middleware("http")
async def limit_request_size(request: Request, call_next):

    if PUBLIC_MODE and request.method in ("POST", "PUT", "PATCH"):

        max_size = 1024 * 1024

        content_length = request.headers.get("content-length")

        if content_length is None:
            return JSONResponse(
                status_code=411,
                content={"detail": "Content-Length required"}
            )

        try:
            size = int(content_length)

            if size < 0:
                raise ValueError()

        except ValueError:
            return JSONResponse(
                status_code=400,
                content={"detail": "Invalid Content-Length"}
            )

        if size > max_size:
            return JSONResponse(
                status_code=413,
                content={"detail": "Request body too large"}
            )
                # Verify actual body size
        body = await request.body()

        if len(body) > max_size:
            return JSONResponse(
                status_code=413,
                content={"detail": "Request body too large"}
            )

    return await call_next(request)


# Configure permitted frontend origins
allowed_origins = [
    origin.strip()
    for origin in os.getenv(
        "ALLOWED_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"])


# Register protected API routers

app.include_router(
    analysis_router,
    prefix="/api/v1",
    tags=["Code Analysis"],
    dependencies=[Depends(require_authenticated_user)]
)

app.include_router(
    graph_router,
    prefix="/api/v1",
    tags=["Dependency Graph"],
    dependencies=[Depends(require_authenticated_user)]
)

app.include_router(
    impact_router,
    prefix="/api/v1",
    tags=["Impact Analysis"],
    dependencies=[Depends(require_authenticated_user)]
)

app.include_router(
    intelligent_router,
    prefix="/api/v1",
    dependencies=[Depends(require_authenticated_user)]
)
app.include_router(
    repository_router,
    prefix="/api/v1",
    dependencies=[Depends(require_authenticated_user)]
)

@app.get("/")
def home():

    return {
        "project": "CodeTrace",
        "message": "Welcome to CodeTrace",
        "status": "Running"
    }


@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "service": "CodeTrace Backend"
    }