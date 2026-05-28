from sqlalchemy import select, func, join
from app.db.models import (
    devices,
    packages,
    ping_issues,
    network_metrics,
    alerts,
)

# 1. Device Inventory Base Query
DEVICE_INVENTORY_BASE = (
    select(
        devices.c.device_id,
        devices.c.hostname,
        devices.c.ip_address,
        devices.c.device_type,
        devices.c.vendor,
        devices.c.model,
        devices.c.location,
        devices.c.status,
        devices.c.last_seen,
        devices.c.created_at,
    )
)

# 2. Device Status Base Query
DEVICE_STATUS_BASE = (
    select(
        devices.c.hostname,
        devices.c.ip_address,
        devices.c.device_type,
        devices.c.location,
        devices.c.status,
        devices.c.last_seen,
    )
)

# 3. Package Status Base Query
PACKAGE_STATUS_BASE = (
    select(
        devices.c.hostname.label("device_hostname"),
        packages.c.package_name,
        packages.c.package_type,
        packages.c.version,
        packages.c.status.label("package_status"),
        packages.c.issue_detected,
        packages.c.issue_description,
        packages.c.last_checked,
    )
    .select_from(packages.join(devices, packages.c.device_id == devices.c.device_id))
)

# 4. Package Issues Base Query
PACKAGE_ISSUES_BASE = (
    select(
        devices.c.hostname.label("device_hostname"),
        packages.c.package_name,
        packages.c.package_type,
        packages.c.version,
        packages.c.status.label("package_status"),
        packages.c.issue_description,
        packages.c.last_checked,
    )
    .select_from(packages.join(devices, packages.c.device_id == devices.c.device_id))
    .where(packages.c.issue_detected == True)
)

# 5. Ping Status Base Query
PING_STATUS_BASE = (
    select(
        devices.c.hostname.label("device_hostname"),
        ping_issues.c.ip_address,
        ping_issues.c.ping_status,
        ping_issues.c.latency_ms,
        ping_issues.c.packet_loss_percentage,
        ping_issues.c.issue_type,
        ping_issues.c.checked_at,
    )
    .select_from(ping_issues.join(devices, ping_issues.c.device_id == devices.c.device_id))
)

# 6. Ping Issues Base Query
PING_ISSUES_BASE = (
    select(
        devices.c.hostname.label("device_hostname"),
        ping_issues.c.ip_address,
        ping_issues.c.ping_status,
        ping_issues.c.latency_ms,
        ping_issues.c.packet_loss_percentage,
        ping_issues.c.issue_type,
        ping_issues.c.issue_description,
        ping_issues.c.checked_at,
    )
    .select_from(ping_issues.join(devices, ping_issues.c.device_id == devices.c.device_id))
)

# 7. Network Metrics Base Query (Latest metrics per device)
latest_metrics_subquery = (
    select(
        network_metrics.c.device_id,
        func.max(network_metrics.c.recorded_at).label("max_recorded")
    )
    .group_by(network_metrics.c.device_id)
    .subquery()
)

NETWORK_METRICS_BASE = (
    select(
        devices.c.hostname.label("device_hostname"),
        network_metrics.c.cpu_usage,
        network_metrics.c.memory_usage,
        network_metrics.c.bandwidth_usage,
        network_metrics.c.uptime,
        network_metrics.c.temperature,
        network_metrics.c.recorded_at,
    )
    .select_from(
        devices.join(network_metrics, devices.c.device_id == network_metrics.c.device_id)
        .join(
            latest_metrics_subquery,
            (network_metrics.c.device_id == latest_metrics_subquery.c.device_id) &
            (network_metrics.c.recorded_at == latest_metrics_subquery.c.max_recorded)
        )
    )
)

# 8. Active Alerts Base Query
ACTIVE_ALERTS_BASE = (
    select(
        devices.c.hostname.label("device_hostname"),
        alerts.c.alert_id,
        alerts.c.severity,
        alerts.c.alert_type,
        alerts.c.message,
        alerts.c.created_at,
    )
    .select_from(alerts.join(devices, alerts.c.device_id == devices.c.device_id))
    .where(alerts.c.is_active == True)
)

# 9. Alert Summary Severity Query
ALERT_SUMMARY_SEVERITY = (
    select(
        alerts.c.severity,
        func.count(alerts.c.alert_id).label("alert_count")
    )
    .where(alerts.c.is_active == True)
    .group_by(alerts.c.severity)
)
