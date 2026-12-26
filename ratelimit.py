import time

import redis.asyncio as redis

r = redis.Redis(host="localhost", port=6379, decode_responses=True)

CAPACITY = 2
REFILL_PER_SEC = 1

LUA = """
local key = KEYS[1]
local capacity = tonumber(ARGV[1])
local refill = tonumber(ARGV[2])
local now = tonumber(ARGV[3])

local data = redis.call('HMGET', key, 'tokens', 'ts')
local tokens = tonumber(data[1])
local ts = tonumber(data[2])
if tokens == nil then
  tokens = capacity
  ts = now
end

tokens = math.min(capacity, tokens + (now - ts) * refill)

local allowed = 0
if tokens >= 1 then
  tokens = tokens - 1
  allowed = 1
end

redis.call('HSET', key, 'tokens', tokens, 'ts', now)
redis.call('EXPIRE', key, 60)
return allowed
"""


async def allow(client_id: str) -> bool:
    result = await r.eval(
        LUA, 1, f"bucket:{client_id}", CAPACITY, REFILL_PER_SEC, time.time()
    )
    return result == 1