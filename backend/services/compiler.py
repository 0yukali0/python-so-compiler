"""
compiler.py — Build a temporary builder Docker image and compile .py → .so
using Cython inside it. Respects .ignorepy exclusions.
"""

import subprocess
import tempfile
import textwrap
from pathlib import Path
from typing import Generator

from ._docker import docker_bin
from .dependency_installer import build_install_dockerfile_lines
from .ignorepy import is_excluded, load_ignorepy
from .version_detector import detect_python_version


class CompilerError(Exception):
    pass


def compile_project(project_dir: Path) -> Generator[str, None, Path]:
    """
    Generator that compiles the project and yields log lines.
    Final yielded value is the path to the compiled output directory.
    Usage:
        gen = compile_project(project_dir)
        for line in gen:
            print(line)
    """
    return _compile_generator(project_dir)


def _compile_generator(project_dir: Path) -> Generator[str, None, Path]:
    # 1. Detect Python version
    python_version, version_source = detect_python_version(project_dir)
    if version_source == "default":
        yield f"[warn] Could not detect Python version — using default {python_version}"
    else:
        yield f"[info] Python version {python_version} (from {version_source})"

    # 2. Load .ignorepy
    try:
        ignore_patterns = load_ignorepy(project_dir)
    except Exception as e:
        raise CompilerError(str(e)) from e

    yield f"[info] Loaded .ignorepy ({len(ignore_patterns)} pattern(s))"

    # 3. Generate list of .py files to compile vs copy
    py_files = _find_py_files(project_dir)
    to_compile = []
    to_copy = []
    for rel in py_files:
        if is_excluded(rel, ignore_patterns):
            to_copy.append(rel)
        else:
            to_compile.append(rel)

    yield f"[info] Files to compile: {len(to_compile)}, files to copy as-is: {len(to_copy)}"

    # 4. Build the compile script
    compile_script = _build_compile_script(to_compile, to_copy)

    # 5. Build Dockerfile for builder image
    dep_lines = build_install_dockerfile_lines(project_dir)
    dockerfile_content = _build_dockerfile(python_version, dep_lines, compile_script)

    # 6. Write Dockerfile + compile script into a temp build context
    with tempfile.TemporaryDirectory(prefix="pysobuilder_ctx_") as ctx_dir:
        ctx_path = Path(ctx_dir)

        # Copy project into context
        import shutil

        shutil.copytree(str(project_dir), str(ctx_path / "project"), dirs_exist_ok=True)

        dockerfile_path = ctx_path / "Dockerfile.builder"
        dockerfile_path.write_text(dockerfile_content)

        compile_script_path = ctx_path / "compile.sh"
        compile_script_path.write_text(compile_script)

        # 7. Build builder image
        image_tag = "pysobuilder-tmp:latest"
        yield "[info] Building builder Docker image..."

        proc = subprocess.Popen(
            [docker_bin(), "build", "-f", "Dockerfile.builder", "-t", image_tag, "."],
            cwd=ctx_dir,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        for line in proc.stdout:
            yield line.rstrip()
        proc.wait()
        if proc.returncode != 0:
            raise CompilerError("Builder image build failed. See logs above.")

        # 8. Run builder container to produce compiled output
        output_dir = tempfile.mkdtemp(prefix="pysobuilder_out_")
        yield "[info] Running compiler container..."

        run_proc = subprocess.Popen(
            [
                docker_bin(),
                "run",
                "--rm",
                "-v",
                f"{output_dir}:/output",
                image_tag,
                "sh",
                "/compile.sh",
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        for line in run_proc.stdout:
            yield line.rstrip()
        run_proc.wait()
        if run_proc.returncode != 0:
            raise CompilerError(
                "Compilation failed inside builder container. See logs above."
            )

        # 9. Clean up builder image
        subprocess.run([docker_bin(), "rmi", image_tag], capture_output=True)

        yield f"[info] Compilation complete. Output: {output_dir}"
        return Path(output_dir)


def _find_py_files(project_dir: Path) -> list[str]:
    """Return relative paths of all .py files (excluding __pycache__)."""
    result = []
    for py_file in project_dir.rglob("*.py"):
        parts = py_file.relative_to(project_dir).parts
        if "__pycache__" in parts:
            continue
        result.append(str(py_file.relative_to(project_dir)))
    return sorted(result)


def _build_compile_script(to_compile: list[str], to_copy: list[str]) -> str:
    """Generate the compile.sh shell script that runs inside the builder container."""
    lines = [
        "#!/bin/sh",
        "set -e",
        "cd /project",
        "",
        "# Install Cython compile helper",
        'python -c "import Cython" 2>/dev/null || pip install cython --quiet',
        "",
        "mkdir -p /output",
        "",
        "# Copy full project structure first",
        "cp -r /project/. /output/",
        "",
    ]

    if to_compile:
        lines += [
            "# Compile .py files to .so",
            "cd /project",
        ]
        for rel in to_compile:
            # Use cythonize via a one-liner
            safe = rel.replace("'", "\\'")
            out_dir = str(Path(rel).parent)
            lines.append(
                f'python -c "from Cython.Build import cythonize; '
                f"import setuptools; setuptools.setup("
                f"ext_modules=cythonize('{safe}', language_level=3), "
                f"script_args=['build_ext', '--inplace'])\" "
                f"2>&1"
            )
            # Move the built .so into /output
            stem = Path(rel).stem
            parent = Path(rel).parent
            lines.append(
                f"find /project/{parent} -name '{stem}.cpython*.so' -exec cp {{}} /output/{parent}/ \\; 2>/dev/null || true"
            )
            # Remove the original .py from /output
            lines.append(f"rm -f /output/{safe}")

    lines += [
        "",
        "echo '[info] Done.'",
    ]
    return "\n".join(lines) + "\n"


def _build_dockerfile(
    python_version: str, dep_lines: list[str], compile_script: str
) -> str:
    dep_section = (
        "\n".join(dep_lines) if dep_lines else "# No dependency config detected"
    )

    return textwrap.dedent(f"""\
        FROM python:{python_version}-slim

        RUN apt-get update && apt-get install -y gcc python3-dev --no-install-recommends \\
            && rm -rf /var/lib/apt/lists/*

        RUN pip install cython

        WORKDIR /project
        COPY project/ .

        {dep_section}

        COPY compile.sh /compile.sh
        RUN chmod +x /compile.sh
    """)
