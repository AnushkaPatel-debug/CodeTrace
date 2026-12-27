import os

from threading import BoundedSemaphore
from uuid import UUID

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field, ConfigDict, model_validator

from app.core.security import limiter, PUBLIC_MODE

from app.core.usage_limits import (
    repository_quota,
    ai_request_quota
)

from app.core.report_store import (
    report_store,
    ReportTooLarge,
    ReportStoreFull
)

from app.services.github_repository import (
    fetched_repository,
    RepositoryError
)

from app.services.github_pull_request import (
    fetched_pull_request
)

from app.services.repository_analysis import RepositoryAnalyzer
from app.services.repository_report import RepositoryReport
from app.services.ai_explainer import AIExplainer
from app.services.analysis_worker import run_analysis_worker


router = APIRouter()

analysis_slots = BoundedSemaphore(1 if PUBLIC_MODE else 2)
ai_slots = BoundedSemaphore(1)


# Public analysis remains disabled by default
def check_public_availability():

    if PUBLIC_MODE and os.getenv(
        "ENABLE_PUBLIC_REPOSITORY_ANALYSIS",
        "false"
    ).strip().lower() != "true":

        raise HTTPException(
            status_code=503,
            detail="Public repository analysis is not enabled."
        )


def get_user_id(request):

    user_id = getattr(request.state, "user_id", None)

    if not user_id:

        raise HTTPException(
            status_code=401,
            detail="Authentication required."
        )

    approved_users = {
        value.strip()
        for value in os.getenv(
            "PUBLIC_PREVIEW_USER_IDS", ""
        ).split(",")
        if value.strip()
    }

    if not approved_users:

        raise HTTPException(
            status_code=503,
            detail="Preview access is not configured."
        )

    if user_id not in approved_users:

        raise HTTPException(
            status_code=403,
            detail="Repository analysis is available to approved preview users."
        )

    return user_id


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
            self.base != "HEAD~1"
            or self.target != "HEAD"
        ):

            raise ValueError(
                "Pull request commits are resolved automatically."
            )

        return self


class ReportReferenceRequest(BaseModel):

    model_config = ConfigDict(extra="forbid")

    report_id: UUID


@router.post("/repository-report")
@limiter.limit("5/minute")
def analyze_repository(
    request: Request,
    payload: RepositoryRequest
):

    check_public_availability()

    user_id = (
        get_user_id(request)
        if PUBLIC_MODE
        else None
    )

    if not analysis_slots.acquire(blocking=False):

        raise HTTPException(
            status_code=429,
            detail="Analysis engine is busy. Try again shortly."
        )

    try:

        if PUBLIC_MODE and not repository_quota.allow(user_id):

            raise HTTPException(
                status_code=429,
                detail="Repository analysis quota exceeded."
            )

        if PUBLIC_MODE:

            report = run_analysis_worker(payload.model_dump())

        else:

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

                if analysis_mode == "pull_request":

                    report["pull_request"] = repo["pull_request"]

        # Store authoritative reports in public mode
        if PUBLIC_MODE:

            report_id = report_store.put(
                user_id,
                report
            )

            report["report_id"] = report_id

        return {
            "status": "success",
            "report": report
        }

    except RepositoryError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

    except ReportTooLarge as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        ) from error

    except ReportStoreFull as error:

        raise HTTPException(
            status_code=503,
            detail=str(error)
        ) from error

    finally:

        analysis_slots.release()


@router.post("/repository-ai-explanation")
@limiter.limit("3/minute")
def generate_repository_ai_explanation(
    request: Request,
    payload: ReportReferenceRequest
):

    if not PUBLIC_MODE:

        raise HTTPException(
            status_code=403,
            detail="Use the local AI explanation endpoint."
        )

    check_public_availability()

    user_id = get_user_id(request)

    report = report_store.get(
        user_id,
        payload.report_id
    )

    if report is None:

        raise HTTPException(
            status_code=404,
            detail="Report not found or expired. Run analysis again."
        )

    if not ai_slots.acquire(blocking=False):

        raise HTTPException(
            status_code=429,
            detail="AI engine is busy. Try again shortly."
        )

    try:

        if not ai_request_quota.allow(user_id):

            raise HTTPException(
                status_code=429,
                detail="AI explanation quota exceeded."
            )

        explanation = AIExplainer().generate_explanation(
            report
        )

        return {
            "status": "success",
            "ai_explanation": explanation
        }

    finally:

        ai_slots.release()