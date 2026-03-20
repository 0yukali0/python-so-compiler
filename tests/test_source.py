import pytest

from backend.services.source import ALLOWED_LOCAL_PREFIXES, SourceError, _copy_local


def test_allowed_local_path_must_exist(tmp_path):
    """A valid path that exists under /tmp should succeed."""
    # tmp_path is under /tmp on most systems; if not, skip
    path_str = str(tmp_path)
    if not any(path_str.startswith(p) for p in ALLOWED_LOCAL_PREFIXES):
        pytest.skip("tmp_path not under an allowed prefix on this system")
    result = _copy_local(path_str)
    assert result.exists()
    import shutil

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
