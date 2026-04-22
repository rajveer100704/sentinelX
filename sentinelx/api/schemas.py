from pydantic import BaseModel, Field
from typing import Dict, Any, Optional, List

class ChatRequest(BaseModel):
    query: str
    role: Optional[str] = "user"
    tool_call: Optional[Dict[str, Any]] = None
    sources: Optional[list] = Field(default_factory=list)

class Response(BaseModel):
    response: str
    model_used: str
    model_provider: str  # Added for enterprise contract
    risk_score: float
    risk_level: str
    blocked: bool
    trace: Dict[str, Any]

class HealthResponse(BaseModel):
    status: str
    services: Dict[str, str]
    version: str
