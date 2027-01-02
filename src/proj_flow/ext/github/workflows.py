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

_GATE_NAME = re.compile(r"all\b.*\bpassed", re.IGNORECASE)


class RequiredChecks(NamedTuple):
    """Result of looking for the required jobs."""

    #: Names of the status checks to require.
    names: List[str]
    #: Explanations, why some of the jobs are not required.
    warnings: List[str]


def _as_list(value: Any) -> list:
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def _load(path: Path) -> dict:
    with path.open(encoding="UTF-8") as f:
        data = yaml.safe_load(f)
    return data if isinstance(data, dict) else {}


def _jobs(workflow: dict) -> Dict[str, dict]:
    jobs = workflow.get("jobs") or {}
    return {id: job for id, job in jobs.items() if isinstance(job, dict)}


def _has_matrix(job: dict):
    strategy = job.get("strategy")
    return isinstance(strategy, dict) and "matrix" in strategy


def _runs_on_every_pull_request(workflow: dict, branch: str) -> bool:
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
    for id, job in _jobs(workflow).items():
        for step in _as_list(job.get("steps")):
            action = str(step.get("uses", "")).split("@", 1)[0]
            if super_linter.find_image(action):
                yield id, job
                break


def _check_name(id: str, job: dict) -> Optional[str]:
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

    for path in sorted(workflows.glob("*")):
        if path.suffix not in [".yml", ".yaml"]:
            continue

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
