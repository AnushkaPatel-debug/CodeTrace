import os
import subprocess
from pathlib import PurePosixPath

from fastapi import APIRouter, HTTPException

from app.models.intelligent import IntelligentReportRequest
from app.services.change_detector import ChangeDetector


router = APIRouter()


@router.post("/intelligent-report")
def generate_intelligent_report(
    request: IntelligentReportRequest
):

    # Retrieve configured repository path
    repo_path = os.getenv("CODETRACE_REPO_PATH")

    # Check whether repository is configured
    if not repo_path:
        raise HTTPException(
            status_code=503,
            detail="Repository path is not configured"
        )

    # Validate repository-relative Python file path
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

        # Initialize change detection engine
        engine = ChangeDetector(repo_path)

        # Generate complete intelligent report
        report = engine.generate_intelligent_report(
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