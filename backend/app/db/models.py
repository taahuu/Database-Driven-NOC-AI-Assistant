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

# 1. locations table
locations = Table(
    "locations",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("site_name", String(100), nullable=False),
    Column("site_code", String(20), unique=True, nullable=False),
    Column("address", Text, nullable=True),
    Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False),
)

# 2. devices table
devices = Table(
    "devices",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("hostname", String(255), unique=True, nullable=False),
    Column("ip_address", _String(45), nullable=False),
    Column("device_type", String(50), nullable=False),  # router, switch, firewall, ap, load_balancer
    Column("vendor", String(100), nullable=True),
    Column("model", String(100), nullable=True),
    Column("os_version", String(100), nullable=True),
    Column("serial_number", String(100), nullable=True),
    Column("location_id", Integer, ForeignKey("locations.id", ondelete="SET NULL"), nullable=True),
    Column("status", String(20), server_default="unknown", nullable=False),  # up, down, degraded
    Column("last_seen", DateTime(timezone=True), nullable=True),
    Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False),
    Column("updated_at", DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False),
)

# 3. interfaces table
interfaces = Table(
    "interfaces",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("device_id", Integer, ForeignKey("devices.id", ondelete="CASCADE"), nullable=False),
    Column("interface_name", String(100), nullable=False),
    Column("status", String(20), server_default="down", nullable=False),  # up, down, testing
    Column("speed_mbps", Integer, nullable=True),
    Column("description", Text, nullable=True),
    Column("ip_address", _String(45), nullable=True),
    Column("packet_loss_pct", Numeric(5, 2), server_default="0.00", nullable=False),
    Column("error_count", Integer, server_default="0", nullable=False),
    Column("utilization_pct", Numeric(5, 2), server_default="0.00", nullable=False),
    Column("last_updated", DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False),
    # Unique constraint on interface name per device
    Index("uq_device_interface", "device_id", "interface_name", unique=True),
)

# 4. device_metrics table
device_metrics = Table(
    "device_metrics",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("device_id", Integer, ForeignKey("devices.id", ondelete="CASCADE"), nullable=False),
    Column("cpu_usage", Numeric(5, 2), nullable=True),
    Column("memory_usage", Numeric(5, 2), nullable=True),
    Column("uptime_seconds", BigInteger, nullable=True),
    Column("temperature_c", Numeric(5, 1), nullable=True),
    Column("recorded_at", DateTime(timezone=True), server_default=func.now(), nullable=False),
)

# 5. config_changes table
config_changes = Table(
    "config_changes",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("device_id", Integer, ForeignKey("devices.id", ondelete="CASCADE"), nullable=False),
    Column("changed_by", String(100), nullable=True),
    Column("change_type", String(50), nullable=True),
    Column("summary", Text, nullable=True),
    Column("diff_hash", String(64), nullable=True),
    Column("changed_at", DateTime(timezone=True), server_default=func.now(), nullable=False),
)

# 6. alerts table
alerts = Table(
    "alerts",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("device_id", Integer, ForeignKey("devices.id", ondelete="CASCADE"), nullable=False),
    Column("severity", String(20), nullable=False),  # critical, warning, info
    Column("alert_type", String(100), nullable=True),
    Column("message", Text, nullable=True),
    Column("is_active", Boolean, server_default="true", nullable=False),
    Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False),
    Column("resolved_at", DateTime(timezone=True), nullable=True),
)

# 7. audit_log table
audit_log = Table(
    "audit_log",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("user_id", String(100), nullable=False),
    Column("user_question", Text, nullable=False),
    Column("parsed_intent", JSON, nullable=True),
    Column("sql_executed", Text, nullable=True),
    Column("row_count", Integer, nullable=True),
    Column("latency_ms", Integer, nullable=True),
    Column("error_message", Text, nullable=True),
    Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False),
)

# ----------------- Indexes -----------------
# Indexes on: device_type, status, location_id, severity, is_active
Index("idx_devices_device_type", devices.c.device_type)
Index("idx_devices_status", devices.c.status)
Index("idx_devices_location_id", devices.c.location_id)
Index("idx_alerts_severity", alerts.c.severity)
Index("idx_alerts_is_active", alerts.c.is_active)

# Indexes on primary timestamp tracking columns
Index("idx_locations_created_at", locations.c.created_at)
Index("idx_devices_last_seen", devices.c.last_seen)
Index("idx_devices_created_at", devices.c.created_at)
Index("idx_devices_updated_at", devices.c.updated_at)
Index("idx_interfaces_last_updated", interfaces.c.last_updated)
Index("idx_device_metrics_recorded_at", device_metrics.c.recorded_at)
Index("idx_config_changes_changed_at", config_changes.c.changed_at)
Index("idx_alerts_created_at", alerts.c.created_at)
Index("idx_alerts_resolved_at", alerts.c.resolved_at)
Index("idx_audit_log_created_at", audit_log.c.created_at)
