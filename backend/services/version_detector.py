import re
from pathlib import Path

DEFAULT_PYTHON_VERSION = "3.11"


def detect_python_version(project_dir: Path) -> tuple[str, str]:
    """
    Detect the Python version required by the project.
    Returns (version, source) where source describes how it was detected.
    Falls back to DEFAULT_PYTHON_VERSION with source='default'.
    """
    # 1. Check .python-version
    python_version_file = project_dir / ".python-version"
    if python_version_file.exists():
        version = python_version_file.read_text().strip()
        if version:
            return _normalize_version(version), ".python-version"

    # 2. Check pyproject.toml [project] requires-python
    pyproject = project_dir / "pyproject.toml"
    if pyproject.exists():
        content = pyproject.read_text()
        match = re.search(r'requires-python\s*=\s*["\']([^"\']+)["\']', content)
        if match:
            spec = match.group(1).strip()
            version = _extract_version_from_spec(spec)
            if version:
                return version, "pyproject.toml"

    # 3. Check runtime.txt (Heroku-style)
    runtime_txt = project_dir / "runtime.txt"
    if runtime_txt.exists():
        content = runtime_txt.read_text().strip()
        match = re.match(r"python-(\d+\.\d+(?:\.\d+)?)", content, re.IGNORECASE)
        if match:
            return _normalize_version(match.group(1)), "runtime.txt"

    return DEFAULT_PYTHON_VERSION, "default"


def _normalize_version(version: str) -> str:
    """Return only major.minor (e.g. '3.11' from '3.11.2')."""
    parts = version.split(".")
    if len(parts) >= 2:
        return f"{parts[0]}.{parts[1]}"
    return version


def _extract_version_from_spec(spec: str) -> str | None:
    """Extract a usable version from a PEP 440 specifier like '>=3.11,<4'."""
    match = re.search(r"(\d+\.\d+)", spec)
    if match:
        return match.group(1)
    return None
