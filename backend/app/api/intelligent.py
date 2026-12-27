import os
import subprocess
from pathlib import PurePosixPath

from fastapi import APIRouter, HTTPException, Request
from app.core.security import limiter, PUBLIC_MODE

from app.models.intelligent import (
    IntelligentReportRequest,
    AIExplanationRequest
)
from app.services.ai_explainer import AIExplainer
from app.services.change_detector import ChangeDetector


router = APIRouter()


# Shared analysis function for both endpoints
def run_analysis(
    request: IntelligentReportRequest,
    include_ai: bool
):
    # Legacy local-file analysis is disabled publicly
    if PUBLIC_MODE:

        raise HTTPException(
            status_code=403,
            detail="Legacy local-file analysis is disabled in public mode."
        )

    # Retrieve configured repository
    repo_path = os.getenv("CODETRACE_REPO_PATH")

    if not repo_path:
        raise HTTPException(
            status_code=503,
            detail="Repository path is not configured"
        )

    # Validate Python file path
    path = PurePosixPath(request.file_path)

    if (
        path.is_absolute()
        or ".." in path.parts
        or path.suffix != ".py"
        or "\x00" in request.file_path
    ):
        raise HTTPException(
            status_code=400,
            detail="Invalid Python file path"
        )

    try:

        # Initialize analysis engine
        engine = ChangeDetector(repo_path)

        # Select analysis method
        if include_ai:

            report = engine.generate_intelligent_report(
                request.file_path,
                request.test_source,
                request.base,
                request.target
            )

        else:

            report = engine.generate_complete_report(
                request.file_path,
                request.test_source,
                request.base,
                request.target
            )

        return {
            "status": "success",
            "report": report
        }

    except SyntaxError as error:

        raise HTTPException(
            status_code=400,
            detail={
                "message": error.msg,
                "line": error.lineno
            }
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except (RuntimeError, subprocess.SubprocessError):

        raise HTTPException(
            status_code=500,
            detail="Git analysis failed"
        )


# Existing endpoint: static analysis + AI
@router.post("/intelligent-report")
@limiter.limit("3/minute")
def generate_intelligent_report(
    request: Request,
    payload: IntelligentReportRequest
):

    return run_analysis(payload, include_ai=True)

@router.post("/complete-report")
@limiter.limit("10/minute")
def generate_complete_report(
    request: Request,
    payload: IntelligentReportRequest
):

    return run_analysis(payload, include_ai=False)
# Generate AI insights independently
@router.post("/ai-explanation")
@limiter.limit("3/minute")
def generate_ai_explanation(
    request: Request,
    payload: AIExplanationRequest
):

    if PUBLIC_MODE:
        raise HTTPException(
            status_code=403,
            detail="Public AI explanations are not enabled yet"
        )
    # Verify required analysis fields
    required_fields = [
        "added",
        "modified",
        "deleted",
        "summary",
        "affected_functions",
        "risk_analysis",
        "test_recommendations"
    ]

    for field in required_fields:
        if field not in payload.report:
            raise HTTPException(
                status_code=400,
                detail=f"Missing report field: {field}"
            )

    try:

        # Initialize AI explanation engine
        ai_engine = AIExplainer()

        # Generate explanation from existing report
        explanation = ai_engine.generate_explanation(
            payload.report
        )

        return {
            "status": "success",
            "ai_explanation": explanation
        }

    except (KeyError, TypeError, ValueError, AttributeError):

        raise HTTPException(
            status_code=400,
            detail="Invalid analysis report structure"
        )