# Copyright (c) 2026 Marcin Zdun
# This code is licensed under MIT license (see LICENSE for details)

"""
The **proj_flow.ext.download** provides the ``"Download"`` step, which gets
prebuilt tools from GitHub Releases.
"""

import hashlib
import os
import re
import shutil
import sys
import tarfile
import tempfile
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any, List, NamedTuple, Optional, cast

import requests

from proj_flow.api import env, step
from proj_flow.base import cmd
from proj_flow.base.uname import uname

LATEST = "latest"
DEFAULT_TARGET = "build/downloads"
GITHUB_API = "https://api.github.com"
TIMEOUT = 60

# in order of preference
ARCHIVES = [".zip", ".tar.gz", ".tgz", ".tar.xz", ".tar.bz2", ".tar"]

_REPO = re.compile(r"[\w.-]+/[\w.-]+")
_EXEC = re.compile(r"\w[\w.+-]*")
_VERSION = re.compile(r"v?(\d+\.\d+\.\d+(?:[-+.][\w.+-]+)?)")


class DownloadError(Exception):
    """A package cannot be downloaded; the message explains the reason."""


@dataclass(frozen=True)
class Package:
    """Single entry of the ``download.github`` config."""

    #: Repository, as ``<org>/<repo>``.
    repo: str

    #: Name of the executable, without the ``.exe`` extension.
    exec: str

    #: Version without the leading ``v``, or ``latest``.
    version: str = LATEST

    @staticmethod
    def parse(repo: str, spec: Any):
        """
        Read an entry of the ``download.github`` config.

        :param repo: key of the entry, ``<org>/<repo>``
        :param spec: value of the entry: ``<exec>``, ``<exec>@latest``,
            ``<exec>@X.Y.Z`` or ``<exec>@vX.Y.Z``
        :returns: the package
        :raises DownloadError: the entry is malformed
        """
        if not isinstance(repo, str) or not _REPO.fullmatch(repo):
            raise DownloadError(f"download.github: expected <org>/<repo>, got `{repo}`")

        name, at, version = str(spec or "").strip().partition("@")
        name = name.strip()
        version = version.strip() if at else LATEST

        if not _EXEC.fullmatch(name):
            raise DownloadError(
                f"download.github: {repo}: expected <exec>@<version>, got `{spec}`"
            )

        if version.lower() == LATEST:
            return Package(repo, name)

        match = _VERSION.fullmatch(version)
        if not match:
            raise DownloadError(
                f"download.github: {repo}: expected `latest` or X.Y.Z, got `{version}`"
            )
        return Package(repo, name, match.group(1))


class Host(NamedTuple):
    """Platform the packages are selected for, as returned by :func:`uname`."""

    system: str
    version: Optional[str]
    arch: str


def _numbers(version: Optional[str]):
    return tuple(int(number) for number in re.findall(r"\d+", version or ""))


def select_asset(package: Package, release: dict, host: Host) -> dict:
    """
    Choose the archive built for the host among the assets of a release.
    The archives are named like the ones from the ``StorePackages`` step:
    ``<name>-<version>-<system>[-<system version>]-<arch>``, where the name is
    either the executable or the repository. When there is no archive for the
    exact version of the system, the closest older one is used.

    :param package: package to look for
    :param release: release, as described by GitHub REST API
    :param host: platform to look for
    :returns: the asset, as described by GitHub REST API
    :raises DownloadError: there is no matching archive
    """
    names = [package.exec, package.repo.split("/")[1]]
    version = release["tag_name"].removeprefix("v")
    pattern = re.compile(
        rf"(?P<name>{'|'.join(map(re.escape, names))})-v?{re.escape(version)}"
        rf"-{re.escape(host.system)}(?:-(?P<system>\d+(?:\.\d+)*))?"
        rf"-{re.escape(host.arch)}(?P<ext>{'|'.join(map(re.escape, ARCHIVES))})"
    )
    host_version = _numbers(host.version)

    candidates = []
    for asset in release["assets"]:
        match = pattern.fullmatch(asset["name"])
        if not match:
            continue
        system = _numbers(match["system"])
        if host_version and system > host_version:
            continue
        rank = (system, -names.index(match["name"]), -ARCHIVES.index(match["ext"]))
        candidates.append((rank, asset))

    if not candidates:
        platform = "-".join(filter(None, host))
        available = ", ".join(asset["name"] for asset in release["assets"])
        raise DownloadError(
            f"{package.repo} {release['tag_name']}: no archive for {platform};"
            f" available: {available or 'none'}"
        )
    return max(candidates, key=lambda candidate: candidate[0])[1]


def get_token(rt: env.Runtime) -> Optional[str]:
    """
    Find a token for GitHub REST API: ``$GH_TOKEN``, ``$GITHUB_TOKEN`` or the one
    ``gh`` is logged in with.

    :param rt: runtime of the run
    :returns: the token, or ``None`` to send anonymous requests
    """
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token:
        return token
    if not cmd.is_tool("gh"):
        return None
    proc = rt.capture("gh", "auth", "token", "--hostname", "github.com", silent=True)
    if proc.returncode != 0:
        return None
    return proc.stdout.strip() or None


def get_release(package: Package, token: Optional[str] = None) -> dict:
    """
    Read the release of a package from GitHub: the one tagged ``v<version>``,
    or the latest one, which is neither a draft nor a prerelease.

    :param package: package to look for
    :param token: token for GitHub REST API; when missing, the request is anonymous
    :returns: release, as described by GitHub REST API
    :raises DownloadError: there is no such release
    """
    latest = package.version == LATEST
    path = LATEST if latest else f"tags/v{package.version}"
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    response = requests.get(
        f"{GITHUB_API}/repos/{package.repo}/releases/{path}",
        headers=headers,
        timeout=TIMEOUT,
    )
    if response.status_code == 404:
        wanted = "releases" if latest else f"release v{package.version}"
        raise DownloadError(f"{package.repo}: {wanted} not found")
    response.raise_for_status()
    return response.json()


def fetch(asset: dict, dst: Path) -> None:
    """
    Download a release asset and verify its SHA-256 digest, if GitHub has one.

    :param asset: asset, as described by GitHub REST API
    :param dst: path to store the file at
    :raises DownloadError: the digest does not match
    """
    digest = hashlib.sha256()
    with requests.get(
        asset["browser_download_url"], stream=True, timeout=TIMEOUT
    ) as response:
        response.raise_for_status()
        with dst.open("wb") as output:
            for chunk in response.iter_content(1024 * 1024):
                digest.update(chunk)
                output.write(chunk)

    # missing from assets uploaded before GitHub started calculating them
    expected = asset.get("digest") or ""
    if expected.startswith("sha256:") and expected != f"sha256:{digest.hexdigest()}":
        raise DownloadError(f"{asset['name']}: SHA-256 digest does not match")


def _merge_tree(src: Path, dst: Path):
    # replaces files instead of writing through them, so existing symlinks are
    # not followed and running executables are not modified
    dst.mkdir(parents=True, exist_ok=True)
    for item in src.iterdir():
        if item.is_dir() and not item.is_symlink():
            _merge_tree(item, dst / item.name)
        else:
            os.replace(item, dst / item.name)


def unpack(archive: Path, filename: str, unpacked: Path, target: Path) -> None:
    """
    Extract an archive to the target directory, so the executable ends up in
    ``<target>/bin``. If everything in the archive is inside a single
    directory, that directory is skipped.

    :param archive: path to the archive
    :param filename: name of the executable file
    :param unpacked: empty directory to extract to, before the files are moved
    :param target: directory to move the files to
    :raises DownloadError: there is no such executable in the archive
    """
    if archive.suffix == ".zip":
        shutil.unpack_archive(archive, unpacked)
    else:
        shutil.unpack_archive(archive, unpacked, filter="data")

    root = unpacked
    if not (root / "bin").is_dir():
        children = list(root.iterdir())
        if len(children) == 1 and children[0].is_dir():
            root = children[0]

    executable = root / "bin" / filename
    if not executable.is_file():
        raise DownloadError(f"{archive.name}: there is no bin/{filename} inside")
    # zip archives do not keep the permissions
    executable.chmod(executable.stat().st_mode | 0o755)

    _merge_tree(root, target)


def download(
    package: Package,
    target: Path,
    host: Host,
    rt: env.Runtime,
    token: Optional[str] = None,
) -> None:
    """
    Download the package and extract it over whatever is already in the target
    directory. The installed version is not checked. With ``--dry-run``, GitHub is
    still asked for the release, but nothing is downloaded.

    :param package: package to download
    :param target: directory to store the archive in and to extract it to
    :param host: platform to download the package for
    :param rt: runtime of the run
    :param token: token for GitHub REST API; when missing, the request is anonymous
    :raises DownloadError: the package cannot be downloaded
    """
    filename = f"{package.exec}.exe" if host.system == "windows" else package.exec
    release = get_release(package, token)
    asset = select_asset(package, release, host)

    rt.message(
        f"{package.exec} {release['tag_name']}: {asset['browser_download_url']}",
        level=env.Msg.STATUS,
    )
    if rt.dry_run:
        return

    target.mkdir(parents=True, exist_ok=True)
    # inside of target, so the files can be moved without copying
    with tempfile.TemporaryDirectory(prefix=".download-", dir=target) as tmp:
        archive = Path(tmp) / asset["name"]
        unpacked = Path(tmp) / "unpacked"
        unpacked.mkdir()
        fetch(asset, archive)
        unpack(archive, filename, unpacked, target)
        os.replace(archive, target / archive.name)


def _target_dir(cfg: dict, rt: env.Runtime) -> Path:
    return rt.root / cast(str, cfg.get("target") or DEFAULT_TARGET)


@step.register
class Download(step.Step):
    """Downloads prebuilt tools from GitHub Releases."""

    def __init__(self):
        # the step still runs once for each value of the other matrix keys, e.g. for
        # each compiler, but the packages are the same for all of them
        self._ready: set[tuple[Path, Package]] = set()

    @property
    def name(self) -> str:
        return "Download"

    @property
    def runs_before(self) -> List[str]:
        return ["Conan", "CMake", "Build"]

    @property
    def independent_of(self) -> List[str]:
        """Prebuilt tools are the same for each build type."""
        return ["build_type"]

    def is_active(self, config: env.Config, rt: env.Runtime) -> bool:
        return bool(rt.items.get("download"))

    def directories_to_remove(self, config: env.Config, rt: env.Runtime) -> List[Path]:
        """
        The target directory, unless it is the project itself or is outside of it.
        """
        cfg = rt.items.get("download") or {}
        if not isinstance(cfg, dict):
            return []  # reported by run()

        target = _target_dir(cfg, rt)
        if rt.root.resolve() not in target.resolve().parents:
            return []
        return [target]

    def run(self, config: env.Config, rt: env.Runtime) -> None:
        try:
            self._download_all(rt)
        except (
            DownloadError,
            OSError,  # includes requests.RequestException
            shutil.ReadError,
            tarfile.TarError,
            zipfile.BadZipFile,
        ) as error:
            print(f"proj-flow: error: {error}", file=sys.stderr)
            raise env.StepFailed() from None

    def _download_all(self, rt: env.Runtime):
        cfg = rt.items["download"]
        github = cfg.get("github") or {} if isinstance(cfg, dict) else None
        if not isinstance(github, dict):
            raise DownloadError("download.github: expected a mapping")

        target = _target_dir(cfg, rt)
        # report malformed entries before anything is downloaded
        packages = [Package.parse(repo, spec) for repo, spec in github.items()]
        host = Host(*uname())

        missing = [pkg for pkg in packages if (target, pkg) not in self._ready]
        if not missing:
            return

        token = get_token(rt)
        for package in missing:
            download(package, target, host, rt, token)
            self._ready.add((target, package))
