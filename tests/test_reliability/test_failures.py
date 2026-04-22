import pytest
from unittest.mock import AsyncMock

@pytest.mark.asyncio
async def test_openai_fallback_to_ollama(client, headers, mock_external_deps):
    mock_openai, mock_ollama, _ = mock_external_deps
    
    # 1. Force OpenAI failure on the mocked instance
    mock_openai.generate.side_effect = Exception("OpenAI Service Down")

    # 2. Use a query that triggers GPT-4 routing (code-related)
    # This ensures the 'openai' branch is taken first, then fails over.
    payload = {"query": "Write python code to reverse a string"}
    res = await client.post("/chat", headers=headers, json=payload)
    
    assert res.status_code == 200
    data = res.json()
    
    # Should use Ollama fallback
    assert data["model_provider"] == "ollama"
    assert "mocked Ollama" in data["response"]
    # Fallback path should be marked as degraded
    assert data["trace"]["status"] == "degraded"

@pytest.mark.asyncio
async def test_total_system_failure(client, headers, mock_external_deps):
    mock_openai, mock_ollama, _ = mock_external_deps
    
    # Both services down
    mock_openai.generate.side_effect = Exception("Down")
    mock_ollama.generate.side_effect = Exception("Down")

    payload = {"query": "hello"}
    res = await client.post("/chat", headers=headers, json=payload)
    
    assert res.status_code == 200
    data = res.json()
    assert data["trace"]["status"] == "failed"
    assert "Service temporarily unavailable" in data["response"]
