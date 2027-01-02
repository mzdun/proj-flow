"""Tests for the Git repository created by ``proj-flow init``."""

import subprocess

import pytest

from proj_flow.api import ctx
from proj_flow.minimal.base import GitInit
from proj_flow.project import interact


def _context(fake_rt, answers=None):
    setup = interact.ContextSetup(
        dest_path=None, interactive=False, simple=False, load=answers
    )
    return interact.get_context(setup, None, fake_rt)


def test_object_format_choices():
    (setting,) = [s for s in ctx.defaults if s.json_key == "GIT.OBJECT_FORMAT"]
    assert setting.calc_value({}) == ["default", "sha1", "sha256"]


def test_object_format_defaults_to_git_choice(fake_rt):
    assert _context(fake_rt)["GIT"] == {"OBJECT_FORMAT": "default"}


def test_object_format_from_answers(fake_rt, tmp_path):
    answers = tmp_path / "answers.yaml"
    answers.write_text("GIT:\n  OBJECT_FORMAT: sha256\n", encoding="UTF-8")
    context = _context(fake_rt, str(answers))
    assert context["GIT"] == {"OBJECT_FORMAT": "sha256"}


@pytest.mark.parametrize("machine", ["sha1", "sha256"])
@pytest.mark.parametrize("answer", [None, "default", "sha1", "sha256"])
def test_git_init_uses_object_format(fake_rt, tmp_path, monkeypatch, answer, machine):
    monkeypatch.setenv("GIT_DEFAULT_HASH", machine)
    context = {} if answer is None else {"GIT": {"OBJECT_FORMAT": answer}}
    explicit = answer in ("sha1", "sha256")
    expected = answer if explicit else machine

    GitInit().postprocess(fake_rt, context)
    init_call = fake_rt.calls[0]
    args = (f"--object-format={answer}",) if explicit else ()
    assert init_call == ("git", "init", *args)

    subprocess.run(init_call, cwd=tmp_path, check=True, capture_output=True)
    proc = subprocess.run(
        ["git", "rev-parse", "--show-object-format"],
        cwd=tmp_path,
        check=True,
        capture_output=True,
        text=True,
    )
    assert proc.stdout.strip() == expected
