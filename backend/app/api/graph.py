from fastapi import APIRouter, HTTPException
from app.models.analysis import AnalysisRequest
from app.services.dependency_graph import DependencyGraph


router = APIRouter()


@router.post("/graph")
def analyze_graph(request: AnalysisRequest):

    try:
        engine = DependencyGraph(request.source_code)

        result = engine.analyze()

        return {
            "status": "success",
            **result
        }

    except SyntaxError as error:

        raise HTTPException(
            status_code=400,
            detail={
                "message": error.msg,
                "line": error.lineno
            }
        )