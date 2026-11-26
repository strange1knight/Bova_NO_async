import asyncio
import time

from pydantic import BaseModel, HttpUrl

from fastapi import APIRouter, BackgroundTasks, HTTPException

from app.storage import create_task, get_task
from app.tasks import queue, sync_cpu_bound

router = APIRouter()


def send_email(email: str, message: str):
    time.sleep(2)
    print(f"Email sent to {email}: {message}", flush=True)


@router.post("/notify/email", tags=["notifications"])
async def notify_email(email: str, message: str, background_tasks: BackgroundTasks):
    background_tasks.add_task(send_email, email, message)
    return {"status": "email will be sent in background"}


class ProcessInput(BaseModel):
    name: str = "unknown"
    callback_url: HttpUrl | None = None


@router.post("/tasks/process", tags=["tasks"])
async def start_processing(data: ProcessInput):
    task_id = await create_task()
    await queue.put((task_id, data.model_dump(mode="json")))
    return {"task_id": task_id}


@router.get("/tasks/{task_id}", tags=["tasks"])
async def task_status(task_id: str):
    task = await get_task(task_id)
    if task is None:
        raise HTTPException(404, "Task not found")
    return task


class ComputeInput(BaseModel):
    value: float = 0


@router.post("/tasks/compute", tags=["tasks"])
async def compute(data: ComputeInput):
    return await asyncio.to_thread(sync_cpu_bound, data.value)
