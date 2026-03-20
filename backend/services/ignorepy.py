from fnmatch import fnmatch
from pathlib import Path


class IgnorePyError(Exception):
    pass


def load_ignorepy(project_dir: Path) -> list[str]:
    """
    Load and parse .ignorepy from project_dir.
    Raises IgnorePyError if the file does not exist.
    Returns a list of patterns (path strings or glob patterns).
    """
    ignorepy_path = project_dir / ".ignorepy"
    if not ignorepy_path.exists():
        raise IgnorePyError(
            ".ignorepy file is required but was not found in the project root. "
            "Create a .ignorepy file listing Python files that should NOT be compiled "
            "(e.g. 'main.py', 'config/*.py'). Leave it empty to compile all .py files."
        )

    patterns = []
    for line in ignorepy_path.read_text().splitlines():
        stripped = line.strip()
        if stripped and not stripped.startswith("#"):
            patterns.append(stripped)
    return patterns


def is_excluded(relative_path: str, patterns: list[str]) -> bool:
    """
    Return True if relative_path matches any pattern in patterns.
    Uses fnmatch for glob-style matching.
    """
    for pattern in patterns:
        if fnmatch(relative_path, pattern):
            return True
        # Also check just the filename against patterns without directory separators
        if "/" not in pattern and fnmatch(Path(relative_path).name, pattern):
            return True
    return False
