from typing import Dict, Any
from sqlalchemy import func, desc, and_
from app.db.models import (
    devices,
    packages,
    ping_issues,
    network_metrics,
    alerts,
)
from app.query import sql_templates

def build_query(intent: str, filters: Dict[str, Any]) -> Any:
    """
    Appends validated filters to pre-defined static SQLAlchemy Core select statements.
    Guarantees parameterized query compilation to prevent SQL injection.
    """
    intent = intent.lower()

    if intent == "device_inventory":
        query = sql_templates.DEVICE_INVENTORY_BASE
        if "hostname" in filters:
            query = query.where(devices.c.hostname.ilike(func.concat("%", filters["hostname"], "%")))
        if "ip_address" in filters:
            query = query.where(devices.c.ip_address.ilike(func.concat("%", filters["ip_address"], "%")))
        if "location" in filters:
            query = query.where(devices.c.location.ilike(func.concat("%", filters["location"], "%")))
        if "status" in filters:
            query = query.where(devices.c.status == filters["status"])
        if "device_type" in filters:
            query = query.where(devices.c.device_type == filters["device_type"])
        return query.order_by(devices.c.hostname)

    elif intent == "device_status":
        query = sql_templates.DEVICE_STATUS_BASE
        if "hostname" in filters:
            query = query.where(devices.c.hostname.ilike(func.concat("%", filters["hostname"], "%")))
        if "ip_address" in filters:
            query = query.where(devices.c.ip_address.ilike(func.concat("%", filters["ip_address"], "%")))
        if "location" in filters:
            query = query.where(devices.c.location.ilike(func.concat("%", filters["location"], "%")))
        if "status" in filters:
            query = query.where(devices.c.status == filters["status"])
        if "device_type" in filters:
            query = query.where(devices.c.device_type == filters["device_type"])
        return query.order_by(devices.c.hostname)

    elif intent == "package_status":
        query = sql_templates.PACKAGE_STATUS_BASE
        if "hostname" in filters:
            query = query.where(devices.c.hostname.ilike(func.concat("%", filters["hostname"], "%")))
        if "package_name" in filters:
            query = query.where(packages.c.package_name.ilike(func.concat("%", filters["package_name"], "%")))
        if "status" in filters:
            query = query.where(packages.c.status == filters["status"])
        return query.order_by(devices.c.hostname, packages.c.package_name)

    elif intent == "package_issues":
        query = sql_templates.PACKAGE_ISSUES_BASE
        if "hostname" in filters:
            query = query.where(devices.c.hostname.ilike(func.concat("%", filters["hostname"], "%")))
        if "package_name" in filters:
            query = query.where(packages.c.package_name.ilike(func.concat("%", filters["package_name"], "%")))
        return query.order_by(devices.c.hostname, packages.c.package_name)

    elif intent == "ping_status":
        query = sql_templates.PING_STATUS_BASE
        if "hostname" in filters:
            query = query.where(devices.c.hostname.ilike(func.concat("%", filters["hostname"], "%")))
        if "ip_address" in filters:
            query = query.where(ping_issues.c.ip_address.ilike(func.concat("%", filters["ip_address"], "%")))
        if "ping_status" in filters:
            query = query.where(ping_issues.c.ping_status == filters["ping_status"])
        return query.order_by(devices.c.hostname)

    elif intent == "ping_issues":
        query = sql_templates.PING_ISSUES_BASE
        if "hostname" in filters:
            query = query.where(devices.c.hostname.ilike(func.concat("%", filters["hostname"], "%")))
        if "ip_address" in filters:
            query = query.where(ping_issues.c.ip_address.ilike(func.concat("%", filters["ip_address"], "%")))
        if "ping_status" in filters:
            query = query.where(ping_issues.c.ping_status == filters["ping_status"])
        if "issue_type" in filters:
            query = query.where(ping_issues.c.issue_type == filters["issue_type"])
        if "packet_loss_gt" in filters:
            query = query.where(ping_issues.c.packet_loss_percentage > filters["packet_loss_gt"])
        return query.order_by(devices.c.hostname)

    elif intent == "network_metrics":
        query = sql_templates.NETWORK_METRICS_BASE
        if "hostname" in filters:
            query = query.where(devices.c.hostname.ilike(func.concat("%", filters["hostname"], "%")))
        if "device_id" in filters:
            query = query.where(network_metrics.c.device_id == filters["device_id"])
        return query.order_by(desc(network_metrics.c.recorded_at))

    elif intent == "active_alerts":
        query = sql_templates.ACTIVE_ALERTS_BASE
        if "hostname" in filters:
            query = query.where(devices.c.hostname.ilike(func.concat("%", filters["hostname"], "%")))
        if "severity" in filters:
            query = query.where(alerts.c.severity == filters["severity"])
        if "alert_type" in filters:
            query = query.where(alerts.c.alert_type.ilike(func.concat("%", filters["alert_type"], "%")))
        return query.order_by(desc(alerts.c.created_at))

    elif intent == "alert_summary":
        return sql_templates.ALERT_SUMMARY_SEVERITY

    else:
        raise ValueError(f"Unsupported query intent mapping: {intent}")
