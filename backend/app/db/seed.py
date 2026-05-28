import asyncio
import random
import sys
import hashlib
from datetime import datetime, timedelta, timezone
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection

from app.db.session import engine, _db_url as _resolved_db_url
from app.db.models import (
    metadata,
    devices,
    packages,
    ping_issues,
    network_metrics,
    alerts,
    audit_log,
)

async def create_roles_and_permissions(conn: AsyncConnection) -> None:
    """
    Creates noc_readonly and noc_audit database roles, and configures appropriate permissions.
    """
    print("Setting up database roles and permissions...")
    # Create roles if they don't exist
    await conn.execute(text("""
        DO $$
        BEGIN
            IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'noc_readonly') THEN
                CREATE ROLE noc_readonly WITH LOGIN PASSWORD 'readonly_password_here';
            END IF;
        END
        $$;
    """))

    await conn.execute(text("""
        DO $$
        BEGIN
            IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'noc_audit') THEN
                CREATE ROLE noc_audit WITH LOGIN PASSWORD 'audit_password_here';
            END IF;
        END
        $$;
    """))

    # Grant connections and usage
    await conn.execute(text("GRANT CONNECT ON DATABASE network_noc TO noc_readonly;"))
    await conn.execute(text("GRANT CONNECT ON DATABASE network_noc TO noc_audit;"))
    await conn.execute(text("GRANT USAGE ON SCHEMA public TO noc_readonly;"))
    await conn.execute(text("GRANT USAGE ON SCHEMA public TO noc_audit;"))

    # Grant read-only access to all tables for noc_readonly
    await conn.execute(text("GRANT SELECT ON ALL TABLES IN SCHEMA public TO noc_readonly;"))
    await conn.execute(text("ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO noc_readonly;"))

    # Grant insert and select access to audit_log for noc_audit (and sequence usage)
    await conn.execute(text("GRANT INSERT, SELECT ON TABLE audit_log TO noc_audit;"))
    await conn.execute(text("GRANT USAGE, SELECT ON SEQUENCE audit_log_audit_id_seq TO noc_audit;"))
    print("Roles and permissions configured successfully.")


async def seed_data(conn: AsyncConnection) -> None:
    """
    Clears all existing entries and seeds devices, packages, ping_issues, network_metrics, alerts, and audit logs.
    """
    print("Clearing existing tables to ensure clean seeding...")
    await conn.execute(alerts.delete())
    await conn.execute(network_metrics.delete())
    await conn.execute(ping_issues.delete())
    await conn.execute(packages.delete())
    await conn.execute(devices.delete())
    await conn.execute(audit_log.delete())
    print("Tables cleared successfully.")
    
    locations_list = [
        "New York Data Center",
        "San Francisco Headquarters",
        "London Edge Site",
        "Tokyo Regional Hub",
        "Paris Office"
    ]
    
    device_types = ["router", "switch", "firewall", "ap", "load_balancer"]
    vendors = {
        "router": ("Cisco", "ISR4451"),
        "switch": ("Juniper", "EX4300"),
        "firewall": ("Palo Alto", "PA-3220"),
        "ap": ("Aruba", "AP-515"),
        "load_balancer": ("F5", "BIG-IP i2600"),
    }
    
    status_choices = ["up", "up", "up", "up", "up", "degraded", "down", "unavailable"]
    now = datetime.now(timezone.utc)
    
    # 1. Seed Router R1 explicitly first to satisfy suggested queries
    r1_vals = {
        "hostname": "R1",
        "ip_address": "10.1.1.1",
        "device_type": "router",
        "vendor": "Cisco",
        "model": "ISR4451",
        "location": "San Francisco Headquarters",
        "status": "up",
        "last_seen": now - timedelta(minutes=5),
        "created_at": now - timedelta(days=120),
        "updated_at": now - timedelta(minutes=5)
    }
    
    insert_res = await conn.execute(devices.insert().values(**r1_vals).returning(devices.c.device_id))
    r1_id = insert_res.scalar_one()

    # Seed R1 dependent telemetry
    await conn.execute(network_metrics.insert().values(
        device_id=r1_id,
        cpu_usage=14.50,
        memory_usage=45.20,
        bandwidth_usage=150.00,
        uptime=345600,
        temperature=42.5,
        recorded_at=now
    ))
    
    await conn.execute(packages.insert().values(
        device_id=r1_id,
        package_name="OS-Kernel",
        package_type="system",
        version="v15.8.3",
        status="active",
        issue_detected=False,
        last_checked=now
    ))

    await conn.execute(ping_issues.insert().values(
        device_id=r1_id,
        ip_address="10.1.1.1",
        ping_status="healthy",
        latency_ms=12.40,
        packet_loss_percentage=0.00,
        issue_type="none",
        issue_description="Ping is healthy",
        checked_at=now
    ))
    
    # 2. Seed other 49 devices to have exactly 50 devices in total
    device_id_map = {1: r1_id}
    
    for i in range(2, 51):
        dev_type = device_types[(i - 1) % len(device_types)]
        vendor, model = vendors[dev_type]
        location = locations_list[(i - 1) % len(locations_list)]
        
        hostname = f"{location.split()[0].lower()}-{dev_type}-{i:02d}"
        ip_addr = f"10.{(i - 1) % len(locations_list) + 1}.{i}.1"
        status = status_choices[i % len(status_choices)]
        
        dev_vals = {
            "hostname": hostname,
            "ip_address": ip_addr,
            "device_type": dev_type,
            "vendor": vendor,
            "model": model,
            "location": location,
            "status": status,
            "last_seen": now - timedelta(minutes=random.randint(0, 120)) if status != "down" else now - timedelta(hours=random.randint(2, 48)),
            "created_at": now - timedelta(days=random.randint(30, 365)),
            "updated_at": now - timedelta(minutes=random.randint(1, 60)),
        }
        
        insert_res = await conn.execute(devices.insert().values(**dev_vals).returning(devices.c.device_id))
        dev_id = insert_res.scalar_one()
        device_id_map[i] = dev_id
            
        # Seed 4 packages per device -> 200 packages total
        package_names = ["OS-Kernel", "Routing-Daemon", "SNMP-Agent", "Telemetry-Collector"]
        for pkg in package_names:
            pkg_status = "active"
            issue_det = False
            issue_desc = None
            
            if status == "degraded" and pkg == "Routing-Daemon":
                pkg_status = "error"
                issue_det = True
                issue_desc = "Daemon crashed due to memory exception."
            elif status == "down" and pkg == "OS-Kernel":
                pkg_status = "failed"
                issue_det = True
                issue_desc = "Kernel panic on boot."
            elif random.random() < 0.08:
                pkg_status = "warning"
                issue_det = True
                issue_desc = "Configuration parse warning."

            await conn.execute(packages.insert().values(
                device_id=dev_id,
                package_name=pkg,
                package_type="daemon" if "Daemon" in pkg or "Agent" in pkg else "system",
                version=f"v{random.randint(1, 5)}.{random.randint(0, 9)}.{random.randint(0, 9)}",
                status=pkg_status,
                issue_detected=issue_det,
                issue_description=issue_desc,
                last_checked=now - timedelta(minutes=random.randint(5, 60))
            ))

        # Seed 1 Ping Issue per device -> 50 ping status entries total
        ping_stat = "healthy"
        latency = float(random.randint(5, 25))
        loss = 0.00
        issue_tp = "none"
        issue_dc = "Ping is healthy"
        
        if status == "down":
            ping_stat = "down"
            latency = None
            loss = 100.00
            issue_tp = "destination_unreachable"
            issue_dc = "No response received from host. 100% packet loss."
        elif status == "degraded":
            ping_stat = "packet_loss"
            latency = float(random.randint(80, 200))
            loss = float(random.randint(11, 35)) # guaranteed to be > 10%
            issue_tp = "high_packet_loss"
            issue_dc = f"Moderate packet loss detected: {loss}%."
        elif random.random() < 0.15:
            ping_stat = "high_latency"
            latency = float(random.randint(120, 350))
            loss = float(random.randint(1, 5))
            issue_tp = "latency_spike"
            issue_dc = "Latency spike exceeding SLA limits."

        await conn.execute(ping_issues.insert().values(
            device_id=dev_id,
            ip_address=ip_addr,
            ping_status=ping_stat,
            latency_ms=latency,
            packet_loss_percentage=loss,
            issue_type=issue_tp,
            issue_description=issue_dc,
            checked_at=now - timedelta(minutes=random.randint(1, 30))
        ))

        # Seed 1 Network Metric per device -> 50 metric records total
        cpu = float(random.randint(10, 45))
        mem = float(random.randint(20, 60))
        temp = float(random.randint(35, 55))
        bandwidth = float(random.randint(50, 800))
        
        if status == "degraded":
            cpu = float(random.randint(75, 99))
            mem = float(random.randint(80, 95))
            temp = float(random.randint(65, 85))
        elif status == "down":
            cpu = 0.00
            mem = 0.00
            temp = 20.0
            bandwidth = 0.00
            
        metric_vals = {
            "device_id": dev_id,
            "cpu_usage": cpu,
            "memory_usage": mem,
            "bandwidth_usage": bandwidth,
            "uptime": random.randint(3600, 1000000) if status != "down" else 0,
            "temperature": temp,
            "recorded_at": now,
        }
        await conn.execute(network_metrics.insert().values(**metric_vals))

        # Seed Alerts (will generate ~15-25 active alerts)
        if status == "down":
            await conn.execute(alerts.insert().values(
                device_id=dev_id,
                severity="critical",
                alert_type="device_unreachable",
                message=f"Device {hostname} is offline and does not respond to ping checks.",
                is_active=True,
                created_at=now - timedelta(hours=random.randint(1, 12)),
            ))
        elif status == "degraded":
            await conn.execute(alerts.insert().values(
                device_id=dev_id,
                severity="warning",
                alert_type="high_cpu_usage",
                message=f"CPU threshold exceeded on {hostname}. Current usage is above 80%.",
                is_active=True,
                created_at=now - timedelta(minutes=random.randint(10, 120)),
            ))

    # Add extra alerts to ensure we have at least 30 alerts total (some active, some resolved)
    print("Generating additional alert history...")
    for i in range(1, 16):
        dev_id = device_id_map[random.randint(1, 50)]
        is_act = random.choice([True, False])
        await conn.execute(alerts.insert().values(
            device_id=dev_id,
            severity=random.choice(["critical", "warning", "info"]),
            alert_type="link_flap" if i % 2 == 0 else "temp_threshold_exceeded",
            message=f"Interface flap warning detected on port gig0/{i}." if i % 2 == 0 else "Chassis temperature warning limit crossed.",
            is_active=is_act,
            created_at=now - timedelta(days=random.randint(1, 5)),
            resolved_at=None if is_act else now - timedelta(hours=random.randint(1, 6))
        ))

    # 3. Seed exactly 30 dummy entries for audit_log
    print("Generating 30 dummy audit log entries...")
    queries_pool = [
        ("show down devices", "device_status", {"status": "down"}, "There are currently 6 down devices.", 6),
        ("list all switch inventory", "device_inventory", {"device_type": "switch"}, "Found 10 switch devices in database.", 10),
        ("show me ping issues", "ping_issues", {}, "Found 12 active ping status issues.", 12),
        ("show active critical alerts", "active_alerts", {"severity": "critical"}, "There are 5 critical alerts active.", 5),
        ("network metrics for router R1", "network_metrics", {"hostname": "R1"}, "CPU usage is 14.5% and Uptime is 4 days.", 1),
        ("devices with packet loss above 10%", "ping_issues", {"packet_loss_gt": 10.0}, "Found 6 degraded devices with packet loss above 10%.", 6),
        ("show unavailable devices", "device_status", {"status": "unavailable"}, "There are 5 unavailable devices.", 5),
        ("show all devices in London", "device_inventory", {"location": "London"}, "Found 10 devices at London Edge Site.", 10),
        ("list package issues", "package_issues", {}, "Found 8 packages with active errors/warnings.", 8),
        ("alerts summary", "alert_summary", {}, "Critical alerts: 5, Warning alerts: 12.", 2),
    ]

    for i in range(1, 31):
        q_text, intent, filters, summary, r_count = random.choice(queries_pool)
        # Add random suffix/variation
        if i % 3 == 0:
            q_text += " please"
        await conn.execute(audit_log.insert().values(
            user_question=q_text,
            detected_intent=intent,
            filters_used=filters,
            response_summary=summary,
            row_count=r_count,
            created_at=now - timedelta(hours=i, minutes=random.randint(10, 50)),
            user_id="dev-onboarding-user" if i % 2 == 0 else "admin-user"
        ))

    print(f"Seeded 50 devices and fully populated all telemetry data successfully.")


async def main() -> None:
    """
    Main database creation and seeding entry point.
    """
    is_sqlite = _resolved_db_url.startswith("sqlite")
    print(f"Database seeding initializing... (dialect: {'SQLite' if is_sqlite else 'PostgreSQL'})")
    async with engine.begin() as conn:
        print("Creating tables...")
        await conn.run_sync(metadata.create_all)
        print("Tables created.")
        
        if not is_sqlite:
            await create_roles_and_permissions(conn)
        else:
            print("Skipping role creation (SQLite local dev mode).")
        
        await seed_data(conn)

    print("Database seeding completed successfully.")

if __name__ == "__main__":
    asyncio.run(main())
