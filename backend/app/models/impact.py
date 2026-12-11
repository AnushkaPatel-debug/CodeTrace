
from typing import Annotated
from pydantic import BaseModel, Field


# Request model for single-function impact analysis
class ImpactRequest(BaseModel):

    # Python source code provided by the user
    source_code: str = Field(
        min_length=1,
        max_length=100000
    )

    # Name of the function that has been modified
    changed_function: str = Field(
        min_length=1,
        max_length=500
    )
    # Request model for multiple-function impact analysis
class MultipleImpactRequest(BaseModel):

    # Python source code provided by the user
    source_code: str = Field(
        min_length=1,
        max_length=100000
    )
       # Validate each function name and the overall list
    changed_functions: list[
        Annotated[str, Field(min_length=1, max_length=500)]
    ] = Field(min_length=1, max_length=100)