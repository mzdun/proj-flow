.. _command-github-repo-init:

.. note::

   This command is part of ``proj_flow.ext.github`` extension.

``./flow github repo-init``
===========================

Synopsis
--------

.. code-block::

   $ ./flow github repo-init [-y] [--owner owner] [--private] [repo]

Description
-----------

Create a GitHub repository for current project, push the default branch to it
and configure it. The repository uses the same object format (SHA-1 or SHA-256),
as the local one. It is added as the ``origin`` remote, so the command refuses
to run, if there already is one.

``repo``
   *(optional)* Name of the new repository. Defaults to the name of the root
   directory of current git repository.

``-y`` / ``--yes``
   *(optional)* Do not ask before creating the repository and before pushing
   to it.

``--owner owner``
   *(optional)* Organization to create the repository in. Defaults to the user
   logged in to ``gh``.

``--private``
   *(optional)* Create a private repository. Without it, the repository is
   public.

With ``--dry-run``, nothing is created nor changed, but GitHub is still asked
for the owner of the repository.

Once the repository is created, a step which fails does not stop the following
ones. The failures are printed and the command ends with an error.

Repository settings
-------------------

Only rebase merging is allowed. Updating pull request branches is always
suggested, auto-merge is allowed and head branches are deleted after merging.
Everything else is left with the GitHub defaults.

Protecting the default branch
-----------------------------

The command looks for the jobs to require before merging:

- jobs from ``build.yml`` named like *All builds passed* or *All tests passed*,
  which list a job with a matrix directly in their ``needs``;
- jobs from any workflow, which use super-linter.

Jobs, which do not run on every pull request to the default branch, or whose
names are only known when the workflow runs, are skipped with a warning, since
requiring them could block all the pull requests.

If any jobs were found, a ruleset named *main branch* is created. It blocks
deleting and force-pushing the default branch and requires linear history, pull
requests and the jobs found. Repository admins can bypass it.

.. note::

   On GitHub Free, rulesets are only available in public repositories, so with
   ``--private`` the default branch may be left unprotected.

.. note::

   The ruleset also blocks releases pushed from a workflow, see
   :ref:`github-release-protected-branch`.
