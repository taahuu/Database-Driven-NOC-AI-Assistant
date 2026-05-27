from typing import Generator
import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock, ANY

from app.dependencies import USER_REQUESTS_LOG
from app.main import app
from app.config import settings
from app.db.session import get_db_ro, get_db_audit

@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    # Clear rate limit logs to prevent state leak across tests
    USER_REQUESTS_LOG.clear()
    
    # Override database connections to prevent active socket connections during test runs
    mock_conn = AsyncMock()
    app.dependency_overrides[get_db_ro] = lambda: mock_conn
    app.dependency_overrides[get_db_audit] = lambda: mock_conn
    
    with TestClient(app) as c:
        yield c
        
    app.dependency_overrides.clear()

def test_query_unauthorized(client: TestClient) -> None:
    # Send a request with no auth headers
    response = client.post("/api/v1/query", json={"question": "show devices"})
    assert response.status_code == 401
    assert "detail" in response.json()

def test_query_invalid_api_key(client: TestClient) -> None:
    # Send request with invalid API Key
    response = client.post(
        "/api/v1/query",
        json={"question": "show devices"},
        headers={"X-API-Key": "wrong-key-123"}
    )
    assert response.status_code == 401

@patch("app.api.query.run_query_pipeline", new_callable=AsyncMock)
def test_query_success_with_api_key(
    mock_pipeline: AsyncMock,
    client: TestClient
) -> None:
    # Setup mock return data
    mock_pipeline.return_value = {
        "answer": "Here are the up routers:\n\n* nyc-router-01",
        "data": [{"hostname": "nyc-router-01", "status": "up"}],
        "intent": {"intent": "device_status", "filters": {"status": "up"}},
        "timing": {
            "intent_extraction_ms": 100,
            "query_execution_ms": 10,
            "response_formatting_ms": 150,
            "total_ms": 260
        }
    }
    
    response = client.post(
        "/api/v1/query",
        json={"question": "show me up routers"},
        headers={"X-API-Key": settings.X_API_KEY}
    )
    
    assert response.status_code == 200
    res_data = response.json()
    assert res_data["answer"] == "Here are the up routers:\n\n* nyc-router-01"
    assert len(res_data["data"]) == 1
    assert res_data["intent"]["intent"] == "device_status"
    assert res_data["timing"]["total_ms"] == 260
    
    mock_pipeline.assert_called_once_with(
        user_question="show me up routers",
        user_id="dev-onboarding-user",
        db_ro=ANY,
        db_audit=ANY
    )

def test_query_rate_limiter(client: TestClient) -> None:
    # Reset or clear logs if we want, but since they are in-memory,
    # we can flood 11 requests and verify that the 11th triggers a 429.
    headers = {"X-API-Key": settings.X_API_KEY}
    
    with patch("app.api.query.run_query_pipeline", new_callable=AsyncMock) as mock_pipeline:
        mock_pipeline.return_value = {
            "answer": "ok",
            "data": [],
            "intent": {"intent": "device_status", "filters": {}},
            "timing": {"intent_extraction_ms": 0, "query_execution_ms": 0, "response_formatting_ms": 0, "total_ms": 0}
        }
        
        # Send 10 requests successfully
        for _ in range(10):
            res = client.post("/api/v1/query", json={"question": "test"}, headers=headers)
            assert res.status_code == 200
            
        # 11th request must fail with 429
        res = client.post("/api/v1/query", json={"question": "test"}, headers=headers)
        assert res.status_code == 429
        assert "Rate limit exceeded" in res.json()["detail"]
