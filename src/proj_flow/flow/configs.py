# Copyright (c) 2025 Marcin Zdun
# This code is licensed under MIT license (see LICENSE for details)

"""
The **proj_flow.flow.configs** provides :class:`Configs`, which uses
:class:`api.env.FlowConfig` to load the matrix definition and filter it out
using ``-D`` switches.
"""

import argparse
import copy
import datetime
import os
import sys
from http import client as http_client
from pathlib import Path
from typing import Any, Callable, Dict, List, cast

import yaml

from proj_flow.api import env
from proj_flow.base import matrix


def _compiler_inner(
    value: str,
    used_compilers: Dict[str, List[List[str]]],
    config_names: Dict[str, List[str]],
):
    compiler, names = matrix.find_compiler(value, config_names)
    if compiler not in used_compilers:
        used_compilers[compiler] = []
    used_compilers[compiler].append(names)
    return compiler


def _compiler(
    used_compilers: Dict[str, List[List[str]]], config_names: Dict[str, List[str]]
):
    return lambda value: _compiler_inner(value, used_compilers, config_names)


def _boolean_inner(value: str, with_name: str):
    v = value.lower()
    return v in _TRUE or v == with_name


def _boolean(with_name: str):
    return lambda value: _boolean_inner(value, with_name)


_TRUE = {"true", "on", "yes", "1"}
_FALSE = {"false", "off", "no", "0"}


def _sanitizer(value: str):
    """
    Converts a ``-D sanitizer=`` value. A project with one sanitizer setup
    keeps ``sanitizer: [true, false]`` in its matrix; one with more of them
    names them, e.g. ``sanitizer: [address, thread, off]`` (YAML reads the
    ``off`` as false). So the boolean words, ``with-sanitizer`` and
    ``without-sanitizer`` give a boolean, and any other value is a name.
    """
    v = value.lower()
    if v in _TRUE or v == "with-sanitizer":
        return True
    if v in _FALSE or v == "without-sanitizer":
        return False
    return v


def _types(
    used_compilers: Dict[str, List[List[str]]], config_names: Dict[str, List[str]]
):
    return {
        "compiler": _compiler(used_compilers, config_names),
        "sanitizer": _sanitizer,
    }


def _config(config: List[str], only_host: bool, types: Dict[str, Callable[[str], Any]]):
    args = {}
    for arg in config:
        if arg[:1] == "-":
            continue
        _arg = arg.split("=", 1)
        if len(_arg) == 1:
            continue

        name, vals = _arg
        name = name.strip()
        conv = types.get(name, lambda value: value)
        values = {conv(val.strip()) for val in vals.split(",")}
        if name in args:
            values.update(args[name])
        args[name] = list(values)

    if only_host and "os" not in args:
        args["os"] = [env.platform]

    return args


def _extras(extra: List[str]):
    args: dict[str, list[str]] = {}
    for arg in extra:
        if arg[:1] == "-":
            continue
        _arg = arg.split("=", 1)
        if len(_arg) == 1:
            continue

        name, vals = _arg
        name = name.strip()
        values = set(vals.split(","))
        if name in args:
            values.update(args[name])
        args[name] = list(values)

    bools: set[str] = set()
    bools.update(_TRUE, _FALSE)
    configs: dict[str, list[str] | list[bool] | list[int]] = {}
    for name, values in args.items():
        l_name = name.lower()
        with_l_name = f"with-{l_name}"
        extended_bool = bools.copy()
        extended_bool.add(with_l_name)
        extended_bool.add(f"without-{l_name}")

        if all(map(lambda value: value.lower() in extended_bool, values)):
            vals = map(
                lambda value: value.lower() in _TRUE or value.lower() == with_l_name,
                values,
            )
            configs[name] = list(vals)
            continue
        try:
            ints = [int(value) for value in values]
            configs[name] = ints
        except ValueError:
            configs[name] = values

    return configs


def _expand_one(config: dict, github_os: str, os_in_name: str):
    os_ver = github_os.split("-")[1]
    build_name = f"{config['build_type']} with {config['compiler']} on {os_in_name}"
    sanitizer = config.get("sanitizer")
    if sanitizer is True:
        build_name += " (and sanitizer)"
    elif sanitizer:
        build_name += f" (and {sanitizer} sanitizer)"
    config["github_os"] = github_os
    config["build_name"] = build_name
    config["needs_gcc_ppa"] = os_ver != "latest" and config["os"] == "ubuntu"
    return config


__printed_lts_ubuntu_warning = False
__this_directory_on_github = "https://raw.githubusercontent.com/mzdun/proj-flow/refs/heads/main/src/proj_flow/flow/"
__files = dict[str, bytes]()


def _download(filename: str):
    import httplib2

    try:
        http = httplib2.Http(".cache", timeout=10)
        response, content = http.request(f"{__this_directory_on_github}/{filename}")
    except (httplib2.HttpLib2Error, http_client.HTTPException, OSError):
        # no network, no DNS, timeout, broken connection...
        return None

    return cast(bytes, content) if int(response.status) // 100 == 2 else None


def _cached_download(filename: str):
    global __files
    if filename not in __files or not __files[filename]:
        content = _download(filename)
        if content is None:
            content = (Path(__file__).parent / filename).read_bytes()
        __files[filename] = content

    return __files[filename]


def _ubuntu_lts():
    return yaml.load(_cached_download("github-runners.yaml"), Loader=yaml.Loader).get(
        "ubuntu", []
    )


def _lts_list(config: dict, lts_list: Dict[str, List[str]]):
    os = config["os"]
    raw = lts_list.get(os)
    if os == "ubuntu":
        if raw is not None:
            global __printed_lts_ubuntu_warning
            if not __printed_lts_ubuntu_warning:
                __printed_lts_ubuntu_warning = True
                print(
                    "\033[1;33m-- lts.ubuntu in config.yaml is deprecated; "
                    "please remove it, so it can be calculated based on "
                    "current date\033[m",
                    file=sys.stderr,
                )
        else:
            raw = list(_ubuntu_lts())
    return raw or []


def _expand_config(config: dict, spread_lts: bool, lts_list: Dict[str, List[str]]):
    if spread_lts:
        spread = _lts_list(config, lts_list)
        if len(spread):
            return [
                _expand_one({key: config[key] for key in config}, lts, lts)
                for lts in spread
            ]
    return [_expand_one(config, f"{config['os']}-latest", config["os"])]


def _load_flow_data(rt: env.Runtime):
    root = ".flow"
    paths = [os.path.join(root, "matrix.yml")]
    if rt.official:
        paths.append(os.path.join(root, "official.yml"))
    configs, keys = matrix.load_matrix(*paths)

    if rt.no_coverage:
        for conf in configs:
            if "coverage" in conf:
                del conf["coverage"]

    return configs, keys


def _apply_postproc_includes(config: dict, postproc_include: List[dict]):
    clone = copy.deepcopy(config)
    for ext in postproc_include:
        if not matrix.partially_matches(config, ext):
            continue

        for key, value in ext.items():
            if key in config:
                continue
            clone[key] = value
    return clone


def _apply_extras(configs: list[dict], extras: list[dict]):
    result: list[dict] = []
    for config in configs:
        for extra in extras:
            result.append({**extra, **config})
    return result


class Configs:
    """
    Run configurations of the project: the matrix from ``.flow``, filtered
    by the ``-D`` switches and expanded with the compilers to use.

    :param rt: runtime of the command
    :param args: parsed command line, with ``configs`` and, optionally,
        ``matrix`` and ``extra``
    :param expand_compilers: replace each compiler name with the compiler
        executables to use
    """

    usable: List[env.Config] = []

    def __init__(
        self, rt: env.Runtime, args: argparse.Namespace, expand_compilers=True
    ):
        configs, keys = _load_flow_data(rt)

        if len(configs) == 0 and len(keys) == 0:
            self.usable = [env.Config({}, keys)]
            return

        used_compilers: Dict[str, List[List[str]]] = {}

        types = _types(used_compilers=used_compilers, config_names=rt.compiler_names)
        arg_configs = matrix.cartesian(_config(args.configs, rt.only_host, types))

        # from commands/github
        spread_lts = hasattr(args, "matrix") and not not args.matrix

        if not spread_lts:
            # allow "run" to see the warning about "lts.ubuntu"
            for config in configs:
                _lts_list(config, rt.lts_list)

        turned = matrix.flatten(
            [
                _expand_config(config, spread_lts, rt.lts_list)
                for config in configs
                if len(arg_configs) == 0 or matrix.matches_any(config, arg_configs)
            ]
        )

        postproc_exclude = rt.postproc_exclude
        postproc_include = rt.postproc_include
        usable = [
            _apply_postproc_includes(config, postproc_include)
            for config in turned
            if len(postproc_exclude) == 0
            or not matrix.matches_any(config, postproc_exclude)
        ]

        extra = (cast(list[str], args.extra) if hasattr(args, "extra") else None) or []
        extra_values = _extras(extra)
        # values from the matrix win over the extra ones, so an extra is a key
        # of the matrix only if some configs get their value from it
        keys = keys + [
            name
            for name in extra_values
            if name not in keys and not all(name in config for config in usable)
        ]
        usable = _apply_extras(usable, matrix.cartesian(extra_values))

        if not expand_compilers:
            self.usable = [env.Config(conf, keys) for conf in usable]
            return

        self.usable = []
        for conf in usable:
            try:
                compilers = used_compilers[conf["compiler"]]
            except KeyError:
                fallback_compiler = matrix.find_compiler(
                    conf["compiler"], config_names=rt.compiler_names
                )
                compilers = [fallback_compiler[1]]
            for compiler in compilers:
                self.usable.append(
                    env.Config(
                        {
                            **conf,
                            "compiler": compiler,
                            "--orig-compiler": conf["compiler"],
                        },
                        keys,
                    )
                )
