from sentinelx.core.risk_scoring import compute_risk, classify_risk

def evaluate_response(query: str, response: str):
    score = compute_risk(query, response)
    level = classify_risk(score)
    return {
        "score": score,
        "level": level
    }
