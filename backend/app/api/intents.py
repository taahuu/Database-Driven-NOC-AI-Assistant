from fastapi import APIRouter
from typing import List, Dict, Any

router = APIRouter(prefix="/intents", tags=["Intents"])

@router.get("", response_model=Dict[str, List[Dict[str, Any]]])
async def list_supported_intents() -> Dict[str, List[Dict[str, Any]]]:
    """
    Returns a list of all whitelisted intents, their descriptions,
    and allowed filters to assist client discovery or automated onboarding.
    """
    return {
        "intents": [
            {
                "name": "device_inventory",
                "description": "Fetch inventory details from devices table.",
                "allowed_filters": {
                    "hostname": "string (e.g. R1)",
                    "ip_address": "string",
                    "location": "string (e.g. SFO)",
                    "status": ["up", "down", "degraded", "unavailable"],
                    "device_type": ["router", "switch", "firewall", "ap", "load_balancer"]
                }
            },
            {
                "name": "device_status",
                "description": "Fetch status (up, down, degraded, unavailable) for devices.",
                "allowed_filters": {
                    "hostname": "string",
                    "ip_address": "string",
                    "location": "string",
                    "status": ["up", "down", "degraded", "unavailable"],
                    "device_type": ["router", "switch", "firewall", "ap", "load_balancer"]
                }
            },
            {
                "name": "package_status",
                "description": "Check versions or statuses of packages installed on devices.",
                "allowed_filters": {
                    "hostname": "string",
                    "package_name": "string",
                    "status": "string"
                }
            },
            {
                "name": "package_issues",
                "description": "List packages that have active issues (issue_detected = true).",
                "allowed_filters": {
                    "hostname": "string",
                    "package_name": "string"
                }
            },
            {
                "name": "ping_status",
                "description": "Check latency and status of ping checks from the database.",
                "allowed_filters": {
                    "hostname": "string",
                    "ip_address": "string",
                    "ping_status": ["healthy", "down", "high_latency", "packet_loss"]
                }
            },
            {
                "name": "ping_issues",
                "description": "Search for devices with packet loss or latency issues in the database.",
                "allowed_filters": {
                    "hostname": "string",
                    "ip_address": "string",
                    "ping_status": ["healthy", "down", "high_latency", "packet_loss"],
                    "issue_type": "string",
                    "packet_loss_gt": "number (0.0 to 100.0)"
                }
            },
            {
                "name": "network_metrics",
                "description": "Query CPU, memory, uptime, bandwidth, and temperature metrics.",
                "allowed_filters": {
                    "hostname": "string",
                    "device_id": "number"
                }
            },
            {
                "name": "active_alerts",
                "description": "List active critical/warning/info alarms.",
                "allowed_filters": {
                    "hostname": "string",
                    "severity": ["critical", "warning", "info"],
                    "alert_type": "string"
                }
            },
            {
                "name": "alert_summary",
                "description": "Get summary count groupings of active alerts.",
                "allowed_filters": {}
            }
        ]
    }
