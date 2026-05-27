from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection
from app.db.session import get_db_ro

router = APIRouter(tags=["Health"])

@router.get("/health")
async def health_check(db_ro: AsyncConnection = Depends(get_db_ro)) -> dict:
    """
    General health check endpoint verifying database reachability.
    """
    try:
        # Run a simple SELECT 1 query using the read-only connection
        await db_ro.execute(text("SELECT 1"))
        db_status = "connected"
    except Exception as e:
        db_status = f"error: {str(e)}"
        
    return {
        "status": "healthy",
        "database": db_status
    }
