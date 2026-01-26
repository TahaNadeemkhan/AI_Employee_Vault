"""Integration tests for Docker Compose health."""
import httpx
import pytest
import subprocess
import time

# Skip this test if docker-compose is not running
# In a CI pipeline, we would start docker-compose before running this
@pytest.mark.integration
async def test_api_gateway_health():
    """Verify API Gateway is healthy."""
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get("http://localhost:8000/health")
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "healthy"
        except httpx.ConnectError:
            pytest.fail("Could not connect to API Gateway. Is docker-compose running?")

@pytest.mark.integration
async def test_vault_service_health():
    """Verify Vault Service is healthy."""
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get("http://localhost:8001/health")
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "healthy"
        except httpx.ConnectError:
            pytest.fail("Could not connect to Vault Service. Is docker-compose running?")
