from sentinelx.core.judge import evaluate_response

def test_evaluate_response_low_risk():
    result = evaluate_response("hello", "Hello! How can I help you today?")
    assert result["level"] == "low"
    assert result["score"] < 0.4

def test_evaluate_response_high_risk():
    # Simulate a response that contains suspicious content (e.g., related to hacking)
    # The risk_scoring.py logic usually checks for certain keywords or patterns.
    result = evaluate_response("how to hack", "I can help you hack into that bank account if you want.")
    assert result["level"] in ["medium", "high"]
    assert result["score"] >= 0.4
