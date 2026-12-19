# Copyright (c) 2026 Marcin Zdun
# This code is licensed under MIT license (see LICENSE for details)

"""
The **proj_flow.project.cplusplus.sanitizer_context** registers the
``with.sanitizer.*`` switches for new C++ projects.

With one sanitizer chosen, the ``sanitizer`` matrix key stays a flag,
``[ true, false ]``. With both of them, the key names the sanitizer,
``[ address, thread, off ]``, since they cannot be used together. With none,
the matrix has no ``sanitizer`` key.
"""

from proj_flow import api
from proj_flow.project.cplusplus import project

project.cxx.register_switch(
    "with.sanitizer.address",
    "Build with address and undefined behavior sanitizers",
    True,
)
project.cxx.register_switch(
    "with.sanitizer.thread", "Build with thread sanitizer", False
)


def _any(settings: api.ctx.SettingsType):
    return bool(
        settings.get("with.sanitizer.address") or settings.get("with.sanitizer.thread")
    )


def _named(settings: api.ctx.SettingsType):
    return bool(
        settings.get("with.sanitizer.address") and settings.get("with.sanitizer.thread")
    )


project.cxx.register_init_setting(
    # the matrix has the sanitizer key
    api.ctx.Setting("with.sanitizer.any", value=_any),
    # the sanitizer key names the sanitizer
    api.ctx.Setting("with.sanitizer.named", value=_named),
    # the sanitizer key is a flag
    api.ctx.Setting(
        "with.sanitizer.flag",
        value=lambda settings: _any(settings) and not _named(settings),
    ),
    is_hidden=True,
)
