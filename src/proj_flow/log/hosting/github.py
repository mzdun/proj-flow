# Copyright (c) 2024 Marcin Zdun
# This code is licensed under MIT license (see LICENSE for details)

"""
The **proj_flow.log.hosting.github** implements the GitHub hosting: commit
and reference links for changelogs and, through ``gh`` CLI, management of
GitHub Releases.
"""

import json
from pprint import pformat
from typing import Any, List, NamedTuple, Optional, Tuple, cast

from proj_flow.api import env
from proj_flow.base import cmd
from proj_flow.log import commit, msg


class _GitHub(NamedTuple):
    remote: str
    owner: str
    repo: str


_NO_GITHUB = _GitHub("", "", "")


class ReleaseInfo(commit.ReleaseInfo):
    """
    Release on GitHub, identified by its GitHub id.

    :param url: web page of the release
    :param is_draft: release is still a draft
    :param id: GitHub id of the release
    :param ref: name of the release
    :param tag: tag the release is attached to
    """

    id: int

    def __init__(
        self,
        url: Optional[str],
        is_draft: Optional[bool],
        id: int,
        ref: Optional[str] = None,
        tag: Optional[str] = None,
    ):
        super().__init__(url, is_draft, ref, tag)
        self.id = id


class GitHub(commit.Hosting):
    """
    Hosting on GitHub: generates links to GitHub and manages its releases
    through ``gh`` CLI.

    :param info: remote, owner and repository found among git remotes
    :param rt: runtime to run ``gh`` with
    """

    _info: _GitHub
    rt: env.Runtime

    def __init__(self, info: _GitHub, rt: env.Runtime):
        super().__init__(f"https://github.com/{info.owner}/{info.repo}")
        self._info = info
        self.rt = rt

    @property
    def is_active(self):
        return not not self._info.remote

    @property
    def remote(self):
        """Name of the git remote pointing to GitHub."""
        return self._info.remote

    @property
    def owner(self):
        """Owner of the GitHub repository."""
        return self._info.owner

    @property
    def repo(self):
        """Name of the GitHub repository."""
        return self._info.repo

    @property
    def root(self):
        """Path of the repository in GitHub REST API."""
        return f"/repos/{self.owner}/{self.repo}"

    def single_commit_link(self, link: commit.Link) -> Optional[str]:
        return f"{self.host_link}/commit/{link.hash}"

    def commit_listing_link(self, setup: commit.LogSetup) -> Optional[str]:
        curr_tag = setup.curr_tag or "HEAD"
        if not setup.prev_tag:
            return f"{self.host_link}/commits/{curr_tag}"

        return f"{self.host_link}/compare/{setup.prev_tag}...{curr_tag}"

    def reference_link(self, ref: str) -> Optional[str]:
        if ref[:1] == "#" and ref[1:].isdigit():
            return f"{self.host_link}/issues/{ref[1:]}"

        return None

    def gh(
        self,
        res: str,
        *args: str,
        method: Optional[str] = None,
        capture_output: bool = True,
        ro_call: bool = False,
        **kwargs,
    ):
        """
        Call GitHub REST API for this repository through ``gh api``. With
        ``--dry-run``, calls, which are not read-only, are only printed.

        :param res: resource path, relative to :attr:`root`
        :param args: additional arguments to ``gh api``
        :param method: HTTP method; when missing, ``gh api`` chooses one
        :param capture_output: capture the output of the call, instead of
            passing it through
        :param ro_call: the call only reads data, so it runs even with
            ``--dry-run``
        :param kwargs: ``accept`` overrides the ``Accept`` header; other
            keywords are ignored
        :returns: finished process, or ``None``, if the call was skipped
        """
        url = f"{self.root}{res}"
        accept = kwargs.get("accept", "application/vnd.github+json")
        call = [
            "gh",
            "api",
            "-H",
            f"Accept: {accept}",
            "-H",
            "X-GitHub-Api-Version: 2022-11-28",
        ]
        if method:
            call.extend(["--method", method.upper()])

        if capture_output:
            if not ro_call and self.rt.dry_run:
                self.rt.print(*call, url, *args)
                return None
            return self.rt.capture(*call, url, *args)

        return self._run(*call, url, *args)

    def _run(self, *args: str):
        self.rt.cmd(*args)
        return None

    def json_from(
        self,
        res: str,
        *args: str,
        method: Optional[str] = None,
        default: Any = {},
        ro_call: bool = False,
    ):
        """
        Call GitHub REST API with :meth:`gh` and parse the JSON response.

        :param res: resource path, relative to :attr:`root`
        :param args: additional arguments to ``gh api``
        :param method: HTTP method; when missing, ``gh api`` chooses one
        :param default: value returned, if the call was skipped
        :param ro_call: the call only reads data, so it runs even with
            ``--dry-run``
        :returns: parsed response, or ``default``
        """
        proc = self.gh(res, *args, method=method, ro_call=ro_call)
        if proc is None:
            return default

        if proc.returncode != 0:
            self.rt.message(proc.stderr.strip(), level=env.Msg.ALWAYS)
            self.rt.fatal(f"gh api {res} ended in failure")

        if self.rt.verbose:
            self.rt.message(f"[DEBUG] returncode={proc.returncode}")
            self.rt.message("[DEBUG] stderr=")
            try:
                self.rt.message(pformat(json.loads(proc.stderr)))
            except json.decoder.JSONDecodeError:
                self.rt.message(proc.stderr)
            self.rt.message("[DEBUG] stdout=")
            try:
                self.rt.message(pformat(json.loads(proc.stdout)))
            except json.decoder.JSONDecodeError:
                self.rt.message(proc.stdout)

        return json.loads(proc.stdout)

    def _release_from_json(self, data: dict, draft: bool = False):
        html_url = cast(Optional[str], data.get("html_url"))
        draft = cast(bool, data.get("draft", draft))
        id = cast(int, data.get("id", 0))
        name = cast(str, data.get("name"))
        tag_name = cast(str, data.get("tag_name"))

        return ReleaseInfo(url=html_url, is_draft=draft, id=id, ref=name, tag=tag_name)

    def add_release(
        self,
        log: commit.ChangeLog,
        setup: commit.LogSetup,
        git: commit.Git,
        draft: bool,
        force_push: bool = False,
    ) -> commit.ReleaseInfo:
        if setup.curr_tag is None:
            git.rt.fatal(f"New tag is needed.")

        git.push_with_refs(
            self.remote,
            git.current_branch() or self.rt.default_branch,
            force=force_push,
        )

        body = msg.ReleaseMessage(setup).format_changelog(log)

        rel = {
            "tag_name": setup.curr_tag,
            "name": setup.curr_tag,
            "body": body,
            "draft": draft,
            "prerelease": len(setup.curr_tag.split("-", 1)) > 1,
        }

        flags: List[str] = []
        for name, value in rel.items():
            is_str = isinstance(value, str)
            if not is_str:
                value = json.dumps(value)
            flags.append("-f" if is_str else "-F")
            flags.append(f"{name}={value}")

        data = self.json_from("/releases", *flags, method="POST", default={})
        return self._release_from_json(data, draft)

    def locate_release(self, release_name: str) -> Optional[commit.ReleaseInfo]:
        releases = self.json_from("/releases", default=[], ro_call=True)
        for release in releases:
            if release.get("name") == release_name:
                return self._release_from_json(release)

        return None

    def upload_to_release(
        self,
        release: commit.ReleaseInfo,
        directory: str,
        names: list[str],
    ) -> None:
        with cmd.cd(directory):
            self._run(
                "gh",
                "release",
                "upload",
                release.tag or release.ref or "",
                *names,
                "--clobber",
            )

    def publish(self, release: commit.ReleaseInfo) -> commit.ReleaseInfo:
        if not isinstance(release, ReleaseInfo):
            return commit.ReleaseInfo(is_draft=False)

        release_id = release.id
        data = self.json_from(
            f"/releases/{release_id}",
            "-f",
            "draft=false",
            "-F",
            "make_latest=legacy",
            method="PATCH",
        )
        return self._release_from_json(data)

    def delete_release(self, release: commit.ReleaseInfo) -> bool:
        """
        Remove given release (draft or not) from GitHub. Does not touch the
        underlying tag. Releases not created by this hosting are ignored.

        :param release: release to remove
        :returns: ``True``, if the release was removed (or would be, with
            ``--dry-run``)
        """
        if not isinstance(release, ReleaseInfo):
            return False

        proc = self.gh(f"/releases/{release.id}", method="DELETE")
        if proc is None:
            return True  # dry run
        if proc.returncode != 0:
            self.rt.message(proc.stderr.strip(), level=env.Msg.ALWAYS)
            return False
        return True

    @staticmethod
    def from_repo(git: commit.Git, remote: Optional[str] = None):
        """
        Find the GitHub repository among the git remotes. The repository
        reported by ``gh repo view`` is preferred, then any remote pointing to
        GitHub.

        :param git: git wrapper to read the remotes with
        :param remote: name of the remote to prefer, if there are many
        :returns: the hosting, or ``None``, if no remote points to GitHub
        """
        info = _find_github(git, remote)
        if info == _NO_GITHUB:
            return None
        return GitHub(info, git.rt)


SSH_PREFIX = "git@github.com:"
HTTPS_PREFIX = "https://github.com/"
GIT_SUFFIX = ".git"
_NO_REPO = "", ""


def _repo_from_gh_cli(git: commit.Git) -> Tuple[str, str]:
    gh = cmd.which("gh")
    if gh is None:
        return _NO_REPO
    proc = git.rt.capture("gh", "repo", "view", "--json", "name,owner", silent=True)
    if proc.returncode != 0:
        return _NO_REPO
    data = json.loads(proc.stdout)
    repo: Optional[str] = data.get("name")
    org: Optional[str] = data.get("owner", {}).get("login")
    if org and repo:
        return org, repo
    return _NO_REPO


def _repo_from_url(url: str):
    for prefix in [SSH_PREFIX, HTTPS_PREFIX]:
        if not url.startswith(prefix):
            continue

        project_path = url[len(prefix) :]
        if project_path.endswith(GIT_SUFFIX):
            project_path = project_path[: -len(GIT_SUFFIX)]

        chunks = project_path.split("/", 1)
        if len(chunks) == 2:
            org, repo = chunks
            return org, repo

    return _NO_REPO


def _github_from_gh(
    gh_repo: Tuple[str, str], remotes: List[commit.Remote], remote_hint: Optional[str]
):
    if gh_repo == _NO_REPO:
        return _NO_GITHUB

    kept_answer = _NO_GITHUB
    for name, _, url in remotes:
        url_repo = _repo_from_url(url)
        if url_repo != gh_repo:
            continue

        candidate = _GitHub(remote=name, owner=url_repo[0], repo=url_repo[1])
        if remote_hint and remote_hint != name:
            kept_answer = candidate
            continue
        return candidate

    return kept_answer


def _github_from_remotes(remotes: List[commit.Remote], remote_hint: Optional[str]):
    kept_answer = _NO_GITHUB
    for name, _, url in remotes:
        url_repo = _repo_from_url(url)
        if url_repo == _NO_REPO:
            continue

        candidate = _GitHub(remote=name, owner=url_repo[0], repo=url_repo[1])
        if remote_hint and remote_hint != name:
            kept_answer = candidate
            continue
        return candidate

    return kept_answer


def _find_github(git: commit.Git, remote_hint: Optional[str]) -> _GitHub:
    gh_repo = _repo_from_gh_cli(git)
    remotes = list(git.remotes(silent=True))

    candidate = _github_from_gh(gh_repo, remotes, remote_hint)

    if candidate != _NO_GITHUB:
        return candidate

    return _github_from_remotes(remotes, remote_hint)
