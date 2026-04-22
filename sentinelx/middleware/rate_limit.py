import time
from .redis_client import redis_client

# Defaults (overridden by API key metadata)
DEFAULT_RATE = 20      # tokens per window
DEFAULT_WINDOW = 60    # seconds

# Lua script: atomic distributed token bucket
LUA_TOKEN_BUCKET = """
local key = KEYS[1]
local now = tonumber(ARGV[1])
local rate = tonumber(ARGV[2])
local window = tonumber(ARGV[3])
local cost = tonumber(ARGV[4])

local bucket = redis.call("HMGET", key, "tokens", "ts")
local tokens = tonumber(bucket[1])
local ts = tonumber(bucket[2])

if tokens == nil then
  tokens = rate
  ts = now
end

local delta = math.max(0, now - ts)
local refill = (delta / window) * rate
tokens = math.min(rate, tokens + refill)

local allowed = tokens >= cost
if allowed then
  tokens = tokens - cost
end

redis.call("HMSET", key, "tokens", tokens, "ts", now)
redis.call("PEXPIRE", key, window)

return { allowed and 1 or 0, tokens }
"""

SCRIPT_SHA = None

async def _ensure_script():
    global SCRIPT_SHA
    if SCRIPT_SHA is None:
        try:
            SCRIPT_SHA = await redis_client.script_load(LUA_TOKEN_BUCKET)
        except Exception:
            return None
    return SCRIPT_SHA

async def is_allowed(user_id: str, rate: int = DEFAULT_RATE, window_sec: int = DEFAULT_WINDOW, cost: int = 1):
    sha = await _ensure_script()
    if sha is None:
        return True, rate

    key = f"rl:{user_id}"
    now_ms = int(time.time() * 1000)
    window_ms = window_sec * 1000

    try:
        allowed, tokens = await redis_client.evalsha(sha, 1, key, now_ms, rate, window_ms, cost)
        return bool(allowed), float(tokens)
    except Exception:
        return True, rate
