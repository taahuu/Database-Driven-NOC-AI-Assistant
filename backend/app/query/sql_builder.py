from typing import Dict, Any
from sqlalchemy import func, desc
from app.db.models import (
    devices,
    locations,
    interfaces,
    device_metrics,
    config_changes,
    alerts,
)
from app.query import sql_templates

def build_query(intent: str, filters: Dict[str, Any]) -> Any:
    """
    Appends validated filters to pre-defined static SQLAlchemy Core select statements.
    Guarantees parameterized query compilation to prevent SQL injection.
    """
    intent = intent.lower()

    if intent == "device_status":
        query = sql_templates.DEVICE_STATUS_BASE
        if "device_type" in filters:
            query = query.where(devices.c.device_type == filters["device_type"])
        if "status" in filters:
            query = query.where(devices.c.status == filters["status"])
        return query.order_by(devices.c.hostname)

    elif intent == "device_inventory":
        query = sql_templates.DEVICE_INVENTORY_BASE
        if "device_type" in filters:
            query = query.where(devices.c.device_type == filters["device_type"])
        if "vendor" in filters:
            # Safe case-insensitive substring match using bind parameters
            query = query.where(devices.c.vendor.ilike(func.concat("%", filters["vendor"], "%")))
        if "location" in filters:
            loc = filters["location"]
            query = query.where(
                (locations.c.site_code.ilike(func.concat("%", loc, "%"))) |
                (locations.c.site_name.ilike(func.concat("%", loc, "%")))
            )
        return query.order_by(devices.c.hostname)

    elif intent == "interface_metrics":
        query = sql_templates.INTERFACE_METRICS_BASE
        
        # Map logical metric name to actual DB columns
        metric_col_map = {
            "packet_loss": interfaces.c.packet_loss_pct,
            "errors": interfaces.c.error_count,
            "utilization": interfaces.c.utilization_pct,
        }
        
        metric_col = metric_col_map[filters["metric"]]
        op = filters["operator"]
        threshold = filters["threshold"]
        
        if op == "gt":
            query = query.where(metric_col > threshold)
        elif op == "lt":
            query = query.where(metric_col < threshold)
        elif op == "eq":
            query = query.where(metric_col == threshold)
        elif op == "gte":
            query = query.where(metric_col >= threshold)
        elif op == "lte":
            query = query.where(metric_col <= threshold)
            
        return query.order_by(desc(metric_col))

    elif intent == "device_metrics":
        query = sql_templates.DEVICE_METRICS_BASE
        
        # Map logical metric name to actual DB columns
        metric_col_map = {
            "cpu_usage": device_metrics.c.cpu_usage,
            "memory_usage": device_metrics.c.memory_usage,
            "uptime_seconds": device_metrics.c.uptime_seconds,
        }
        
        metric_col = metric_col_map[filters["metric"]]
        op = filters["operator"]
        threshold = filters["threshold"]
        
        if op == "gt":
            query = query.where(metric_col > threshold)
        elif op == "lt":
            query = query.where(metric_col < threshold)
        elif op == "eq":
            query = query.where(metric_col == threshold)
        elif op == "gte":
            query = query.where(metric_col >= threshold)
        elif op == "lte":
            query = query.where(metric_col <= threshold)
            
        return query.order_by(desc(metric_col))

    elif intent == "config_changes":
        query = sql_templates.CONFIG_CHANGES_BASE
        if "changed_by" in filters:
            query = query.where(config_changes.c.changed_by == filters["changed_by"])
        if "change_type" in filters:
            query = query.where(config_changes.c.change_type == filters["change_type"])
        if "date" in filters:
            # Compare only the date portion
            query = query.where(func.date(config_changes.c.changed_at) == func.date(filters["date"]))
        return query.order_by(desc(config_changes.c.changed_at))

    elif intent == "active_alerts":
        query = sql_templates.ACTIVE_ALERTS_BASE
        if "severity" in filters:
            query = query.where(alerts.c.severity == filters["severity"])
        if "alert_type" in filters:
            query = query.where(alerts.c.alert_type.ilike(func.concat("%", filters["alert_type"], "%")))
        return query.order_by(desc(alerts.c.created_at))

    elif intent == "alert_summary":
        # Returns summary grouped count
        return sql_templates.ALERT_SUMMARY_SEVERITY

    elif intent == "device_uptime":
        query = sql_templates.DEVICE_UPTIME_BASE
        if "hostname" in filters:
            query = query.where(devices.c.hostname == filters["hostname"])
        return query.order_by(desc(device_metrics.c.recorded_at)).limit(1)

    else:
        raise ValueError(f"Unsupported query intent mapping: {intent}")
