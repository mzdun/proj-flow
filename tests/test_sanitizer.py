"""Tests for the ``sanitizer`` matrix key: booleans and named sanitizers."""

import textwrap
from types import SimpleNamespace

import pytest

from proj_flow.api import env
from proj_flow.base import matrix
from proj_flow.flow.cmake_vars import cmake_value
from proj_flow.flow import configs


@pytest.mark.parametrize(
    "value, expected",
    [
        ("true", True),
        ("ON", True),
        ("with-sanitizer", True),
        ("off", False),
        ("0", False),
        ("without-sanitizer", False),
        ("thread", "thread"),
        ("Address", "address"),
    ],
)
def test_sanitizer_values(value, expected):
    assert configs._sanitizer(value) == expected


def _filter(matrix_yml: str, tmp_path, *args: str):
    path = tmp_path / "matrix.yml"
    path.write_text(textwrap.dedent(matrix_yml), encoding="UTF-8")
    loaded, _ = matrix.load_matrix(str(path))
    types = {"sanitizer": configs._sanitizer}
    wanted = matrix.cartesian(configs._config(list(args), False, types))
    return [conf for conf in loaded if not wanted or matrix.matches_any(conf, wanted)]


NAMED = """
    matrix:
      build_type: [Debug]
      sanitizer: [address, thread, off]
"""

BOOLEAN = """
    matrix:
      build_type: [Debug]
      sanitizer: [true, false]
"""


@pytest.mark.parametrize(
    "matrix_yml, arg, expected",
    [
        (NAMED, "sanitizer=thread", ["thread"]),
        (NAMED, "sanitizer=address,thread", ["address", "thread"]),
        (NAMED, "sanitizer=off", [False]),
        (NAMED, "sanitizer=on", []),
        (BOOLEAN, "sanitizer=with-sanitizer", [True]),
        (BOOLEAN, "sanitizer=no", [False]),
        (BOOLEAN, "sanitizer=thread", []),
    ],
)
def test_filtering(matrix_yml, arg, expected, tmp_path):
    found = _filter(matrix_yml, tmp_path, arg)
    assert sorted(conf["sanitizer"] for conf in found) == sorted(
        expected, key=lambda value: (str(type(value)), value)
    )


@pytest.mark.parametrize(
    "sanitizer, suffix",
    [
        (False, ""),
        (True, " (and sanitizer)"),
        ("thread", " (and thread sanitizer)"),
    ],
)
def test_build_name(sanitizer, suffix):
    config = {
        "build_type": "Debug",
        "compiler": "gcc",
        "os": "ubuntu",
        "sanitizer": sanitizer,
    }
    expanded = configs._expand_one(config, "ubuntu-24.04", "ubuntu-24.04")
    assert expanded["build_name"] == f"Debug with gcc on ubuntu-24.04{suffix}"


RT = SimpleNamespace(cutdown_os=True, missing=None)


@pytest.mark.parametrize(
    "reference, sanitizer, expected",
    [
        ("?config:sanitizer", True, "ON"),
        ("?config:sanitizer", False, "OFF"),
        ("?config:sanitizer", "thread", "ON"),
        ("?config:sanitizer=thread", "thread", "ON"),
        ("?config:sanitizer=thread", "address", "OFF"),
        ("?config:sanitizer=thread", False, "OFF"),
        ("?config:sanitizer=thread", True, "OFF"),
        ("?config:sanitizer=true", True, "ON"),
        ("?config:sanitizer=false", False, "ON"),
        ("?config:unknown=thread", "thread", "OFF"),
        ("?runtime:cutdown_os", False, "ON"),
        ("?runtime:missing", False, "OFF"),
        ("config:sanitizer", "thread", "thread"),
        ("literal", False, "literal"),
    ],
)
def test_cmake_value(reference, sanitizer, expected):
    config = env.Config({"sanitizer": sanitizer}, ["sanitizer"])
    assert cmake_value(reference, config, RT) == expected  # type: ignore[arg-type]


def test_build_name_without_sanitizer_key():
    config = {"build_type": "Debug", "compiler": "gcc", "os": "ubuntu"}
    expanded = configs._expand_one(config, "ubuntu-24.04", "ubuntu-24.04")
    assert expanded["build_name"] == "Debug with gcc on ubuntu-24.04"


SWITCHES = [
    # address, thread, matrix sanitizer values, matrix keys left
    (True, False, [True, False]),
    (False, True, [True, False]),
    (True, True, ["address", "thread", False]),
    (False, False, None),
]


def _switch_context(address: bool, thread: bool):
    from proj_flow.api import ctx
    from proj_flow.project.cplusplus import sanitizer_context  # noqa: F401

    settings: ctx.SettingsType = {
        "with.sanitizer.address": address,
        "with.sanitizer.thread": thread,
    }
    for setting in ctx.hidden:
        if setting.json_key.startswith("with.sanitizer."):
            settings[setting.json_key] = setting.calc_value(settings)
    return settings


@pytest.mark.parametrize("address, thread, values", SWITCHES)
def test_switches(address, thread, values):
    settings = _switch_context(address, thread)
    assert settings["with.sanitizer.any"] == (values is not None)
    assert settings["with.sanitizer.named"] == (address and thread)
    assert settings["with.sanitizer.flag"] == (values == [True, False])


@pytest.mark.parametrize("address, thread, values", SWITCHES)
def test_template_matrix(address, thread, values, tmp_path):
    from pathlib import Path

    import chevron

    import proj_flow
    from proj_flow.project.interact import _split_keys

    template = (
        Path(proj_flow.__file__).parent
        / "template/layers/base/.flow/matrix.yml.mustache"
    ).read_text(encoding="UTF-8")
    path = tmp_path / "matrix.yml"
    rendered = chevron.render(template, _split_keys(_switch_context(address, thread)))
    path.write_text(rendered, encoding="UTF-8")

    loaded, keys = matrix.load_matrix(str(path))
    if values is None:
        assert "sanitizer" not in keys
        assert all("sanitizer" not in conf for conf in loaded)
        return

    found = {conf["sanitizer"] for conf in loaded}
    assert found == set(values)
    sanitized = [conf for conf in loaded if conf["sanitizer"]]
    assert all(conf["build_type"] == "Debug" for conf in sanitized)
    if thread:
        thread_value = "thread" if address else True
        assert not any(
            conf["os"] == "windows" and conf["sanitizer"] == thread_value
            for conf in loaded
        )
