from fastapi import APIRouter, Depends, HTTPException
from sentinelx.api.schemas import ChatRequest, Response, HealthResponse
from sentinelx.api.auth import verify_key
from sentinelx.middleware.rate_limit import is_allowed
from sentinelx.core.engine import apply_policies
from sentinelx.core.input_filter import run_input_checks
from sentinelx.core.tool_validator import validate_tool_call
from sentinelx.core.llm_guard import hybrid_detect
from sentinelx.core.router import route_request
from sentinelx.core.judge import evaluate_response
from sentinelx.infra.openai_client import OpenAIClient
from sentinelx.infra.ollama_client import OllamaClient
from sentinelx.observability.logging import log_event
from sentinelx.observability.metrics import REQUEST_COUNT, BLOCKED_REQUESTS, REQUEST_LATENCY, RISK_LEVEL_COUNT, DEGRADED_REQUESTS, get_metrics
from sentinelx.config import SentinelConfig
import time
import asyncio
import uuid

router = APIRouter()
openai_client = OpenAIClient()
ollama_client = OllamaClient()

semaphore = asyncio.Semaphore(15)

def classify_risk(risk_score: float) -> str:
    if risk_score >= 0.8: return "high"
    if risk_score >= 0.4: return "medium"
    return "low"

def build_response(response: str, model_used: str, model_provider: str, risk: float, blocked: bool, trace: dict) -> Response:
    """
    Centralized builder to enforce the enterprise API contract.
    """
    risk_level = classify_risk(risk)
    if SentinelConfig.ENABLE_METRICS:
        RISK_LEVEL_COUNT.labels(level=risk_level).inc()
    
    full_trace = {
        "request_id": trace.get("request_id", "unknown"),
        "decision_path": trace.get("decision_path", []),
        "latency_ms": trace.get("latency_ms", 0.0),
        "status": trace.get("status", "blocked" if blocked else "success"),
        "model_provider": model_provider or trace.get("model_provider", "none"),
        "timeout_budget_ms": trace.get("timeout_budget_ms", 0),
        "normalization_applied": trace.get("normalization_applied", True)
    }

    if blocked and SentinelConfig.ENABLE_METRICS:
        reason = full_trace["decision_path"][-1] if full_trace["decision_path"] else "blocked"
        BLOCKED_REQUESTS.labels(reason=reason).inc()
        
    return Response(
        response=response,
        model_used=model_used,
        model_provider=full_trace["model_provider"],
        risk_score=risk,
        risk_level=risk_level,
        blocked=blocked,  
        trace=full_trace
    )

@router.post("/chat", response_model=Response)
async def chat(req: ChatRequest, auth: tuple = Depends(verify_key)):
    start_time = time.time()
    req_id = str(uuid.uuid4())
    if SentinelConfig.ENABLE_METRICS:
        REQUEST_COUNT.labels(method="POST", endpoint="/chat", status="200").inc()
    
    api_key, key_meta = auth
    decision_path = []
    
    def _get_latency(): return (time.time() - start_time) * 1000

    # 1. Modular Rate Limiting
    if SentinelConfig.ENABLE_RATE_LIMIT:
        allowed, remaining = await is_allowed(
            user_id=api_key,
            rate=key_meta.get("rate", 20),
            window_sec=key_meta.get("window", 60)
        )
        if not allowed:
            trace = {"request_id": req_id, "decision_path": ["rate_limit: blocked"], "latency_ms": _get_latency(), "status": "blocked"}
            return build_response("Rate limit exceeded.", "none", "none", 1.0, True, trace)

    # 2. Safety Dual-View Processing
    safety_result = run_input_checks(req.query)
    decision_path.append("safety: dual-view analyzed")
    
    if safety_result["pii"]:
        trace = {"request_id": req_id, "decision_path": decision_path + ["safety: pii_blocked"], "latency_ms": _get_latency()}
        return build_response("Blocked: PII detected", "none", "none", 1.0, True, trace)
        
    if safety_result["attack"]:
        trace = {"request_id": req_id, "decision_path": decision_path + ["ensemble: blocked"], "latency_ms": _get_latency()}
        return build_response("Blocked: Adversarial input detected", "none", "none", 1.0, True, trace)

    decision_path.append("safety: passed")

    # 3. Policy Enforcement
    policy_result = apply_policies(req.model_dump() if hasattr(req, "model_dump") else req.dict())
    if policy_result["action"] == "block":
        trace = {"request_id": req_id, "decision_path": decision_path + [f"policy: {policy_result.get('reason')}"], "latency_ms": _get_latency()}
        return build_response(f"Policy Block: {policy_result.get('reason')}", "none", "none", 1.0, True, trace)
    decision_path.append("policy: passed")

    # 4. Intelligent Routing
    model_name = route_request(req.query) if SentinelConfig.ENABLE_ROUTER else "gpt-3.5"
    
    # 5. Resilient Execution
    model_response, model_used, model_provider = "", "none", "none"
    try:
        async with semaphore:
            if "gpt" in model_name:
                try:
                    model_response = await asyncio.wait_for(
                        openai_client.generate(req.query, model_name), 
                        timeout=SentinelConfig.OPENAI_TIMEOUT
                    )
                    model_used, model_provider = model_name, "openai"
                    decision_path.append(f"router: {model_name}")
                except Exception:
                    # Fallback to Local (if enabled)
                    if SentinelConfig.ENABLE_FALLBACK:
                        model_used, model_provider = "mistral-local", "ollama"
                        model_response = await asyncio.wait_for(
                            ollama_client.generate(req.query), 
                            timeout=SentinelConfig.OLLAMA_TIMEOUT
                        )
                        decision_path.append("fallback: ollama")
                        if SentinelConfig.ENABLE_METRICS: DEGRADED_REQUESTS.inc()
                    else:
                        raise Exception("Primary failed and fallback disabled")
            else:
                model_used, model_provider = "mistral-local", "ollama"
                model_response = await asyncio.wait_for(
                    ollama_client.generate(req.query), 
                    timeout=SentinelConfig.OLLAMA_TIMEOUT
                )
                decision_path.append("router: mistral")

    except Exception:
        trace = {"request_id": req_id, "decision_path": decision_path + ["status: failed"], "status": "failed", "latency_ms": _get_latency()}
        return build_response("Service temporarily unavailable", "none", "none", 1.0, True, trace)
    
    # 6. Final Evaluation
    eval_result = evaluate_response(req.query, model_response)
    status = "success" if "fallback" not in str(decision_path) else "degraded"

    trace = {
        "request_id": req_id,
        "decision_path": decision_path + [f"eval: {eval_result['level']}"],
        "latency_ms": _get_latency(),
        "status": status,
        "model_provider": model_provider,
        "timeout_budget_ms": SentinelConfig.OPENAI_TIMEOUT * 1000 if model_provider == "openai" else SentinelConfig.OLLAMA_TIMEOUT * 1000
    }

    if SentinelConfig.ENABLE_TRACE:
        log_event({"request_id": req_id, "status": status, "trace": trace})
        
    return build_response(model_response.strip(), model_used, model_provider, eval_result["score"], False, trace)

@router.get("/health", response_model=HealthResponse)
async def health():
    return HealthResponse(status="ok", services={"api": "online"}, version=SentinelConfig.get_version())

@router.get("/metrics")
async def metrics():
    if SentinelConfig.ENABLE_METRICS:
        return get_metrics()
    return {"status": "metrics disabled"}

@router.get("/ready")
async def ready(): return {"status": "ready"}
