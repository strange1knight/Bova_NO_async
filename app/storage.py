import json
import logging
from uuid import uuid4

from redis.asyncio import Redis

from app.config import settings

redis = Redis.from_url(settings.redis_url, decode_responses=True, protocol=2)


async def create_task():
    task_id = str(uuid4())
    await update_task(task_id, "pending")
    return task_id


async def update_task(task_id, status, result=None):
    value = json.dumps({"status": status, "result": result}, ensure_ascii=False)
    await redis.set(f"task:{task_id}", value, ex=settings.task_ttl)
    logging.info("Задача %s: %s %s", task_id, status, result or "")


async def get_task(task_id):
    value = await redis.get(f"task:{task_id}")
    return json.loads(value) if value else None
