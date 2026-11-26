import asyncio
import time

from app.storage import update_task


async def long_running_task(task_id, data):
    try:
        for step in range(1, 11):
            await asyncio.sleep(1)
            await update_task(task_id, "running", {"progress": step, "total": 10})
        result = {"output": f"Processed {data.get('name', 'unknown')}", "success": True}
        await update_task(task_id, "completed", result)
    except Exception as error:
        await update_task(task_id, "error", {"error": str(error)})


def sync_cpu_bound(value: float):
    time.sleep(3)
    return {"computed": value * 2}


queue = asyncio.Queue()


async def worker():
    while True:
        task_id, data = await queue.get()
        try:
            await long_running_task(task_id, data)
        finally:
            queue.task_done()
