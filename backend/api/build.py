import asyncio
import threading

from fastapi import APIRouter
from pydantic import BaseModel

from ..services.build_pipeline import create_task, run_pipeline

router = APIRouter()


class BuildRequest(BaseModel):
    source: str
    ref: str | None = None
    image_name: str
    tag: str = "latest"
    subdir: str | None = None


class BuildResponse(BaseModel):
    task_id: str
    status: str


@router.post("/api/build", response_model=BuildResponse)
async def start_build(req: BuildRequest):
    task = create_task()

    def _run():
        for _ in run_pipeline(
            task, req.source, req.ref, req.image_name, req.tag, req.subdir
        ):
            pass  # logs are stored in task.logs; SSE endpoint reads them

    thread = threading.Thread(target=_run, daemon=True)
    thread.start()

    return BuildResponse(task_id=task.task_id, status=task.status)
