# Copyright (c) 2027 Marcin Zdun
# This code is licensed under MIT license (see LICENSE for details)

"""
The **proj_flow.base.super_linter** recognizes GitHub actions running
super-linter.
"""

from typing import Optional

IMAGES = ["github/super-linter", "super-linter/super-linter"]


def find_image(action: str) -> Optional[str]:
    """
    Find the super-linter repository of an action.

    :param action: name of the action, without the version, e.g.
        ``super-linter/super-linter/slim``
    :returns: one of :data:`IMAGES`, or ``None`` for any other action
    """
    for image in IMAGES:
        if action == image or action.startswith(f"{image}/"):
            return image
    return None
