import pytest
from app.query.intent_validator import validate_intent_and_filters, OutOfScopeException

def test_validate_valid_device_status() -> None:
    # Test valid combination
    res = validate_intent_and_filters(
        intent="device_status",
        filters={"device_type": "router", "status": "up"}
    )
    assert res["intent"] == "device_status"
    assert res["filters"]["device_type"] == "router"
    assert res["filters"]["status"] == "up"

def test_validate_invalid_device_status_filters() -> None:
    # Invalid device_type value
    with pytest.raises(OutOfScopeException):
        validate_intent_and_filters(
            intent="device_status",
            filters={"device_type": "mainframe", "status": "up"}
        )
        
    # Invalid status value
    with pytest.raises(OutOfScopeException):
        validate_intent_and_filters(
            intent="device_status",
            filters={"device_type": "router", "status": "sleeping"}
        )

    # Unknown key for device_status
    with pytest.raises(OutOfScopeException):
        validate_intent_and_filters(
            intent="device_status",
            filters={"device_type": "router", "vendor": "Cisco"}
        )

def test_validate_interface_metrics_bounds() -> None:
    # Valid interface metric threshold (packet loss %)
    res = validate_intent_and_filters(
        intent="interface_metrics",
        filters={"metric": "packet_loss", "operator": "gt", "threshold": 5.5}
    )
    assert res["intent"] == "interface_metrics"
    assert res["filters"]["threshold"] == 5.5
    
    # Invalid operator
    with pytest.raises(OutOfScopeException):
        validate_intent_and_filters(
            intent="interface_metrics",
            filters={"metric": "packet_loss", "operator": "multiply", "threshold": 5}
        )

    # Threshold too high (limit is 10000)
    with pytest.raises(OutOfScopeException):
        validate_intent_and_filters(
            intent="interface_metrics",
            filters={"metric": "packet_loss", "operator": "gt", "threshold": 12000}
        )
        
    # Threshold too low
    with pytest.raises(OutOfScopeException):
        validate_intent_and_filters(
            intent="interface_metrics",
            filters={"metric": "packet_loss", "operator": "gt", "threshold": -1}
        )

def test_validate_device_metrics_bounds() -> None:
    # Valid CPU threshold
    res = validate_intent_and_filters(
        intent="device_metrics",
        filters={"metric": "cpu_usage", "operator": "gte", "threshold": 95}
    )
    assert res["filters"]["threshold"] == 95.0
    
    # Invalid CPU threshold (out of percentage bounds 0-100)
    with pytest.raises(OutOfScopeException):
        validate_intent_and_filters(
            intent="device_metrics",
            filters={"metric": "cpu_usage", "operator": "gt", "threshold": 105}
        )

def test_validate_out_of_scope_intent() -> None:
    # Entirely unsupported intent
    with pytest.raises(OutOfScopeException):
        validate_intent_and_filters(
            intent="delete_all_databases",
            filters={}
        )
        
    # Standard out_of_scope label
    with pytest.raises(OutOfScopeException):
        validate_intent_and_filters(
            intent="out_of_scope",
            filters={}
        )
