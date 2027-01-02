# Copyright (c) 2025 Marcin Zdun
# This code is licensed under MIT license (see LICENSE for details)

"""
The **proj_flow.minimal.base** provides basic initialization setup for all
new projects.
"""

import sys
from typing import List

from proj_flow import __version__, api
from proj_flow.base import path_get
from proj_flow.flow import layer
from proj_flow.minimal import workflow_python


class GitInit(api.init.InitStep):
    layers: List[layer.LayerInfo] = []

    def priority(self) -> int:
        return sys.maxsize

    def platform_dependencies(self):
        return ["git>=2.29"]  # git init --object-format

    def postprocess(self, rt: api.env.Runtime, context: dict) -> None:
        def git(*args):
            rt.cmd("git", *args)

        object_format = path_get(context, "GIT.OBJECT_FORMAT", "default")
        if object_format == "default":
            # let git choose, e.g. from init.defaultObjectFormat
            git("init")
        else:
            git("init", f"--object-format={object_format}")
        git("add", ".")

        executables: List[str] = []

        for fs_layer in GitInit.layers:
            for info in fs_layer.get_git_checks():
                if info.is_executable:
                    executables.append(info.dst)

        if len(executables):
            git("update-index", "--chmod=+x", *executables)

        if path_get(context, "with.conventional-commits"):
            message = "chore: initial commit"
        else:
            message = "Initial commit"

        git("commit", "-m", message)


api.init.register_init_step(GitInit())
api.ctx.register_common_init_setting(
    api.ctx.Setting(
        "GIT.OBJECT_FORMAT",
        "Object format of the Git repository",
        ["default", "sha1", "sha256"],
    ),
)
api.ctx.register_common_switch(
    "with.conventional-commits", "Use Conventional Commits (adds COMMITS.md)", True
)
api.ctx.register_init_setting(
    api.ctx.Setting("__flow_version__", value=__version__),
    api.ctx.Setting("${", value="${"),
    api.ctx.Setting("PYTHON_VERSION", value=workflow_python.workflow_python_version),
    project=None,
    is_hidden=True,
)
