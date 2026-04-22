from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from fastapi.responses import Response

# Metrics Definitions
REQUEST_COUNT = Counter("sentinelx_requests_total", "Total requests processed", ["method", "endpoint", "status"])
BLOCKED_REQUESTS = Counter("sentinelx_blocked_total", "Total blocked requests", ["reason"])
REQUEST_LATENCY = Histogram("sentinelx_request_latency_seconds", "Request latency in seconds")
RISK_LEVEL_COUNT = Counter("sentinelx_risk_levels_total", "Requests by risk level", ["level"])
DEGRADED_REQUESTS = Counter("sentinelx_degraded_total", "Total requests that triggered a model fallback")

def get_metrics():
    """
    Returns the latest prometheus metrics as a response.
    """
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)
