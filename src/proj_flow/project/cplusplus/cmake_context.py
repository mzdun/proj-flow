# Copyright (c) 2025 Marcin Zdun
# This code is licensed under MIT license (see LICENSE for details)

"""
The **proj_flow.project.cplusplus.cmake_context** provides CMake-specific
initialization context.
"""

import uuid

from proj_flow import api, project
from proj_flow.base.__cmake_version__ import TEMPLATE_CMAKE_VERSION
from proj_flow.project import data
from proj_flow.project.cplusplus import project


def _list_cmake_types():
    return api.ctx.move_to_front(
        "console-application",
        sorted(key for key in data.get_internal("cmake").keys() if key),
    )


project.cxx.register_init_setting(
    api.ctx.Setting("PROJECT.TYPE", "CMake project type", _list_cmake_types)
)
project.cxx.register_init_setting(
    api.ctx.Setting("cmake", fix="{PROJECT.TYPE$map:cmake}"),
    api.ctx.Setting("CMAKE_VERSION", value=TEMPLATE_CMAKE_VERSION),
    api.ctx.Setting("PROJECT.WIX.UPGRADE_GUID", value=lambda: str(uuid.uuid4())),
    # library package for the Pitchfork layout: libs/{LIB_NAME}/...
    api.ctx.Setting("LIB_NAME", fix="lib{PROJECT.NAME}"),
    is_hidden=True,
)
project.cxx.register_switch("with.cmake", "Use CMake", True)
project.cxx.register_switch(
    "with.libs",
    "Use Pitchfork submodules in libs/ (as opposed to top-level src/)",
    True,
)
project.cxx.register_internal(
    "cmake",
    {
        "": {"cmd": "add_executable", "type": ""},
        "console-application": {
            "cmd": "add_executable",
            "type": "",
            "console-application": True,
            "console": True,
            "application": True,
            "link_access": "PRIVATE",
        },
        "win32-application": {
            "cmd": "add_executable",
            "type": " WIN32",
            "win32-application": True,
            "win32": True,
            "application": True,
            "link_access": "PRIVATE",
        },
        "static-library": {
            "cmd": "add_library",
            "type": " STATIC",
            "static-library": True,
            "static": True,
            "library": True,
            "link_access": "PUBLIC",
        },
        "shared-library": {
            "cmd": "add_library",
            "type": " SHARED",
            "shared-library": True,
            "shared": True,
            "library": True,
            "link_access": "PUBLIC",
        },
        "plugin-library": {
            "cmd": "add_library",
            "type": " MODULE",
            "plugin-library": True,
            "plugin": True,
            "library": True,
            "link_access": "PUBLIC",
        },
    },
)
