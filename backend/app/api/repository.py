from threading import BoundedSemaphore

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field, model_validator

from app.core.security import limiter, PUBLIC_MODE

from app.services.github_repository import (
    fetched_repository,
    RepositoryError
)

from app.services.github_pull_request import (
    fetched_pull_request
)

from app.services.repository_analysis import RepositoryAnalyzer
from app.services.repository_report import RepositoryReport


router = APIRouter()

analysis_slots = BoundedSemaphore(2)


# Request validation

class RepositoryRequest(BaseModel):

    repository_url: str | None = Field(
        default=None,
        min_length=3,
        max_length=250
    )

    pull_request_url: str | None = Field(
        default=None,
        min_length=3,
        max_length=300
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

    @model_validator(mode="after")
    def validate_analysis_mode(self):

        has_repository = self.repository_url is not None
        has_pull_request = self.pull_request_url is not None

        if has_repository == has_pull_request:

            raise ValueError(
                "Provide either a repository URL "
                "or a pull request URL."
            )

        if has_pull_request and (
            self.base != "HEAD~1" or self.target != "HEAD"
        ):

            raise ValueError(
                "Pull request commits are resolved automatically."
            )

        return self


@router.post("/repository-report")
@limiter.limit("5/minute")
def analyze_repository(
    request: Request,
    payload: RepositoryRequest
):

    # Restrict the feature to local development for now

    if PUBLIC_MODE:

        raise HTTPException(
            status_code=503,
            detail="Repository analysis is not yet enabled publicly."
        )

    # Shared concurrency limit

    if not analysis_slots.acquire(blocking=False):

        raise HTTPException(
            status_code=429,
            detail="Analysis engine is busy. Try again shortly."
        )

    try:

        # Select repository or pull request mode

        if payload.pull_request_url:

            repository_context = fetched_pull_request(
                payload.pull_request_url
            )

            analysis_mode = "pull_request"

        else:

            repository_context = fetched_repository(
                payload.repository_url,
                payload.base,
                payload.target
            )

            analysis_mode = "repository"

        # Reuse the existing analysis engine

        with repository_context as repo:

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

            report["analysis_mode"] = analysis_mode

            # Attach PR metadata when applicable

            if analysis_mode == "pull_request":

                report["pull_request"] = repo["pull_request"]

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