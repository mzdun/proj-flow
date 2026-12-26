# Copyright (c) 2026 Marcin Zdun
# This code is licensed under MIT license (see LICENSE for details)

import struct
import sys

import pytest

if sys.platform != "win32":
    pytest.skip("signtool support is Windows-only", allow_module_level=True)

from proj_flow.api.env import Config
from proj_flow.ext.sign import win32
from proj_flow.ext.sign.api import Key
from proj_flow.ext.sign.win32 import Win32SigningTool


def _dos_header(pe_offset: int, magic: bytes = b"MZ"):
    return magic + bytes(58) + struct.pack("<I", pe_offset)


@pytest.mark.parametrize("as_package", [False, True])
@pytest.mark.parametrize(
    "content,expected",
    [
        pytest.param(b"", False, id="empty"),
        pytest.param(b"MZ", False, id="only-magic"),
        pytest.param(_dos_header(64)[:-1], False, id="63-bytes"),
        pytest.param(_dos_header(64, b"{{"), False, id="not-mz"),
        pytest.param(_dos_header(64), False, id="no-pe-header"),
        pytest.param(_dos_header(64) + b"P", False, id="cut-pe-signature"),
        pytest.param(_dos_header(4096) + b"PE\0\0", False, id="offset-past-eof"),
        pytest.param(_dos_header(64) + b"PE\0\0", True, id="pe"),
        pytest.param(_dos_header(128) + bytes(64) + b"PE\0\0", True, id="pe-with-stub"),
    ],
)
def test_is_signable(tmp_path, content: bytes, expected: bool, as_package: bool):
    path = tmp_path / "file.bin"
    path.write_bytes(content)
    assert Win32SigningTool().is_signable(str(path), as_package) is expected


@pytest.mark.parametrize("dry_run", [False, True])
def test_sign_respects_dry_run(fake_rt, tmp_path, monkeypatch, dry_run: bool):
    calls = []
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(win32, "get_key", lambda rt: Key("token", b"secret"))
    monkeypatch.setattr(win32, "_find_sign_tool", lambda rt: "signtool.exe")
    monkeypatch.setattr(
        win32.subprocess, "run", lambda args, **kwargs: calls.append(args)
    )

    fake_rt.dry_run = dry_run
    Win32SigningTool().sign(Config({}, []), fake_rt, ["app.exe"])

    assert len(calls) == (0 if dry_run else 1)
    assert list(tmp_path.iterdir()) == []
