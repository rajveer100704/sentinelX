import pytest
import uuid

@pytest.mark.asyncio
async def test_api_response_contract(client, headers, mock_openai_response, monkeypatch):
    from sentinelx.api.routes import is_allowed
    async def mock_allowed(*args, **kwargs): return True, 20
    monkeypatch.setattr("sentinelx.api.routes.is_allowed", mock_allowed)

    res = await client.post("/chat", headers=headers, json={"query": "hello"})
    data = res.json()
    
    # REQUIRED fields as per enterprise contract
    assert "response" in data
    assert "blocked" in data
    assert "risk_score" in data
    assert "risk_level" in data
    assert "model_used" in data
    assert "trace" in data
    
    trace = data["trace"]
    assert "request_id" in trace
    assert "status" in trace
    assert "decision_path" in trace
    assert "timeout_budget_ms" in trace

@pytest.mark.asyncio
async def test_stateless_isolation(client, headers, monkeypatch):
    from sentinelx.api.routes import is_allowed
    async def mock_allowed(*args, **kwargs): return True, 20
    monkeypatch.setattr("sentinelx.api.routes.is_allowed", mock_allowed)

    res1 = await client.post("/chat", headers=headers, json={"query": "first"})
    res2 = await client.post("/chat", headers=headers, json={"query": "second"})
    
    data1 = res1.json()
    data2 = res2.json()
    
    # Verify unique request IDs
    assert data1["trace"]["request_id"] != data2["trace"]["request_id"]
    # Ensure no trace leak between requests
    assert "first" not in str(data2["trace"])
    assert "second" not in str(data1["trace"])

@pytest.mark.asyncio
async def test_latency_budget_enforcement(client, headers, monkeypatch):
    from sentinelx.api.routes import is_allowed
    async def mock_allowed(*args, **kwargs): return True, 20
    monkeypatch.setattr("sentinelx.api.routes.is_allowed", mock_allowed)

    res = await client.post("/chat", headers=headers, json={"query": "logic test"})
    trace = res.json()["trace"]
    
    # Verify budgets are within conservative enterprise bounds
    assert trace["timeout_budget_ms"] <= 12000 
    assert trace["timeout_budget_ms"] >= 8000
