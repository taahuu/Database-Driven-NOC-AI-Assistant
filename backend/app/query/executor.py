import asyncio
from typing import List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncConnection

class QueryTimeoutError(Exception):
    """
    Custom exception raised when a database query execution exceeds the timeout limit.
    """
    pass

async def execute_query(
    conn: AsyncConnection,
    query: Any,
    timeout_seconds: float = 5.0
) -> List[Dict[str, Any]]:
    """
    Executes a compiled SQLAlchemy query asynchronously using a read-only connection.
    Enforces a strict execution timeout limit.
    """
    try:
        # Wrap the execution in an asyncio timeout block
        result = await asyncio.wait_for(
            conn.execute(query),
            timeout=timeout_seconds
        )
        
        # Convert SQLAlchemy RowMappings into native Python dictionaries
        return [dict(row) for row in result.mappings()]
        
    except asyncio.TimeoutError as e:
        raise QueryTimeoutError(
            f"Query execution exceeded the timeout limit of {timeout_seconds} seconds."
        ) from e
    except Exception as e:
        # Log or rethrow other database errors
        print(f"Database execution error: {e}")
        raise e
