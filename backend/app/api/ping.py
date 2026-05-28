from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncConnection

from app.auth.middleware import get_current_user
from app.db.session import get_db_ro
from app.db.repository import get_ping_issues

router = APIRouter(prefix="/ping", tags=["Ping"])

@router.get("/issues", response_model=List[Dict[str, Any]])
async def list_ping_issues(
    hostname: Optional[str] = None,
    ip_address: Optional[str] = None,
    ping_status: Optional[str] = None,
    issue_type: Optional[str] = None,
    packet_loss_gt: Optional[float] = None,
    user: dict = Depends(get_current_user),
    db_ro: AsyncConnection = Depends(get_db_ro)
) -> List[Dict[str, Any]]:
    """
    Fetch all ping issues with optional filtering.
    """
    return await get_ping_issues(
        conn=db_ro,
        hostname=hostname,
        ip_address=ip_address,
        ping_status=ping_status,
        issue_type=issue_type,
        packet_loss_gt=packet_loss_gt
    )
