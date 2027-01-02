"""Tests for ``proj-flow github repo-init``."""

import json
import subprocess
from pathlib import Path

import chevron
import pytest
from fakes import FakeRuntime

from proj_flow.ext.github import repo_init
from proj_flow.api import ctx
from proj_flow.ext.github.workflows import find_releases, find_required_checks

GATE = """
on: {trigger}
jobs:
  M:
    runs-on: ubuntu-latest
  build:
    needs: M
    strategy:
      matrix: ${{{{ fromJson(needs.M.outputs.matrix) }}}}
    name: ${{{{ matrix.build_name }}}}
  checks:
    name: {name}
    if: always()
    needs: {needs}
"""

LINTER = """
on:
  pull_request:
jobs:
  reusable:
    uses: owner/repo/.github/workflows/other.yml@v1
  lint:
    name: Linter
    steps:
      - run: echo
      - uses: {uses}
"""


def gate(name="All builds passed", needs="[M, build]", trigger="[push, pull_request]"):
    return GATE.format(name=name, needs=needs, trigger=trigger)


def write(root: Path, **files: str):
    for name, text in files.items():
        (root / f"{name}.yml").write_text(text, encoding="UTF-8")


@pytest.mark.parametrize("name", ["All builds passed", "All tests passed"])
@pytest.mark.parametrize("needs", ["build", "[M, build]"])
def test_gate_is_found(tmp_path, name, needs):
    write(tmp_path, build=gate(name, needs))
    assert find_required_checks(tmp_path, "main") == ([name], [])


@pytest.mark.parametrize(
    "kwargs, warns",
    [
        ({"needs": "M"}, True),
        ({"name": "Merge artifacts"}, False),
        ({"name": "All ${{ github.ref }} passed"}, True),
        ({"trigger": "push"}, True),
        ({"trigger": "{pull_request: {paths: [src/**]}}"}, True),
        ({"trigger": "{pull_request: {types: [closed]}}"}, True),
        ({"trigger": "{pull_request: {branches: [other]}}"}, True),
    ],
)
def test_gate_is_rejected(tmp_path, kwargs, warns):
    write(tmp_path, build=gate(**kwargs))
    names, warnings = find_required_checks(tmp_path, "main")
    assert names == []
    assert bool(warnings) == warns


def test_gate_is_only_taken_from_build(tmp_path):
    write(tmp_path, other=gate())
    assert find_required_checks(tmp_path, "main") == ([], [])


def test_gate_without_condition_warns(tmp_path):
    write(tmp_path, build=gate().replace("    if: always()\n", ""))
    names, warnings = find_required_checks(tmp_path, "main")
    assert names == ["All builds passed"]
    assert len(warnings) == 1


@pytest.mark.parametrize(
    "uses, names",
    [
        ("github/super-linter/slim@v5", ["Linter"]),
        ("super-linter/super-linter@v8.5.0", ["Linter"]),
        ("other/super-linter@v1", []),
    ],
)
def test_linter(tmp_path, uses, names):
    write(tmp_path, lint=LINTER.format(uses=uses))
    assert find_required_checks(tmp_path, "main") == (names, [])


def test_no_workflows(tmp_path):
    assert find_required_checks(tmp_path / "missing", "main") == ([], [])


@pytest.mark.parametrize(
    "variant, releases", [("basic", (False, False)), ("auto-release", (True, True))]
)
def test_template_workflows(tmp_path, variant, releases):
    source = (
        Path(ctx.package_root)
        / "template/layers/github_actions/.github/workflows"
        / f"build.yml.{variant}.mustache"
    )
    write(tmp_path, build=chevron.render(source.read_text(encoding="UTF-8"), {}))
    assert find_required_checks(tmp_path, "main") == (["All builds passed"], [])
    assert find_releases(tmp_path) == releases


class GhRuntime(FakeRuntime):
    """Keeps the payloads, which are removed after each call."""

    def __init__(self, root: Path, object_format="sha1", **kwargs):
        super().__init__(root, **kwargs)
        self.payloads: dict[tuple[str, str], dict] = {}
        self.api_errors: dict[str, str] = {}
        self.respond("git", "rev-parse", "--show-toplevel", stdout=f"{root}\n")
        self.respond(
            "git", "rev-parse", "--show-object-format", stdout=f"{object_format}\n"
        )
        self.respond("gh", "config", stdout="ssh\n")
        self.user = {"login": "me", "html_url": "https://github.com/me"}
        self.accounts: dict[str, dict] = {}

    def cmd(self, *args: str):
        super().cmd(*args)
        if args[0] == "ssh-keygen" and not self.dry_run:
            path = Path(args[args.index("-f") + 1])
            path.write_bytes(b"PRIVATE\n")
            path.with_suffix(".pub").write_text("ssh-ed25519 PUBLIC\n")
            self.key_path = path

    def capture(self, *args: str, silent=False):
        result = super().capture(*args, silent=silent)
        if args[:2] != ("gh", "api"):
            return result

        method, path = args[args.index("--method") + 1 :][:2]
        result.stdout = json.dumps(
            self.user if path == "user" else self.accounts.get(path, {})
        )
        if "--input" in args:
            text = Path(args[-1]).read_text(encoding="UTF-8")
            self.payloads[(method, path)] = json.loads(text)
        if path in self.api_errors:
            result.returncode = 1
            result.stderr = self.api_errors[path]
        return result


@pytest.fixture
def project(tmp_path):
    root = tmp_path / "project"
    workflows = root / ".github" / "workflows"
    workflows.mkdir(parents=True)
    write(workflows, build=gate())
    return root


CREATE = ("POST", "user/repos")
CONFIGURE = ("PATCH", "repos/me/project")
PROTECT = ("POST", "repos/me/project/rulesets")
ADD_REMOTE = ("git", "remote", "add", "origin", "git@github.com:me/project.git")
PUSH = ("git", "push", "--set-upstream", "origin", "main")


def run(rt, repo=None, yes=True, owner=None, private=False):
    return repo_init.repo_init(repo=repo, yes=yes, owner=owner, private=private, rt=rt)


@pytest.mark.parametrize("object_format", ["sha1", "sha256"])
@pytest.mark.parametrize("private", [False, True])
def test_everything_is_set_up(project, object_format, private):
    rt = GhRuntime(project, object_format)
    assert run(rt, private=private) == 0

    assert list(rt.payloads) == [CREATE, CONFIGURE, PROTECT]
    assert rt.payloads[CREATE] == {
        "name": "project",
        "private": private,
        "hash_algorithm": object_format,
    }
    assert rt.payloads[CONFIGURE] == {
        "allow_merge_commit": False,
        "allow_squash_merge": False,
        "allow_rebase_merge": True,
        "allow_update_branch": True,
        "allow_auto_merge": True,
        "delete_branch_on_merge": True,
        "default_branch": "main",
    }
    rules = {rule["type"]: rule for rule in rt.payloads[PROTECT]["rules"]}
    assert set(rules) == {
        "deletion",
        "required_linear_history",
        "non_fast_forward",
        "pull_request",
        "required_status_checks",
    }
    checks = rules["required_status_checks"]["parameters"]
    assert checks["strict_required_status_checks_policy"] is False
    assert checks["required_status_checks"] == [
        {"context": "All builds passed", "integration_id": 15368}
    ]
    assert rt.calls == [ADD_REMOTE, PUSH]


def test_enterprise_host(project):
    rt = GhRuntime(project)
    rt.user["html_url"] = "https://git.example.com/me"
    assert run(rt, repo="other") == 0
    assert "Creating public sha1 repository https://git.example.com/me/other" in (
        rt.messages
    )
    assert rt.calls[0][-1] == "git@git.example.com:me/other.git"
    rules = rt.payloads[("POST", "repos/me/other/rulesets")]["rules"]
    assert rules[-1]["parameters"]["required_status_checks"] == [
        {"context": "All builds passed"}
    ]


RELEASE = """
on: push
jobs:
  release:
    steps:
      - uses: actions/checkout@v7
        with:
          ssh-key: {key}
      - run: ./flow github release
"""
KEYS = ("POST", "repos/me/project/keys")


@pytest.fixture
def secrets(monkeypatch):
    calls = []
    result = subprocess.CompletedProcess([], 0, b"", b"")

    def run_gh(args, input, **_):
        calls.append((args, input))
        return result

    monkeypatch.setattr(repo_init.subprocess, "run", run_gh)
    monkeypatch.setattr(repo_init.cmd, "which", lambda name: name)
    return calls, result


def add_release(project, key="${{ secrets.RELEASE_DEPLOY_KEY }}"):
    write(project / ".github" / "workflows", release=RELEASE.format(key=key))


def bypass(rt):
    return [actor["actor_type"] for actor in rt.payloads[PROTECT]["bypass_actors"]]


def test_release_key(project, secrets):
    add_release(project)
    rt = GhRuntime(project)
    assert run(rt) == 0

    assert list(rt.payloads) == [CREATE, KEYS, CONFIGURE, PROTECT]
    assert rt.payloads[KEYS] == {
        "title": "Release workflow (RELEASE_DEPLOY_KEY)",
        "key": "ssh-ed25519 PUBLIC",
        "read_only": False,
    }
    repo = "github.com/me/project"
    args = ["gh", "secret", "set", "RELEASE_DEPLOY_KEY", "--repo", repo]
    assert secrets[0] == [(args, b"PRIVATE\n")]
    assert bypass(rt) == ["RepositoryRole", "DeployKey"]
    # the first push may start a release
    assert [call[0] for call in rt.calls] == ["ssh-keygen", "git", "git"]
    assert not rt.key_path.exists()


def test_release_without_key_warns(project, secrets):
    add_release(project, key="")
    rt = GhRuntime(project)
    assert run(rt) == 0
    assert secrets[0] == []
    assert KEYS not in rt.payloads
    assert bypass(rt) == ["RepositoryRole"]
    assert any("will be rejected" in message for message in rt.messages)


def test_forbidden_deploy_keys(project, secrets):
    add_release(project)
    rt = GhRuntime(project)
    rt.api_errors[KEYS[1]] = "Deploy keys are disabled"
    assert run(rt) == 1
    assert secrets[0] == []
    assert PUSH in rt.calls
    assert bypass(rt) == ["RepositoryRole"]
    assert any("Deploy keys are disabled" in message for message in rt.messages)


def test_failed_secret(project, secrets):
    add_release(project)
    secrets[1].returncode = 1
    secrets[1].stderr = b"no secrets"
    rt = GhRuntime(project)
    assert run(rt) == 1
    assert bypass(rt) == ["RepositoryRole"]
    assert any("no secrets" in message for message in rt.messages)


def test_release_key_dry_run(project, secrets):
    add_release(project)
    rt = GhRuntime(project, dry_run=True)
    assert run(rt) == 0
    assert secrets[0] == []
    assert rt.payloads == {}


def test_organization(project):
    rt = GhRuntime(project)
    rt.accounts["users/ORG"] = {
        "login": "org",
        "html_url": "https://github.com/org",
        "type": "Organization",
    }
    assert run(rt, owner="ORG") == 0
    assert list(rt.payloads) == [
        ("POST", "orgs/org/repos"),
        ("PATCH", "repos/org/project"),
        ("POST", "repos/org/project/rulesets"),
    ]
    assert rt.calls[0][-1] == "git@github.com:org/project.git"


def test_owner_is_current_user(project):
    rt = GhRuntime(project)
    assert run(rt, owner="Me") == 0
    assert CREATE in rt.payloads


def test_owner_is_another_user(project):
    rt = GhRuntime(project)
    rt.accounts["users/other"] = {
        "login": "other",
        "html_url": "https://github.com/other",
        "type": "User",
    }
    with pytest.raises(SystemExit, match="neither an organization"):
        run(rt, owner="other")
    assert rt.payloads == {}


def test_unknown_owner(project):
    rt = GhRuntime(project)
    rt.api_errors["users/nobody"] = "Not Found"
    with pytest.raises(SystemExit, match="Not Found"):
        run(rt, owner="nobody")
    assert rt.payloads == {}


def test_no_ruleset_without_checks(project):
    (project / ".github" / "workflows" / "build.yml").unlink()
    rt = GhRuntime(project)
    assert run(rt) == 0
    assert list(rt.payloads) == [CREATE, CONFIGURE]


@pytest.mark.parametrize("answer", ["", "n", EOFError()])
def test_refusing_creates_nothing(project, monkeypatch, answer):
    answers(monkeypatch, answer)
    rt = GhRuntime(project)
    assert run(rt, yes=False) == 1
    assert rt.payloads == {}
    assert rt.calls == []


def test_refusing_push_still_configures(project, monkeypatch):
    answers(monkeypatch, "y", "n")
    rt = GhRuntime(project)
    assert run(rt, yes=False) == 0
    assert rt.calls == [ADD_REMOTE]
    assert "default_branch" not in rt.payloads[CONFIGURE]
    assert PROTECT in rt.payloads


def answers(monkeypatch, *values):
    replies = iter(values)

    def reply(_):
        value = next(replies)
        if isinstance(value, Exception):
            raise value
        return value

    monkeypatch.setattr("builtins.input", reply)


def test_dry_run_changes_nothing(project, monkeypatch):
    answers(monkeypatch)
    rt = GhRuntime(project, dry_run=True)
    assert run(rt, yes=False) == 0
    assert rt.payloads == {}


def test_failed_creation_stops(project):
    rt = GhRuntime(project)
    rt.api_errors["user/repos"] = "name already exists"
    with pytest.raises(SystemExit, match="name already exists"):
        run(rt)
    assert rt.calls == []


def test_later_failures_do_not_stop(project):
    rt = GhRuntime(project)
    rt.failing.append(("git", "push"))
    rt.api_errors["repos/me/project"] = "no settings"
    rt.api_errors["repos/me/project/rulesets"] = "Upgrade to GitHub Pro"
    assert run(rt) == 1
    assert list(rt.payloads) == [CREATE, CONFIGURE, PROTECT]
    text = "\n".join(rt.messages)
    for expected in ["push `main`", "no settings", "Upgrade to GitHub Pro"]:
        assert expected in text


@pytest.mark.parametrize(
    "command, kwargs, error",
    [
        (("git", "rev-parse", "--show-toplevel"), {"returncode": 1}, "inside a git"),
        (("git", "rev-parse", "--verify"), {"returncode": 1}, "no `main` branch"),
        (("git", "remote"), {"stdout": "origin\n"}, "already has a remote"),
    ],
)
def test_local_problems_create_nothing(project, command, kwargs, error):
    rt = GhRuntime(project)
    rt.respond(*command, **kwargs)
    with pytest.raises(SystemExit, match=error):
        run(rt)
    assert rt.payloads == {}


def test_invalid_name(project):
    rt = GhRuntime(project)
    with pytest.raises(SystemExit, match="not a valid name"):
        run(rt, repo="owner/name")
    assert rt.payloads == {}
