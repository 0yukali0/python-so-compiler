"""
build_pipeline.py — Orchestrates the full build: source → compile → docker build.
Yields log lines throughout so callers can stream progress.
"""

import asyncio
import shutil
import tempfile
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import AsyncGenerator, Generator

from .compiler import CompilerError, compile_project
from .docker_builder import DockerBuildError, build_final_image
from .source import SourceError, prepare_source


@dataclass
class BuildTask:
    task_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    status: str = "pending"  # pending | running | success | failed
    logs: list[str] = field(default_factory=list)
    error: str | None = None


# In-memory task store (single-server, no persistence)
_tasks: dict[str, BuildTask] = {}


def create_task() -> BuildTask:
    task = BuildTask()
    _tasks[task.task_id] = task
    return task


def get_task(task_id: str) -> BuildTask | None:
    return _tasks.get(task_id)


def run_pipeline(
    task: BuildTask,
    source: str,
    ref: str | None,
    image_name: str,
    tag: str,
    subdir: str | None = None,
) -> Generator[str, None, None]:
    """
    Synchronous generator that runs the build pipeline and yields log lines.
    Updates task status and logs in-place.
    """
    task.status = "running"
    work_dir: Path | None = None
    compiled_dir: Path | None = None

    def emit(line: str) -> str:
        task.logs.append(line)
        return line

    try:
        yield emit(f"[info] Starting build: {image_name}:{tag}")
        yield emit(f"[info] Source: {source}" + (f" @ {ref}" if ref else ""))

        # Step 1: Prepare source
        yield emit("[step] Preparing source...")
        project_dir, src_warnings = prepare_source(source, ref, subdir)
        # Find the temp root (immediate child of tempdir) for cleanup
        _tmp_root = Path(tempfile.gettempdir())
        _root = project_dir
        while _root.parent != _tmp_root and _root.parent != _root:
            _root = _root.parent
        work_dir = _root
        for warning in src_warnings:
            yield emit(warning)
        yield emit(f"[info] Project directory: {project_dir}")

        # Step 2: Compile
        yield emit("[step] Compiling Python files...")
        compiler_gen = compile_project(project_dir)
        compiled_dir = None
        try:
            while True:
                line = next(compiler_gen)
                yield emit(line)
        except StopIteration as e:
            compiled_dir = e.value

        if compiled_dir is None:
            raise CompilerError("Compiler did not return output directory.")

        # Step 3: Docker build
        yield emit("[step] Building final Docker image...")
        for line in build_final_image(compiled_dir, image_name, tag):
            yield emit(line)

        task.status = "success"
        yield emit(f"[done] Build complete: {image_name}:{tag}")

    except (SourceError, CompilerError, DockerBuildError) as e:
        task.status = "failed"
        task.error = str(e)
        yield emit(f"[error] {e}")
    except Exception as e:
        task.status = "failed"
        task.error = str(e)
        yield emit(f"[error] Unexpected error: {e}")
    finally:
        if work_dir and work_dir.exists():
            shutil.rmtree(work_dir, ignore_errors=True)
        if compiled_dir and compiled_dir.exists():
            shutil.rmtree(compiled_dir, ignore_errors=True)


async def run_pipeline_async(
    task: BuildTask,
    source: str,
    ref: str | None,
    image_name: str,
    tag: str,
    subdir: str | None = None,
) -> AsyncGenerator[str, None]:
    """Async wrapper that runs the synchronous pipeline in a thread executor."""
    loop = asyncio.get_event_loop()
    queue: asyncio.Queue[str | None] = asyncio.Queue()

    def _run():
        for line in run_pipeline(task, source, ref, image_name, tag, subdir):
            loop.call_soon_threadsafe(queue.put_nowait, line)
        loop.call_soon_threadsafe(queue.put_nowait, None)  # sentinel

    loop.run_in_executor(None, _run)

    while True:
        line = await queue.get()
        if line is None:
            break
        yield line
