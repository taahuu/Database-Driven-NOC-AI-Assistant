import pytest
from typing import Generator
from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock, ANY

from app.main import app
from app.config import settings
from app.db.session import get_db_ro

@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    # Set up client with mocked DB
    mock_conn = AsyncMock()
    app.dependency_overrides[get_db_ro] = lambda: mock_conn
    
    with TestClient(app) as c:
        yield c
        
    app.dependency_overrides.clear()

def test_get_devices_unauthorized(client: TestClient) -> None:
    response = client.get("/api/v1/devices")
    assert response.status_code == 401

@patch("app.api.devices.get_devices", new_callable=AsyncMock)
def test_get_devices_success(
    mock_get_devices: AsyncMock,
    client: TestClient
) -> None:
    mock_get_devices.return_value = [{"device_id": 1, "hostname": "R1", "status": "up"}]
    
    response = client.get(
        "/api/v1/devices",
        headers={"X-API-Key": settings.X_API_KEY}
    )
    
    assert response.status_code == 200
    assert response.json() == [{"device_id": 1, "hostname": "R1", "status": "up"}]
    mock_get_devices.assert_called_once()

@patch("app.api.devices.get_device_by_id", new_callable=AsyncMock)
def test_get_device_by_id_success(
    mock_get_device: AsyncMock,
    client: TestClient
) -> None:
    mock_get_device.return_value = {"device_id": 1, "hostname": "R1", "status": "up"}
    
    response = client.get(
        "/api/v1/devices/1",
        headers={"X-API-Key": settings.X_API_KEY}
    )
    
    assert response.status_code == 200
    assert response.json() == {"device_id": 1, "hostname": "R1", "status": "up"}
    mock_get_device.assert_called_once_with(conn=ANY, device_id=1)

@patch("app.api.devices.get_device_by_id", new_callable=AsyncMock)
def test_get_device_by_id_not_found(
    mock_get_device: AsyncMock,
    client: TestClient
) -> None:
    mock_get_device.return_value = None
    
    response = client.get(
        "/api/v1/devices/999",
        headers={"X-API-Key": settings.X_API_KEY}
    )
    
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()

@patch("app.api.packages.get_package_issues", new_callable=AsyncMock)
def test_get_packages_issues_success(
    mock_get_pkg_issues: AsyncMock,
    client: TestClient
) -> None:
    mock_get_pkg_issues.return_value = [{"package_name": "daemon", "issue_detected": True}]
    
    response = client.get(
        "/api/v1/packages/issues",
        headers={"X-API-Key": settings.X_API_KEY}
    )
    
    assert response.status_code == 200
    assert response.json() == [{"package_name": "daemon", "issue_detected": True}]

@patch("app.api.ping.get_ping_issues", new_callable=AsyncMock)
def test_get_ping_issues_success(
    mock_get_ping_issues: AsyncMock,
    client: TestClient
) -> None:
    mock_get_ping_issues.return_value = [{"ip_address": "10.1.1.1", "ping_status": "down"}]
    
    response = client.get(
        "/api/v1/ping/issues",
        headers={"X-API-Key": settings.X_API_KEY}
    )
    
    assert response.status_code == 200
    assert response.json() == [{"ip_address": "10.1.1.1", "ping_status": "down"}]

@patch("app.api.alerts.get_active_alerts", new_callable=AsyncMock)
def test_get_active_alerts_success(
    mock_get_alerts: AsyncMock,
    client: TestClient
) -> None:
    mock_get_alerts.return_value = [{"alert_id": 1, "severity": "critical"}]
    
    response = client.get(
        "/api/v1/alerts/active",
        headers={"X-API-Key": settings.X_API_KEY}
    )
    
    assert response.status_code == 200
    assert response.json() == [{"alert_id": 1, "severity": "critical"}]

@patch("app.api.metrics.get_network_metrics", new_callable=AsyncMock)
def test_get_device_metrics_success(
    mock_get_metrics: AsyncMock,
    client: TestClient
) -> None:
    mock_get_metrics.return_value = [{"cpu_usage": 15.5, "memory_usage": 40.0}]
    
    response = client.get(
        "/api/v1/metrics/1",
        headers={"X-API-Key": settings.X_API_KEY}
    )
    
    assert response.status_code == 200
    assert response.json() == [{"cpu_usage": 15.5, "memory_usage": 40.0}]
