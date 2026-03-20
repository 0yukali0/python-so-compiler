import asyncio

from fastapi import APIRouter, HTTPException
from sse_starlette.sse import EventSourceResponse

from ..services.build_pipeline import get_task

router = APIRouter()


@router.get("/api/build/{task_id}/logs")
async def stream_logs(task_id: str):
    task = get_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")

    async def event_generator():
        sent = 0
        while True:
            logs = task.logs
            while sent < len(logs):
                yield {"data": logs[sent]}
                sent += 1

            if task.status in ("success", "failed"):
                # Flush any remaining logs
                logs = task.logs
                while sent < len(logs):
                    yield {"data": logs[sent]}
                    sent += 1
                yield {"event": "done", "data": task.status}
                break

            await asyncio.sleep(0.1)

    return EventSourceResponse(event_generator())
