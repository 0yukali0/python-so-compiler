from pathlib import Path


def detect_install_command(project_dir: Path) -> tuple[str, str] | tuple[None, None]:
    """
    Detect the dependency installation method for the project.
    Returns (tool, command) or (None, None) if no config found.
    Priority: uv (uv.lock) > pip (requirements.txt)
    """
    if (project_dir / "uv.lock").exists():
        return "uv", "uv sync --no-dev --lock"

    if (project_dir / "requirements.txt").exists():
        return "pip", "pip install -r requirements.txt"

    return None, None


def build_install_dockerfile_lines(project_dir: Path) -> list[str]:
    """
    Return Dockerfile RUN lines for dependency installation.
    Returns empty list if no dependency config is found.
    """
    tool, command = detect_install_command(project_dir)

    if tool is None:
        return []

    lines = []
    if tool == "uv":
        lines.append("RUN pip install uv")
        # Copy only lock files first for better layer caching
        if (project_dir / "pyproject.toml").exists():
            lines.append("COPY pyproject.toml uv.lock* ./")
        lines.append(f"RUN {command}")
    else:
        lines.append("COPY requirements.txt ./")
        lines.append(f"RUN {command}")

    return lines
