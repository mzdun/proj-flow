# Copyright (c) 2025 Marcin Zdun
# This code is licensed under MIT license (see LICENSE for details)

"""
The **proj_flow.minimal.bootstrap** implements ``./flow bootstrap`` command.
"""

import importlib
import os
import subprocess
import sys
from typing import Annotated, cast

from proj_flow.api import arg, env
from proj_flow.minimal import workflow_python


@arg.command("bootstrap")
def main(
    _ign: Annotated[
        bool,
        arg.FlagArgument(
            help="Bootstrap the Flow without virtual environment (usable with solutions like pyenv)",
            names=["--no-venv"],
        ),
    ],
    rt: env.Runtime,
):
    """Finish bootstrapping on behalf of flow.py"""

    export_to_github()

    rt.message("Flow is now ready", level=env.Msg.ALWAYS)

    workflow_python.warn_about_workflows(rt)

    packages = set[str]()
    for name in cast(list[str], rt.items.get("extensions", [])):
        packages.add(name.split(".", 1)[0])

    packages.add("proj_flow")

    print_versions(rt, packages)


#: Variables set by ``export_venv()`` in ``.flow/flow.py``.
VENV_VARIABLES = ["VIRTUAL_ENV", "Python_ROOT_DIR", "Python3_ROOT_DIR"]


def export_to_github():
    """
    Keep the virtual environment for the later steps of a GitHub job: add
    its ``bin`` (or ``Scripts``) directory to ``GITHUB_PATH`` and its
    variables to ``GITHUB_ENV``. The ``PATH`` itself is not written to
    ``GITHUB_ENV``, as it would hide anything later steps add to
    ``GITHUB_PATH``. Does nothing outside of GitHub Actions.
    """
    github_path = os.environ.get("GITHUB_PATH")
    if github_path is not None:
        with open(github_path, "a", encoding="UTF-8") as out:
            print(os.path.dirname(sys.executable), file=out)

    github_env = os.environ.get("GITHUB_ENV")
    if github_env is not None:
        with open(github_env, "a", encoding="UTF-8") as out:
            for name in VENV_VARIABLES:
                value = os.environ.get(name)
                if value is not None:
                    print(f"{name}={value}", file=out)


def get_versions() -> dict[str, str]:
    """
    Read the versions of installed packages from ``pip freeze``.

    :returns: package versions by package name; empty, if ``pip`` failed
    """
    pip_run = cast(
        subprocess.CompletedProcess[bytes],
        subprocess.run(
            [sys.executable, "-m", "pip", "freeze"],
            shell=False,
            capture_output=True,
        ),
    )
    if pip_run.returncode != 0:
        return {}

    output = pip_run.stdout.decode("utf-8").replace("\r\n", "\n").rstrip()
    versioned = [line.split("==", 1) for line in output.split("\n") if "==" in line]
    return {key.strip(): value.strip() for key, value in versioned}


def get_version(name: str, versions: dict[str, str]):
    """
    Find the version of a package. If neither the name nor its dashed
    variant is listed in ``versions``, the module is imported and its
    ``__version__`` or ``VERSION`` is used; a module, which cannot be
    imported, has an unknown version. A leading ``v`` is removed from the
    version.

    :param name: name of the package
    :param versions: package versions, e.g. from :func:`get_versions`
    :returns: tuple of the name, under which the package was found, and its
        version, or an empty string, if the version is unknown
    """
    label = name
    ver = versions.get(name)
    if not ver:
        name_dash = name.replace("_", "-")
        ver = versions.get(name_dash)
        if ver:
            label = name_dash
    if not ver:
        try:
            named_module = importlib.import_module(name).__dict__
        except ImportError:
            named_module = {}
        ver = named_module.get("__version__") or named_module.get("VERSION")
        if not isinstance(ver, str):
            ver = None
    if ver and ver.startswith("v"):
        ver = ver[1:]

    return (label, ver or "")


def print_versions(rt: env.Runtime, packages: set[str]):
    """
    Print the sorted list of packages with their versions.

    :param rt: runtime used to print the list
    :param packages: names of the packages to print
    """
    length = 0
    lines: list[tuple[str, str]] = []
    versions = get_versions()
    for name in sorted(packages):
        label, ver = get_version(name, versions)
        if length < len(label):
            length = len(label)
        lines.append((label, f"v{ver}" if ver else "-"))

    rt.message("Dependencies:", level=env.Msg.STATUS)
    if not lines:
        rt.message("  <empty>", level=env.Msg.STATUS)
    for name, version in lines:
        rt.message(f"  {name:<{length}} {version}", level=env.Msg.STATUS)
