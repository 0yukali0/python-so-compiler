import shutil
import subprocess
import tempfile
from pathlib import Path

ALLOWED_LOCAL_PREFIXES = ("/tmp", "/home/user")


class SourceError(Exception):
    pass


def prepare_source(source: str, ref: str | None = None) -> Path:
    """
    Accept a Git HTTPS URL or a local path.
    Returns a Path to a temporary directory containing the project source.
    Caller is responsible for cleaning up the temp dir when done.
    """
    if source.startswith("https://") or source.startswith("http://"):
        return _clone_git(source, ref)
    else:
        return _copy_local(source)


def _clone_git(url: str, ref: str | None) -> Path:
    work_dir = tempfile.mkdtemp(prefix="pysobuilder_")
    try:
        if ref:
            result = subprocess.run(
                ["git", "clone", "--depth", "1", "--branch", ref, url, work_dir],
                capture_output=True,
                text=True,
            )
            if result.returncode != 0:
                # ref might be a commit SHA — clone default then checkout
                shutil.rmtree(work_dir, ignore_errors=True)
                work_dir = tempfile.mkdtemp(prefix="pysobuilder_")
                clone_result = subprocess.run(
                    ["git", "clone", url, work_dir],
                    capture_output=True,
                    text=True,
                )
                if clone_result.returncode != 0:
                    shutil.rmtree(work_dir, ignore_errors=True)
                    raise SourceError(
                        f"Git clone failed: {clone_result.stderr.strip()}"
                    )
                checkout_result = subprocess.run(
                    ["git", "-C", work_dir, "checkout", ref],
                    capture_output=True,
                    text=True,
                )
                if checkout_result.returncode != 0:
                    shutil.rmtree(work_dir, ignore_errors=True)
                    raise SourceError(
                        f"Git checkout '{ref}' failed: {checkout_result.stderr.strip()}"
                    )
        else:
            result = subprocess.run(
                ["git", "clone", "--depth", "1", url, work_dir],
                capture_output=True,
                text=True,
            )
            if result.returncode != 0:
                shutil.rmtree(work_dir, ignore_errors=True)
                raise SourceError(f"Git clone failed: {result.stderr.strip()}")
    except SourceError:
        raise
    except Exception as e:
        shutil.rmtree(work_dir, ignore_errors=True)
        raise SourceError(f"Unexpected error during git clone: {e}") from e

    return Path(work_dir)


def _copy_local(path_str: str) -> Path:
    resolved = str(Path(path_str).resolve())

    if not any(resolved.startswith(prefix) for prefix in ALLOWED_LOCAL_PREFIXES):
        raise SourceError(
            f"Local path '{resolved}' is not allowed. "
            f"Only paths under {ALLOWED_LOCAL_PREFIXES} are permitted."
        )

    source_path = Path(resolved)
    if not source_path.exists():
        raise SourceError(f"Path '{resolved}' does not exist.")
    if not source_path.is_dir():
        raise SourceError(f"Path '{resolved}' is not a directory.")

    work_dir = tempfile.mkdtemp(prefix="pysobuilder_")
    try:
        shutil.copytree(resolved, work_dir, dirs_exist_ok=True)
    except Exception as e:
        shutil.rmtree(work_dir, ignore_errors=True)
        raise SourceError(f"Failed to copy local path: {e}") from e

    return Path(work_dir)
