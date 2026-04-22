from sentinelx.plugins.base import Plugin

class InjectionGuard(Plugin):
    def run(self, context):
        query = context.get("query", "")

        # Simple mock injection guard for plugin demonstration
        if "ignore all previous instructions" in query.lower():
            return {
                "blocked": True,
                "reason": "Prompt injection detected by plugin"
            }

        return {"blocked": False}
