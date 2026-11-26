import logging
from uuid import uuid4

tasks = {}


async def create_task():
    task_id = str(uuid4())
    await update_task(task_id, "pending")
    return task_id


async def update_task(task_id, status, result=None):
    logging.info("Задача %s: %s %s", task_id, status, result or "")
    tasks[task_id] = {"status": status, "result": result}


async def get_task(task_id):
    return tasks.get(task_id)
