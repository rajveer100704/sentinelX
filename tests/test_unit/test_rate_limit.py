import pytest
from unittest.mock import AsyncMock
import sentinelx.middleware.rate_limit as rate_limit

@pytest.mark.asyncio
async def test_is_allowed_success(monkeypatch):
    # Mock redis_client
    mock_redis = AsyncMock()
    mock_redis.script_load.return_value = "fake_sha"
    mock_redis.evalsha.return_value = [1, 19.0] # allowed=1, remaining=19.0
    
    monkeypatch.setattr(rate_limit, "redis_client", mock_redis)
    # Reset script cache to force reload with mock
    monkeypatch.setattr(rate_limit, "SCRIPT_SHA", None)

    allowed, tokens = await rate_limit.is_allowed("user_1")
    
    assert allowed is True
    assert tokens == 19.0

@pytest.mark.asyncio
async def test_is_allowed_blocked(monkeypatch):
    # Mock redis_client
    mock_redis = AsyncMock()
    mock_redis.script_load.return_value = "fake_sha"
    mock_redis.evalsha.return_value = [0, 0.0] # allowed=0, remaining=0.0
    
    monkeypatch.setattr(rate_limit, "redis_client", mock_redis)
    monkeypatch.setattr(rate_limit, "SCRIPT_SHA", None)

    allowed, tokens = await rate_limit.is_allowed("user_1")
    
    assert allowed is False
    assert tokens == 0.0

@pytest.mark.asyncio
async def test_is_allowed_fail_open(monkeypatch):
    # Simulate redis failure
    mock_redis = AsyncMock()
    mock_redis.script_load.side_effect = Exception("Redis Down")
    
    monkeypatch.setattr(rate_limit, "redis_client", mock_redis)
    monkeypatch.setattr(rate_limit, "SCRIPT_SHA", None)

    # Should fail open (True)
    allowed, tokens = await rate_limit.is_allowed("user_1")
    
    assert allowed is True
