# Copyright (c) 2026 Marcin Zdun
# This code is licensed under MIT license (see LICENSE for details)

import subprocess
import sys

SCRIPT = "from proj_flow.minimal.list import _cursor_pos; print(_cursor_pos())"


def test_cursor_pos_does_not_wait_for_an_answer_without_a_terminal():
    proc = subprocess.run(
        [sys.executable, "-c", SCRIPT],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        encoding="utf-8",
        timeout=30,
    )

    assert proc.returncode == 0, proc.stderr
    assert proc.stdout.strip() == "(1, 1)"
