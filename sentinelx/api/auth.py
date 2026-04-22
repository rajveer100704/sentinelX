from fastapi import Header, HTTPException, Depends
from typing import Dict, Any

# Production-grade API Key Registry with Quota Management
VALID_KEYS: Dict[str, Dict[str, Any]] = {
    "sk-sentinelx-dev-123456": {
        "user_id": "rajveer_dev",
        "role": "admin",
        "rate": 100,
        "window": 60
    },
    "sk-sentinelx-basic-789012": {
        "user_id": "test_user",
        "role": "standard",
        "rate": 20,
        "window": 60
    }
}

async def verify_key(x_api_key: str = Header(None)):
    """
    Dependency to verify API keys and extract quota metadata.
    """
    if not x_api_key:
        raise HTTPException(status_code=401, detail="API Key missing")
        
    if x_api_key not in VALID_KEYS:
        raise HTTPException(status_code=401, detail="Unauthorized: Invalid API Key")
        
    return x_api_key, VALID_KEYS[x_api_key]
