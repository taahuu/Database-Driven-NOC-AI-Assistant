from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncConnection

from app.auth.middleware import get_current_user
from app.db.session import get_db_ro
from app.db.repository import get_network_metrics

router = APIRouter(prefix="/metrics", tags=["Metrics"])

@router.get("/{device_id}", response_model=List[Dict[str, Any]])
async def get_metrics(
    device_id: int,
    user: dict = Depends(get_current_user),
    db_ro: AsyncConnection = Depends(get_db_ro)
) -> List[Dict[str, Any]]:
    """
    Fetch metrics for a single device.
    """
    metrics = await get_network_metrics(conn=db_ro, device_id=device_id)
    return metrics
