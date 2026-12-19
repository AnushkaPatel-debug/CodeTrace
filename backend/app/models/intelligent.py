from pydantic import BaseModel, Field


class IntelligentReportRequest(BaseModel):

    # Python file to analyze
    file_path: str = Field(
        min_length=1,
        max_length=500
    )

    # Source code containing regression tests
    test_source: str = Field(
        min_length=1,
        max_length=100000
    )

    # Original Git revision
    base: str = Field(
        default="HEAD~1",
        min_length=1,
        max_length=200
    )

    # Target Git revision
    target: str = Field(
        default="HEAD",
        min_length=1,
        max_length=200
    )

class AIExplanationRequest(BaseModel):

    # Previously generated static analysis report
    report: dict = Field(min_length=1)