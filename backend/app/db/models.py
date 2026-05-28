from sqlalchemy import (
    MetaData,
    Table,
    Column,
    Integer,
    String,
    Text,
    ForeignKey,
    Numeric,
    Boolean,
    DateTime,
    BigInteger,
    Index,
    func
)
from sqlalchemy import JSON
from sqlalchemy import String as _String

# INET and JSONB replaced with portable equivalents for SQLite/PostgreSQL compatibility
INET = _String(45)   # IPv4/IPv6 as text
JSONB = JSON         # JSON works on both SQLite and PostgreSQL

# MetaData object to contain all database table schemas
metadata = MetaData()

# 1. devices table
devices = Table(
    "devices",
    metadata,
    Column("device_id", Integer, primary_key=True, autoincrement=True),
    Column("hostname", String(255), unique=True, nullable=False),
    Column("ip_address", INET, nullable=False),
    Column("device_type", String(50), nullable=False),  # router, switch, firewall, ap, load_balancer
    Column("vendor", String(100), nullable=True),
    Column("model", String(100), nullable=True),
    Column("location", String(255), nullable=True),
    Column("status", String(20), server_default="unknown", nullable=False),  # up, down, degraded, unavailable
    Column("last_seen", DateTime(timezone=True), nullable=True),
    Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False),
    Column("updated_at", DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False),
)

# 2. packages table
packages = Table(
    "packages",
    metadata,
    Column("package_id", Integer, primary_key=True, autoincrement=True),
    Column("device_id", Integer, ForeignKey("devices.device_id", ondelete="CASCADE"), nullable=False),
    Column("package_name", String(100), nullable=False),
    Column("package_type", String(50), nullable=True),
    Column("version", String(50), nullable=True),
    Column("status", String(50), nullable=True),
    Column("issue_detected", Boolean, server_default="false", nullable=False),
    Column("issue_description", Text, nullable=True),
    Column("last_checked", DateTime(timezone=True), nullable=True),
    Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False),
    Column("updated_at", DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False),
)

# 3. ping_issues table
ping_issues = Table(
    "ping_issues",
    metadata,
    Column("ping_id", Integer, primary_key=True, autoincrement=True),
    Column("device_id", Integer, ForeignKey("devices.device_id", ondelete="CASCADE"), nullable=False),
    Column("ip_address", INET, nullable=False),
    Column("ping_status", String(50), nullable=False),  # healthy, down, high_latency, packet_loss
    Column("latency_ms", Numeric(10, 2), nullable=True),
    Column("packet_loss_percentage", Numeric(5, 2), nullable=True),
    Column("issue_type", String(100), nullable=True),
    Column("issue_description", Text, nullable=True),
    Column("checked_at", DateTime(timezone=True), server_default=func.now(), nullable=False),
)

# 4. network_metrics table
network_metrics = Table(
    "network_metrics",
    metadata,
    Column("metric_id", Integer, primary_key=True, autoincrement=True),
    Column("device_id", Integer, ForeignKey("devices.device_id", ondelete="CASCADE"), nullable=False),
    Column("cpu_usage", Numeric(5, 2), nullable=True),
    Column("memory_usage", Numeric(5, 2), nullable=True),
    Column("bandwidth_usage", Numeric(15, 2), nullable=True),
    Column("uptime", BigInteger, nullable=True),  # uptime in seconds
    Column("temperature", Numeric(5, 1), nullable=True),
    Column("recorded_at", DateTime(timezone=True), server_default=func.now(), nullable=False),
)

# 5. alerts table
alerts = Table(
    "alerts",
    metadata,
    Column("alert_id", Integer, primary_key=True, autoincrement=True),
    Column("device_id", Integer, ForeignKey("devices.device_id", ondelete="CASCADE"), nullable=False),
    Column("alert_type", String(100), nullable=True),
    Column("severity", String(20), nullable=False),  # critical, warning, info
    Column("message", Text, nullable=True),
    Column("is_active", Boolean, server_default="true", nullable=False),
    Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False),
    Column("resolved_at", DateTime(timezone=True), nullable=True),
)

# 6. audit_log table
audit_log = Table(
    "audit_log",
    metadata,
    Column("audit_id", Integer, primary_key=True, autoincrement=True),
    Column("user_question", Text, nullable=False),
    Column("detected_intent", String(100), nullable=True),
    Column("filters_used", JSONB, nullable=True),
    Column("response_summary", Text, nullable=True),
    Column("row_count", Integer, nullable=True),
    Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False),
    Column("user_id", String(100), nullable=True),
)

# ----------------- Indexes -----------------
Index("idx_devices_device_type", devices.c.device_type)
Index("idx_devices_status", devices.c.status)
Index("idx_devices_location", devices.c.location)
Index("idx_alerts_severity", alerts.c.severity)
Index("idx_alerts_is_active", alerts.c.is_active)
Index("idx_packages_issue_detected", packages.c.issue_detected)
Index("idx_ping_issues_status", ping_issues.c.ping_status)
Index("idx_network_metrics_recorded_at", network_metrics.c.recorded_at)
Index("idx_audit_log_created_at", audit_log.c.created_at)
