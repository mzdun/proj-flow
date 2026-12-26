"""Tests of running the steps for each of the run configurations."""

import argparse
from pathlib import Path
from types import SimpleNamespace

import pytest

from proj_flow.api import step
from proj_flow.api.env import Config
from proj_flow.ext.download import Download
from proj_flow.flow import configs as flow_configs
from proj_flow.minimal.run import refresh_directories, run_steps

KEYS = ["os", "build_type"]


class Recorder(step.Step):
    def __init__(self, name="Inv", independent_of=(), active=lambda config: True):
        self._name = name
        self._independent_of = list(independent_of)
        self._active = active
        self.ran = []

    @property
    def name(self):
        return self._name

    @property
    def independent_of(self):
        return self._independent_of

    def is_active(self, config, rt):
        return self._active(config)

    def run(self, config, rt):
        self.ran.append(config.build_name)


def make_config(os, build_type, keys=KEYS, **items):
    # build_name and preset are derived, so they differ between build types
    return Config(
        {
            "os": os,
            "build_type": build_type,
            "build_name": f"{build_type} on {os}",
            "preset": build_type.lower(),
            **items,
        },
        keys,
    )


MATRIX = [
    make_config(os, build_type)
    for os in ["windows", "ubuntu"]
    for build_type in ["Debug", "Release"]
]


def run(rt, *steps, configs=MATRIX):
    run_steps(SimpleNamespace(usable=configs), rt, list(steps), False)


def test_skips_configs_differing_by_key(fake_rt, capsys):
    inv = Recorder(independent_of=["build_type"])
    other = Recorder("Other")
    run(fake_rt, inv, other)

    assert inv.ran == ["Debug on windows", "Debug on ubuntu"]
    assert other.ran == [config.build_name for config in MATRIX]
    assert [line for line in capsys.readouterr().err.splitlines() if line] == [
        "- 1/4: Debug on windows",
        "-- step 1/2: Inv",
        "-- step 2/2: Other",
        "- 2/4: Release on windows",
        "-- step 1/2: Inv (skipped)",
        "-- step 2/2: Other",
        "- 3/4: Debug on ubuntu",
        "-- step 1/2: Inv",
        "-- step 2/2: Other",
        "- 4/4: Release on ubuntu",
        "-- step 1/2: Inv (skipped)",
        "-- step 2/2: Other",
    ]


@pytest.mark.parametrize(
    "keys,count",
    [([], 4), (["os"], 2), (["os", "build_type"], 1), (["unknown"], 4)],
)
def test_run_count(fake_rt, keys, count):
    inv = Recorder(independent_of=keys)
    run(fake_rt, inv)
    assert len(inv.ran) == count


def test_first_active_config_runs(fake_rt):
    inv = Recorder(
        independent_of=["build_type"],
        active=lambda config: config.build_type == "Release",
    )
    run(fake_rt, inv)
    assert inv.ran == ["Release on windows", "Release on ubuntu"]


def test_expanded_compilers_are_compared(fake_rt):
    keys = [*KEYS, "compiler"]
    configs = [
        make_config("ubuntu", build_type, keys, compiler=compiler)
        for compiler in (["gcc", "g++"], ["clang", "clang++"])
        for build_type in ("Debug", "Release")
    ]
    inv = Recorder(independent_of=["build_type"])
    run(fake_rt, inv, configs=configs)
    assert len(inv.ran) == 2


@pytest.mark.parametrize(
    "children,expected",
    [
        ([], []),
        ([["build_type", "os"], ["build_type"]], ["build_type"]),
        ([["build_type"], []], []),
    ],
)
def test_serial_step_is_independent_of_common_keys(children, expected):
    class Serial(step.SerialStep):
        name = "Serial"

    serial = Serial()
    serial.children = [Recorder(independent_of=keys) for keys in children]
    assert serial.independent_of == expected


def test_download_is_independent_of_build_type():
    assert Download().independent_of == ["build_type"]


def test_extra_values_are_keys(fake_rt, monkeypatch):
    data = [
        {"os": "ubuntu", "compiler": "gcc", "build_type": name, "preset": name}
        for name in ("Debug", "Release")
    ]
    keys = ["os", "compiler", "build_type"]
    monkeypatch.setattr(flow_configs, "_load_flow_data", lambda _: (data, keys))
    fake_rt._cfg = {"lts": {"ubuntu": ["ubuntu-24.04"]}}
    # the matrix already has a preset, so the extra one changes nothing
    args = argparse.Namespace(configs=[], extra=["flavor=a,b", "preset=x"])
    configs = flow_configs.Configs(fake_rt, args)

    assert configs.usable[0].keys == [*keys, "flavor"]
    inv = Recorder(independent_of=["build_type"])
    run(fake_rt, inv, configs=configs.usable)
    assert len(configs.usable) == 4
    assert len(inv.ran) == 2


class OldStep(step.Step):
    """Written before directories_to_remove() got the runtime."""

    name = "Old"

    def directories_to_remove(self, config):
        """Old docs."""
        return [Path("build") / config.preset]

    def run(self, config, rt):
        pass


class OldStepChild(OldStep):
    def directories_to_remove(self, config):
        return [*super().directories_to_remove(config), Path("child")]


class OldMixin:
    def directories_to_remove(self, config):
        return [Path("mixin")]


class OldMixedStep(OldMixin, Recorder):
    pass


class NewStep(OldStep):
    def directories_to_remove(self, config, rt):
        return [*super().directories_to_remove(config, rt), rt.root / "new"]


class Both(step.SerialStep):
    name = "Both"
    children = [OldStep(), NewStep()]


@pytest.mark.parametrize(
    "cls,expected",
    [
        (Recorder, []),
        (OldStep, ["build/debug"]),
        (OldStepChild, ["build/debug", "child"]),
        (OldMixedStep, ["mixin"]),
        (NewStep, ["build/debug", "root/new"]),
        (Both, ["build/debug", "build/debug", "root/new"]),
    ],
)
def test_directories_to_remove(fake_rt, cls, expected):
    fake_rt.root = Path("root")
    dirs = cls().directories_to_remove(MATRIX[0], fake_rt)
    assert [path.as_posix() for path in dirs] == expected


def test_adapted_method_keeps_docs():
    assert OldStep.directories_to_remove.__doc__ == "Old docs."


def test_register_adapts_plain_class(fake_rt, monkeypatch):
    monkeypatch.setattr(step, "__steps", [])

    @step.register
    class Plain:
        """Plain step."""

        name = "Plain"

        def directories_to_remove(self, config):
            return [Path("plain")]

        def run(self, config, rt):
            pass

    assert Plain().directories_to_remove(MATRIX[0], fake_rt) == [Path("plain")]
    assert ":Removes: ``plain``" in Plain.__doc__


@pytest.mark.parametrize("dry_run", [False, True])
def test_refresh_removes_directories(fake_rt, dry_run):
    fake_rt.dry_run = dry_run
    stale = fake_rt.root / "build" / "downloads" / "bin" / "old"
    stale.parent.mkdir(parents=True)
    stale.touch()
    other = fake_rt.root / "build" / "other"
    other.touch()
    fake_rt._cfg = {"download": {"github": {}}}

    refresh_directories(SimpleNamespace(usable=MATRIX), fake_rt, [Download()])

    assert stale.exists() == dry_run
    assert (fake_rt.root / "build" / "downloads").exists() == dry_run
    assert other.exists()
