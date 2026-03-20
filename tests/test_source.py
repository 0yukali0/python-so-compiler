import shutil

import pytest

from backend.services.source import (
    ALLOWED_LOCAL_PREFIXES,
    SourceError,
    _copy_local,
    prepare_source,
)


def test_allowed_local_path_must_exist(tmp_path):
    """A valid path that exists under /tmp should succeed."""
    path_str = str(tmp_path)
    if not any(path_str.startswith(p) for p in ALLOWED_LOCAL_PREFIXES):
        pytest.skip("tmp_path not under an allowed prefix on this system")
    result = _copy_local(path_str)
    assert result.exists()
    shutil.rmtree(result, ignore_errors=True)


def test_disallowed_local_path_raises():
    with pytest.raises(SourceError, match="not allowed"):
        _copy_local("/etc/passwd")


def test_nonexistent_path_raises(tmp_path):
    nonexistent = str(tmp_path / "does_not_exist")
    with pytest.raises(SourceError, match="does not exist"):
        _copy_local(nonexistent)


def test_file_path_raises(tmp_path):
    f = tmp_path / "file.py"
    f.write_text("print('hello')")
    with pytest.raises(SourceError, match="not a directory"):
        _copy_local(str(f))


# --- subdir tests ---


def test_subdir_invalid_format_raises(tmp_path):
    """Subdir with '..' or absolute path should raise SourceError."""
    path_str = str(tmp_path)
    if not any(path_str.startswith(p) for p in ALLOWED_LOCAL_PREFIXES):
        pytest.skip("tmp_path not under an allowed prefix on this system")
    for bad in ["../escape", "/absolute", ".hidden", "a/../b"]:
        with pytest.raises(SourceError, match="Invalid subdir"):
            prepare_source(path_str, subdir=bad)


def _find_pysobuilder_root(path: "Path") -> "Path":
    """Walk up to find the pysobuilder_ temp dir for cleanup."""
    p = path
    while not p.name.startswith("pysobuilder_"):
        parent = p.parent
        if parent == p:
            return path  # fallback: clean up what we have
        p = parent
    return p


def test_subdir_exists_returns_subdir(tmp_path):
    """When subdir exists, project_dir should point to the subdirectory."""
    path_str = str(tmp_path)
    if not any(path_str.startswith(p) for p in ALLOWED_LOCAL_PREFIXES):
        pytest.skip("tmp_path not under an allowed prefix on this system")
    sub = tmp_path / "services" / "api"
    sub.mkdir(parents=True)
    project_dir, warnings = prepare_source(path_str, subdir="services/api")
    try:
        assert project_dir.name == "api"
        assert warnings == []
    finally:
        shutil.rmtree(_find_pysobuilder_root(project_dir), ignore_errors=True)


def test_subdir_missing_falls_back_to_root(tmp_path):
    """When subdir does not exist, falls back to root and emits a warning."""
    path_str = str(tmp_path)
    if not any(path_str.startswith(p) for p in ALLOWED_LOCAL_PREFIXES):
        pytest.skip("tmp_path not under an allowed prefix on this system")
    project_dir, warnings = prepare_source(path_str, subdir="nonexistent/sub")
    try:
        assert len(warnings) == 1
        assert "[warn]" in warnings[0]
        assert "nonexistent/sub" in warnings[0]
        assert project_dir.name != "sub"
    finally:
        shutil.rmtree(_find_pysobuilder_root(project_dir), ignore_errors=True)
