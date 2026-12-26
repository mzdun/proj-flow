"""Tests of the Download step; GitHub is replaced with canned releases."""

import hashlib
import io
import tarfile
import zipfile

import pytest

from proj_flow.api.env import Config, StepFailed
from proj_flow.ext import download as dl

LINUX = dl.Host("ubuntu", "24.04", "x86_64")
WINDOWS = dl.Host("windows", None, "x86_64")
REPO = "mzdun/cov"


def make_release(version, *names):
    return {
        "tag_name": f"v{version}",
        "assets": [
            {"name": name, "browser_download_url": f"https://host.test/{name}"}
            for name in names
        ],
    }


def make_tar(files):
    output = io.BytesIO()
    with tarfile.open(fileobj=output, mode="w:gz") as tar:
        for name, data in files.items():
            info = tarfile.TarInfo(name)
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))
    return output.getvalue()


def make_zip(files):
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w") as archive:
        for name, data in files.items():
            archive.writestr(name, data)
    return output.getvalue()


class Response:
    def __init__(self, status_code=200, data=None, content=b""):
        self.status_code = status_code
        self.data = data
        self.content = content

    def __enter__(self):
        return self

    def __exit__(self, *_):
        pass

    def json(self):
        return self.data

    def raise_for_status(self):
        if self.status_code >= 400:
            raise dl.requests.HTTPError(f"status {self.status_code}")

    def iter_content(self, _):
        yield self.content


@pytest.fixture
def web(monkeypatch):
    """Maps URLs to responses; also lists the URLs, which were requested."""

    class Web(dict):
        calls: list = []
        headers: list = []

        def release(self, path, data, repo=REPO):
            url = f"{dl.GITHUB_API}/repos/{repo}/releases/{path}"
            self[url] = Response(data=data)

    pages = Web()
    pages.calls = []
    pages.headers = []

    def get(url, headers=None, **_):
        pages.calls.append(url)
        pages.headers.append(headers or {})
        return pages.get(url, Response(404))

    monkeypatch.setattr(dl.requests, "get", get)
    monkeypatch.setattr(dl, "uname", lambda: tuple(LINUX))
    monkeypatch.delenv("GH_TOKEN", raising=False)
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)
    monkeypatch.setattr(dl.cmd, "is_tool", lambda _: False)
    return pages


def install(rt):
    path = rt.root / "tools" / "bin" / "cov"
    path.parent.mkdir(parents=True)
    path.write_bytes(b"old")
    return path


def run(rt, spec, step=None):
    rt._cfg = {"download": {"target": "tools", "github": {REPO: spec}}}
    (step or dl.Download()).run(Config({}, []), rt)


@pytest.mark.parametrize(
    "spec,version",
    [
        ("cov", "latest"),
        ("cov@latest", "latest"),
        ("cov@Latest", "latest"),
        ("cov@1.2.3", "1.2.3"),
        ("cov@v1.2.3", "1.2.3"),
        (" cov @ v1.2.3 ", "1.2.3"),
        ("cov@1.2.3-rc.1", "1.2.3-rc.1"),
    ],
)
def test_parse(spec, version):
    assert dl.Package.parse(REPO, spec) == dl.Package(REPO, "cov", version)


@pytest.mark.parametrize(
    "repo,spec",
    [
        ("cov", "cov"),
        ("a/b/c", "cov"),
        (REPO, None),
        (REPO, "@1.2.3"),
        (REPO, "../cov"),
        (REPO, "cov@"),
        (REPO, "cov@1.2"),
        (REPO, "cov@newest"),
    ],
)
def test_parse_malformed(repo, spec):
    with pytest.raises(dl.DownloadError):
        dl.Package.parse(repo, spec)


NAMES = [
    "cov-1.2.3-ubuntu-22.04-x86_64.deb",
    "cov-1.2.3-ubuntu-22.04-x86_64.tar.gz",
    "cov-1.2.3-ubuntu-24.04-x86_64.tar.gz",
    "cov-1.2.3-ubuntu-24.04-x86_64-dbg.tar.gz",
    "cov-1.2.3-ubuntu-26.04-x86_64.tar.gz",
    "cov-1.2.3-windows-x86_64.msi",
    "cov-1.2.3-windows-x86_64.zip",
    "sha256sum.txt",
]


@pytest.mark.parametrize(
    "host,expected",
    [
        (LINUX, "cov-1.2.3-ubuntu-24.04-x86_64.tar.gz"),
        (LINUX._replace(version="25.10"), "cov-1.2.3-ubuntu-24.04-x86_64.tar.gz"),
        (WINDOWS, "cov-1.2.3-windows-x86_64.zip"),
    ],
)
def test_select_asset(host, expected):
    release = make_release("1.2.3", *NAMES)
    assert dl.select_asset(dl.Package(REPO, "cov"), release, host)["name"] == expected


@pytest.mark.parametrize(
    "host",
    [
        LINUX._replace(version="20.04"),
        LINUX._replace(system="debian"),
        LINUX._replace(arch="aarch64"),
    ],
)
def test_select_asset_missing(host):
    with pytest.raises(dl.DownloadError, match="no archive for"):
        dl.select_asset(dl.Package(REPO, "cov"), make_release("1.2.3", *NAMES), host)


def test_select_asset_named_after_repo():
    name = "cov-1.2.3-windows-x86_64.zip"
    package = dl.Package(REPO, "other")
    assert dl.select_asset(package, make_release("1.2.3", name), WINDOWS)


@pytest.mark.parametrize("wrapper", ["", "cov-1.2.3-ubuntu-24.04-x86_64/"])
@pytest.mark.parametrize(
    "spec,path", [("cov@1.2.3", "tags/v1.2.3"), ("cov@latest", "latest")]
)
def test_always_replaces(fake_rt, web, wrapper, spec, path):
    exe = install(fake_rt)
    name = "cov-1.2.3-ubuntu-24.04-x86_64.tar.gz"
    content = make_tar({f"{wrapper}bin/cov": b"new", f"{wrapper}share/x": b"x"})
    release = make_release("1.2.3", *NAMES)
    for asset in release["assets"]:
        asset["digest"] = f"sha256:{hashlib.sha256(content).hexdigest()}"
    web.release(path, release)
    web[f"https://host.test/{name}"] = Response(content=content)

    run(fake_rt, spec)

    target = fake_rt.root / "tools"
    assert exe.read_bytes() == b"new"
    assert fake_rt.captured == []
    assert (target / "share" / "x").read_bytes() == b"x"
    assert (target / name).read_bytes() == content
    assert {item.name for item in target.iterdir()} == {"bin", "share", name}


def test_windows_zip(fake_rt, web, monkeypatch):
    monkeypatch.setattr(dl, "uname", lambda: tuple(WINDOWS))
    web.release("latest", make_release("1.2.3", *NAMES))
    web["https://host.test/cov-1.2.3-windows-x86_64.zip"] = Response(
        content=make_zip({"bin/cov.exe": b"new"})
    )
    run(fake_rt, "cov")
    assert (fake_rt.root / "tools/bin/cov.exe").read_bytes() == b"new"


@pytest.mark.parametrize(
    "content,digest",
    [
        (make_tar({"bin/cov": b"new"}), "sha256:bad"),
        (make_tar({"bin/other": b"new"}), None),
        (make_tar({"../../evil": b"new"}), None),
        (b"not an archive", None),
    ],
)
def test_bad_archive_keeps_target(fake_rt, web, content, digest):
    exe = install(fake_rt)
    name = "cov-1.2.3-ubuntu-24.04-x86_64.tar.gz"
    release = make_release("1.2.3", name)
    release["assets"][0]["digest"] = digest
    web.release("latest", release)
    web[f"https://host.test/{name}"] = Response(content=content)

    with pytest.raises(StepFailed):
        run(fake_rt, "cov")
    assert exe.read_bytes() == b"old"
    assert [item.name for item in (fake_rt.root / "tools").iterdir()] == ["bin"]


def test_missing_release(fake_rt, web, capsys):
    with pytest.raises(StepFailed):
        run(fake_rt, "cov@1.2.3")
    assert "release v1.2.3 not found" in capsys.readouterr().err


def test_dry_run(fake_rt, web):
    fake_rt.dry_run = True
    web.release("latest", make_release("1.2.3", *NAMES))
    run(fake_rt, "cov")
    assert len(web.calls) == 1
    assert not (fake_rt.root / "tools").exists()


def test_downloaded_once_per_run(fake_rt, web):
    name = "cov-1.2.3-ubuntu-24.04-x86_64.tar.gz"
    web.release("latest", make_release("1.2.3", name))
    web[f"https://host.test/{name}"] = Response(content=make_tar({"bin/cov": b""}))
    step = dl.Download()
    run(fake_rt, "cov", step)
    run(fake_rt, "cov", step)
    assert len(web.calls) == 2  # release and archive
    run(fake_rt, "cov")
    assert len(web.calls) == 4


def test_token_is_sent_only_to_api(fake_rt, web, monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "secret")
    name = "cov-1.2.3-ubuntu-24.04-x86_64.tar.gz"
    web.release("latest", make_release("1.2.3", name))
    web[f"https://host.test/{name}"] = Response(content=make_tar({"bin/cov": b""}))
    run(fake_rt, "cov")
    assert [h.get("Authorization") for h in web.headers] == ["Bearer secret", None]


GH_AUTH_TOKEN = ("gh", "auth", "token", "--hostname", "github.com")


@pytest.mark.parametrize(
    "returncode,stdout,expected",
    [(0, "from-gh\n", "from-gh"), (0, "\n", None), (1, "", None)],
)
def test_token_from_gh(fake_rt, web, monkeypatch, returncode, stdout, expected):
    monkeypatch.setattr(dl.cmd, "is_tool", lambda name: name == "gh")
    fake_rt.respond(*GH_AUTH_TOKEN, stdout=stdout, returncode=returncode)
    fake_rt.dry_run = True
    web.release("latest", make_release("1.2.3", *NAMES))
    run(fake_rt, "cov")
    assert fake_rt.captured == [GH_AUTH_TOKEN]
    authorization = f"Bearer {expected}" if expected else None
    assert [h.get("Authorization") for h in web.headers] == [authorization]


@pytest.mark.parametrize(
    "variables,expected",
    [
        ({"GH_TOKEN": "gh", "GITHUB_TOKEN": "github"}, "gh"),
        ({"GITHUB_TOKEN": "github"}, "github"),
    ],
)
def test_token_from_env_before_gh(fake_rt, web, monkeypatch, variables, expected):
    monkeypatch.setattr(dl.cmd, "is_tool", lambda name: name == "gh")
    for name, value in variables.items():
        monkeypatch.setenv(name, value)
    assert dl.get_token(fake_rt) == expected
    assert fake_rt.captured == []


@pytest.mark.parametrize(
    "cfg,expected",
    [
        ({}, "build/downloads"),
        ({"target": None}, "build/downloads"),
        ({"target": "tools"}, "tools"),
        ({"target": "a/../tools"}, "a/../tools"),
        ({"target": "."}, None),
        ({"target": "tools/.."}, None),
        ({"target": ".."}, None),
        ({"target": "../other"}, None),
        ("malformed", None),
    ],
)
def test_directories_to_remove(fake_rt, cfg, expected):
    fake_rt._cfg = {"download": cfg}
    dirs = dl.Download().directories_to_remove(Config({}, []), fake_rt)
    assert dirs == ([fake_rt.root / expected] if expected else [])


def test_absolute_target_outside_is_not_removed(fake_rt, tmp_path):
    outside = tmp_path / "outside"
    fake_rt.root = tmp_path / "project"
    fake_rt._cfg = {"download": {"target": str(outside)}}
    assert dl.Download().directories_to_remove(Config({}, []), fake_rt) == []


def test_active_only_with_config(fake_rt):
    step = dl.Download()
    assert not step.is_active(Config({}, []), fake_rt)
    fake_rt._cfg = {"download": {"github": {REPO: "cov"}}}
    assert step.is_active(Config({}, []), fake_rt)
