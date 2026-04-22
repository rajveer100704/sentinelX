import requests

class SentinelXError(Exception):
    """Base exception for SentinelX SDK errors."""
    pass

class SentinelX:
    """
    SentinelX SDK: The entry point for safe and reliable LLM usage.
    Hides infrastructure complexity while providing production-grade governance.
    """
    def __init__(
        self,
        api_key: str = None,
        base_url: str = None,
        timeout: int = 15
    ):
        self.api_key = api_key
        self.base_url = (base_url or "http://localhost:8000").rstrip("/")
        self.timeout = timeout

    def chat(self, query: str, raise_on_block: bool = True):
        """
        Sends a query through the SentinelX control plane.
        
        Args:
            query: The user input to process.
            raise_on_block: If True, raises SentinelXError if the request is blocked by safety/policy.
        """
        try:
            url = f"{self.base_url}/chat"
            headers = {
                "Content-Type": "application/json",
                "x-api-key": self.api_key
            }
            payload = {"query": query}
            
            response = requests.post(
                url, 
                json=payload, 
                headers=headers, 
                timeout=self.timeout
            )
            
            # Handle Auth/Rate Limit errors from Gateway
            if response.status_code == 401:
                raise SentinelXError("Unauthorized: Invalid API Key")
            if response.status_code == 429:
                raise SentinelXError("Rate Limit Exceeded")
            
            data = response.json()
            
            if raise_on_block and data.get("blocked"):
                reason = data.get("trace", {}).get("decision_path", ["blocked"])[-1]
                raise SentinelXError(f"Request blocked by SentinelX Governance: {reason}")
                
            return data
            
        except requests.exceptions.RequestException as e:
            raise SentinelXError(f"SDK Connection Error: {str(e)}")
        except Exception as e:
            if isinstance(e, SentinelXError):
                raise e
            raise SentinelXError(f"Unexpected SDK Error: {str(e)}")

    def get_health(self):
        """Checks the health of the SentinelX gateway."""
        try:
            res = requests.get(f"{self.base_url}/health", timeout=5)
            return res.json()
        except:
            return {"status": "offline"}
