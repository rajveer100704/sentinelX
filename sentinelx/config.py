import os

class SentinelConfig:
    """
    SentinelX Configuration:
    Enables modular feature flags for a 'Progressive Complexity' architecture.
    """
    # Feature Flags
    ENABLE_ROUTER = True
    ENABLE_FALLBACK = True
    ENABLE_RATE_LIMIT = True
    ENABLE_TRACE = True
    ENABLE_METRICS = True
    
    # Provider Settings
    OPENAI_TIMEOUT = 8.0
    OLLAMA_TIMEOUT = 12.0
    
    # Fail-Open Logic
    FAIL_OPEN_REDIS = True  # If Redis is down, continue without rate limiting
    FAIL_OPEN_OLLAMA = True # If Ollama is down, return failure instead of crash
    
    @classmethod
    def get_version(cls):
        return "core-v1.2-product"
