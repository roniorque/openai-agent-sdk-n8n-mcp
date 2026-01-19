# Workflow endpoint tests
import pytest
from unittest.mock import patch, AsyncMock


@pytest.mark.asyncio
async def test_health_check(async_client):
    """Test the health check endpoint returns healthy status."""
    response = await async_client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "message" in data


@pytest.mark.asyncio
async def test_workflow_run_success(async_client):
    """Test successful workflow execution."""
    mock_result = {"output_text": "Hi John, Hope you've been well!"}
    
    with patch(
        "app.api.routes.workflow.run_workflow",
        new_callable=AsyncMock,
        return_value=mock_result
    ):
        response = await async_client.post(
            "/api/v1/workflow/run",
            json={
                "input_as_text": "Customer Name: John\nItem Name: Boots\nDate: 1 year ago"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "output_text" in data
        assert data["message"] == "Workflow executed successfully"


@pytest.mark.asyncio
async def test_workflow_run_missing_input(async_client):
    """Test workflow with missing required input field."""
    response = await async_client.post(
        "/api/v1/workflow/run",
        json={}
    )
    
    assert response.status_code == 422  # Validation error


@pytest.mark.asyncio
async def test_workflow_run_error(async_client):
    """Test workflow error handling."""
    with patch(
        "app.api.routes.workflow.run_workflow",
        new_callable=AsyncMock,
        side_effect=Exception("Test error")
    ):
        response = await async_client.post(
            "/api/v1/workflow/run",
            json={"input_as_text": "Test input"}
        )
        
        assert response.status_code == 500
        data = response.json()
        assert "detail" in data
