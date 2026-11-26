import asyncio
from contextlib import asynccontextmanager, suppress

from fastapi import FastAPI

from app.tasks import worker

from app.config import settings
from app.routers import tasks_router, websocket_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(worker())
    try:
        yield
    finally:
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task


app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.include_router(tasks_router)
app.include_router(websocket_router)


@app.get("/")
async def root():
    return {"message": "Hello, Async FastAPI!"}
