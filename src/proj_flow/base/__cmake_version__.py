# Copyright (c) 2025 Marcin Zdun
# This code is licensed under MIT license (see LICENSE for details)

"""
The **proj_flow.base.__cmake_version__** contains only the values of
expected versions of CMake.
"""

#: Version needed by the steps, in both old and new projects.
CMAKE_VERSION = "4.0"

#: Version needed by newly created projects; 4.2 is the first one with the
#: "Visual Studio 18 2026" generator.
TEMPLATE_CMAKE_VERSION = "4.2"
