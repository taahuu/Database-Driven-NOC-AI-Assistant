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
    locations,
    devices,
    interfaces,
    device_metrics,
    config_changes,
    alerts,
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
    await conn.execute(text("GRANT USAGE, SELECT ON SEQUENCE audit_log_id_seq TO noc_audit;"))
    print("Roles and permissions configured successfully.")


async def seed_data(conn: AsyncConnection) -> None:
    """
    Seeds locations, devices, interfaces, metrics, configuration logs, and active alerts.
    """
    print("Seeding mock database...")
    
    # 1. Seed Locations
    locs_data = [
        {"site_name": "New York Data Center", "site_code": "NYC-01", "address": "111 8th Ave, New York, NY"},
        {"site_name": "San Francisco Headquarters", "site_code": "SFO-02", "address": "555 Market St, San Francisco, CA"},
        {"site_name": "London Edge Site", "site_code": "LDN-03", "address": "240 Blackfriars Rd, London, UK"},
        {"site_name": "Tokyo Regional Hub", "site_code": "NRT-04", "address": "1-2-1 Otemachi, Chiyoda-ku, Tokyo, JP"},
    ]
    
    loc_ids = []
    for loc in locs_data:
        # Check if exists
        res = await conn.execute(locations.select().where(locations.c.site_code == loc["site_code"]))
        existing = res.fetchone()
        if existing:
            loc_ids.append(existing[0])
        else:
            insert_res = await conn.execute(locations.insert().values(**loc).returning(locations.c.id))
            loc_ids.append(insert_res.scalar_one())
            
    print(f"Seeded {len(loc_ids)} locations.")

    # 2. Seed Devices (50 devices)
    device_types = ["router", "switch", "firewall", "ap", "load_balancer"]
    vendors = {
        "router": ("Cisco", "ISR4451", "IOS-XE"),
        "switch": ("Juniper", "EX4300", "Junos OS"),
        "firewall": ("Palo Alto", "PA-3220", "PAN-OS"),
        "ap": ("Aruba", "AP-515", "ArubaOS"),
        "load_balancer": ("F5", "BIG-IP i2600", "TMOS"),
    }
    
    status_choices = ["up", "up", "up", "up", "up", "up", "degraded", "down"]
    
    now = datetime.now(timezone.utc)
    devices_seeded = 0
    
    for i in range(1, 51):
        dev_type = device_types[(i - 1) % len(device_types)]
        vendor, model, os_ver = vendors[dev_type]
        loc_id = loc_ids[(i - 1) % len(loc_ids)]
        site_code = locs_data[(i - 1) % len(loc_ids)]["site_code"].lower()
        
        hostname = f"{site_code}-{dev_type}-{i:02d}"
        ip_addr = f"10.{(i - 1) % len(loc_ids) + 1}.{i}.1"
        status = status_choices[i % len(status_choices)]
        serial_no = f"SN-{hashlib.md5(hostname.encode()).hexdigest()[:12].upper()}"
        
        # Check if device exists
        res = await conn.execute(devices.select().where(devices.c.hostname == hostname))
        existing_dev = res.fetchone()
        
        dev_id = None
        dev_vals = {
            "hostname": hostname,
            "ip_address": ip_addr,
            "device_type": dev_type,
            "vendor": vendor,
            "model": model,
            "os_version": os_ver,
            "serial_number": serial_no,
            "location_id": loc_id,
            "status": status,
            "last_seen": now - timedelta(minutes=random.randint(0, 120)) if status != "down" else now - timedelta(hours=random.randint(2, 48)),
            "created_at": now - timedelta(days=random.randint(30, 365)),
            "updated_at": now - timedelta(minutes=random.randint(1, 60)),
        }
        
        if existing_dev:
            dev_id = existing_dev[0]
            # Update status
            await conn.execute(devices.update().where(devices.c.id == dev_id).values(status=status))
        else:
            insert_res = await conn.execute(devices.insert().values(**dev_vals).returning(devices.c.id))
            dev_id = insert_res.scalar_one()
            devices_seeded += 1

        # Seed Interfaces for this device
        if not existing_dev:
            # Create interfaces
            num_interfaces = random.randint(3, 6)
            for j in range(1, num_interfaces + 1):
                int_name = f"GigabitEthernet0/{j}" if dev_type in ["router", "switch"] else f"ethernet1/{j}"
                int_status = "up" if status == "up" else ("down" if status == "down" else random.choice(["up", "down"]))
                
                # Assign metrics based on status
                loss = 0.00
                errors = 0
                util = float(random.randint(5, 45))
                
                if int_status == "up":
                    if status == "degraded":
                        loss = float(random.randint(5, 25))
                        errors = random.randint(10, 150)
                        util = float(random.randint(70, 95))
                    elif random.random() < 0.1:  # 10% chance of small loss on normal interfaces
                        loss = float(random.randint(1, 3))
                        errors = random.randint(1, 10)
                else:
                    util = 0.00
                    
                int_vals = {
                    "device_id": dev_id,
                    "interface_name": int_name,
                    "status": int_status,
                    "speed_mbps": random.choice([1000, 10000]),
                    "description": f"Uplink connection {j}" if j == 1 else f"Access port {j}",
                    "ip_address": f"10.{(i - 1) % len(loc_ids) + 1}.{i}.{j + 1}" if j == 1 else None,
                    "packet_loss_pct": loss,
                    "error_count": errors,
                    "utilization_pct": util,
                    "last_updated": now - timedelta(minutes=random.randint(1, 30)),
                }
                await conn.execute(interfaces.insert().values(**int_vals))

        # Seed metrics history
        # Always insert a current metric
        cpu = float(random.randint(10, 45))
        mem = float(random.randint(20, 60))
        temp = float(random.randint(35, 55))
        
        if status == "degraded":
            cpu = float(random.randint(75, 99))
            mem = float(random.randint(80, 95))
            temp = float(random.randint(65, 85))
        elif status == "down":
            cpu = 0.00
            mem = 0.00
            temp = 20.0  # Ambient
            
        metric_vals = {
            "device_id": dev_id,
            "cpu_usage": cpu,
            "memory_usage": mem,
            "uptime_seconds": random.randint(3600, 1000000) if status != "down" else 0,
            "temperature_c": temp,
            "recorded_at": now,
        }
        await conn.execute(device_metrics.insert().values(**metric_vals))

        # Seed config changes (only for some)
        if not existing_dev and random.random() < 0.3:
            changed_by_choices = ["admin", "netops_bot", "c_security"]
            change_type_choices = ["interface_description", "vlan_update", "routing_policy"]
            
            config_vals = {
                "device_id": dev_id,
                "changed_by": random.choice(changed_by_choices),
                "change_type": random.choice(change_type_choices),
                "summary": f"Standard configuration update for {hostname}",
                "diff_hash": hashlib.sha256(hostname.encode()).hexdigest(),
                "changed_at": now - timedelta(days=random.randint(1, 10)),
            }
            await conn.execute(config_changes.insert().values(**config_vals))

        # Seed alerts for degraded/down devices
        if status == "down":
            alert_vals = {
                "device_id": dev_id,
                "severity": "critical",
                "alert_type": "device_unreachable",
                "message": f"Device {hostname} is offline and does not respond to ICMP ping.",
                "is_active": True,
                "created_at": now - timedelta(hours=random.randint(1, 12)),
            }
            await conn.execute(alerts.insert().values(**alert_vals))
        elif status == "degraded":
            alert_vals = {
                "device_id": dev_id,
                "severity": "warning",
                "alert_type": "high_cpu_usage",
                "message": f"CPU threshold exceeded on {hostname}. Current usage is above 80%.",
                "is_active": True,
                "created_at": now - timedelta(minutes=random.randint(10, 120)),
            }
            await conn.execute(alerts.insert().values(**alert_vals))

    print(f"Seeded {devices_seeded} devices and their dependent telemetry.")


async def main() -> None:
    """
    Main database creation and seeding entry point.
    """
    is_sqlite = _resolved_db_url.startswith("sqlite")
    print(f"Database seeding initializing... (dialect: {'SQLite' if is_sqlite else 'PostgreSQL'})")
    async with engine.begin() as conn:
        # Create all tables if they don't exist
        print("Creating tables...")
        await conn.run_sync(metadata.create_all)
        print("Tables created.")
        
        if not is_sqlite:
            # Configure roles and permissions (PostgreSQL only)
            await create_roles_and_permissions(conn)
        else:
            print("Skipping role creation (SQLite local dev mode).")
        
        # Populate seeding data
        await seed_data(conn)

    print("Database seeding completed successfully.")

if __name__ == "__main__":
    asyncio.run(main())
