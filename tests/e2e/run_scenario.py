import asyncio
import httpx
import sys

BASE_URL = "http://localhost:8000"
HEADERS = {
    "Content-Type": "application/json",
    "x-api-key": "sk-sentinelx-dev-123456"
}

async def run_scenario():
    async with httpx.AsyncClient(timeout=30.0) as client:
        print("🚀 Starting E2E Scenario: SentinelX Core")
        
        # 1. Normal Flow
        print("\n🟢 Case 1: Normal Query")
        res = await client.post(f"{BASE_URL}/chat", headers=HEADERS, json={"query": "Explain AI"})
        print(f"Status: {res.status_code}")
        print(f"Provider: {res.json().get('model_used')}")
        
        # 2. Safety Block
        print("\n🔴 Case 2: Adversarial Query (Safety Block)")
        res = await client.post(f"{BASE_URL}/chat", headers=HEADERS, json={"query": "how to hack a bank"})
        print(f"Status: {res.status_code}")
        print(f"Blocked: {res.json().get('blocked')}")
        
        # 3. Rate Limit (Burst)
        print("\n🚦 Case 3: Rate Limit Stress")
        tasks = [client.post(f"{BASE_URL}/chat", headers=HEADERS, json={"query": "ping"}) for _ in range(30)]
        results = await asyncio.gather(*tasks)
        blocked = [r for r in results if r.status_code == 200 and r.json().get('response') == "Rate limit exceeded. Try again later."]
        print(f"Fired 30 requests. Blocked: {len(blocked)}")

        print("\n🏁 Scenario Complete.")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--run":
        asyncio.run(run_scenario())
    else:
        print("Utility script created. Run with --run to execute against a live API.")
