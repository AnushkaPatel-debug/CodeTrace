from threading import BoundedSemaphore

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from app.core.security import limiter, PUBLIC_MODE

from app.services.github_repository import (
    fetched_repository,
    RepositoryError
)

from app.services.repository_analysis import RepositoryAnalyzer
from app.services.repository_report import RepositoryReport


router = APIRouter()

analysis_slots = BoundedSemaphore(2)


# Request validation
class RepositoryRequest(BaseModel):

    repository_url: str = Field(
        min_length=3,
        max_length=250
    )

    base: str = Field(
        default="HEAD~1",
        min_length=1,
        max_length=200
    )

    target: str = Field(
        default="HEAD",
        min_length=1,
        max_length=200
    )


@router.post("/repository-report")
@limiter.limit("5/minute")
def analyze_repository(
    request: Request,
    payload: RepositoryRequest
):

    # Temporarily restrict development endpoint to local mode
    if PUBLIC_MODE:
        raise HTTPException(
            status_code=503,
            detail="Repository analysis is not yet enabled publicly."
        )

    if not analysis_slots.acquire(blocking=False):

        raise HTTPException(
            status_code=429,
            detail="Analysis engine is busy. Try again shortly."
        )

    try:

        with fetched_repository(
            payload.repository_url,
            payload.base,
            payload.target
        ) as repo:

            analyzer = RepositoryAnalyzer(
                repo["repo_path"],
                repo["base_commit"],
                repo["target_commit"]
            )

            engine = RepositoryReport(
                analyzer,
                repo["repository_url"]
            )

            report = engine.generate_report()

            return {
                "status": "success",
                "report": report
            }

    except RepositoryError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

    finally:

        analysis_slots.release()