from fastapi import APIRouter, HTTPException
# Import both request validation models
from app.models.impact import ImpactRequest, MultipleImpactRequest
from app.services.impact_analyzer import ImpactAnalyzer

# Create a router for impact analysis endpoints
router = APIRouter()


# Endpoint for analyzing a single modified function
@router.post("/impact")
def analyze_impact(request: ImpactRequest):

    try:
        # Build the dependency graph
        engine = ImpactAnalyzer(request.source_code)

        # Generate the complete impact report
        result = engine.generate_report(
            request.changed_function
        )

        # Return successful analysis
        return {"status": "success", **result}

    except SyntaxError as error:

        # Handle invalid Python source code
        raise HTTPException(
            status_code=400,
            detail={
                "message": error.msg,
                "line": error.lineno
            }
        )

    except ValueError as error:

        # Handle unknown function names
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )
    # Endpoint for analyzing multiple modified functions
@router.post("/impact/multiple")
def analyze_multiple_impact(request: MultipleImpactRequest):

    try:
        # Build the dependency graph from source code
        engine = ImpactAnalyzer(request.source_code)

        # Remove duplicate modified function names
        changed = list(dict.fromkeys(request.changed_functions))

        # Find unique affected functions
        affected = engine.analyze_multiple_changes(changed)

        # Count total and affected functions
        total = engine.graph.number_of_nodes()
        affected_count = len(affected)

                # Calculate the percentage of affected functions
        percentage = round((affected_count / total) * 100, 2)

        # Return a structured response
        return {
            "status": "success",
            "changed_functions": changed,
            "summary": {
                "total_functions": total,
                "total_changed": len(changed),
                "total_affected": affected_count,
                "impact_percentage": percentage
            },
            "affected_functions": affected
        }

    except SyntaxError as error:

        # Handle invalid Python syntax
        raise HTTPException(
            status_code=400,
            detail={"message": error.msg, "line": error.lineno}
        )

    except ValueError as error:

        # Handle unknown function names
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )