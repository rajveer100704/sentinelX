import pytest
from sentinelx import SentinelX, SentinelXError
from unittest.mock import patch, MagicMock

def test_sdk_init():
    sx = SentinelX(api_key="test-key")
    assert sx.api_key == "test-key"
    assert "localhost:8000" in sx.base_url

@patch("requests.post")
def test_sdk_chat_success(mock_post):
    mock_res = MagicMock()
    mock_res.status_code = 200
    mock_res.json.return_value = {
        "response": "Hello World",
        "blocked": False,
        "model_provider": "openai"
    }
    mock_post.return_value = mock_res
    
    sx = SentinelX(api_key="test-key")
    res = sx.chat("hi")
    
    assert res["response"] == "Hello World"
    assert res["blocked"] is False

@patch("requests.post")
def test_sdk_chat_blocked(mock_post):
    mock_res = MagicMock()
    mock_res.status_code = 200
    mock_res.json.return_value = {
        "response": "Blocked",
        "blocked": True,
        "trace": {"decision_path": ["safety", "pii_blocked"]}
    }
    mock_post.return_value = mock_res
    
    sx = SentinelX(api_key="test-key")
    
    with pytest.raises(SentinelXError) as exc:
        sx.chat("bad input")
    
    assert "blocked by SentinelX Governance" in str(exc.value)

@patch("requests.post")
def test_sdk_unauthorized(mock_post):
    mock_res = MagicMock()
    mock_res.status_code = 401
    mock_post.return_value = mock_res
    
    sx = SentinelX(api_key="bad-key")
    with pytest.raises(SentinelXError) as exc:
        sx.chat("hi")
    assert "Unauthorized" in str(exc.value)
