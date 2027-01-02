# Roadmap

- [x] GitHub setup
- [x] Auto-release
- [x] Breaking change works
- [x] `chmod +x`, but on Windows
- [x] `./flow github release --retract`, retract a release, if chore commit is at HEAD
- [ ] bug_report's `version.options`: change to
  1. Current (vX.Y.Z)
  2. Previous (vX.Y-1.Z)
  3. Older, than vX.Y-1.Z
- [ ] New GitHub YAMLs in template
- [x] Move the GitHub actions to current major versions, both in the template and in this
      repo: `actions/*@v7` (`download-artifact@v8`); needed by SHA-256 repositories
- [ ] Update `super-linter` in the template from v5 to v8.5.0, with the settings and
      permissions taken from `mzdun/cov`
- [ ] Back-port the modernized environment from `mzdun/cov` to the template: go through the
      differences in `.github/workflows`, `.flow` and CMake files, e.g. newer GCC, Clang,
      CMake, Python and clang-format, with the versions kept in one place in `build.yml`
- [ ] GitHub bootstrap action
- [ ] Tests
- [ ] `proj-flow init <lang> --update`
- [ ] C++
  - [x] Update package dependencies in Conan / default to CMake 4+
  - [x] Allow for `libs/` vs `src/`/`include/`
  - [x] `.github/ISSUE_TEMPLATE` to YAML
  - [x] Fix Conan cache directory
  - [ ] Overall refresh the template
  - [x] Icons extension uses "wall" as package name
  - [x] `find_package(GTest REQUIRED)` duplicated
