import re
from typing import Dict, Any, Literal, Optional, List
from pydantic import BaseModel, Field, ValidationError, model_validator

# Allowed lists for enums
DEVICE_TYPES = ["router", "switch", "firewall", "ap", "load_balancer"]
DEVICE_STATUSES = ["up", "down", "degraded"]
INTERFACE_METRICS = ["packet_loss", "errors", "utilization"]
DEVICE_METRICS = ["cpu_usage", "memory_usage", "uptime_seconds"]
OPERATORS = ["gt", "lt", "eq", "gte", "lte"]
ALERT_SEVERITIES = ["critical", "warning", "info"]

class OutOfScopeException(Exception):
    """
    Custom exception raised when intent or filters fail whitelist validation or are out of scope.
    """
    pass

class DeviceStatusFilters(BaseModel):
    device_type: Optional[str] = None
    status: Optional[str] = None

    @model_validator(mode="before")
    @classmethod
    def validate_fields(cls, values: Dict[str, Any]) -> Dict[str, Any]:
        # Check for unknown keys
        allowed_keys = {"device_type", "status"}
        for k in values.keys():
            if k not in allowed_keys:
                raise ValueError(f"Unknown filter key: {k}")
                
        # Validate values if present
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
            
        return values

class DeviceInventoryFilters(BaseModel):
    device_type: Optional[str] = None
    vendor: Optional[str] = None
    location: Optional[str] = None

    @model_validator(mode="before")
    @classmethod
    def validate_fields(cls, values: Dict[str, Any]) -> Dict[str, Any]:
        allowed_keys = {"device_type", "vendor", "location"}
        for k in values.keys():
            if k not in allowed_keys:
                raise ValueError(f"Unknown filter key: {k}")
                
        # Normalize and clean inputs
        if "device_type" in values and values["device_type"] is not None:
            val = str(values["device_type"]).lower()
            if val not in DEVICE_TYPES:
                raise ValueError(f"Invalid device_type: {val}")
            values["device_type"] = val
            
        for string_field in ["vendor", "location"]:
            if string_field in values and values[string_field] is not None:
                values[string_field] = str(values[string_field]).strip()
                
        return values

class InterfaceMetricsFilters(BaseModel):
    metric: str
    operator: str
    threshold: float

    @model_validator(mode="before")
    @classmethod
    def validate_fields(cls, values: Dict[str, Any]) -> Dict[str, Any]:
        allowed_keys = {"metric", "operator", "threshold"}
        for k in values.keys():
            if k not in allowed_keys:
                raise ValueError(f"Unknown filter key: {k}")
                
        if "metric" not in values or "operator" not in values or "threshold" not in values:
            raise ValueError("metric, operator, and threshold are required.")
            
        metric = str(values["metric"]).lower()
        operator = str(values["operator"]).lower()
        try:
            threshold = float(values["threshold"])
        except (TypeError, ValueError):
            raise ValueError("threshold must be a number.")
            
        if metric not in INTERFACE_METRICS:
            raise ValueError(f"Invalid metric: {metric}")
        if operator not in OPERATORS:
            raise ValueError(f"Invalid operator: {operator}")
        if not (0 <= threshold <= 10000):
            raise ValueError(f"threshold must be between 0 and 10000, got: {threshold}")
            
        values["metric"] = metric
        values["operator"] = operator
        values["threshold"] = threshold
        return values

class DeviceMetricsFilters(BaseModel):
    metric: str
    operator: str
    threshold: float

    @model_validator(mode="before")
    @classmethod
    def validate_fields(cls, values: Dict[str, Any]) -> Dict[str, Any]:
        allowed_keys = {"metric", "operator", "threshold"}
        for k in values.keys():
            if k not in allowed_keys:
                raise ValueError(f"Unknown filter key: {k}")
                
        if "metric" not in values or "operator" not in values or "threshold" not in values:
            raise ValueError("metric, operator, and threshold are required.")
            
        metric = str(values["metric"]).lower()
        operator = str(values["operator"]).lower()
        try:
            threshold = float(values["threshold"])
        except (TypeError, ValueError):
            raise ValueError("threshold must be a number.")
            
        if metric not in DEVICE_METRICS:
            raise ValueError(f"Invalid metric: {metric}")
        if operator not in OPERATORS:
            raise ValueError(f"Invalid operator: {operator}")
            
        # Specific sub-ranges
        if metric in ["cpu_usage", "memory_usage"] and not (0 <= threshold <= 100):
            raise ValueError(f"Percentage metrics must be between 0 and 100: {threshold}")
        if metric == "uptime_seconds" and threshold < 0:
            raise ValueError(f"Uptime threshold cannot be negative: {threshold}")
            
        values["metric"] = metric
        values["operator"] = operator
        values["threshold"] = threshold
        return values

class ConfigChangesFilters(BaseModel):
    changed_by: Optional[str] = None
    change_type: Optional[str] = None
    date: Optional[str] = None

    @model_validator(mode="before")
    @classmethod
    def validate_fields(cls, values: Dict[str, Any]) -> Dict[str, Any]:
        allowed_keys = {"changed_by", "change_type", "date"}
        for k in values.keys():
            if k not in allowed_keys:
                raise ValueError(f"Unknown filter key: {k}")
                
        if "changed_by" in values and values["changed_by"] is not None:
            values["changed_by"] = str(values["changed_by"]).strip()
            
        if "change_type" in values and values["change_type"] is not None:
            values["change_type"] = str(values["change_type"]).strip()
            
        if "date" in values and values["date"] is not None:
            date_str = str(values["date"]).strip()
            # Verify YYYY-MM-DD
            if not re.match(r"^\d{4}-\d{2}-\d{2}$", date_str):
                raise ValueError("date must be in YYYY-MM-DD format.")
            values["date"] = date_str
            
        return values

class ActiveAlertsFilters(BaseModel):
    severity: Optional[str] = None
    alert_type: Optional[str] = None

    @model_validator(mode="before")
    @classmethod
    def validate_fields(cls, values: Dict[str, Any]) -> Dict[str, Any]:
        allowed_keys = {"severity", "alert_type"}
        for k in values.keys():
            if k not in allowed_keys:
                raise ValueError(f"Unknown filter key: {k}")
                
        if "severity" in values and values["severity"] is not None:
            val = str(values["severity"]).lower()
            if val not in ALERT_SEVERITIES:
                raise ValueError(f"Invalid severity: {val}")
            values["severity"] = val
            
        if "alert_type" in values and values["alert_type"] is not None:
            values["alert_type"] = str(values["alert_type"]).strip()
            
        return values

class DeviceUptimeFilters(BaseModel):
    hostname: Optional[str] = None

    @model_validator(mode="before")
    @classmethod
    def validate_fields(cls, values: Dict[str, Any]) -> Dict[str, Any]:
        allowed_keys = {"hostname"}
        for k in values.keys():
            if k not in allowed_keys:
                raise ValueError(f"Unknown filter key: {k}")
        if "hostname" in values and values["hostname"] is not None:
            values["hostname"] = str(values["hostname"]).strip().lower()
        return values

def validate_intent_and_filters(intent: str, filters: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validates intent against the whitelist and executes strict Pydantic checks
    on the filters dictionary.
    
    Raises OutOfScopeException if validation fails.
    """
    intent = str(intent).lower().strip()
    
    # 1. Reject out of scope intents immediately
    if intent not in [
        "device_status", "device_inventory", "interface_metrics", 
        "device_metrics", "config_changes", "active_alerts", 
        "alert_summary", "device_uptime"
    ]:
        raise OutOfScopeException("Intent is out of scope or unknown.")

    # Remove None values from filters to make Pydantic processing simpler
    cleaned_filters = {k: v for k, v in filters.items() if v is not None}

    try:
        if intent == "device_status":
            validated = DeviceStatusFilters(**cleaned_filters)
            return {"intent": intent, "filters": validated.model_dump(exclude_none=True)}
            
        elif intent == "device_inventory":
            validated = DeviceInventoryFilters(**cleaned_filters)
            return {"intent": intent, "filters": validated.model_dump(exclude_none=True)}
            
        elif intent == "interface_metrics":
            validated = InterfaceMetricsFilters(**cleaned_filters)
            return {"intent": intent, "filters": validated.model_dump(exclude_none=True)}
            
        elif intent == "device_metrics":
            validated = DeviceMetricsFilters(**cleaned_filters)
            return {"intent": intent, "filters": validated.model_dump(exclude_none=True)}
            
        elif intent == "config_changes":
            validated = ConfigChangesFilters(**cleaned_filters)
            return {"intent": intent, "filters": validated.model_dump(exclude_none=True)}
            
        elif intent == "active_alerts":
            validated = ActiveAlertsFilters(**cleaned_filters)
            return {"intent": intent, "filters": validated.model_dump(exclude_none=True)}
            
        elif intent == "device_uptime":
            validated = DeviceUptimeFilters(**cleaned_filters)
            return {"intent": intent, "filters": validated.model_dump(exclude_none=True)}
            
        elif intent == "alert_summary":
            # alert_summary has no filters to validate
            if cleaned_filters:
                raise OutOfScopeException("alert_summary intent does not accept any filters.")
            return {"intent": intent, "filters": {}}
            
    except ValidationError as e:
        # Wrap any Pydantic errors into our domain out of scope exception
        raise OutOfScopeException(f"Filter validation failed: {str(e)}") from e

    raise OutOfScopeException("Unhandled intent validation.")
