Run steps
=========

The steps run for each configuration of the matrix. A step may be independent of
some of the matrix keys, in which case it runs only for the first of the
configurations differing by nothing else and is marked as skipped for the
others:

.. code-block:: none

    - 1/2: Debug with gcc on ubuntu
    -- step 1/4: Download
    ...
    - 2/2: Release with gcc on ubuntu
    -- step 1/4: Download (skipped)
    ...

Custom steps list such keys in :attr:`Step.independent_of
<proj_flow.api.step.Step.independent_of>`.

Download
--------

+-------------------+-------------------------------------------------+
| **Needs:**        | ``proj_flow.ext.download`` extension            |
|                   | and ``download`` in flow config                 |
+-------------------+-------------------------------------------------+
| **Runs before:**  | Conan, CMake and Build                          |
+-------------------+-------------------------------------------------+
| **Independent     | ``build_type``                                  |
| of:**             |                                                 |
+-------------------+-------------------------------------------------+

Downloads prebuilt tools from GitHub Releases and extracts them to
``download.target``. For more information, see :ref:`config-download` flow
config.

The whole ``download.target`` directory is removed before the run and the tools
are always downloaded again, without looking at the versions already there. If an
installed tool misbehaves, running ``./flow run -s Download`` again replaces it
with a fresh copy.

The release must contain an archive named
``<exec>-<version>-<system>[-<system version>]-<arch>``, with ``.zip`` or
``.tar.*`` extension, which is how the StorePackages step names them. If there is
no archive for current version of the system, the closest older one is used.

.. note::

    GitHub has a low rate limit for anonymous requests. To avoid it, log in with
    ``gh auth login`` or, especially on CI, set ``$GH_TOKEN`` or
    ``$GITHUB_TOKEN``. The variables take precedence over ``gh``.

Conan
-----

+-------------------+---------------------------------------+
| **Uses:**         | ``conan``                             |
+-------------------+---------------------------------------+
| **Needs:**        | ``conanfile.py`` or ``conanfile.txt`` |
+-------------------+---------------------------------------+
| **Aliased with:** | ``./flow config``                     |
+-------------------+---------------------------------------+

Prepares the external dependencies, by downloading and compiling Conan packages
as needed. Produces the ``build/conan`` directory with all the CMake targets.

The settings for the profile are taken from ``conan2_settings`` of the current
config or, if missing, from ``conan_settings``.

.. deprecated:: 0.35

    Conan v1 has reached its end of support at JFrog. It is still used, when
    found on ``PATH``, but the support will be removed in a future version.
    When the version of Conan cannot be read, Conan v2 is assumed.

CMake
-----

+-------------------+----------------------------------------------+
| **Uses:**         | ``cmake>=4.0``                               |
+-------------------+----------------------------------------------+
| **Needs:**        | ``CMakeLists.txt`` and ``CMakePresets.json`` |
+-------------------+----------------------------------------------+
| **Runs after:**   | Conan                                        |
+-------------------+----------------------------------------------+
| **Aliased with:** | ``./flow config``                            |
+-------------------+----------------------------------------------+

Prepares the build system in ``build/<build_type>`` directory (e.g.
``build/debug`` or ``build/release``)

Icons
-----

+-------------------+---------------------------+
| **Uses:**         | ``magick>=6`` on Windows, |
|                   | ``convert>=6`` otherwise  |
+-------------------+---------------------------+
| **Runs after:**   | Build                     |
+-------------------+---------------------------+

Uses the SVG images to create an ``data/assets/appicon.ico`` and
``data/assets/appicon-256.png``. Installed during ``proj-flow init`` as an
example of *Project Flow* extension read from project directory.

Build
-----

+-------------------+----------------------------------------------+
| **Uses:**         | ``cmake>=4.0``                               |
+-------------------+----------------------------------------------+
| **Needs:**        | ``CMakeLists.txt`` and ``CMakePresets.json`` |
+-------------------+----------------------------------------------+
| **Runs after:**   | Conan and CMake                              |
+-------------------+----------------------------------------------+
| **Aliased with:** | ``./flow build``, ``./flow test``            |
|                   | and ``./flow verify``                        |
+-------------------+----------------------------------------------+

Builds previously configured project in terms of ``cmake --build``.

Test
----

+-------------------+----------------------------------------------+
| **Uses:**         | ``cmake>=4.0`` and ``ctest>=4.0``            |
+-------------------+----------------------------------------------+
| **Needs:**        | ``CMakeLists.txt`` and ``CMakePresets.json`` |
+-------------------+----------------------------------------------+
| **Runs after:**   | Build                                        |
+-------------------+----------------------------------------------+
| **Aliased with:** | ``./flow test`` and ``./flow verify``        |
+-------------------+----------------------------------------------+

Runs all tests registered with CTest.

Sign
----

+-------------------+------------------------------------------------+
| **Needs:**        | A Windows run, a valid ``signtool`` path and a |
|                   | key in either ``$SIGN_TOKEN``,                 |
|                   | ``signature.key`` or ``~/signature.key``.      |
+-------------------+------------------------------------------------+
| **Runs after:**   | Build                                          |
+-------------------+------------------------------------------------+
| **Runs before:**  | Pack                                           |
+-------------------+------------------------------------------------+

.. warning::

    This step is only supported on Windows. On other systems it is
    quietly removed.

Signs all PE files in directories with binaries. For more information, see
:ref:`config-sign` flow config.

.. note::

    ``$SIGN_TOKEN`` holds the JSON document of the key itself, not a path to
    a file with it.

Pack
----

+-------------------+-------------------------------------------+
| **Uses:**         | ``cmake>=4.0`` and ``cpack>=4.0``;        |
|                   | if the ``"cpack_generator"`` contains     |
|                   | ``WIX``, also ``wix>=4,<5``               |
+-------------------+-------------------------------------------+
| **Needs:**        | ``CMakeLists.txt``, ``CMakePresets.json`` |
|                   | and non-empty ``"cpack_generator"`` list  |
|                   | in current config                         |
+-------------------+-------------------------------------------+
| **Runs after:**   | Build                                     |
+-------------------+-------------------------------------------+

Packs all archives and installers using CPack.

.. note::

    The WiX 4 dependency is not enforced yet


StoreTests
----------

+-------------------+------+
| **Runs after:**   | Test |
+-------------------+------+

Copies all files generated by tests to place they can be picked up by CI tools.

SignPackages
------------

+-------------------+------------------------------------------------+
| **Needs:**        | A Windows run, a valid ``signtool`` path and a |
|                   | key in either ``$SIGN_TOKEN``,                 |
|                   | ``signature.key`` or ``~/signature.key``.      |
+-------------------+------------------------------------------------+
| **Runs after:**   | Pack                                           |
+-------------------+------------------------------------------------+
| **Runs before:**  | StorePackages and Store                        |
+-------------------+------------------------------------------------+

.. warning::

    This step is only supported on Windows. On other systems it is
    quietly removed.

Signs all ``.msi`` files in packages directory.

.. note::

    ``$SIGN_TOKEN`` holds the JSON document of the key itself, not a path to
    a file with it.


StorePackages
-------------

+-------------------+------+
| **Runs after:**   | Pack |
+-------------------+------+

Copies all (possibly signed) archives and installers to place they can be picked
up by CI tools.

Store
-----

+-------------------+---------------+
| **Runs after:**   | Test and Pack |
+-------------------+---------------+

Runs both StoreTests and StorePackages


JUnitToCtrf
-----------

+-------------------+-------------------------------------------------+
| **Needs:**        | ``proj_flow.ext.tests`` extension               |
+-------------------+-------------------------------------------------+
| **Runs after:**   | Test                                            |
+-------------------+-------------------------------------------------+

Converts JUnit XML reports produced by Google Test and Qt QTest to CTRF JSON
files. The XML files are searched for in directories named by
``test.gtest-dir``, ``test.junit-dir`` and ``test.junit-dirs`` and the JSON
files are written to ``test.ctrf-dir``. For more information, see
:ref:`config-test` flow config.

MergeCtrfFiles
--------------

+-------------------+-------------------------------------------------+
| **Needs:**        | ``proj_flow.ext.tests`` extension               |
+-------------------+-------------------------------------------------+
| **Runs after:**   | Test and JUnitToCtrf                            |
+-------------------+-------------------------------------------------+

Merges all CTRF JSON files from ``test.ctrf-dir`` into a single
``test.ctrf-report`` file and prints the summary of the tests.

Python projects
---------------

The ``proj_flow.ext.python`` extension replaces the C++ steps with ones
maintaining a Python package. It is used by *Project Flow* itself.

Install
:::::::

+-------------------+---------------------+
| **Uses:**         | ``python -m pip``   |
+-------------------+---------------------+

Installs the project into the current environment with ``pip install``.

Build
:::::

+-------------------+---------------------+
| **Uses:**         | ``python -m build`` |
+-------------------+---------------------+

Builds the source distribution and the wheel in ``dist`` directory.

Check Twine
:::::::::::

+-------------------+---------------------+
| **Uses:**         | ``twine``           |
+-------------------+---------------------+
| **Runs after:**   | Build               |
+-------------------+---------------------+

Runs ``twine check`` on the project's packages found in ``dist`` directory.

RTD
:::

+-------------------+--------------------------------+
| **Uses:**         | ``python -m PyYAML``           |
+-------------------+--------------------------------+
| **Needs:**        | ``.readthedocs.yaml``          |
+-------------------+--------------------------------+

Runs the jobs defined by ``.readthedocs.yaml`` to build the documentation
locally.
