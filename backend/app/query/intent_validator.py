import re
from typing import Dict, Any, Literal, Optional, List
from pydantic import BaseModel, Field, ValidationError, model_validator

# Allowed lists for enums
DEVICE_TYPES = ["router", "switch", "firewall", "ap", "load_balancer"]
DEVICE_STATUSES = ["up", "down", "degraded", "unavailable"]
PING_STATUSES = ["healthy", "down", "high_latency", "packet_loss"]
ALERT_SEVERITIES = ["critical", "warning", "info"]

class OutOfScopeException(Exception):
    """
    Custom exception raised when intent or filters fail whitelist validation or are out of scope.
    """
    pass

class DeviceInventoryFilters(BaseModel):
    hostname: Optional[str] = None
    ip_address: Optional[str] = None
    location: Optional[str] = None
    status: Optional[str] = None
    device_type: Optional[str] = None

    @model_validator(mode="before")
    @classmethod
    def validate_fields(cls, values: Dict[str, Any]) -> Dict[str, Any]:
        allowed_keys = {"hostname", "ip_address", "location", "status", "device_type"}
        for k in values.keys():
            if k not in allowed_keys:
                raise ValueError(f"Unknown filter key: {k}")
                
        if "device_type" in values and values["device_type"] is not None:
            val = str(values["device_type"]).lower()
            if val not in DEVICE_TYPES:
                raise ValueError(f"Invalid device_type: {val}")
            values["device_type"] = val
            
        if "status" in values and values["status"] is not None:
            val = str(values["status"]).lower()
            if val not in DEVICE_STATUSES:
                raise ValueError(f"Invalid status: {val}")
            values["status"] = val
            
        for f in ["hostname", "ip_address", "location"]:
            if f in values and values[f] is not None:
                values[f] = str(values[f]).strip()
                
        return values

class DeviceStatusFilters(BaseModel):
    hostname: Optional[str] = None
    ip_address: Optional[str] = None
    location: Optional[str] = None
    status: Optional[str] = None
    device_type: Optional[str] = None

    @model_validator(mode="before")
    @classmethod
    def validate_fields(cls, values: Dict[str, Any]) -> Dict[str, Any]:
        allowed_keys = {"hostname", "ip_address", "location", "status", "device_type"}
        for k in values.keys():
            if k not in allowed_keys:
                raise ValueError(f"Unknown filter key: {k}")
                
        if "device_type" in values and values["device_type"] is not None:
            val = str(values["device_type"]).lower()
            if val not in DEVICE_TYPES:
                raise ValueError(f"Invalid device_type: {val}")
            values["device_type"] = val
            
        if "status" in values and values["status"] is not None:
            val = str(values["status"]).lower()
            if val not in DEVICE_STATUSES:
                raise ValueError(f"Invalid status: {val}")
            values["status"] = val
            
        for f in ["hostname", "ip_address", "location"]:
            if f in values and values[f] is not None:
                values[f] = str(values[f]).strip()
                
        return values

class PackageStatusFilters(BaseModel):
    hostname: Optional[str] = None
    package_name: Optional[str] = None
    status: Optional[str] = None

    @model_validator(mode="before")
    @classmethod
    def validate_fields(cls, values: Dict[str, Any]) -> Dict[str, Any]:
        allowed_keys = {"hostname", "package_name", "status"}
        for k in values.keys():
            if k not in allowed_keys:
                raise ValueError(f"Unknown filter key: {k}")
        for f in ["hostname", "package_name", "status"]:
            if f in values and values[f] is not None:
                values[f] = str(values[f]).strip()
        return values

class PackageIssuesFilters(BaseModel):
    hostname: Optional[str] = None
    package_name: Optional[str] = None

    @model_validator(mode="before")
    @classmethod
    def validate_fields(cls, values: Dict[str, Any]) -> Dict[str, Any]:
        allowed_keys = {"hostname", "package_name"}
        for k in values.keys():
            if k not in allowed_keys:
                raise ValueError(f"Unknown filter key: {k}")
        for f in ["hostname", "package_name"]:
            if f in values and values[f] is not None:
                values[f] = str(values[f]).strip()
        return values

class PingStatusFilters(BaseModel):
    hostname: Optional[str] = None
    ip_address: Optional[str] = None
    ping_status: Optional[str] = None

    @model_validator(mode="before")
    @classmethod
    def validate_fields(cls, values: Dict[str, Any]) -> Dict[str, Any]:
        allowed_keys = {"hostname", "ip_address", "ping_status"}
        for k in values.keys():
            if k not in allowed_keys:
                raise ValueError(f"Unknown filter key: {k}")
        if "ping_status" in values and values["ping_status"] is not None:
            val = str(values["ping_status"]).lower()
            if val not in PING_STATUSES:
                raise ValueError(f"Invalid ping_status: {val}")
            values["ping_status"] = val
        for f in ["hostname", "ip_address"]:
            if f in values and values[f] is not None:
                values[f] = str(values[f]).strip()
        return values

class PingIssuesFilters(BaseModel):
    hostname: Optional[str] = None
    ip_address: Optional[str] = None
    ping_status: Optional[str] = None
    issue_type: Optional[str] = None
    packet_loss_gt: Optional[float] = None

    @model_validator(mode="before")
    @classmethod
    def validate_fields(cls, values: Dict[str, Any]) -> Dict[str, Any]:
        allowed_keys = {"hostname", "ip_address", "ping_status", "issue_type", "packet_loss_gt"}
        for k in values.keys():
            if k not in allowed_keys:
                raise ValueError(f"Unknown filter key: {k}")
        if "ping_status" in values and values["ping_status"] is not None:
            val = str(values["ping_status"]).lower()
            if val not in PING_STATUSES:
                raise ValueError(f"Invalid ping_status: {val}")
            values["ping_status"] = val
        if "packet_loss_gt" in values and values["packet_loss_gt"] is not None:
            try:
                val = float(values["packet_loss_gt"])
                if not (0.0 <= val <= 100.0):
                    raise ValueError("packet_loss_gt must be between 0.0 and 100.0")
                values["packet_loss_gt"] = val
            except (TypeError, ValueError) as e:
                raise ValueError(f"Invalid packet_loss_gt: {str(e)}")
        for f in ["hostname", "ip_address", "issue_type"]:
            if f in values and values[f] is not None:
                values[f] = str(values[f]).strip()
        return values

class NetworkMetricsFilters(BaseModel):
    hostname: Optional[str] = None
    device_id: Optional[int] = None

    @model_validator(mode="before")
    @classmethod
    def validate_fields(cls, values: Dict[str, Any]) -> Dict[str, Any]:
        allowed_keys = {"hostname", "device_id"}
        for k in values.keys():
            if k not in allowed_keys:
                raise ValueError(f"Unknown filter key: {k}")
        if "hostname" in values and values["hostname"] is not None:
            values["hostname"] = str(values["hostname"]).strip()
        if "device_id" in values and values["device_id"] is not None:
            try:
                values["device_id"] = int(values["device_id"])
            except (TypeError, ValueError):
                raise ValueError("device_id must be an integer.")
        return values

class ActiveAlertsFilters(BaseModel):
    hostname: Optional[str] = None
    severity: Optional[str] = None
    alert_type: Optional[str] = None

    @model_validator(mode="before")
    @classmethod
    def validate_fields(cls, values: Dict[str, Any]) -> Dict[str, Any]:
        allowed_keys = {"hostname", "severity", "alert_type"}
        for k in values.keys():
            if k not in allowed_keys:
                raise ValueError(f"Unknown filter key: {k}")
        if "severity" in values and values["severity"] is not None:
            val = str(values["severity"]).lower()
            if val not in ALERT_SEVERITIES:
                raise ValueError(f"Invalid severity: {val}")
            values["severity"] = val
        for f in ["hostname", "alert_type"]:
            if f in values and values[f] is not None:
                values[f] = str(values[f]).strip()
        return values

def validate_intent_and_filters(intent: str, filters: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validates intent against the whitelist and executes strict Pydantic checks
    on the filters dictionary.
    
    Raises OutOfScopeException if validation fails.
    """
    intent = str(intent).lower().strip()
    
    # Whitelist of allowed intents
    allowed_intents = {
        "device_inventory", "device_status", "package_status", 
        "package_issues", "ping_status", "ping_issues", 
        "network_metrics", "active_alerts", "alert_summary"
    }
    
    if intent not in allowed_intents:
        raise OutOfScopeException(f"Intent '{intent}' is out of scope or unknown.")

    # Remove None values from filters to make Pydantic processing simpler
    cleaned_filters = {k: v for k, v in filters.items() if v is not None}

    try:
        if intent == "device_inventory":
            validated = DeviceInventoryFilters(**cleaned_filters)
            return {"intent": intent, "filters": validated.model_dump(exclude_none=True)}
            
        elif intent == "device_status":
            validated = DeviceStatusFilters(**cleaned_filters)
            return {"intent": intent, "filters": validated.model_dump(exclude_none=True)}
            
        elif intent == "package_status":
            validated = PackageStatusFilters(**cleaned_filters)
            return {"intent": intent, "filters": validated.model_dump(exclude_none=True)}
            
        elif intent == "package_issues":
            validated = PackageIssuesFilters(**cleaned_filters)
            return {"intent": intent, "filters": validated.model_dump(exclude_none=True)}
            
        elif intent == "ping_status":
            validated = PingStatusFilters(**cleaned_filters)
            return {"intent": intent, "filters": validated.model_dump(exclude_none=True)}
            
        elif intent == "ping_issues":
            validated = PingIssuesFilters(**cleaned_filters)
            return {"intent": intent, "filters": validated.model_dump(exclude_none=True)}
            
        elif intent == "network_metrics":
            validated = NetworkMetricsFilters(**cleaned_filters)
            return {"intent": intent, "filters": validated.model_dump(exclude_none=True)}
            
        elif intent == "active_alerts":
            validated = ActiveAlertsFilters(**cleaned_filters)
            return {"intent": intent, "filters": validated.model_dump(exclude_none=True)}
            
        elif intent == "alert_summary":
            if cleaned_filters:
                raise OutOfScopeException("alert_summary intent does not accept any filters.")
            return {"intent": intent, "filters": {}}
            
    except ValidationError as e:
        # Wrap any Pydantic errors into our domain out of scope exception
        raise OutOfScopeException(f"Filter validation failed: {str(e)}") from e

    raise OutOfScopeException("Unhandled intent validation.")
