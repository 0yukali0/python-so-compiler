import shutil


def docker_bin() -> str:
    """Return the absolute path to the docker binary."""
    path = shutil.which("docker")
    if path is None:
        raise RuntimeError(
            "docker executable not found. "
            "Please ensure Docker is installed and available in PATH."
        )
    return path
