"""Tests of the GitHub runners list; the network is replaced with fakes."""

import http.client
from pathlib import Path
from types import SimpleNamespace

import httplib2
import pytest

from proj_flow.flow import configs

INSTALLED = (Path(configs.__file__).parent / "github-runners.yaml").read_bytes()


@pytest.fixture(autouse=True)
def empty_cache(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(configs, "__files", {})


def fake_request(monkeypatch, status=200, content=b"", error=None):
    def request(self, uri, *args, **kwargs):
        if error is not None:
            raise error
        return SimpleNamespace(status=status), content

    monkeypatch.setattr(httplib2.Http, "request", request)


def test_downloaded_list_is_used(monkeypatch):
    fake_request(monkeypatch, content=b"ubuntu: [ubuntu-99.04]")
    assert configs._ubuntu_lts() == ["ubuntu-99.04"]


@pytest.mark.parametrize(
    "error",
    [
        httplib2.ServerNotFoundError("no DNS"),
        ConnectionRefusedError(),
        TimeoutError(),
        http.client.RemoteDisconnected(),
    ],
    ids=lambda error: type(error).__name__,
)
def test_network_error_uses_installed_copy(monkeypatch, error):
    fake_request(monkeypatch, error=error)
    assert configs._cached_download("github-runners.yaml") == INSTALLED


@pytest.mark.parametrize("status", [403, 404, 500, 503])
def test_http_error_uses_installed_copy(monkeypatch, status):
    fake_request(monkeypatch, status=status, content=b"error page")
    assert configs._cached_download("github-runners.yaml") == INSTALLED
