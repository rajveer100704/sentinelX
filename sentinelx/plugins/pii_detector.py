from sentinelx.plugins.base import Plugin
import re

class PIIDetector(Plugin):
    def run(self, context):
        query = context.get("query", "")

        if re.search(r"\d{10}", query):
            return {
                "blocked": True,
                "reason": "PII detected"
            }

        return {"blocked": False}
