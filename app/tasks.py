import asyncio
import time
import logging

import httpx

from app.storage import update_task


async def send_callback(url, task_id, result):
    async with httpx.AsyncClient(timeout=3) as client:
        for attempt in range(1, 4):
            try:
                response = await client.post(url, json={"task_id": task_id, "result": result})
                response.raise_for_status()
                return
            except httpx.HTTPError as error:
                logging.warning("Callback %s, попытка %s: %s", task_id, attempt, type(error).__name__)
                if attempt < 3:
                    await asyncio.sleep(attempt)


async def long_running_task(task_id, data):
    try:
        for step in range(1, 11):
            await asyncio.sleep(1)
            await update_task(task_id, "running", {"progress": step, "total": 10})
        result = {"output": f"Processed {data.get('name', 'unknown')}", "success": True}
        await update_task(task_id, "completed", result)
        if data.get("callback_url"):
            await send_callback(data["callback_url"], task_id, result)
    except Exception as error:
        logging.exception("Ошибка обработки %s", task_id)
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
        except Exception:
            logging.exception("Не удалось сохранить состояние задачи %s", task_id)
        finally:
            queue.task_done()
