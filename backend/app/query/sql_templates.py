from sqlalchemy import select, func, join
from app.db.models import (
    devices,
    locations,
    interfaces,
    device_metrics,
    config_changes,
    alerts,
)

# 1. Device Status Base Query
# Selects device details, joining locations for context
DEVICE_STATUS_BASE = (
    select(
        devices.c.hostname,
        devices.c.ip_address,
        devices.c.device_type,
        devices.c.status,
        devices.c.last_seen,
        locations.c.site_name,
        locations.c.site_code,
    )
    .select_from(devices.join(locations, devices.c.location_id == locations.c.id, isouter=True))
)

# 2. Device Inventory Base Query
DEVICE_INVENTORY_BASE = (
    select(
        devices.c.hostname,
        devices.c.ip_address,
        devices.c.device_type,
        devices.c.vendor,
        devices.c.model,
        devices.c.os_version,
        devices.c.serial_number,
        devices.c.status,
        locations.c.site_name,
    )
    .select_from(devices.join(locations, devices.c.location_id == locations.c.id, isouter=True))
)

# 3. Interface Metrics Base Query
# Fetches interfaces and their physical status, along with the device hostname
INTERFACE_METRICS_BASE = (
    select(
        devices.c.hostname,
        interfaces.c.interface_name,
        interfaces.c.status.label("interface_status"),
        interfaces.c.speed_mbps,
        interfaces.c.description,
        interfaces.c.ip_address.label("interface_ip"),
        interfaces.c.packet_loss_pct,
        interfaces.c.error_count,
        interfaces.c.utilization_pct,
        interfaces.c.last_updated,
    )
    .select_from(interfaces.join(devices, interfaces.c.device_id == devices.c.id))
)

# 4. Device Metrics Base Query (Latest metrics per device)
# Subquery to identify the latest recorded metric timestamp per device
latest_metrics_subquery = (
    select(
        device_metrics.c.device_id,
        func.max(device_metrics.c.recorded_at).label("max_recorded")
    )
    .group_by(device_metrics.c.device_id)
    .subquery()
)

DEVICE_METRICS_BASE = (
    select(
        devices.c.hostname,
        device_metrics.c.cpu_usage,
        device_metrics.c.memory_usage,
        device_metrics.c.uptime_seconds,
        device_metrics.c.temperature_c,
        device_metrics.c.recorded_at,
    )
    .select_from(
        devices.join(device_metrics, devices.c.id == device_metrics.c.device_id)
        .join(
            latest_metrics_subquery,
            (device_metrics.c.device_id == latest_metrics_subquery.c.device_id) &
            (device_metrics.c.recorded_at == latest_metrics_subquery.c.max_recorded)
        )
    )
)

# 5. Config Changes Base Query
CONFIG_CHANGES_BASE = (
    select(
        devices.c.hostname,
        config_changes.c.changed_by,
        config_changes.c.change_type,
        config_changes.c.summary,
        config_changes.c.changed_at,
    )
    .select_from(config_changes.join(devices, config_changes.c.device_id == devices.c.id))
)

# 6. Active Alerts Base Query
ACTIVE_ALERTS_BASE = (
    select(
        devices.c.hostname,
        alerts.c.id.label("alert_id"),
        alerts.c.severity,
        alerts.c.alert_type,
        alerts.c.message,
        alerts.c.created_at,
    )
    .select_from(alerts.join(devices, alerts.c.device_id == devices.c.id))
    .where(alerts.c.is_active == True)
)

# 7. Alert Summary Query
# Returns a summary count of active alerts grouped by severity
ALERT_SUMMARY_SEVERITY = (
    select(
        alerts.c.severity,
        func.count(alerts.c.id).label("alert_count")
    )
    .where(alerts.c.is_active == True)
    .group_by(alerts.c.severity)
)

# 8. Device Uptime (historical list of latest uptimes)
DEVICE_UPTIME_BASE = (
    select(
        devices.c.hostname,
        device_metrics.c.uptime_seconds,
        device_metrics.c.recorded_at,
    )
    .select_from(devices.join(device_metrics, devices.c.id == device_metrics.c.device_id))
)
