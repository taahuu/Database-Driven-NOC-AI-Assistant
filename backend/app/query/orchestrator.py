import time
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from sqlalchemy.dialects import postgresql
from sqlalchemy.ext.asyncio import AsyncConnection

from app.llm.intent_extractor import extract_intent
from app.llm.response_formatter import format_response
from app.query.intent_validator import validate_intent_and_filters, OutOfScopeException
from app.query.sql_builder import build_query
from app.query.executor import execute_query, QueryTimeoutError
from app.db.models import audit_log

CANNED_OUT_OF_SCOPE_RESPONSE = "sorry, I can only help with network stuff"

async def run_query_pipeline(
    user_question: str,
    user_id: str,
    db_ro: AsyncConnection,
    db_audit: AsyncConnection,
) -> Dict[str, Any]:
    """
    Orchestrates the Two-Call Pipeline for the Network AI Assistant:
    1. Call 1: Intent Extraction (Gemini).
    2. Intent Validation: Evaluates limits/schema. Short-circuits on failure.
    3. SQL Mapping: Generates a static parameterized SQLAlchemy select query.
    4. Database Execution: Executes query using the read-only role (5s timeout).
    5. Call 2: Response Formatting (Gemini).
    6. Audit Logging: Records details to audit_log table using the audit role.
    7. Timing statistics collection.
    """
    start_time = time.time()
    
    intent_extraction_ms = 0
    query_execution_ms = 0
    response_formatting_ms = 0
    
    parsed_intent: Optional[Dict[str, Any]] = None
    sql_executed_str: Optional[str] = None
    row_count = 0
    error_message: Optional[str] = None
    query_results: List[Dict[str, Any]] = []
    answer = CANNED_OUT_OF_SCOPE_RESPONSE

    try:
        # Step 1: Call 1 (Intent Extraction)
        intent_start = time.time()
        parsed_intent = await extract_intent(user_question)
        intent_extraction_ms = int((time.time() - intent_start) * 1000)
        
        # Step 2: Intent & Filter Validation
        # If intent is out_of_scope or validation fails, it raises OutOfScopeException
        validated_data = validate_intent_and_filters(
            intent=parsed_intent.get("intent", "out_of_scope"),
            filters=parsed_intent.get("filters", {})
        )
        intent_name = validated_data["intent"]
        validated_filters = validated_data["filters"]
        
        # Step 3: SQL Builder
        query = build_query(intent_name, validated_filters)
        
        # Compile SQL for audit logging purposes
        try:
            sql_executed_str = str(
                query.compile(
                    dialect=postgresql.dialect(),
                    compile_kwargs={"literal_binds": True}
                )
            )
        except Exception:
            sql_executed_str = str(query)

        # Step 4: Execute query (RO connection)
        query_start = time.time()
        query_results = await execute_query(db_ro, query)
        query_execution_ms = int((time.time() - query_start) * 1000)
        row_count = len(query_results)
        
        # Step 5: Call 2 (Response Formatting)
        formatting_start = time.time()
        answer = await format_response(user_question, query_results)
        response_formatting_ms = int((time.time() - formatting_start) * 1000)

    except OutOfScopeException as ose:
        # Short circuit
        print(f"Validation short-circuit triggered: {ose}")
        error_message = f"Out of Scope: {str(ose)}"
        # Canned response
        answer = CANNED_OUT_OF_SCOPE_RESPONSE
        
    except QueryTimeoutError as qte:
        print(f"Database query timed out: {qte}")
        error_message = f"Timeout: {str(qte)}"
        answer = "I'm sorry, the database query timed out. Please try a simpler search."
        
    except Exception as e:
        print(f"Pipeline processing error: {e}")
        error_message = f"System Error: {str(e)}"
        answer = "I'm sorry, I encountered an internal error while processing your query."

    # Total elapsed time calculation
    total_ms = int((time.time() - start_time) * 1000)
    
    # Step 6: Log transaction to audit_log (using the insert-only audit role connection)
    try:
        await db_audit.execute(
            audit_log.insert().values(
                user_id=user_id,
                user_question=user_question,
                parsed_intent=parsed_intent,
                sql_executed=sql_executed_str,
                row_count=row_count,
                latency_ms=total_ms,
                error_message=error_message,
                created_at=datetime.now(timezone.utc),
            )
        )
        # Commit manually since we are using connection directly
        await db_audit.commit()
    except Exception as audit_err:
        print(f"Failed to record transaction audit log: {audit_err}")

    # Step 7: Return final structured response format
    return {
        "answer": answer,
        "data": query_results,
        "intent": parsed_intent,
        "timing": {
            "intent_extraction_ms": intent_extraction_ms,
            "query_execution_ms": query_execution_ms,
            "response_formatting_ms": response_formatting_ms,
            "total_ms": total_ms,
        }
    }
