from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncConnection

from app.auth.middleware import get_current_user
from app.db.session import get_db_ro
from app.db.repository import get_package_issues

router = APIRouter(prefix="/packages", tags=["Packages"])

@router.get("/issues", response_model=List[Dict[str, Any]])
async def list_package_issues(
    hostname: Optional[str] = None,
    package_name: Optional[str] = None,
    user: dict = Depends(get_current_user),
    db_ro: AsyncConnection = Depends(get_db_ro)
) -> List[Dict[str, Any]]:
    """
    Fetch all package issues (where issue_detected = true) with optional filtering.
    """
    return await get_package_issues(
        conn=db_ro,
        hostname=hostname,
        package_name=package_name
    )
