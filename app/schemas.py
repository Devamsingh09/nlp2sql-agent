from pydantic import BaseModel, Field
from typing import Any, Optional

class QueryRequest(BaseModel):
    question: str = Field(..., min_length=3)

class QueryResponse(BaseModel):
    question: str
    sql: str
    result: Any
    execution_time_ms: float
    retries: int
    error: Optional[str] = None

class StatsResponse(BaseModel):
    total_queries: int
    common_keywords: list[dict]
    slowest_query: dict | None
