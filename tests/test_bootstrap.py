"""Tests for ``./flow bootstrap`` handing the venv over to GitHub Actions."""

import os
import sys

from proj_flow.minimal import bootstrap


def test_export_to_github(monkeypatch, tmp_path):
    github_path = tmp_path / "path.txt"
    github_env = tmp_path / "env.txt"
    monkeypatch.setenv("GITHUB_PATH", str(github_path))
    monkeypatch.setenv("GITHUB_ENV", str(github_env))
    monkeypatch.setenv("VIRTUAL_ENV", "/work/.venv")
    monkeypatch.setenv("Python_ROOT_DIR", "/work/.venv")
    monkeypatch.delenv("Python3_ROOT_DIR", raising=False)

    bootstrap.export_to_github()

    assert github_path.read_text(encoding="UTF-8").splitlines() == [
        os.path.dirname(sys.executable)
    ]
    env_lines = github_env.read_text(encoding="UTF-8").splitlines()
    assert env_lines == ["VIRTUAL_ENV=/work/.venv", "Python_ROOT_DIR=/work/.venv"]
    assert not any(line.startswith("PATH=") for line in env_lines)


def test_export_outside_github(monkeypatch, tmp_path):
    monkeypatch.delenv("GITHUB_PATH", raising=False)
    monkeypatch.delenv("GITHUB_ENV", raising=False)
    monkeypatch.chdir(tmp_path)

    bootstrap.export_to_github()

    assert list(tmp_path.iterdir()) == []
