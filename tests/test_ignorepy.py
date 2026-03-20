import pytest

from backend.services.ignorepy import IgnorePyError, is_excluded, load_ignorepy


def test_load_ignorepy_missing_raises(tmp_path):
    with pytest.raises(IgnorePyError, match=".ignorepy"):
        load_ignorepy(tmp_path)


def test_load_ignorepy_returns_patterns(tmp_path):
    (tmp_path / ".ignorepy").write_text("main.py\n# comment\n\nconfig/*.py\n")
    patterns = load_ignorepy(tmp_path)
    assert patterns == ["main.py", "config/*.py"]


def test_load_ignorepy_empty_file(tmp_path):
    (tmp_path / ".ignorepy").write_text("# only comments\n\n")
    patterns = load_ignorepy(tmp_path)
    assert patterns == []


def test_is_excluded_exact_match():
    assert is_excluded("main.py", ["main.py"]) is True


def test_is_excluded_glob_match():
    assert is_excluded("config/settings.py", ["config/*.py"]) is True


def test_is_excluded_no_match():
    assert is_excluded("app/logic.py", ["main.py", "config/*.py"]) is False


def test_is_excluded_filename_without_directory():
    assert is_excluded("subdir/main.py", ["main.py"]) is True


def test_is_excluded_empty_patterns():
    assert is_excluded("main.py", []) is False
