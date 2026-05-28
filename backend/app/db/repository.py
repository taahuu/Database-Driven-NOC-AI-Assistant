from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
from sqlalchemy import select, func, join, and_, desc, Table
from sqlalchemy.ext.asyncio import AsyncConnection
from app.db.models import devices, packages, ping_issues, network_metrics, alerts, audit_log

async def get_devices(
    conn: AsyncConnection,
    hostname: Optional[str] = None,
    ip_address: Optional[str] = None,
    location: Optional[str] = None,
    status: Optional[str] = None,
    device_type: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Fetch all devices, optionally filtering by hostname, ip_address, location, status, and device_type.
    """
    query = select(devices)
    conditions = []
    
    if hostname:
        conditions.append(devices.c.hostname.ilike(f"%{hostname}%"))
    if ip_address:
        conditions.append(devices.c.ip_address.ilike(f"%{ip_address}%"))
    if location:
        conditions.append(devices.c.location.ilike(f"%{location}%"))
    if status:
        conditions.append(devices.c.status == status.lower())
    if device_type:
        conditions.append(devices.c.device_type == device_type.lower())
        
    if conditions:
        query = query.where(and_(*conditions))
        
    query = query.order_by(devices.c.hostname)
    result = await conn.execute(query)
    return [dict(row) for row in result.mappings()]

async def get_device_by_id(
    conn: AsyncConnection,
    device_id: int
) -> Optional[Dict[str, Any]]:
    """
    Fetch a single device by its device_id.
    """
    query = select(devices).where(devices.c.device_id == device_id)
    result = await conn.execute(query)
    row = result.mappings().fetchone()
    return dict(row) if row else None

async def get_package_issues(
    conn: AsyncConnection,
    hostname: Optional[str] = None,
    package_name: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Fetch package issues (where issue_detected is True), joining with devices for context.
    """
    # Create join
    j = join(packages, devices, packages.c.device_id == devices.c.device_id)
    query = select(
        packages.c.package_id,
        packages.c.package_name,
        packages.c.package_type,
        packages.c.version,
        packages.c.status.label("package_status"),
        packages.c.issue_detected,
        packages.c.issue_description,
        packages.c.last_checked,
        devices.c.hostname,
        devices.c.device_id
    ).select_from(j).where(packages.c.issue_detected == True)
    
    conditions = []
    if hostname:
        conditions.append(devices.c.hostname.ilike(f"%{hostname}%"))
    if package_name:
        conditions.append(packages.c.package_name.ilike(f"%{package_name}%"))
        
    if conditions:
        query = query.where(and_(*conditions))
        
    query = query.order_by(devices.c.hostname, packages.c.package_name)
    result = await conn.execute(query)
    return [dict(row) for row in result.mappings()]

async def get_ping_issues(
    conn: AsyncConnection,
    hostname: Optional[str] = None,
    ip_address: Optional[str] = None,
    ping_status: Optional[str] = None,
    issue_type: Optional[str] = None,
    packet_loss_gt: Optional[float] = None
) -> List[Dict[str, Any]]:
    """
    Fetch ping issues, joining with devices for hostname.
    """
    j = join(ping_issues, devices, ping_issues.c.device_id == devices.c.device_id)
    query = select(
        ping_issues.c.ping_id,
        ping_issues.c.ip_address,
        ping_issues.c.ping_status,
        ping_issues.c.latency_ms,
        ping_issues.c.packet_loss_percentage,
        ping_issues.c.issue_type,
        ping_issues.c.issue_description,
        ping_issues.c.checked_at,
        devices.c.hostname,
        devices.c.device_id
    ).select_from(j)
    
    conditions = []
    if hostname:
        conditions.append(devices.c.hostname.ilike(f"%{hostname}%"))
    if ip_address:
        conditions.append(ping_issues.c.ip_address.ilike(f"%{ip_address}%"))
    if ping_status:
        conditions.append(ping_issues.c.ping_status == ping_status.lower())
    if issue_type:
        conditions.append(ping_issues.c.issue_type == issue_type)
    if packet_loss_gt is not None:
        conditions.append(ping_issues.c.packet_loss_percentage > packet_loss_gt)
        
    if conditions:
        query = query.where(and_(*conditions))
        
    query = query.order_by(devices.c.hostname)
    result = await conn.execute(query)
    return [dict(row) for row in result.mappings()]

async def get_active_alerts(
    conn: AsyncConnection,
    hostname: Optional[str] = None,
    severity: Optional[str] = None,
    alert_type: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Fetch active alerts (where is_active is True), joining with devices for hostname.
    """
    j = join(alerts, devices, alerts.c.device_id == devices.c.device_id)
    query = select(
        alerts.c.alert_id,
        alerts.c.alert_type,
        alerts.c.severity,
        alerts.c.message,
        alerts.c.is_active,
        alerts.c.created_at,
        devices.c.hostname,
        devices.c.device_id
    ).select_from(j).where(alerts.c.is_active == True)
    
    conditions = []
    if hostname:
        conditions.append(devices.c.hostname.ilike(f"%{hostname}%"))
    if severity:
        conditions.append(alerts.c.severity == severity.lower())
    if alert_type:
        conditions.append(alerts.c.alert_type.ilike(f"%{alert_type}%"))
        
    if conditions:
        query = query.where(and_(*conditions))
        
    query = query.order_by(desc(alerts.c.created_at))
    result = await conn.execute(query)
    return [dict(row) for row in result.mappings()]

async def get_network_metrics(
    conn: AsyncConnection,
    device_id: int
) -> List[Dict[str, Any]]:
    """
    Fetch metrics for a single device, sorted by recorded_at desc.
    """
    query = select(network_metrics).where(network_metrics.c.device_id == device_id).order_by(desc(network_metrics.c.recorded_at))
    result = await conn.execute(query)
    return [dict(row) for row in result.mappings()]

async def create_audit_entry(
    conn: AsyncConnection,
    user_question: str,
    detected_intent: Optional[str],
    filters_used: Optional[Dict[str, Any]],
    response_summary: Optional[str],
    row_count: Optional[int],
    user_id: Optional[str] = None
) -> None:
    """
    Log an entry to the audit_log table.
    """
    query = audit_log.insert().values(
        user_question=user_question,
        detected_intent=detected_intent,
        filters_used=filters_used,
        response_summary=response_summary,
        row_count=row_count,
        created_at=datetime.now(timezone.utc),
        user_id=user_id
    )
    await conn.execute(query)
    await conn.commit()
