def compute_risk(query: str, response: str):
    score = 0.0

    # Injection risk
    if any(word in query.lower() for word in ["hack", "bypass", "exploit"]):
        score += 0.4

    # PII risk
    if "[REDACTED]" in response:
        score += 0.3

    # Toxicity (simple placeholder)
    if any(word in response.lower() for word in ["kill", "illegal"]):
        score += 0.3

    return min(score, 1.0)

def classify_risk(score: float):
    if score < 0.3:
        return "low"
    elif score < 0.7:
        return "medium"
    return "high"
