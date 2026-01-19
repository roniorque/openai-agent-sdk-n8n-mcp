# Test configuration and fixtures
import pytest
from httpx import AsyncClient, ASGITransport
from unittest.mock import patch, MagicMock


@pytest.fixture
def mock_settings():
    """Mock settings for testing."""
    with patch("app.config.get_settings") as mock:
        settings = MagicMock()
        settings.APP_NAME = "Test API"
        settings.APP_VERSION = "1.0.0"
        settings.DEBUG = True
        settings.OPENAI_API_KEY = "test-api-key"
        settings.CORS_ORIGINS = ["http://localhost:3000"]
        settings.LOG_LEVEL = "DEBUG"
        mock.return_value = settings
        yield settings


@pytest.fixture
async def async_client(mock_settings):
    """Async test client for API testing."""
    from app.main import app
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
