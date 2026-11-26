import time

from fastapi import APIRouter, BackgroundTasks

router = APIRouter()


def send_email(email: str, message: str):
    time.sleep(2)
    print(f"Email sent to {email}: {message}", flush=True)


@router.post("/notify/email", tags=["notifications"])
async def notify_email(email: str, message: str, background_tasks: BackgroundTasks):
    background_tasks.add_task(send_email, email, message)
    return {"status": "email will be sent in background"}
