from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncConnection

from app.auth.middleware import get_current_user
from app.db.session import get_db_ro
from app.db.repository import get_active_alerts

router = APIRouter(prefix="/alerts", tags=["Alerts"])

@router.get("/active", response_model=List[Dict[str, Any]])
async def list_active_alerts(
    hostname: Optional[str] = None,
    severity: Optional[str] = None,
    alert_type: Optional[str] = None,
    user: dict = Depends(get_current_user),
    db_ro: AsyncConnection = Depends(get_db_ro)
) -> List[Dict[str, Any]]:
    """
    Fetch active alerts with optional filtering.
    """
    return await get_active_alerts(
        conn=db_ro,
        hostname=hostname,
        severity=severity,
        alert_type=alert_type
    )
