from typing import Any, Dict
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncConnection
from pydantic import BaseModel, Field

from app.auth.middleware import get_current_user
from app.dependencies import check_rate_limit
from app.db.session import get_db_ro, get_db_audit
from app.query.orchestrator import run_query_pipeline

router = APIRouter(prefix="/query", tags=["Query"])

class QueryRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        max_length=1000,
        description="The natural language question submitted by the user."
    )

class TimingStats(BaseModel):
    intent_extraction_ms: int
    query_execution_ms: int
    response_formatting_ms: int
    total_ms: int

class QueryResponse(BaseModel):
    answer: str
    data: list
    intent: Any
    timing: TimingStats

@router.post("", response_model=QueryResponse)
async def query_assistant(
    payload: QueryRequest,
    user: dict = Depends(check_rate_limit),  # Implicitly validates auth as well
    db_ro: AsyncConnection = Depends(get_db_ro),
    db_audit: AsyncConnection = Depends(get_db_audit),
) -> Dict[str, Any]:
    """
    Translates a natural language question into network telemetry data safely
    and returns a formatted markdown summary with raw rows and performance timing.
    """
    result = await run_query_pipeline(
        user_question=payload.question,
        user_id=user["user_id"],
        db_ro=db_ro,
        db_audit=db_audit
    )
    return result
