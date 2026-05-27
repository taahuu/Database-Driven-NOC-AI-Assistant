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
                "name": "device_status",
                "description": "Fetch current status (up, down, degraded) for devices.",
                "allowed_filters": {
                    "device_type": ["router", "switch", "firewall", "ap", "load_balancer"],
                    "status": ["up", "down", "degraded"]
                }
            },
            {
                "name": "device_inventory",
                "description": "Search devices by hardware inventory filters (serial number, location, etc.).",
                "allowed_filters": {
                    "device_type": "string (router/switch/etc.)",
                    "vendor": "string (e.g. Cisco/Juniper)",
                    "location": "string (site code SFO-02 / site name SFO)"
                }
            },
            {
                "name": "interface_metrics",
                "description": "Query specific interface error rates, packet loss, or utilization thresholds.",
                "allowed_filters": {
                    "metric": ["packet_loss", "errors", "utilization"],
                    "operator": ["gt", "lt", "eq", "gte", "lte"],
                    "threshold": "number (0 to 10000)"
                }
            },
            {
                "name": "device_metrics",
                "description": "Query live CPU usage, memory utilization, or uptime ranges.",
                "allowed_filters": {
                    "metric": ["cpu_usage", "memory_usage", "uptime_seconds"],
                    "operator": ["gt", "lt", "eq", "gte", "lte"],
                    "threshold": "number"
                }
            },
            {
                "name": "config_changes",
                "description": "Search historical config updates made by administrators or automation tools.",
                "allowed_filters": {
                    "changed_by": "string (username)",
                    "change_type": "string (vlan_update/interface_description)",
                    "date": "string in YYYY-MM-DD format"
                }
            },
            {
                "name": "active_alerts",
                "description": "List currently active network alerts sorted by severity.",
                "allowed_filters": {
                    "severity": ["critical", "warning", "info"],
                    "alert_type": "string (device_unreachable/high_cpu_usage)"
                }
            },
            {
                "name": "alert_summary",
                "description": "Get summary count groupings of all active alerts.",
                "allowed_filters": {}
            },
            {
                "name": "device_uptime",
                "description": "Get current uptime metric values for a specific hostname.",
                "allowed_filters": {
                    "hostname": "string (hostname e.g. nyc-router-01)"
                }
            }
        ]
    }
