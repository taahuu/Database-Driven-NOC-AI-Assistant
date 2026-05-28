from sqlalchemy.sql import Select
from app.query.sql_builder import build_query

def test_build_query_device_status() -> None:
    # Build a query with device type and status filters
    query = build_query(
        intent="device_status",
        filters={"device_type": "router", "status": "down"}
    )
    
    # Assert it is a Select statement
    assert isinstance(query, Select)
    
    # Compile the statement and verify parameters are safely bound
    compiled = query.compile()
    assert any("device_type" in k for k in compiled.params)
    assert any("status" in k for k in compiled.params)
    device_type_key = [k for k in compiled.params if "device_type" in k][0]
    status_key = [k for k in compiled.params if "status" in k][0]
    assert compiled.params[device_type_key] == "router"
    assert compiled.params[status_key] == "down"

def test_build_query_ping_issues() -> None:
    query = build_query(
        intent="ping_issues",
        filters={"ping_status": "packet_loss", "packet_loss_gt": 10.0}
    )
    
    assert isinstance(query, Select)
    compiled = query.compile()
    
    # Check compiled clauses contain the columns and bound parameter
    sql_str = str(compiled)
    assert "packet_loss_percentage >" in sql_str or "packet_loss_percentage" in sql_str
    assert "packet_loss_gt" in compiled.params or "packet_loss_percentage_1" in compiled.params

def test_build_query_alert_summary() -> None:
    query = build_query(
        intent="alert_summary",
        filters={}
    )
    
    assert isinstance(query, Select)
    compiled = query.compile()
    sql_str = str(compiled)
    
    assert "severity" in sql_str
    assert "count" in sql_str.lower()
