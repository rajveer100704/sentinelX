import pytest
from httpx import AsyncClient, ASGITransport
from unittest.mock import AsyncMock

@pytest.fixture
async def client():
    # Final product namespace: sentinelx.api.main
    from sentinelx.api.main import app
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

@pytest.fixture
def headers():
    return {
        "Content-Type": "application/json",
        "x-api-key": "sk-sentinelx-dev-123456"
    }

@pytest.fixture
def mock_openai_response(monkeypatch):
    mock_openai = AsyncMock()
    mock_openai.generate.return_value = "mocked OpenAI response"
    # Patch the instance inside the API routes
    monkeypatch.setattr("sentinelx.api.routes.openai_client", mock_openai, raising=False)
    return mock_openai

@pytest.fixture
def mock_ollama_response(monkeypatch):
    mock_ollama = AsyncMock()
    mock_ollama.generate.return_value = "mocked Ollama response"
    monkeypatch.setattr("sentinelx.api.routes.ollama_client", mock_ollama, raising=False)
    return mock_ollama

@pytest.fixture(autouse=True)
def mock_external_deps(monkeypatch, mock_openai_response, mock_ollama_response):
    """
    Standardize all infrastructure mocks for the new sentinelx.* namespace.
    """
    mock_redis = AsyncMock()
    mock_redis.evalsha.return_value = [1, 20.0]
    monkeypatch.setattr("sentinelx.middleware.rate_limit.redis_client", mock_redis, raising=False)
    
    return mock_openai_response, mock_ollama_response, mock_redis
