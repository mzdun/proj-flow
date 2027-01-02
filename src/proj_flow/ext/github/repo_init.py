# Copyright (c) 2027 Marcin Zdun
# This code is licensed under MIT license (see LICENSE for details)

"""
The **proj_flow.ext.github.repo_init** implements the ``github repo-init``
command, which creates and configures a GitHub repository for current project.
"""

import json
import re
import subprocess
import tempfile
import typing
from pathlib import Path
from urllib.parse import urlparse

import yaml

from proj_flow.api import arg, env
from proj_flow.base import cmd
from proj_flow.ext.github.workflows import (
    RELEASE_KEY,
    find_releases,
    find_required_checks,
)

REMOTE = "origin"
RULESET_NAME = "main branch"

#: Settings of the new repository.
REPO_SETTINGS = {
    "allow_merge_commit": False,
    "allow_squash_merge": False,
    "allow_rebase_merge": True,
    "allow_update_branch": True,
    "allow_auto_merge": True,
    "delete_branch_on_merge": True,
}

_REPO_ADMIN_ROLE = 5
_GITHUB_ACTIONS_APP = 15368


class _ApiError(Exception):
    """GitHub has refused a request."""


def _error_text(stdout: str, stderr: str):
    """Join the message printed by ``gh`` with the details from the response."""
    lines = [stderr.strip()]
    try:
        errors = json.loads(stdout).get("errors", [])
    except (json.JSONDecodeError, AttributeError):
        errors = []
    for error in errors:
        lines.append(
            str(error.get("message", error)) if isinstance(error, dict) else str(error)
        )
    return "\n".join(line for line in lines if line) or "gh api ended in failure"


def _api(
    rt: env.Runtime, path: str, method: str = "GET", payload: typing.Any = None
) -> dict:
    """Call GitHub REST API; with ``--dry-run``, calls with a payload are only printed."""
    call = ["gh", "api", "-H", "Accept: application/vnd.github+json"]
    call += ["--method", method, path]

    if payload is None:
        proc = rt.capture(*call)
    elif rt.dry_run:
        rt.print(*call, "--input", "<payload>")
        rt.message(json.dumps(payload, indent=2), level=env.Msg.STATUS)
        return {}
    else:
        with tempfile.TemporaryDirectory() as tmp:
            filename = Path(tmp) / "payload.json"
            filename.write_text(json.dumps(payload), encoding="UTF-8")
            proc = rt.capture(*call, "--input", str(filename))

    if proc.returncode != 0:
        raise _ApiError(_error_text(proc.stdout, proc.stderr))
    return json.loads(proc.stdout)


def _git(rt: env.Runtime, *args: str):
    """Get the output of a git query, or ``None``, if it has failed."""
    proc = rt.capture("git", *args)
    return proc.stdout.strip() if proc.returncode == 0 else None


def _confirm(rt: env.Runtime, question: str, yes: bool):
    """Ask a yes/no question, unless already answered with ``--yes``."""
    if yes or rt.dry_run:
        return True
    try:
        answer = input(f"{question} [y/N] ")
    except EOFError:
        print()
        return False
    return answer.strip().lower() in ["y", "yes"]


def _set_secret(rt: env.Runtime, repo: str, name: str, value: bytes):
    """Store a value as a GitHub Actions secret of the repository."""
    # the value goes through stdin, as command lines are visible to others
    call = ["gh", "secret", "set", name, "--repo", repo]
    rt.print(*call)
    if rt.dry_run:
        return
    proc = subprocess.run(call, input=value, capture_output=True)
    if proc.returncode != 0:
        raise _ApiError(proc.stderr.decode("UTF-8", errors="replace").strip())


def _add_release_key(rt: env.Runtime, host: str, repo: str):
    """
    Create a key pair for the release workflow: the public key becomes a deploy
    key with write access, the private one is only stored as a secret.
    """
    if cmd.which("ssh-keygen") is None:
        raise _ApiError("ssh-keygen was not found")

    with tempfile.TemporaryDirectory() as tmp:
        private = Path(tmp) / "release_key"
        public = Path(tmp) / "release_key.pub"
        comment = "release workflow"
        rt.cmd(
            *["ssh-keygen", "-q", "-t", "ed25519"],
            *["-N", "", "-C", comment, "-f", str(private)],
        )
        key = "<public key>" if rt.dry_run else public.read_text("UTF-8").strip()
        # With a secret, but without the deploy key, the checkout would fail; the
        # other way around, the workflow falls back to GITHUB_TOKEN.
        _api(
            rt,
            f"repos/{repo}/keys",
            "POST",
            {
                "title": f"Release workflow ({RELEASE_KEY})",
                "key": key,
                "read_only": False,
            },
        )
        value = b"" if rt.dry_run else private.read_bytes()
        _set_secret(rt, f"{host}/{repo}", RELEASE_KEY, value)


def build_ruleset(
    checks: typing.List[str], github_com: bool = True, deploy_keys: bool = False
) -> dict:
    """
    Build the definition of the ruleset protecting the default branch.

    :param checks: names of the required status checks
    :param github_com: the repository is on github.com, where the id of the
        GitHub Actions app is known, so only that app can report the checks
    :param deploy_keys: let the deploy keys with write access bypass the rules
    :returns: payload for the GitHub REST API
    """
    bypass: typing.List[dict] = [
        {
            "actor_id": _REPO_ADMIN_ROLE,
            "actor_type": "RepositoryRole",
            "bypass_mode": "always",
        }
    ]
    if deploy_keys:
        bypass.append(
            {"actor_id": None, "actor_type": "DeployKey", "bypass_mode": "always"}
        )

    app = {"integration_id": _GITHUB_ACTIONS_APP} if github_com else {}
    return {
        "name": RULESET_NAME,
        "target": "branch",
        "enforcement": "active",
        "bypass_actors": bypass,
        "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}},
        "rules": [
            {"type": "deletion"},
            {"type": "required_linear_history"},
            {"type": "non_fast_forward"},
            {
                "type": "pull_request",
                "parameters": {
                    "allowed_merge_methods": ["rebase"],
                    "dismiss_stale_reviews_on_push": False,
                    "require_code_owner_review": False,
                    "require_last_push_approval": False,
                    "required_approving_review_count": 0,
                    "required_review_thread_resolution": False,
                },
            },
            {
                "type": "required_status_checks",
                "parameters": {
                    "strict_required_status_checks_policy": False,
                    "do_not_enforce_on_create": True,
                    "required_status_checks": [
                        {"context": name, **app} for name in checks
                    ],
                },
            },
        ],
    }


@arg.command("github", "repo-init")
def repo_init(
    repo: typing.Annotated[
        typing.Optional[str],
        arg.Argument(
            help="Name of the new repository. Defaults to the name of the root "
            "directory of current git repository.",
            pos=True,
        ),
    ],
    yes: typing.Annotated[
        bool,
        arg.FlagArgument(
            help="Create the repository and push to it without asking.",
            names=["-y", "--yes"],
        ),
    ],
    owner: typing.Annotated[
        typing.Optional[str],
        arg.Argument(
            help="Organization to create the repository in. Defaults to the user "
            "logged in to gh.",
            meta="owner",
        ),
    ],
    private: typing.Annotated[
        bool,
        arg.FlagArgument(
            help="Create a private repository. Without it, the repository is public."
        ),
    ],
    rt: env.Runtime,
) -> int:
    """Create a GitHub repository for current project, push to it and configure it"""

    # Everything, what can go wrong locally, is checked before the repository
    # is created.
    root = _git(rt, "rev-parse", "--show-toplevel")
    object_format = _git(rt, "rev-parse", "--show-object-format")
    if not root or not object_format:
        rt.fatal("repo-init needs to be run inside a git repository.")

    branch = rt.default_branch
    if _git(rt, "rev-parse", "--verify", f"refs/heads/{branch}") is None:
        rt.fatal(f"There is no `{branch}` branch to push.")
    if REMOTE in (_git(rt, "remote") or "").split():
        rt.fatal(f"This repository already has a remote named `{REMOTE}`.")

    repo = repo or Path(root).name
    if not re.fullmatch(r"[A-Za-z0-9._-]+", repo):
        rt.fatal(f"`{repo}` is not a valid name of a GitHub repository.")

    try:
        workflows = Path(root) / ".github" / "workflows"
        checks = find_required_checks(workflows, branch)
        releases = find_releases(workflows)
    except yaml.YAMLError as err:
        rt.fatal(f"Cannot read the workflows: {err}")

    create_path = "user/repos"
    try:
        account = _api(rt, "user")
        if owner and owner.lower() != account["login"].lower():
            account = _api(rt, f"users/{owner}")
            if account["type"] != "Organization":
                rt.fatal(f"`{owner}` is neither an organization, nor current user.")
            create_path = f"orgs/{account['login']}/repos"
    except _ApiError as err:
        rt.fatal(f"Cannot find the owner of the repository: {err}")

    owner = account["login"]
    # takes the host gh is logged in to, e.g. a GitHub Enterprise one
    url = f"{account['html_url']}/{repo}"
    host = urlparse(url).hostname or "github.com"

    visibility = "private" if private else "public"
    what = f"{visibility} {object_format} repository {url}"
    if yes or rt.dry_run:
        rt.message(f"Creating {what}", level=env.Msg.STATUS)
    elif not _confirm(rt, f"Create {what}?", yes):
        rt.message("Nothing was created", level=env.Msg.STATUS)
        return 1

    try:
        created = _api(
            rt,
            create_path,
            "POST",
            {"name": repo, "private": private, "hash_algorithm": object_format},
        )
    except _ApiError as err:
        rt.fatal(f"Cannot create {url}: {err}")

    # From now on, the command cannot be simply repeated, so a failed step does
    # not stop the next ones.
    failed: typing.List[str] = []

    def problem(step: str, details: object = ""):
        failed.append(step)
        rt.message(f"Failed to {step}", str(details), level=env.Msg.ALWAYS)

    # The first push may already start a release, so the key goes before it.
    has_release_key = False
    if releases.use_key:
        try:
            _add_release_key(rt, host, f"{owner}/{repo}")
            has_release_key = True
        except env.StepFailed:
            problem("create the release key")
        except _ApiError as err:
            problem("add the release key:", err)

    ssh = _git_protocol(rt, host) == "ssh"
    remote_url = created.get(
        "ssh_url" if ssh else "clone_url",
        f"git@{host}:{owner}/{repo}.git" if ssh else f"{url}.git",
    )

    pushed = False
    try:
        rt.cmd("git", "remote", "add", REMOTE, remote_url)
        if _confirm(rt, f"Push `{branch}` to {url}?", yes):
            rt.cmd("git", "push", "--set-upstream", REMOTE, branch)
            pushed = True
    except env.StepFailed:
        problem(f"push `{branch}`")

    settings: typing.Dict[str, typing.Any] = {**REPO_SETTINGS}
    if pushed:
        settings["default_branch"] = branch
    try:
        reply = _api(rt, f"repos/{owner}/{repo}", "PATCH", settings)
        # settings not available in current plan are ignored without an error
        ignored = [
            name
            for name in settings
            if reply.get(name, settings[name]) != settings[name]
        ]
        if ignored:
            problem("change some settings:", ", ".join(ignored))
    except _ApiError as err:
        problem("configure the repository:", err)

    for warning in checks.warnings:
        rt.message("Warning:", warning, level=env.Msg.ALWAYS)

    if checks.names:
        if releases.made and not has_release_key:
            rt.message(
                f"Warning: releases pushed from a workflow to `{branch}` will be "
                f"rejected, as there is no {RELEASE_KEY}",
                level=env.Msg.ALWAYS,
            )
        rt.message("Required checks:", ", ".join(checks.names), level=env.Msg.STATUS)
        try:
            ruleset = build_ruleset(
                checks.names,
                github_com=host == "github.com",
                deploy_keys=has_release_key,
            )
            _api(rt, f"repos/{owner}/{repo}/rulesets", "POST", ruleset)
        except _ApiError as err:
            problem(f"protect `{branch}`:", err)
    else:
        rt.message(
            f"No jobs to require, leaving `{branch}` unprotected", level=env.Msg.STATUS
        )

    if failed:
        rt.message(f"{url} needs to be finished by hand", level=env.Msg.ALWAYS)
        return 1
    return 0


def _git_protocol(rt: env.Runtime, host: str):
    """Get the protocol ``gh`` is set to use for git remotes: ``ssh`` or ``https``."""
    proc = rt.capture("gh", "config", "get", "git_protocol", "--host", host)
    return proc.stdout.strip()
