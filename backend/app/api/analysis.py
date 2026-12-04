from fastapi import APIRouter, HTTPException
from app.models.analysis import AnalysisRequest
from app.services.ast_parser import ASTParser


router = APIRouter()


@router.post("/analyze")
def analyze_code(request: AnalysisRequest):

    try:
        parser = ASTParser(request.source_code)
        result = parser.analyze()

        return {
            "status": "success",
            "summary": {
                "total_functions": len(result["functions"]),
                "total_classes": len(result["classes"]),
                "total_imports": len(result["imports"]),
                "total_calls": len(result["calls"])
            },
            "analysis": result
        }

    except SyntaxError as error:
        raise HTTPException(
            status_code=400,
            detail={
                "message": error.msg,
                "line": error.lineno
            }
        )