"""
docker_builder.py — Build the final Docker image from a compiled project directory
using the project's own Dockerfile.
"""

import subprocess
from pathlib import Path
from typing import Generator

from ._docker import docker_bin


class DockerBuildError(Exception):
    pass


def build_final_image(
    compiled_dir: Path,
    image_name: str,
    tag: str = "latest",
) -> Generator[str, None, None]:
    """
    Generator that builds the final Docker image and yields log lines.
    Uses compiled_dir as build context with the Dockerfile found there.
    """
    dockerfile = compiled_dir / "Dockerfile"
    if not dockerfile.exists():
        raise DockerBuildError(
            "Dockerfile not found in the project. "
            "Please add a Dockerfile to build the final image."
        )

    full_tag = f"{image_name}:{tag}"
    yield f"[info] Building final image: {full_tag}"

    proc = subprocess.Popen(
        [docker_bin(), "build", "-t", full_tag, "."],
        cwd=str(compiled_dir),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    for line in proc.stdout:
        yield line.rstrip()
    proc.wait()

    if proc.returncode != 0:
        raise DockerBuildError(
            f"docker build failed with exit code {proc.returncode}. See logs above."
        )

    yield f"[info] Successfully built image: {full_tag}"
