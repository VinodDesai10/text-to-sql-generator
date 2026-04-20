from typing import Any

from pydantic import BaseModel, Field


class GenerateRequest(BaseModel):
    question: str = Field(..., min_length=3, description="Natural language query")


class GenerateResponse(BaseModel):
    question: str
    generated_sql: str
    rows: list[dict[str, Any]]
    row_count: int
    schema_snapshot: str
    retrieved_context: str
