import pytest

@pytest.mark.asyncio
async def test_trace_completeness(client, headers, mock_external_deps, monkeypatch):
    # mocks are autouse, so no need to manually patch unless specific behavior needed
    res = await client.post("/chat", headers=headers, json={"query": "hello"})
    data = res.json()
    
    trace = data["trace"]
    assert "request_id" in trace
    assert "decision_path" in trace
    assert "status" in trace
    assert "latency_ms" in trace
    assert "model_provider" in trace
    assert "timeout_budget_ms" in trace

@pytest.mark.asyncio
async def test_metrics_endpoint_active(client, headers, mock_external_deps):
    # Call chat once to ensure some metrics are populated
    await client.post("/chat", headers=headers, json={"query": "ping"})
    
    res = await client.get("/metrics")
    assert res.status_code == 200
    # Prometheus metrics usually have a TYPE and HELP line first, then the value
    assert "sentinelx_requests_total" in res.text
