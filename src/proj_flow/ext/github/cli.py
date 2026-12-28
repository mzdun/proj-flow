# Copyright (c) 2025 Marcin Zdun
# This code is licensed under MIT license (see LICENSE for details)

"""
The **proj_flow.ext.github.cli** adds the ``github`` command, replacing the
old ``ci`` code. Additionally, it provides ``github matrix``, ``github
release`` and ``github publish`` commands, the last one finishing the job
started in ``release``.
"""

import argparse
import json
import os
import sys
import typing

from proj_flow import log
from proj_flow.api import arg, env, release
from proj_flow.base import cmd
from proj_flow.base.name_list import name_list
from proj_flow.ext.github import publishing
from proj_flow.flow.configs import Configs
from proj_flow.log import commit, hosting, rich_text

FORCED_LEVEL_CHOICES = list(commit.FORCED_LEVEL.keys())


@arg.command("github")
def github():
    """Interact with GitHub workflows and releases"""


@arg.command("github", "matrix")
def matrix(
    pretty: typing.Annotated[bool, arg.FlagArgument(help="Indent JSON document")],
    official: typing.Annotated[
        bool, arg.FlagArgument(help="Cut matrix to release builds only")
    ],
    rt: env.Runtime,
):
    """Supply data for GitHub Actions"""

    configs = Configs(
        rt,
        argparse.Namespace(configs=[], matrix=True, official=official),
        expand_compilers=False,
    )

    usable = [usable.items for usable in configs.usable]
    for config in usable:
        if "--orig-compiler" in config:
            orig_compiler = config["--orig-compiler"]
            del config["--orig-compiler"]
            config["compiler"] = orig_compiler

    if "GITHUB_ACTIONS" in os.environ:
        var = json.dumps({"include": usable})
        GITHUB_OUTPUT = os.environ.get("GITHUB_OUTPUT")
        if GITHUB_OUTPUT is not None:
            with open(GITHUB_OUTPUT, "a", encoding="UTF-8") as github_output:
                print(f"matrix={var}", file=github_output)
        else:
            print(f"matrix={var}")
    elif pretty:
        json.dump(usable, sys.stdout, indent=2)
    else:
        json.dump(usable, sys.stdout)


def _check_default_branch(rt: env.Runtime, git: commit.Git):
    branch = git.current_branch()
    if not branch and "GITHUB_ACTIONS" in os.environ:
        # Detached HEAD in a workflow; for pull_request events the target
        # branch is in GITHUB_BASE_REF, otherwise the ref is in GITHUB_REF_NAME
        branch = os.environ.get("GITHUB_BASE_REF") or os.environ.get(
            "GITHUB_REF_NAME", ""
        )

    expected = rt.default_branch
    if branch == expected:
        return

    current = f"`{branch}`" if branch else "a detached HEAD"
    message = f"Releases are made from `{expected}`, currently on {current}."
    if rt.dry_run:
        # nothing gets committed, tagged or pushed, so previewing a release
        # from a feature branch is harmless
        rt.message(message, "Continuing with --dry-run.", level=env.Msg.ALWAYS)
        return

    rt.fatal(message)


@arg.command("github", "release")
def release_cmd(
    rt: env.Runtime,
    all: typing.Annotated[
        bool, arg.FlagArgument(help="Take all Conventional Commits.")
    ],
    force: typing.Annotated[
        typing.Optional[str],
        arg.Argument(
            help="Ignore the version change from changelog and instead use this value. "
            f"Allowed values are: {name_list(FORCED_LEVEL_CHOICES)}.",
            meta="level",
            choices=FORCED_LEVEL_CHOICES,
        ),
    ],
    publish: typing.Annotated[
        typing.Optional[str],
        arg.Argument(
            help="Publish the release during this command.",
            choices=["ON", "OFF"],
        ),
    ],
    changelog: typing.Annotated[
        bool,
        arg.FlagArgument(
            help="Even with --dry-run, write changes in project files, changelog, etc."
        ),
    ],
    omit: typing.Annotated[
        typing.Optional[list[str]],
        arg.Argument(
            help="Hide these commits in the generated changelog",
            meta="range",
            action="append",
            default=lambda: list(),
        ),
    ],
    with_types: typing.Annotated[
        typing.Optional[list[str]],
        arg.Argument(
            help="Use these commit types in addition to breaking/feat/fix",
            names=["--with"],
            nargs="+",
            meta="type",
            action="append",
            default=lambda: list(),
        ),
    ],
    force_push: typing.Annotated[
        bool,
        arg.FlagArgument(
            help="Push the release with --force-with-lease. Without it, the push "
            "is rejected, if the remote branch has commits missing locally.",
            names=["--force-push"],
        ),
    ],
    retract: typing.Annotated[
        bool,
        arg.FlagArgument(
            help='Instead of releasing, undo the release, whose "chore" commit '
            "is at HEAD: remove the GitHub release, delete the tag locally and "
            "remotely, reset the branch to HEAD~ and push it with lease."
        ),
    ],
    force_retract: typing.Annotated[
        bool,
        arg.FlagArgument(
            help="With --retract, remove the GitHub release even if it is no "
            "longer a draft.",
            names=["--force-retract"],
        ),
    ],
):
    """
    Bump the project version based on current git logs, create a "chore"
    commit for the change, attach an annotated tag with the version number
    and push it all to GitHub.
    """

    git = commit.Git(rt)
    _check_default_branch(rt, git)

    if force_retract and not retract:
        rt.fatal("--force-retract can only be used with --retract.")

    if retract:
        gh = hosting.github.GitHub.from_repo(git)
        if gh is None:
            rt.message(
                "No GitHub repository found among git remotes, retracting locally",
                level=env.Msg.STATUS,
            )
        try:
            tag = log.release.retract_release(
                rt=rt,
                git=git,
                hosting=gh or commit.NoHosting(),
                remote=gh.remote if gh else None,
                force=force_retract,
            )
        except log.error.ReleaseError as err:
            rt.fatal(str(err))
        rt.message(f"Retracted {tag}", level=env.Msg.ALWAYS)
        return

    with_types = [
        with_type for type_group in (with_types or []) for with_type in type_group
    ]

    generator = (
        rich_text.api.changelog_generators.first()
        or rich_text.markdown.ChangelogGenerator()
    )
    forced_level = commit.FORCED_LEVEL.get(force) if force else None
    gh_links = hosting.github.GitHub.from_repo(git) or commit.NoHosting()

    released = False
    next_tag = ""
    try:
        next_tag = log.release.add_release(
            rt=rt,
            dbg_changelog=changelog,
            forced_level=forced_level,
            take_all=all,
            with_types=with_types,
            draft=publish != "ON",
            generator=generator,
            omit=omit or [],
            git=git,
            hosting=gh_links,
            force_push=force_push,
        )
        released = not not next_tag
    except log.release.VersionNotAdvancing as err:
        rt.message(str(err), level=env.Msg.STATUS)
        return
    except log.error.ReleaseError as err:
        rt.fatal(str(err))
    finally:
        if "GITHUB_ACTIONS" in os.environ:
            GITHUB_OUTPUT = os.environ.get("GITHUB_OUTPUT")
            if GITHUB_OUTPUT is not None:
                with open(GITHUB_OUTPUT, "a", encoding="UTF-8") as github_output:
                    print(f"tag={next_tag}", file=github_output)
                    print(f"released={json.dumps(released)}", file=github_output)


@arg.command("github", "publish")
def publish(
    rt: env.Runtime,
    ref: typing.Annotated[
        typing.Optional[str],
        arg.Argument(
            help="Publish this release draft. In case this is called from within "
            "GitHub Actions and your release is named exactly like the tag used to "
            "trigger this flow, you can use ${{ github.ref_name }} variable. "
            "Defaults to current tag.",
            meta="release",
        ),
    ],
    upload: typing.Annotated[
        typing.Optional[str],
        arg.Argument(
            help="If present, upload files from the directory to the referenced "
            "release before publishing.",
            meta="directory",
        ),
    ],
):
    """
    Upload package artifacts to a GitHub release and in case the release
    is still in draft, publish it.
    """

    git = commit.Git(rt)
    gh_links = hosting.github.GitHub.from_repo(git) or commit.NoHosting()
    project = release.get_project(rt)

    tag_name = ref or project.tag_name

    release_info = gh_links.locate_release(tag_name)
    if release_info is None and not rt.dry_run:
        rt.fatal(f"No release matches {tag_name}")

    if upload is not None:
        matcher = publishing.build_regex(project)
        directory, names = publishing.gather_artifacts(upload, matcher)
        if not len(names):
            rt.fatal(f"No artifact matches {matcher.pattern}")

        publishing.checksums(rt, directory, names, "sha256sum.txt")

        if release_info is not None:
            gh_links.upload_to_release(release_info, directory, names)
        else:
            rt.message(f"Would upload:", level=env.Msg.STATUS)
            for name in names:
                rt.message(f"  * {name}", level=env.Msg.STATUS)

    if release_info is not None:
        info = gh_links.publish(release_info)
        if info.url:
            msg = "Visit draft at" if info.is_draft else "Visit release at"
            rt.message(msg, info.url, level=env.Msg.ALWAYS)
