from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncConnection

from app.auth.middleware import get_current_user
from app.db.session import get_db_ro
from app.db.repository import get_devices, get_device_by_id

router = APIRouter(prefix="/devices", tags=["Devices"])

@router.get("", response_model=List[Dict[str, Any]])
async def list_devices(
    hostname: Optional[str] = None,
    ip_address: Optional[str] = None,
    location: Optional[str] = None,
    status: Optional[str] = None,
    device_type: Optional[str] = None,
    user: dict = Depends(get_current_user),
    db_ro: AsyncConnection = Depends(get_db_ro)
) -> List[Dict[str, Any]]:
    """
    Fetch all devices, optionally filtering by hostname, ip_address, location, status, and device_type.
    """
    return await get_devices(
        conn=db_ro,
        hostname=hostname,
        ip_address=ip_address,
        location=location,
        status=status,
        device_type=device_type
    )

@router.get("/{device_id}", response_model=Dict[str, Any])
async def get_device(
    device_id: int,
    user: dict = Depends(get_current_user),
    db_ro: AsyncConnection = Depends(get_db_ro)
) -> Dict[str, Any]:
    """
    Fetch a single device by device_id.
    """
    device = await get_device_by_id(conn=db_ro, device_id=device_id)
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device with ID {device_id} not found."
        )
    return device
