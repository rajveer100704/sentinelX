import argparse
import sys
import json
import os
import uvicorn
from sentinelx import SentinelX, SentinelXError

DEFAULT_CONFIG = """# SentinelX Configuration
server:
  host: 0.0.0.0
  port: 8000

governance:
  enable_safety: true
  enable_policies: true
  
llm:
  primary: openai
  fallback: ollama
  timeout_ms: 8000
"""

def main():
    parser = argparse.ArgumentParser(description="SentinelX CLI: The terminal interface to AI Governance.")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # 'start' command
    start_parser = subparsers.add_parser("start", help="Start the SentinelX Gateway Server")
    start_parser.add_argument("--host", default="0.0.0.0", help="Host to bind to")
    start_parser.add_argument("--port", type=int, default=8000, help="Port to bind to")

    # 'config' command
    subparsers.add_parser("config", help="Generate a default sentinelx.yaml configuration file")

    # 'chat' command
    chat_parser = subparsers.add_parser("chat", help="Send a query to the SentinelX control plane")
    chat_parser.add_argument("query", help="The text to process")
    chat_parser.add_argument("--key", help="SentinelX API Key", default="sk-sentinelx-dev-123456")

    # 'trace' command
    trace_parser = subparsers.add_parser("trace", help="Debug the internal decision path for a query")
    trace_parser.add_argument("query", help="The text to trace")
    trace_parser.add_argument("--key", help="SentinelX API Key", default="sk-sentinelx-dev-123456")

    # 'health' command
    subparsers.add_parser("health", help="Check the health of the SentinelX gateway")

    args = parser.parse_args()

    if args.command == "start":
        print(f"🚀 Starting SentinelX Gateway on {args.host}:{args.port}...")
        uvicorn.run("sentinelx.api.main:app", host=args.host, port=args.port, reload=True)

    elif args.command == "config":
        if os.path.exists("sentinelx.yaml"):
            print("⚠️ sentinelx.yaml already exists. Skipping.")
        else:
            with open("sentinelx.yaml", "w") as f:
                f.write(DEFAULT_CONFIG)
            print("✅ Generated default sentinelx.yaml")

    elif args.command == "chat":
        sx = SentinelX(api_key=args.key)
        try:
            res = sx.chat(args.query, raise_on_block=False)
            if res.get("blocked"):
                print(f"\033[91m[BLOCKED]\033[0m {res['response']}")
            else:
                print(f"\033[92m[SUCCESS]\033[0m {res['response']}")
        except Exception as e:
            print(f"\033[91m[ERROR]\033[0m {str(e)}")

    elif args.command == "trace":
        sx = SentinelX(api_key=args.key)
        try:
            res = sx.chat(args.query, raise_on_block=False)
            trace = res.get("trace", {})
            status = trace.get("status", "unknown")
            path = trace.get("decision_path", [])
            
            color = "\033[91m" if res.get("blocked") else "\033[92m"
            print(f"Query: \"{args.query}\"")
            print(f"Status: {color}{status.upper()}\033[0m")
            print("\nDecision Path Trace:")
            for i, step in enumerate(path):
                prefix = "|-- " if i < len(path)-1 else "L-- "
                print(f"{prefix} {step}")
        except Exception as e:
            print(f"\033[91m[ERROR]\033[0m {str(e)}")

    elif args.command == "health":
        sx = SentinelX(base_url="http://localhost:8000")
        try:
            health = sx.get_health()
            print(json.dumps(health, indent=2))
        except Exception as e:
            print(f"❌ Could not connect to gateway: {str(e)}")

    else:
        parser.print_help()

if __name__ == "__main__":
    main()
