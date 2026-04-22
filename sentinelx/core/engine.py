import yaml
import os

class PolicyEngine:
    def __init__(self, path="policy_engine/policies.yaml"):
        # Default to correct path if launched from root
        if not os.path.exists(path):
            path = os.path.join(os.path.dirname(__file__), "policies.yaml")
        
        with open(path) as f:
            self.policies = yaml.safe_load(f)["policies"]

    def evaluate(self, context: dict):
        for policy in self.policies:
            try:
                # context will have keys like 'role' and 'query'
                if eval(policy["condition"], {}, context):
                    return {
                        "blocked": policy["action"] == "block",
                        "reason": policy["name"]
                    }
            except Exception as e:
                # Ignore eval failures from variables not being present
                continue

        return {"blocked": False, "reason": None}

# Global instance for easier import
engine = PolicyEngine()

def apply_policies(context: dict) -> dict:
    result = engine.evaluate(context)
    return {
        "action": "block" if result["blocked"] else "allow",
        "reason": result["reason"]
    }
