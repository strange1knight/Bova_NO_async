import asyncio
import logging

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.storage import get_task

router = APIRouter()


@router.websocket("/ws/task/{task_id}")
async def task_progress(websocket: WebSocket, task_id: str):
    await websocket.accept()
    logging.info("WebSocket подключён к задаче %s", task_id)
    try:
        while True:
            task = await get_task(task_id)
            if task is None:
                await websocket.send_json({"error": "Task not found"})
                break
            await websocket.send_json(task)
            if task["status"] in ("completed", "error"):
                break
            await asyncio.sleep(1)
        await websocket.close()
    except WebSocketDisconnect:
        logging.info("WebSocket отключён от задачи %s", task_id)
