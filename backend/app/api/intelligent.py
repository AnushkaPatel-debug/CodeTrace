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
    # Restrict public users to the demo repository revisions
    if PUBLIC_MODE:
        if (
            request.file_path != "sample.py"
            or request.base != "HEAD~1"
            or request.target != "HEAD"
        ):
            raise HTTPException(
                status_code=403,
                detail="Public mode supports demo analysis only"
            )
            # Use fixed regression tests in public mode
    if PUBLIC_MODE:
        request = request.model_copy(
            update={
                "test_source": (
                    "def test_payment():\n"
                    "    payment()\n\n"
                    "def test_checkout():\n"
                    "    checkout()\n\n"
                    "def test_place_order():\n"
                    "    place_order()\n\n"
                    "def test_refund():\n"
                    "    refund()\n"
                )
            }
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
            detail="Use the public demo analysis endpoint"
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