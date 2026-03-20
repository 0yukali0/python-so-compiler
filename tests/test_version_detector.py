from backend.services.version_detector import (
    DEFAULT_PYTHON_VERSION,
    detect_python_version,
)


def test_default_when_no_config(tmp_path):
    version, source = detect_python_version(tmp_path)
    assert version == DEFAULT_PYTHON_VERSION
    assert source == "default"


def test_detect_from_python_version_file(tmp_path):
    (tmp_path / ".python-version").write_text("3.12\n")
    version, source = detect_python_version(tmp_path)
    assert version == "3.12"
    assert source == ".python-version"


def test_detect_from_python_version_file_strips_patch(tmp_path):
    (tmp_path / ".python-version").write_text("3.11.4")
    version, source = detect_python_version(tmp_path)
    assert version == "3.11"


def test_detect_from_pyproject_toml(tmp_path):
    (tmp_path / "pyproject.toml").write_text('[project]\nrequires-python = ">=3.10"\n')
    version, source = detect_python_version(tmp_path)
    assert version == "3.10"
    assert source == "pyproject.toml"


def test_detect_from_runtime_txt(tmp_path):
    (tmp_path / "runtime.txt").write_text("python-3.9.18\n")
    version, source = detect_python_version(tmp_path)
    assert version == "3.9"
    assert source == "runtime.txt"


def test_python_version_takes_priority_over_pyproject(tmp_path):
    (tmp_path / ".python-version").write_text("3.12")
    (tmp_path / "pyproject.toml").write_text('[project]\nrequires-python = ">=3.10"\n')
    version, source = detect_python_version(tmp_path)
    assert version == "3.12"
    assert source == ".python-version"
