=========
Changelog
=========

All notable changes to this project will be documented in this file.

`0.43.1 <https://github.com/mzdun/proj-flow/compare/v0.43.0...v0.43.1>`_ (2027-01-02)
=====================================================================================

Bug Fixes
---------

- **template**: use the system compilers on Ubuntu 26.04 (`9c07c59 <https://github.com/mzdun/proj-flow/commit/9c07c5985f3ec9acecda07bf2a62bb7c02cc8349>`_)
- **template**: use Visual Studio 2026 (`e8dfa5b <https://github.com/mzdun/proj-flow/commit/e8dfa5b066683ab2b3b7558fc52efdd9e57ba98e>`_)
- **template**: link with the address sanitizer on VS 2026 (`7e640a5 <https://github.com/mzdun/proj-flow/commit/7e640a576f254e6bc2fb98d4091d7b2e84baa067>`_)

Documentation
-------------

- plan updating super-linter (`4977b03 <https://github.com/mzdun/proj-flow/commit/4977b032e87102e0ec91a7106f76b01ce3136bc3>`_)
- plan back-porting the environment from cov (`124f165 <https://github.com/mzdun/proj-flow/commit/124f165b727dcd685bcfd9c75e4a13a443ac87c8>`_)

`0.43.0 <https://github.com/mzdun/proj-flow/compare/v0.42.0...v0.43.0>`_ (2027-01-02)
=====================================================================================

New Features
------------

- **github**: add repo-init command (`49e35e0 <https://github.com/mzdun/proj-flow/commit/49e35e0c2708e0cdf80833bc4cb30ac67ba4fa4a>`_)
- **github**: set up the release key in repo-init (`ca9352a <https://github.com/mzdun/proj-flow/commit/ca9352af7481a3b2db894f43c8c86d467a90aa94>`_)
- **template**: release to a protected branch (`448da88 <https://github.com/mzdun/proj-flow/commit/448da884d49509bb8a36e66140443fb6e6002d39>`_)

Documentation
-------------

- plan updating the GitHub actions (`69c0baf <https://github.com/mzdun/proj-flow/commit/69c0baf5a409c9c448487e907736c4cc3d775a53>`_)

`0.42.0 <https://github.com/mzdun/proj-flow/compare/v0.41.5...v0.42.0>`_ (2027-01-02)
=====================================================================================

New Features
------------

- **init**: ask for the object format of the git repository (`c4abfe0 <https://github.com/mzdun/proj-flow/commit/c4abfe0fd70fd35fc358dfd1d3801fa3d280ca31>`_)

`0.41.5 <https://github.com/mzdun/proj-flow/compare/v0.41.4...v0.41.5>`_ (2026-12-28)
=====================================================================================

Bug Fixes
---------

- **list**: do not wait for the terminal to report the cursor (`3ea74a0 <https://github.com/mzdun/proj-flow/commit/3ea74a03077f8424f1eb476756abdea886e2c7b8>`_)

`0.41.4 <https://github.com/mzdun/proj-flow/compare/v0.41.3...v0.41.4>`_ (2026-12-28)
=====================================================================================

Bug Fixes
---------

- **github**: do not force-push releases by default (`3dc8c73 <https://github.com/mzdun/proj-flow/commit/3dc8c73eac163af714b6b73c85c1263a648865f0>`_)
- **github**: undo local release when push fails (`0d1afbd <https://github.com/mzdun/proj-flow/commit/0d1afbdcafc015a50a85b998c20ab73b48285dfd>`_)

`0.41.3 <https://github.com/mzdun/proj-flow/compare/v0.41.2...v0.41.3>`_ (2026-12-27)
=====================================================================================

Bug Fixes
---------

- **github**: use installed runner list when network is down (`c8c589c <https://github.com/mzdun/proj-flow/commit/c8c589c873d8ee208a9e29ac89f27a40d5824964>`_)

`0.41.2 <https://github.com/mzdun/proj-flow/compare/v0.41.1...v0.41.2>`_ (2026-12-26)
=====================================================================================

Bug Fixes
---------

- **sign**: do not run signtool in dry runs (`ef9d563 <https://github.com/mzdun/proj-flow/commit/ef9d563178570770a7fec2bfe588bc98192ab2e9>`_)

`0.41.1 <https://github.com/mzdun/proj-flow/compare/v0.41.0...v0.41.1>`_ (2026-12-26)
=====================================================================================

Bug Fixes
---------

- **sign**: do not crash on files too short for PE headers (`1601230 <https://github.com/mzdun/proj-flow/commit/1601230857d8050a118fdf24c257c2be2f007930>`_)

`0.41.0 <https://github.com/mzdun/proj-flow/compare/v0.40.0...v0.41.0>`_ (2026-12-26)
=====================================================================================

New Features
------------

- **run**: skip steps independent of some matrix keys (`f902f6d <https://github.com/mzdun/proj-flow/commit/f902f6d4d1d3ee6c36c462b375501a792bb1abe4>`_)
- **run**: pass runtime to directories_to_remove (`92cf777 <https://github.com/mzdun/proj-flow/commit/92cf7778a23302ce599bc6cffebe30f1852ac1f4>`_)

`0.40.0 <https://github.com/mzdun/proj-flow/compare/v0.39.0...v0.40.0>`_ (2026-12-26)
=====================================================================================

New Features
------------

- **download**: add step getting tools from GitHub Releases (`eee0ad8 <https://github.com/mzdun/proj-flow/commit/eee0ad8eda4c7a43d81474a19c42cd690014ec39>`_)

`0.39.0 <https://github.com/mzdun/proj-flow/compare/v0.38.3...v0.39.0>`_ (2026-12-19)
=====================================================================================

New Features
------------

- **init**: select sanitizers with switches (`469d917 <https://github.com/mzdun/proj-flow/commit/469d9170b6f3e3f678f1fb3248ec42d5cd59dfa5>`_)

Bug Fixes
---------

- **bootstrap**: keep the venv on GITHUB_PATH, not PATH in GITHUB_ENV (`a9141dc <https://github.com/mzdun/proj-flow/commit/a9141dc73b2b93f3c054960073eb6dfb37bf78ea>`_)
- **template**: backport bootstrap fixes from live flow.py (`138aa79 <https://github.com/mzdun/proj-flow/commit/138aa7903332aa1d3292e2d97e6efaa1bdced9b0>`_)

`0.38.3 <https://github.com/mzdun/proj-flow/compare/v0.38.2...v0.38.3>`_ (2026-11-29)
=====================================================================================

Bug Fixes
---------

- **log**: list docs in own section and commits oldest first (`4de318e <https://github.com/mzdun/proj-flow/commit/4de318e83d2f879d07ce26c936d0d5b995cfc490>`_)

`0.38.2 <https://github.com/mzdun/proj-flow/compare/v0.38.1...v0.38.2>`_ (2026-11-25)
=====================================================================================

Bug Fixes
---------

- **api**: rebuild makefile statements downstream of rebuilt files (`1b8126f <https://github.com/mzdun/proj-flow/commit/1b8126f3f421868dfb20839c153f58c3968bcce4>`_)

`0.38.1 <https://github.com/mzdun/proj-flow/compare/v0.38.0...v0.38.1>`_ (2026-11-24)
=====================================================================================

Bug Fixes
---------

- **tools**: keep GitHub-only super-linter settings out of local runs (`6918685 <https://github.com/mzdun/proj-flow/commit/6918685a23adb426f243d2cd253b27e6292cad7a>`_)

`0.38.0 <https://github.com/mzdun/proj-flow/compare/v0.37.3...v0.38.0>`_ (2026-11-20)
=====================================================================================

New Features
------------

- allow naming sanitizers in the matrix (`530e5dc <https://github.com/mzdun/proj-flow/commit/530e5dc868446503bfb476131be2309d01e3ccd3>`_)

`0.37.3 <https://github.com/mzdun/proj-flow/compare/v0.37.2...v0.37.3>`_ (2026-11-16)
=====================================================================================

Bug Fixes
---------

- work around Python_EXECUTABLE on Windows (`cb0847f <https://github.com/mzdun/proj-flow/commit/cb0847f8a1238f9e2bb7d6ee2f6c5d164a3993ae>`_)

`0.37.2 <https://github.com/mzdun/proj-flow/compare/v0.37.1...v0.37.2>`_ (2026-11-15)
=====================================================================================

Bug Fixes
---------

- use proper API names for statement args (`b2c398a <https://github.com/mzdun/proj-flow/commit/b2c398a88a71afc962e533405fb8648c2cabfa5d>`_)

`0.37.1 <https://github.com/mzdun/proj-flow/compare/v0.37.0...v0.37.1>`_ (2026-11-15)
=====================================================================================

Bug Fixes
---------

- enable releasing from Actions to protected branch (`feaa7d6 <https://github.com/mzdun/proj-flow/commit/feaa7d6476ae0f4e3e38e571cb2e71e17f2edf29>`_)
- allow ``github release --dry-run`` on feature branches (`054715f <https://github.com/mzdun/proj-flow/commit/054715f2183a4d74ac3c00964407003c5185e1c1>`_)
- patch project version in proper directory (`da2ea3c <https://github.com/mzdun/proj-flow/commit/da2ea3caa783bbe74c3ebf0caab074d2d312307c>`_)
- bump versions more carefully (`73e2696 <https://github.com/mzdun/proj-flow/commit/73e269691f75e55a229d2b149ce7bcfe0b1647de>`_)
- data lost when combining matrix files (`f95b577 <https://github.com/mzdun/proj-flow/commit/f95b577e59e6be269360aed6f70a7325747441b1>`_)

`0.37.0 <https://github.com/mzdun/proj-flow/compare/v0.36.0...v0.37.0>`_ (2026-11-15)
=====================================================================================

New Features
------------

- add AGENTS.md to C++ templates (`ba97464 <https://github.com/mzdun/proj-flow/commit/ba97464a7f5781d97bbdcbff14065a6d19ed45fe>`_)
- add COMMITS.md to C++ templates (`4ff15b7 <https://github.com/mzdun/proj-flow/commit/4ff15b76f49cb4efc3d9753b7b711babc1a40631>`_)

Bug Fixes
---------

- generate source groups per directory (`515ebeb <https://github.com/mzdun/proj-flow/commit/515ebeb74c867a89ebc6f71927a051c913a65585>`_)
- use proj-flow actions in build YAMLs (`dfd63bf <https://github.com/mzdun/proj-flow/commit/dfd63bfdede59b6dd564b148d0cea7cc4d8c0999>`_)

`0.36.0 <https://github.com/mzdun/proj-flow/compare/v0.35.0...v0.36.0>`_ (2026-11-15)
=====================================================================================

New Features
------------

- make exceptional handling a bit more pythonic (`1320c58 <https://github.com/mzdun/proj-flow/commit/1320c5821aa960101e225fd4e8f994ade13774d0>`_)

Bug Fixes
---------

- react to a failed upload with an error (`4bc8766 <https://github.com/mzdun/proj-flow/commit/4bc87662208038df466f124cd468f793b3898b8d>`_)
- break cyclic dependencies with an error (`99449f0 <https://github.com/mzdun/proj-flow/commit/99449f026770583a5b28a2a7315023fff6377719>`_)
- remove unused error type (`df93bdd <https://github.com/mzdun/proj-flow/commit/df93bddcf45c9ec9d184535647cc660e66e87ad3>`_)

`0.35.0 <https://github.com/mzdun/proj-flow/compare/v0.34.0...v0.35.0>`_ (2026-11-15)
=====================================================================================

New Features
------------

- empty parent commands now require a child (`74e5a34 <https://github.com/mzdun/proj-flow/commit/74e5a3428cce2b538477cc624eb73377e07925dc>`_)
- allow initializing Pitchfork libs/ projects (`b0090a5 <https://github.com/mzdun/proj-flow/commit/b0090a589981af2a58367cd1a732791e0285b350>`_)
- expand template's "when" to a list of fences (`8b0ba57 <https://github.com/mzdun/proj-flow/commit/8b0ba57b4bff4458edc54480a4410e1e3743acb0>`_)

Bug Fixes
---------

- print unmodified $VAR names (crucial on \*nixes) (`942aa07 <https://github.com/mzdun/proj-flow/commit/942aa073a17803eb46c3470027ed0a9620ced809>`_)
- cleanup version tags handling (`9697399 <https://github.com/mzdun/proj-flow/commit/96973999eadb7c38f59733b31005426246d30981>`_)
- properly sort CTRF tests (`0db9836 <https://github.com/mzdun/proj-flow/commit/0db9836ed06f1121d18273fb739f126e690f2a5c>`_)
- deprecate conan 1.x (`3002035 <https://github.com/mzdun/proj-flow/commit/3002035a59566800eb3b4a1567a2717c8e7138af>`_)
- check, if project uses compatible Python version (`191e80c <https://github.com/mzdun/proj-flow/commit/191e80c5e1da35dc48aba96852122370d7e07240>`_)
- do not crash test runner if output is invalid UTF-8 (`a8aa7d8 <https://github.com/mzdun/proj-flow/commit/a8aa7d84241d0f5636d2e8f633660a37617b36a5>`_)
- pass volume arguments to docker properly (`2ed04d1 <https://github.com/mzdun/proj-flow/commit/2ed04d1520bcebe71915924346d909b3a3b26d5a>`_)
- only ignore signature.key, if it is not yet ignored (`a1ccbbf <https://github.com/mzdun/proj-flow/commit/a1ccbbff2cefb906ca81d7faf5804bd00738fe1b>`_)
- use safer regex escaping in github extension (`12638eb <https://github.com/mzdun/proj-flow/commit/12638eb53c99b5ca9882a723303d717d09101e2e>`_)
- parse CMakeLists.txt without crashing (`94ce1de <https://github.com/mzdun/proj-flow/commit/94ce1de8b398dcf862bd5e80cc8dec60e2be8d7c>`_)
- remove small issues in templating (`1a16f49 <https://github.com/mzdun/proj-flow/commit/1a16f49f3303bb8b13fa5e9fad068b23d79f71f4>`_)
- strengthen the .venv jail (`0bf37b5 <https://github.com/mzdun/proj-flow/commit/0bf37b54b12fc6bf3c291befdb1a49a64c3d198e>`_)
- avoid crash, when running ``./flow list`` through redirection (`e07f749 <https://github.com/mzdun/proj-flow/commit/e07f749437ee8bc5bfde22cbed8ee8502081e61b>`_)
- allow rst logger to properly find sections (`613d70a <https://github.com/mzdun/proj-flow/commit/613d70a259ea7ad6865616db93513e0562a66fa3>`_)
- use issue links in github logging (`37f4f4e <https://github.com/mzdun/proj-flow/commit/37f4f4e6c9d619acc041696dee4e2ce3d7613c75>`_)
- start the generated project with v0.0.0 (`938c6b7 <https://github.com/mzdun/proj-flow/commit/938c6b738e574ff6d976f8e9860b5e70b9a1e871>`_)
- cleanup API return types (`9bf3960 <https://github.com/mzdun/proj-flow/commit/9bf39609730111ec7e12a25d25cce6e3b1c0a1ba>`_)
- move default cmake to 4.0 (`42c652e <https://github.com/mzdun/proj-flow/commit/42c652ea05b1502526f99215d1888baf199d1883>`_)
- use YAML issue templates in C++ (`dba083c <https://github.com/mzdun/proj-flow/commit/dba083c70d1dd15e792a938c57be81c90d8a9a48>`_)
- cache proper Conan directory (`7916b2a <https://github.com/mzdun/proj-flow/commit/7916b2ad599d19837e1e9939d7cdf56a7fd25f4f>`_)
- de-duplicate GTest finding, drop fmt (`0edfa7c <https://github.com/mzdun/proj-flow/commit/0edfa7c6fec25ccce3aaadd1f516fc255f5af953>`_)
- get rid of indirect mention of an older project (`18a7855 <https://github.com/mzdun/proj-flow/commit/18a785523df1ef6956a48170763707e52e89b240>`_)
- **docs**: overhaul missing documentation (`38850f1 <https://github.com/mzdun/proj-flow/commit/38850f1ed5fb80bb4f2214527d468cb9da333c7c>`_)

`0.34.0 <https://github.com/mzdun/proj-flow/compare/v0.33.0...v0.34.0>`_ (2026-11-14)
=====================================================================================

New Features
------------

- retract latest release (`8052f1b <https://github.com/mzdun/proj-flow/commit/8052f1bf9f63a53f70ba18553776a7029741b076>`_)

`0.33.0 <https://github.com/mzdun/proj-flow/compare/v0.32.0...v0.33.0>`_ (2026-11-09)
=====================================================================================

New Features
------------

- add support for (`0253735 <https://github.com/mzdun/proj-flow/commit/0253735ae0df3d0e2bc95a05e31db044f2213d20>`_)

Bug Fixes
---------

- break dependency cycle in WebIDLs (`508cbdd <https://github.com/mzdun/proj-flow/commit/508cbdd139ed95517f4a1de83c6d186e09eba887>`_)

`0.32.0 <https://github.com/mzdun/proj-flow/compare/v0.31.1...v0.32.0>`_ (2026-07-02)
=====================================================================================

New Features
------------

- rework bug_report release edit (`d87ef5b <https://github.com/mzdun/proj-flow/commit/d87ef5be19a3ea69d89015eacfda0902b3c0267c>`_)

`0.31.1 <https://github.com/mzdun/proj-flow/compare/v0.31.0...v0.31.1>`_ (2026-06-22)
=====================================================================================

Bug Fixes
---------

- remove debug print (`e995447 <https://github.com/mzdun/proj-flow/commit/e995447c86994df0ad70b2f4b3b6fab83348a32f>`_)

`0.31.0 <https://github.com/mzdun/proj-flow/compare/v0.30.1...v0.31.0>`_ (2026-06-22)
=====================================================================================

New Features
------------

- allow changelogs in the middle of current extremes (`cbb2091 <https://github.com/mzdun/proj-flow/commit/cbb209102aabe8f0b1fb692f7ebdccf170600882>`_)

`0.30.1 <https://github.com/mzdun/proj-flow/compare/v0.30.0...v0.30.1>`_ (2026-06-21)
=====================================================================================

Bug Fixes
---------

- fold stdout/stderr into message (for github plugin) (`f5c20e7 <https://github.com/mzdun/proj-flow/commit/f5c20e7be1b664a9a2ac9c2c5391b5251fc6984d>`_)

`0.30.0 <https://github.com/mzdun/proj-flow/compare/v0.29.4...v0.30.0>`_ (2026-06-20)
=====================================================================================

New Features
------------

- allow triggering a release from Actions tab (`047c62a <https://github.com/mzdun/proj-flow/commit/047c62a09dd5d43c25f7335afc47aef0a014e702>`_)

`0.29.4 <https://github.com/mzdun/proj-flow/compare/v0.29.3...v0.29.4>`_ (2026-06-20)
=====================================================================================

Bug Fixes
---------

- use curated list of known Ubuntu runners (`adf6dad <https://github.com/mzdun/proj-flow/commit/adf6dad49f938c44d581c05e0fd48eec45192f07>`_)

`0.29.3 <https://github.com/mzdun/proj-flow/compare/v0.29.2...v0.29.3>`_ (2026-06-20)
=====================================================================================

Bug Fixes
---------

- move system-out to stdout and relax gtest-specific tests (`9498f4d <https://github.com/mzdun/proj-flow/commit/9498f4db93c533c3270148717dbd682b826bb467>`_)

`0.29.2 <https://github.com/mzdun/proj-flow/compare/v0.29.1...v0.29.2>`_ (2026-06-17)
=====================================================================================

Bug Fixes
---------

- add additional information available in QTest JUnits (`9070f76 <https://github.com/mzdun/proj-flow/commit/9070f7625d631eb9b2ace5ed284d35fe27f451ca>`_)

`0.29.1 <https://github.com/mzdun/proj-flow/compare/v0.29.0...v0.29.1>`_ (2026-06-17)
=====================================================================================

Bug Fixes
---------

- read QTest JUnit XML files (`45050e2 <https://github.com/mzdun/proj-flow/commit/45050e202e9c983a25eebe54bf8dca3153dac7dc>`_)

`0.29.0 <https://github.com/mzdun/proj-flow/compare/v0.28.3...v0.29.0>`_ (2026-06-16)
=====================================================================================

New Features
------------

- set environment variables through ``run-env.<StepName>`` variable (`586e565 <https://github.com/mzdun/proj-flow/commit/586e56558d1a30ca9577d9a6d99f60021cbdcba4>`_)

`0.28.3 <https://github.com/mzdun/proj-flow/compare/v0.28.2...v0.28.3>`_ (2026-06-03)
=====================================================================================

Bug Fixes
---------

- Ubuntu 26.04 is not ready yet (`0bb9a62 <https://github.com/mzdun/proj-flow/commit/0bb9a62f9027f86a9aba496568973fad909b5d8e>`_)

`0.28.2 <https://github.com/mzdun/proj-flow/compare/v0.28.1...v0.28.2>`_ (2026-05-12)
=====================================================================================

Bug Fixes
---------

- allow hiding some commits from changelog (`2a5ff68 <https://github.com/mzdun/proj-flow/commit/2a5ff6876780a4f75f51190632a21b658360b700>`_)

`0.28.1 <https://github.com/mzdun/proj-flow/compare/v0.28.0...v0.28.1>`_ (2026-05-12)
=====================================================================================

Bug Fixes
---------

- better ext_attrs (`565b792 <https://github.com/mzdun/proj-flow/commit/565b7922f38b7c0b4d2f3e272925e610256be791>`_)

`0.28.0 <https://github.com/mzdun/proj-flow/compare/v0.27.0...v0.28.0>`_ (2026-05-06)
=====================================================================================

New Features
------------

- allow IDL versioning (`d61a5fa <https://github.com/mzdun/proj-flow/commit/d61a5fa7ef96b411e28135cee3f1ea0fe1192346>`_)

`0.27.0 <https://github.com/mzdun/proj-flow/compare/v0.26.8...v0.27.0>`_ (2026-04-26)
=====================================================================================

New Features
------------

- update flow.py to current state of play in quick_dra (`4900b8e <https://github.com/mzdun/proj-flow/commit/4900b8e220ebc8554a9ad42cbce7b2e9789ad2fa>`_)
- add more information from bootstrap (`0f46263 <https://github.com/mzdun/proj-flow/commit/0f46263ff67d6eb82b13eceb039159fd2dc8d36e>`_)

`0.26.8 <https://github.com/mzdun/proj-flow/compare/v0.26.7...v0.26.8>`_ (2026-04-20)
=====================================================================================

Bug Fixes
---------

- LTS is not ready on 1st of April yet (`5b825bb <https://github.com/mzdun/proj-flow/commit/5b825bb6f4799f81140839ee13a1fc22a5f8f5d4>`_)

`0.26.7 <https://github.com/mzdun/proj-flow/compare/v0.26.6...v0.26.7>`_ (2026-02-23)
=====================================================================================

Bug Fixes
---------

- quick-fix for write-only files (`7ca58d0 <https://github.com/mzdun/proj-flow/commit/7ca58d0983c6879a6745b40fb0bb1f95a7c2108d>`_)

`0.26.6 <https://github.com/mzdun/proj-flow/compare/v0.26.5...v0.26.6>`_ (2026-02-21)
=====================================================================================

Bug Fixes
---------

- allow to use super-linters action directly (`69d2d72 <https://github.com/mzdun/proj-flow/commit/69d2d723a7ad17f4772fc3a5956762924a41b646>`_)

`0.26.5 <https://github.com/mzdun/proj-flow/compare/v0.26.4...v0.26.5>`_ (2026-02-19)
=====================================================================================

Bug Fixes
---------

- bring back results/environment and then some (`fd99061 <https://github.com/mzdun/proj-flow/commit/fd9906179663d71499616d7a2e6276033725deec>`_)

`0.26.4 <https://github.com/mzdun/proj-flow/compare/v0.26.3...v0.26.4>`_ (2026-02-19)
=====================================================================================

Bug Fixes
---------

- raquo made some issues on Windows (`88ee900 <https://github.com/mzdun/proj-flow/commit/88ee900a5ca00bed3127794d570b286be159c12b>`_)

`0.26.3 <https://github.com/mzdun/proj-flow/compare/v0.26.2...v0.26.3>`_ (2026-02-19)
=====================================================================================

Bug Fixes
---------

- prepend test name with suite path (`a1e79ac <https://github.com/mzdun/proj-flow/commit/a1e79ac672ecd4030a894b9b624ab9c390f42fbf>`_)

`0.26.2 <https://github.com/mzdun/proj-flow/compare/v0.26.1...v0.26.2>`_ (2026-02-19)
=====================================================================================

Bug Fixes
---------

- one missed use of "ctrf" as property name (`2cff10e <https://github.com/mzdun/proj-flow/commit/2cff10ec1be4187e3f90c8b91d8ecba3d427eb22>`_)

`0.26.1 <https://github.com/mzdun/proj-flow/compare/v0.26.0...v0.26.1>`_ (2026-02-19)
=====================================================================================

Bug Fixes
---------

- add dateutil dependency properly (`4eb98d9 <https://github.com/mzdun/proj-flow/commit/4eb98d9ec4744fbc0c399178f6ba6cf32905f742>`_)

`0.26.0 <https://github.com/mzdun/proj-flow/compare/v0.25.4...v0.26.0>`_ (2026-02-19)
=====================================================================================

New Features
------------

- support ctrf.io report format (`a6e4526 <https://github.com/mzdun/proj-flow/commit/a6e45267b72ceb8cead1926eac8de03b2e945be2>`_)

`0.25.4 <https://github.com/mzdun/proj-flow/compare/v0.25.3...v0.25.4>`_ (2026-02-15)
=====================================================================================

Bug Fixes
---------

- expose env to test writers (`d626dcd <https://github.com/mzdun/proj-flow/commit/d626dcd6629ce68bedb4b61a2396de8a09733759>`_)

`0.25.3 <https://github.com/mzdun/proj-flow/compare/v0.25.2...v0.25.3>`_ (2026-02-15)
=====================================================================================

Bug Fixes
---------

- allow removing protected access warning from pylint reports (`6cfe662 <https://github.com/mzdun/proj-flow/commit/6cfe6623a841e3a8eceafc9cf61dbc512f8f0f9e>`_)

`0.25.2 <https://github.com/mzdun/proj-flow/compare/v0.25.1...v0.25.2>`_ (2026-02-14)
=====================================================================================

Bug Fixes
---------

- get OS name only from ``system`` (`896dab5 <https://github.com/mzdun/proj-flow/commit/896dab5769bef64b395588daf1bdd55c438f83eb>`_)
- get currently registered step (`4fd506f <https://github.com/mzdun/proj-flow/commit/4fd506fb96b37e87ef741a77f67bd808f820b754>`_)

`0.25.1 <https://github.com/mzdun/proj-flow/compare/v0.25.0...v0.25.1>`_ (2026-02-11)
=====================================================================================

Bug Fixes
---------

- extra fail on Github workflows (`3e6e7d7 <https://github.com/mzdun/proj-flow/commit/3e6e7d7a179c8a2c68a3837e2dd243b819e53863>`_)

`0.25.0 <https://github.com/mzdun/proj-flow/compare/v0.24.0...v0.25.0>`_ (2026-02-11)
=====================================================================================

New Features
------------

- add -E to runs, allowing clients to additionally extend the matrix (`c0e69b9 <https://github.com/mzdun/proj-flow/commit/c0e69b9444e878d71fb97c6a8f87bcbf98429292>`_)

Bug Fixes
---------

- have a stricter flow bootstrap version check (`98fc506 <https://github.com/mzdun/proj-flow/commit/98fc50679b8a7c861b6db2de869d10f393937acd>`_)

`0.24.0 <https://github.com/mzdun/proj-flow/compare/v0.23.2...v0.24.0>`_ (2026-02-09)
=====================================================================================

New Features
------------

- support "input" in test-runner YAMLs (`00645c2 <https://github.com/mzdun/proj-flow/commit/00645c28618a40c4ee595df473993c0e54ff815f>`_)

`0.23.2 <https://github.com/mzdun/proj-flow/compare/v0.23.1...v0.23.2>`_ (2026-02-05)
=====================================================================================

Bug Fixes
---------

- cooperate with core.autocrlf=true (`af795b8 <https://github.com/mzdun/proj-flow/commit/af795b8d9b340a3c4bc89bcad968dddc4e8e8d88>`_)

`0.23.1 <https://github.com/mzdun/proj-flow/compare/v0.23.0...v0.23.1>`_ (2026-02-05)
=====================================================================================

Bug Fixes
---------

- describe the test runtime a bit more (`f78df8e <https://github.com/mzdun/proj-flow/commit/f78df8efda38a41b203dbe92aa9cb156f9845835>`_)

`0.23.0 <https://github.com/mzdun/proj-flow/compare/v0.22.3...v0.23.0>`_ (2026-02-04)
=====================================================================================

New Features
------------

- read expected output as a YAML object (`477ca93 <https://github.com/mzdun/proj-flow/commit/477ca936579d3db46dd566c246b1161dee4f6b43>`_)
- save template file if it is missing (`926b57e <https://github.com/mzdun/proj-flow/commit/926b57ede05a96cb15cbb15876e02a5947e860ef>`_)

Bug Fixes
---------

- drop support for JSON testcases (`ba4e4f0 <https://github.com/mzdun/proj-flow/commit/ba4e4f061bd69d3d53f70bd3155734cb9cc74aa4>`_)
- **docs**: prepare new expected and writes schema (`97f2198 <https://github.com/mzdun/proj-flow/commit/97f21983f7af59deadcd6ca4729eb47353231385>`_)

`0.22.3 <https://github.com/mzdun/proj-flow/compare/v0.22.2...v0.22.3>`_ (2026-02-04)
=====================================================================================

Bug Fixes
---------

- use UTF-8 when writing back test-runner tests (`9722eb1 <https://github.com/mzdun/proj-flow/commit/9722eb17e9ff4ac77b9fc61b8ed69809b9320b16>`_)

`0.22.2 <https://github.com/mzdun/proj-flow/compare/v0.22.1...v0.22.2>`_ (2026-02-04)
=====================================================================================

Bug Fixes
---------

- when saving YAML files, allow Unicode characters (`e5d5692 <https://github.com/mzdun/proj-flow/commit/e5d56926b50000a4676a7fe7d62b1c6b86843437>`_)

`0.22.1 <https://github.com/mzdun/proj-flow/compare/v0.22.0...v0.22.1>`_ (2026-02-03)
=====================================================================================

Bug Fixes
---------

- add $id to test-runner schema (`8769ddf <https://github.com/mzdun/proj-flow/commit/8769ddfbd4dd959b1001ff62163e094cdd064fb1>`_)

`0.22.0 <https://github.com/mzdun/proj-flow/compare/v0.21.0...v0.22.0>`_ (2026-02-03)
=====================================================================================

New Features
------------

- get test-runner over from cov (`4829061 <https://github.com/mzdun/proj-flow/commit/4829061c153ea66b8c323766f82147d2e71ee5b7>`_)

Bug Fixes
---------

- make CMake presets more accessible (`d78726f <https://github.com/mzdun/proj-flow/commit/d78726fd708804a04ee3170fa5e90e27a6fa3941>`_)
- move ``rt.root`` to ``Path`` (`fe6f3e7 <https://github.com/mzdun/proj-flow/commit/fe6f3e7b6968a01f847599e06c67bfeb463d7802>`_)

`0.21.0 <https://github.com/mzdun/proj-flow/compare/v0.20.3...v0.21.0>`_ (2026-02-03)
=====================================================================================

New Features
------------

- recursively list known commands (`991b120 <https://github.com/mzdun/proj-flow/commit/991b120df9da90fee9047d440c2d0cc133ce740c>`_)
- **list**: wrap cmd help around terminal width (`64bd30c <https://github.com/mzdun/proj-flow/commit/64bd30cfd3c05da92be705a436f5d9cfcad14630>`_)

Bug Fixes
---------

- **docs**: touchup on documentation (`4c374be <https://github.com/mzdun/proj-flow/commit/4c374be954f8af5597ba6a25f13cd332bf7bcc5e>`_)

`0.20.3 <https://github.com/mzdun/proj-flow/compare/v0.20.2...v0.20.3>`_ (2026-01-30)
=====================================================================================

Bug Fixes
---------

- allow postproc includes (`07ecd17 <https://github.com/mzdun/proj-flow/commit/07ecd1770170ffb90150d1bcf622e625c39d3f50>`_)

`0.20.2 <https://github.com/mzdun/proj-flow/compare/v0.20.1...v0.20.2>`_ (2026-01-21)
=====================================================================================

Bug Fixes
---------

- unescape string ext attributes (`27cbd9c <https://github.com/mzdun/proj-flow/commit/27cbd9cba6aad60749648e7ceaead903d9edb4e5>`_)

`0.20.1 <https://github.com/mzdun/proj-flow/compare/v0.20.0...v0.20.1>`_ (2026-01-19)
=====================================================================================

Bug Fixes
---------

- add missing dependency (`55eb30d <https://github.com/mzdun/proj-flow/commit/55eb30d6aae45f7188804c63cfc866aeb4fc6936>`_)

`0.20.0 <https://github.com/mzdun/proj-flow/compare/v0.19.0...v0.20.0>`_ (2026-01-19)
=====================================================================================

New Features
------------

- add tools from templates to extension (`b6de775 <https://github.com/mzdun/proj-flow/commit/b6de775b6b3190ef1935dd8d2e99dc7e05ff4634>`_)

`0.19.0 <https://github.com/mzdun/proj-flow/compare/v0.18.0...v0.19.0>`_ (2026-01-18)
=====================================================================================

New Features
------------

- add codegen through WebIDL and {{mustache}} (`9cb7d52 <https://github.com/mzdun/proj-flow/commit/9cb7d527bb9529af6334514155f5b2aa2ce6f48d>`_)

`0.18.0 <https://github.com/mzdun/proj-flow/compare/v0.17.2...v0.18.0>`_ (2026-01-11)
=====================================================================================

New Features
------------

- allow overriding predefined set of steps (`f325e41 <https://github.com/mzdun/proj-flow/commit/f325e41f972073be7e8bb206b03ddf351c2c89b4>`_)

`0.17.2 <https://github.com/mzdun/proj-flow/compare/v0.17.1...v0.17.2>`_ (2026-01-11)
=====================================================================================

Bug Fixes
---------

- take the whole CMake var name (`f72991d <https://github.com/mzdun/proj-flow/commit/f72991d391c7bb488c0203fb4d7fd921b186ab08>`_)

`0.17.1 <https://github.com/mzdun/proj-flow/compare/v0.17.0...v0.17.1>`_ (2026-01-08)
=====================================================================================

Bug Fixes
---------

- bring back github actions (`37c9cee <https://github.com/mzdun/proj-flow/commit/37c9cee75e3e415ed9a9cfd3951a6767f2ff53da>`_)

`0.17.0 <https://github.com/mzdun/proj-flow/compare/v0.16.0...v0.17.0>`_ (2025-08-28)
=====================================================================================

New Features
------------

- use CMake presets to find binary directory (`2312366 <https://github.com/mzdun/proj-flow/commit/2312366ace1ba2152490c5aa710db82b982bbc02>`_)

`0.16.0 <https://github.com/mzdun/proj-flow/compare/v0.15.3...v0.16.0>`_ (2025-03-02)
=====================================================================================

New Features
------------

- add bootstrap action (`57cf99b <https://github.com/mzdun/proj-flow/commit/57cf99bad7c34aa22d357746824647499d70eb07>`_)

`0.15.3 <https://github.com/mzdun/proj-flow/compare/v0.15.2...v0.15.3>`_ (2025-02-24)
=====================================================================================

Bug Fixes
---------

- only use two most-recent minor versions in YAML (`24e4b05 <https://github.com/mzdun/proj-flow/commit/24e4b05c6bb6c3dc2a7db534e49f7ba542d396da>`_)

`0.15.2 <https://github.com/mzdun/proj-flow/compare/v0.15.1...v0.15.2>`_ (2025-02-24)
=====================================================================================

Bug Fixes
---------

- carry +x on Windows (`846f6a1 <https://github.com/mzdun/proj-flow/commit/846f6a1b8d71d682e04dbd12b31ba9a6311b3d0b>`_)

`0.15.1 <https://github.com/mzdun/proj-flow/compare/v0.15.0...v0.15.1>`_ (2025-02-23)
=====================================================================================

Bug Fixes
---------

- mark commit as breaking if the header was found (`61a7f99 <https://github.com/mzdun/proj-flow/commit/61a7f999f0700238078ef1e27f9f179ae68d3d81>`_)

`0.15.0 <https://github.com/mzdun/proj-flow/compare/v0.14.1...v0.15.0>`_ (2025-02-23)
=====================================================================================

New Features
------------

- create auto-release GitHub workflow (`c604390 <https://github.com/mzdun/proj-flow/commit/c60439051fc1fa13657188cfddef6a399a9b6f80>`_)
- support file-based answers (`bc82f42 <https://github.com/mzdun/proj-flow/commit/bc82f429ff511166f0a4ec0a2d86fa36ce46af54>`_)
- add exclusive groups to command arguments (`9ed050f <https://github.com/mzdun/proj-flow/commit/9ed050f7b63ce308a626c1e6b9f7f29a3115bb92>`_)
- setup context for auto-release (`be63643 <https://github.com/mzdun/proj-flow/commit/be63643fb0eb103adaee20a32f643984942ad614>`_)

Bug Fixes
---------

- support dotted paths in config.get (`c6be45e <https://github.com/mzdun/proj-flow/commit/c6be45ea44b4da2c645abec75ea0b9851a00fcdf>`_)

`0.14.1 <https://github.com/mzdun/proj-flow/compare/v0.14.0...v0.14.1>`_ (2025-02-23)
=====================================================================================

Bug Fixes
---------

- unbound variables in no-release (`e908e2b <https://github.com/mzdun/proj-flow/commit/e908e2b5a35b9f6c330855a25aa819dd73879fd0>`_)

`0.14.0 <https://github.com/mzdun/proj-flow/compare/v0.13.1...v0.14.0>`_ (2025-02-23)
=====================================================================================

New Features
------------

- update bug_report.yaml on release (`1d6ac37 <https://github.com/mzdun/proj-flow/commit/1d6ac3724ddd6dc18870fc568143fc1dbf8e3a07>`_)

`0.13.1 <https://github.com/mzdun/proj-flow/compare/v0.13.0...v0.13.1>`_ (2025-02-22)
=====================================================================================

Bug Fixes
---------

- allow GitHub Actions' GH to access drafts (`da81eff <https://github.com/mzdun/proj-flow/commit/da81eff2a9bb6e83f13a4cca276508715e1c0f97>`_)

`0.13.0 <https://github.com/mzdun/proj-flow/compare/v0.12.0...v0.13.0>`_ (2025-02-22)
=====================================================================================

New Features
------------

- calculate lts.ubuntu from current date (`2bfa12e <https://github.com/mzdun/proj-flow/commit/2bfa12e87cf7b5b163ef88473d2f4779afeed938>`_)

`0.12.0 <https://github.com/mzdun/proj-flow/compare/v0.11.3...v0.12.0>`_ (2025-02-22)
=====================================================================================

New Features
------------

- add ``github publish`` (`2f6ef1e <https://github.com/mzdun/proj-flow/commit/2f6ef1eaf4053f25633bf3f5037991fa4567023b>`_)

`0.11.3 <https://github.com/mzdun/proj-flow/compare/v0.11.2...v0.11.3>`_ (2025-02-19)
=====================================================================================

Bug Fixes
---------

- finish sign changes (`14c19b5 <https://github.com/mzdun/proj-flow/commit/14c19b503ce7859808888a30b64be01cc9a3e047>`_)

`0.11.2 <https://github.com/mzdun/proj-flow/compare/v0.11.1...v0.11.2>`_ (2025-02-19)
=====================================================================================

Bug Fixes
---------

- remove 'cov' from project template (`cb75e53 <https://github.com/mzdun/proj-flow/commit/cb75e5350b57aa9c9ceb8546580d0884ea54e437>`_)

`0.11.1 <https://github.com/mzdun/proj-flow/compare/v0.11.0...v0.11.1>`_ (2025-02-19)
=====================================================================================

Bug Fixes
---------

- bring back base ext (git initial commit) (`3f97d0a <https://github.com/mzdun/proj-flow/commit/3f97d0a6407b26728f4e99bf8985600e8d41acae>`_)

`0.11.0 <https://github.com/mzdun/proj-flow/compare/v0.10.0...v0.11.0>`_ (2025-02-09)
=====================================================================================

New Features
------------

- read config in user directory (`8721d90 <https://github.com/mzdun/proj-flow/commit/8721d90ee9be579f544baadfa466f6d1621366e6>`_)

Bug Fixes
---------

- bring back cmake and conan initailisation (`8148f52 <https://github.com/mzdun/proj-flow/commit/8148f52e6d3fda66349f552dfb02f524a81ee33c>`_)

`0.10.0 <https://github.com/mzdun/proj-flow/compare/v0.9.4...v0.10.0>`_ (2025-02-09)
====================================================================================

New Features
------------

- add ``project`` parameter to ``proj-flow init`` (`7d8c942 <https://github.com/mzdun/proj-flow/commit/7d8c942d608eea091589cebb21ca4e2c91654e4a>`_)
- add project key to init settings (`c03662a <https://github.com/mzdun/proj-flow/commit/c03662a4878d47f19d0d3f200baa335c3e7eba44>`_)
- introduce init-specific project module (`61e8710 <https://github.com/mzdun/proj-flow/commit/61e871067c79dcbbfffd121f095ac9c7ce3b69df>`_)
- evaluate command argument' properties lazily (`18ecb83 <https://github.com/mzdun/proj-flow/commit/18ecb837a584d7e4670fce689661319cf832388e>`_)

`0.9.4 <https://github.com/mzdun/proj-flow/compare/v0.9.3...v0.9.4>`_ (2025-02-09)
==================================================================================

Bug Fixes
---------

- remove vestiges of old plugin finder + styles (`484fec4 <https://github.com/mzdun/proj-flow/commit/484fec44107474fe765091b7754b94094395c838>`_)
- move C++ things to ext.cplusplus (`fce7318 <https://github.com/mzdun/proj-flow/commit/fce7318b614a645dd9b72854a4ab78c0c5cf7b00>`_)
- move last command to minimal (`c3f1dba <https://github.com/mzdun/proj-flow/commit/c3f1dba7c4f55fc8f62eb4d44162833991cd516f>`_)
- **docs**: cleanup the docstrings after moving (`a952ebe <https://github.com/mzdun/proj-flow/commit/a952ebe19c65cb51585dc2c69ead74bfe7fff5cc>`_)

`0.9.3 <https://github.com/mzdun/proj-flow/compare/v0.9.2...v0.9.3>`_ (2025-02-08)
==================================================================================

Bug Fixes
---------

- build release packages from the same workflow (`72608cf <https://github.com/mzdun/proj-flow/commit/72608cf1b4f3ca57ff4690328bc21593fa715473>`_)
- get the history needed (`f7f899a <https://github.com/mzdun/proj-flow/commit/f7f899a2946572598566d84b879355c8cc550d83>`_)
- add debug output to ``github release`` (`126e034 <https://github.com/mzdun/proj-flow/commit/126e034867bbce705fa801df59440470c40a69df>`_)

`0.9.2 <https://github.com/mzdun/proj-flow/compare/v0.9.1...v0.9.2>`_ (2025-02-07)
==================================================================================

Bug Fixes
---------

- check gh release output (6) (`271b7ed <https://github.com/mzdun/proj-flow/commit/271b7eda53d72ccee945e7956f57689faebb4f99>`_)
- check gh release output (5) (`af79c49 <https://github.com/mzdun/proj-flow/commit/af79c4994ab1565d0702507659b6ffcee819d9c6>`_)
- check gh release output (4) (`974c4f1 <https://github.com/mzdun/proj-flow/commit/974c4f12b6af135cd44875efd0b6cbfab73123fb>`_)
- check gh release output (3) (`6d76591 <https://github.com/mzdun/proj-flow/commit/6d76591f0bad51500387485b78239655e94ac171>`_)
- check gh release output (2) (`54ce04b <https://github.com/mzdun/proj-flow/commit/54ce04be570dd872eecbbc756475eee9d8fadadf>`_)
- check gh release output (`392321b <https://github.com/mzdun/proj-flow/commit/392321bf6a948ee8c3065ac8541733b28f115bb4>`_)
- introduce yourself to Git (`022015b <https://github.com/mzdun/proj-flow/commit/022015b302c35721d7ea6907eb824d1f25bce32e>`_)

`0.9.1 <https://github.com/mzdun/proj-flow/compare/v0.9.0...v0.9.1>`_ (2025-02-07)
==================================================================================

Bug Fixes
---------

- turn auto-release on (`1a79267 <https://github.com/mzdun/proj-flow/commit/1a792677e66c882266b3e2b61f5adde885653814>`_)
- prepare for autorelease (`9bbc4c5 <https://github.com/mzdun/proj-flow/commit/9bbc4c5abba3a945908f1ad796fed0e3d5bf390e>`_)

`0.9.0 <https://github.com/mzdun/proj-flow/compare/v0.8.1...v0.9.0>`_ (2025-02-07)
==================================================================================

New Features
------------

- add python steps and version bumper (`1bca0cb <https://github.com/mzdun/proj-flow/commit/1bca0cb11e53ee137b0179d951c3d9767475fb8d>`_)
- add ``github matrix`` and ``github release`` (`56d3ada <https://github.com/mzdun/proj-flow/commit/56d3ada74b2f38f1c1fb0dd8d63cdcb1e3e6ac98>`_)
- allow making software releases (`7ae1552 <https://github.com/mzdun/proj-flow/commit/7ae1552011c62fb92aefa8dafcef8cf499c2165d>`_)
- create hosting extension point (`f1464c2 <https://github.com/mzdun/proj-flow/commit/f1464c2da6dfea8aa42ce59d0d039505e6b37ae6>`_)
- add simple decorator for extension points (`1483dba <https://github.com/mzdun/proj-flow/commit/1483dba8794e75ad8444e831af9a38fc7dc2d430>`_)
- introduce new plugin system (`eb62ce3 <https://github.com/mzdun/proj-flow/commit/eb62ce3b5b9649affc9c925ce454940cbd2d52c3>`_)

Bug Fixes
---------

- add some verbosity to plugin system (`830f6b8 <https://github.com/mzdun/proj-flow/commit/830f6b8227ba62286ec039d0445c1b5dc81cd65a>`_)

`0.8.1 <https://github.com/mzdun/proj-flow/compare/v0.8.0...v0.8.1>`_ (2025-02-05)
==================================================================================

Bug Fixes
---------

- rename the package (`a994760 <https://github.com/mzdun/proj-flow/commit/a994760c82630aee5c962d8910d4183408b10def>`_)

`0.8.0 <https://github.com/mzdun/proj-flow/compare/v0.7.1...v0.8.0>`_ (2025-02-05)
==================================================================================

New Features
------------

- add ci commands (`e90afde <https://github.com/mzdun/proj-flow/commit/e90afde2e4fd1c1e3439f056a9ace31032554cba>`_)
- changelog support (`a77b99c <https://github.com/mzdun/proj-flow/commit/a77b99c632957a38d83cd91f4f54268b5a0eadeb>`_)

Bug Fixes
---------

- extract the code common to docstr and argparse (`ce09b2f <https://github.com/mzdun/proj-flow/commit/ce09b2f131e8bd2df7563b600ac5d1ff50928957>`_)

`0.7.1 <https://github.com/mzdun/proj-flow/compare/v0.7.0...v0.7.1>`_ (2025-02-02)
==================================================================================

*Nothing to report.*


`0.7.0 <https://github.com/mzdun/proj-flow/compare/v0.6.0...v0.7.0>`_ (2025-02-02)
==================================================================================

New Features
------------

- prepare for docstr modification of commands (`7712728 <https://github.com/mzdun/proj-flow/commit/7712728c91c966d8e31e38d2b84bd5f7c2734faa>`_)
- support shell completion ``proj-flow`` (`a13358b <https://github.com/mzdun/proj-flow/commit/a13358b5bddd34f3d30fe883d89592742a5395a6>`_)

Bug Fixes
---------

- set CC and CXX before each new configuration (`13fb9a0 <https://github.com/mzdun/proj-flow/commit/13fb9a020fac336cf450b42f18e88ee5c1a1380a>`_)
- **docs**: adding autodoc to command functions (`cf0b522 <https://github.com/mzdun/proj-flow/commit/cf0b52259a88fd161f90e379716067fe0389cefe>`_)
- **docs**: extend docstrings for steps (`782dd77 <https://github.com/mzdun/proj-flow/commit/782dd77ed9197d34ca5263fb10084d574dc24721>`_)
- **docs**: add quick module docstrings (`aaa0f6d <https://github.com/mzdun/proj-flow/commit/aaa0f6de4fe41b19e3f50380967551fe1e974907>`_)
- **docs**: tweak wording (`25b29db <https://github.com/mzdun/proj-flow/commit/25b29db69eebfedcb551a06a7d868bcafffbdfbb>`_)


`0.6.0 <https://github.com/mzdun/proj-flow/compare/v0.5.0...v0.6.0>`_ (2025-01-31)
==================================================================================

New Features
------------

- swap JSON with YAML (`9080581 <https://github.com/mzdun/proj-flow/commit/90805812d6cb850522df95f4fa28ef8fa79c49c1>`_)
- reorganize code (`7f9f256 <https://github.com/mzdun/proj-flow/commit/7f9f256b0c2885e9a74103d6b107e00578d9ad26>`_)

Bug Fixes
---------

- **docs**: add documentation for usage (`a37bf7b <https://github.com/mzdun/proj-flow/commit/a37bf7b8c54c67041a4c32e14b7fc80949d62e2d>`_)


`0.5.0 <https://github.com/mzdun/proj-flow/compare/v0.4.3...v0.5.0>`_ (2025-01-27)
==================================================================================

New Features
------------

- add subcommands support (`b50919a <https://github.com/mzdun/proj-flow/commit/b50919acd56cb1fcf9dce4e0c943fffda0e24cd5>`_)


`0.4.3 <https://github.com/mzdun/proj-flow/compare/v0.4.2...v0.4.3>`_ (2025-01-27)
==================================================================================

Bug Fixes
---------

- move github bootstrap into proj-flow (`f1569be <https://github.com/mzdun/proj-flow/commit/f1569be3713a2bf9634fa3b5dedf5455a6cad0f1>`_)


`0.4.2 <https://github.com/mzdun/proj-flow/compare/v0.4.1...v0.4.2>`_ (2025-01-27)
==================================================================================

Bug Fixes
---------

- code cleanups (`4ac2a64 <https://github.com/mzdun/proj-flow/commit/4ac2a6463e0dffc2437ff7a59e618558b0843ed0>`_)


`0.4.1 <https://github.com/mzdun/proj-flow/compare/v0.3.7...v0.4.1>`_ (2025-01-27)
==================================================================================

Bug Fixes
---------

- keep to stderr (`ee0b920 <https://github.com/mzdun/proj-flow/commit/ee0b920f6f166a7600dbbcc531e1a51c41abd4cd>`_)
- reorder the signature reading code (`5ab1e8e <https://github.com/mzdun/proj-flow/commit/5ab1e8e60e03d238bc00f25db77bd86b49d715b9>`_)
- work with misconfigured environments better (`ed944e9 <https://github.com/mzdun/proj-flow/commit/ed944e9aa074f2ed94a8983c53ec54a1e45effeb>`_)


`0.3.7 <https://github.com/mzdun/proj-flow/compare/v0.3.6...v0.3.7>`_ (2025-01-27)
==================================================================================

Bug Fixes
---------

- tak generator from a real place (`db5ffd8 <https://github.com/mzdun/proj-flow/commit/db5ffd8b52c5d5e0eda890bc9e086846942e1871>`_)


`0.3.6 <https://github.com/mzdun/proj-flow/compare/v0.3.5...v0.3.6>`_ (2025-01-27)
==================================================================================

Bug Fixes
---------

- write the generators on store (`396e5f2 <https://github.com/mzdun/proj-flow/commit/396e5f21f6d6c66b2808792c00d21e7ea9fe219f>`_)


`0.3.5 <https://github.com/mzdun/proj-flow/compare/v0.3.4...v0.3.5>`_ (2025-01-26)
==================================================================================

Bug Fixes
---------

- bring back Windows in github --matrix (`63f1cef <https://github.com/mzdun/proj-flow/commit/63f1ceff17e253eeadd1bd501f8966b03569c509>`_)


`0.3.4 <https://github.com/mzdun/proj-flow/compare/v0.3.3...v0.3.4>`_ (2025-01-26)
==================================================================================

Bug Fixes
---------

- bring back f-strings (+ fix the build workflow) (`168c679 <https://github.com/mzdun/proj-flow/commit/168c679eb19f36e599f49e086925f4481d1a302c>`_)


`0.3.3 <https://github.com/mzdun/proj-flow/compare/v0.3.2...v0.3.3>`_ (2025-01-26)
==================================================================================

Bug Fixes
---------

- downgrade Python even more (`424ae45 <https://github.com/mzdun/proj-flow/commit/424ae4558137557cf905178ef7ad3f88aa202666>`_)


`0.3.2 <https://github.com/mzdun/proj-flow/compare/v0.3.1...v0.3.2>`_ (2025-01-26)
==================================================================================

Bug Fixes
---------

- clean GitHub Actions support (`f3b572e <https://github.com/mzdun/proj-flow/commit/f3b572e87168cbb4758742b0f28dc692887603dc>`_)


`0.3.1 <https://github.com/mzdun/proj-flow/compare/v0.3.0...v0.3.1>`_ (2025-01-26)
==================================================================================

Bug Fixes
---------

- downgrade required python (`4eb14b9 <https://github.com/mzdun/proj-flow/commit/4eb14b92eb514adc1a8405bf58be22157cf7c8ae>`_)


`0.3.0 <https://github.com/mzdun/proj-flow/compare/v0.2.0...v0.3.0>`_ (2025-01-26)
==================================================================================

New Features
------------

- add application icon (`7e42a1c <https://github.com/mzdun/proj-flow/commit/7e42a1cb05894d12aadb418b20b6733148e3e136>`_)
- add Makefile rule list (`1af5ba3 <https://github.com/mzdun/proj-flow/commit/1af5ba3ce3f323700134132da55479cf5c6cf364>`_)
- look into .flow/extensions (`fe3741f <https://github.com/mzdun/proj-flow/commit/fe3741f46ae4e20baba286dbec5f8eccdad8941c>`_)
- add runs_before to steps (`2d65734 <https://github.com/mzdun/proj-flow/commit/2d65734fda53182875637c641f7de947175c02c1>`_)
- move config dirs inside .flow (`db4e406 <https://github.com/mzdun/proj-flow/commit/db4e4063bac0ccfd4b8f3ef481a2407ce02c6ffc>`_)
- return the WIX support (`b81011b <https://github.com/mzdun/proj-flow/commit/b81011bbb00ddd3bb34dd5918e9aa46342ab239e>`_)

Bug Fixes
---------

- copy attributes from layers (`7e2ea63 <https://github.com/mzdun/proj-flow/commit/7e2ea637ffe6db855fca5d3a09eb395b8e8d7d62>`_)
- ignore signature, if it exists (`9b21854 <https://github.com/mzdun/proj-flow/commit/9b218544514edf5e6b9e881062c0e013c7fdeb80>`_)


`0.2.0 <https://github.com/mzdun/proj-flow/commits/v0.2.0>`_ (2025-01-22)
=========================================================================

New Features
------------

- use win32 signtool on exes and msis (`98c1162 <https://github.com/mzdun/proj-flow/commit/98c11629a7115b9d343374bb14f6fa23f92e6192>`_)
- add list command (`4ab8ec9 <https://github.com/mzdun/proj-flow/commit/4ab8ec9853c1bc19c495dc4e52190f9603ad6c09>`_)
- add flow helpers in project root (`18c0afa <https://github.com/mzdun/proj-flow/commit/18c0afaa36067d31d46394370e737fb277e0f660>`_)
- add store steps (`e3e20e6 <https://github.com/mzdun/proj-flow/commit/e3e20e6a4522218bf9e1602dea4f2862bdb44cfb>`_)
- add cpack step (`9698c8f <https://github.com/mzdun/proj-flow/commit/9698c8f3d53af42bcc1811e185db00e3165cf6e3>`_)
- add system command (`b17e6b4 <https://github.com/mzdun/proj-flow/commit/b17e6b4223d3f96641273f453161af6b7620189c>`_)
- add ctest step (`2f7d32c <https://github.com/mzdun/proj-flow/commit/2f7d32c3bec375517edb8acea2301ebdaaee8a8f>`_)

Bug Fixes
---------

- bring back path re-writing on Windows (`8509f96 <https://github.com/mzdun/proj-flow/commit/8509f96fac75ad289b2c8f60a66ece5048cd22ae>`_)


