# Copyright (c) 2027 Marcin Zdun
# This code is licensed under MIT license (see LICENSE for details)

"""
The **proj_flow.ext.github.workflows** looks through GitHub workflows for the
jobs, which should be required to pass before merging a pull request.
"""

import re
from fnmatch import fnmatchcase
from pathlib import Path
from typing import Any, Dict, Iterator, List, NamedTuple, Optional, Tuple

import yaml

from proj_flow.base import super_linter

#: Name of the secret with the private deploy key used for pushing releases.
RELEASE_KEY = "RELEASE_DEPLOY_KEY"

_RELEASE_COMMAND = re.compile(r"\bgithub\s+release\b")
_RELEASE_KEY_REF = re.compile(rf"\bsecrets\.{RELEASE_KEY}\b")
_GATE_NAME = re.compile(r"all\b.*\bpassed", re.IGNORECASE)


class RequiredChecks(NamedTuple):
    """Result of looking for the required jobs."""

    #: Names of the status checks to require.
    names: List[str]
    #: Explanations, why some of the jobs are not required.
    warnings: List[str]


class Releases(NamedTuple):
    """Result of looking for the jobs making releases."""

    #: Some of the jobs call ``github release``.
    made: bool
    #: Some of the jobs check out with the key from :data:`RELEASE_KEY`.
    use_key: bool


def _as_list(value: Any) -> list:
    """Unify YAML values, which can be either a single item, or a list."""
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def _load(path: Path) -> dict:
    """Read a workflow; anything but a YAML mapping is taken as an empty one."""
    with path.open(encoding="UTF-8") as f:
        data = yaml.safe_load(f)
    return data if isinstance(data, dict) else {}


def _workflow_files(workflows: Path) -> List[Path]:
    """List the workflow files, in a stable order."""
    return [
        path for path in sorted(workflows.glob("*")) if path.suffix in [".yml", ".yaml"]
    ]


def _jobs(workflow: dict) -> Dict[str, dict]:
    """Get well-formed jobs of a workflow."""
    jobs = workflow.get("jobs") or {}
    return {id: job for id, job in jobs.items() if isinstance(job, dict)}


def _has_matrix(job: dict):
    """Check, if the job is started once for each item of a matrix."""
    strategy = job.get("strategy")
    return isinstance(strategy, dict) and "matrix" in strategy


def _runs_on_every_pull_request(workflow: dict, branch: str) -> bool:
    """Check, if no filter can stop the workflow from starting for a pull request."""
    # A required check, which is never started, blocks the pull request forever.
    # YAML 1.1 reads the bare `on` key as a boolean.
    triggers = workflow.get("on", workflow.get(True))
    if not isinstance(triggers, dict):
        return "pull_request" in _as_list(triggers)
    if "pull_request" not in triggers:
        return False

    config = triggers["pull_request"] or {}
    if any(key in config for key in ["paths", "paths-ignore", "branches-ignore"]):
        return False
    if "types" in config and not {"opened", "synchronize"}.issubset(
        _as_list(config["types"])
    ):
        return False
    return "branches" not in config or any(
        fnmatchcase(branch, pattern) for pattern in _as_list(config["branches"])
    )


def _find_gates(workflow: dict, warnings: List[str]) -> Iterator[Tuple[str, dict]]:
    """Find the jobs summing up the results of the matrix jobs."""
    jobs = _jobs(workflow)
    matrix_jobs = {id for id, job in jobs.items() if _has_matrix(job)}

    for id, job in jobs.items():
        name = str(job.get("name", id))
        if not _GATE_NAME.fullmatch(name):
            continue
        # only the direct dependencies are visible in the `needs` context
        if not matrix_jobs.intersection(_as_list(job.get("needs"))):
            warnings.append(f"`{name}` does not need any matrix job")
            continue
        if "if" not in job:
            warnings.append(
                f"`{name}` has no `if: always()`; when a build fails, the job is "
                "skipped and GitHub takes it as passed"
            )
        yield id, job


def _find_linters(workflow: dict) -> Iterator[Tuple[str, dict]]:
    """Find the jobs with a super-linter step."""
    for id, job in _jobs(workflow).items():
        for step in _as_list(job.get("steps")):
            action = str(step.get("uses", "")).split("@", 1)[0]
            if super_linter.find_image(action):
                yield id, job
                break


def _check_name(id: str, job: dict) -> Optional[str]:
    """Get the name of the status check, or ``None``, if it is not fixed."""
    # names of matrix jobs are only known, when the workflow runs
    name = str(job.get("name", id))
    return None if _has_matrix(job) or "${{" in name else name


def find_required_checks(workflows: Path, branch: str) -> RequiredChecks:
    """
    Find the jobs to require before merging to a branch:

    - from ``build.yml``, jobs named like *All builds passed*, which directly
      need a job with a matrix;
    - from all the workflows, jobs using super-linter.

    Jobs of workflows, which may not start for a pull request, and jobs, whose
    names depend on the workflow run, are skipped with a warning.

    :param workflows: path of the ``.github/workflows`` directory
    :param branch: target branch of the pull requests
    :returns: names of the checks and the warnings
    """
    names: List[str] = []
    warnings: List[str] = []

    for path in _workflow_files(workflows):
        workflow = _load(path)
        found: List[Tuple[str, dict]] = []
        if path.stem == "build":
            found.extend(_find_gates(workflow, warnings))
        found.extend(_find_linters(workflow))

        always_runs = _runs_on_every_pull_request(workflow, branch)
        for id, job in found:
            name = _check_name(id, job)
            if name is None:
                warnings.append(
                    f"{path.name}: name of job `{id}` is not fixed, not requiring it"
                )
            elif not always_runs:
                warnings.append(
                    f"{path.name}: `{name}` does not run on every pull request "
                    f"to `{branch}`, not requiring it"
                )
            elif name not in names:
                names.append(name)

    return RequiredChecks(names, warnings)


def find_releases(workflows: Path) -> Releases:
    """
    Check, if the workflows make releases and if they push them with a deploy
    key.

    :param workflows: path of the ``.github/workflows`` directory
    :returns: what was found in all the workflows together
    """
    made = False
    use_key = False
    for path in _workflow_files(workflows):
        for job in _jobs(_load(path)).values():
            for step in _as_list(job.get("steps")):
                if _RELEASE_COMMAND.search(str(step.get("run", ""))):
                    made = True
                ssh_key = (step.get("with") or {}).get("ssh-key", "")
                if _RELEASE_KEY_REF.search(str(ssh_key)):
                    use_key = True
    return Releases(made, use_key)
