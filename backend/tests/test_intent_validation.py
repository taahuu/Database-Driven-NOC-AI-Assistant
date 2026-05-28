import pytest
from app.query.intent_validator import validate_intent_and_filters, OutOfScopeException

def test_validate_valid_device_status() -> None:
    # Test valid combination
    res = validate_intent_and_filters(
        intent="device_status",
        filters={"device_type": "router", "status": "unavailable"}
    )
    assert res["intent"] == "device_status"
    assert res["filters"]["device_type"] == "router"
    assert res["filters"]["status"] == "unavailable"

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
            filters={"device_type": "router", "non_existent_key": "someval"}
        )

def test_validate_ping_issues_bounds() -> None:
    # Valid ping issue packet loss filter
    res = validate_intent_and_filters(
        intent="ping_issues",
        filters={"ping_status": "packet_loss", "packet_loss_gt": 10.5}
    )
    assert res["intent"] == "ping_issues"
    assert res["filters"]["packet_loss_gt"] == 10.5
    
    # Invalid packet loss threshold (> 100)
    with pytest.raises(OutOfScopeException):
        validate_intent_and_filters(
            intent="ping_issues",
            filters={"packet_loss_gt": 105.0}
        )
        
    # Invalid packet loss threshold (< 0)
    with pytest.raises(OutOfScopeException):
        validate_intent_and_filters(
            intent="ping_issues",
            filters={"packet_loss_gt": -2.0}
        )

def test_validate_active_alerts_severity() -> None:
    # Valid alerts severity
    res = validate_intent_and_filters(
        intent="active_alerts",
        filters={"severity": "critical", "alert_type": "device_unreachable"}
    )
    assert res["filters"]["severity"] == "critical"
    
    # Invalid severity value
    with pytest.raises(OutOfScopeException):
        validate_intent_and_filters(
            intent="active_alerts",
            filters={"severity": "very_high"}
        )

def test_validate_out_of_scope_intent() -> None:
    # Entirely unsupported intent
    with pytest.raises(OutOfScopeException):
        validate_intent_and_filters(
            intent="drop_table_devices",
            filters={}
        )
        
    # Standard out_of_scope label
    with pytest.raises(OutOfScopeException):
        validate_intent_and_filters(
            intent="out_of_scope",
            filters={}
        )
