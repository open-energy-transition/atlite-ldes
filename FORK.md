<!--
SPDX-FileCopyrightText: Contributors to atlite <https://github.com/pypsa/atlite>

SPDX-License-Identifier: CC-BY-4.0
-->

# About this fork

This repository is the Open Energy Transition fork of
[PyPSA/atlite](https://github.com/PyPSA/atlite), used for the AVANGUARD project
(climate projections and hydropower modelling).

It is **not** the official atlite. To use atlite, install the official release.

Work follows the [AVANGUARD implementation plan](https://claude.ai/artifact/K988SFWCSkHNRgBMZApLsW).

## Branches

- **`master`**: an exact mirror of `PyPSA/atlite` `master`. Never commit to it
  directly. It is updated with GitHub's "Sync fork" button at least once a week.
- **`avanguard`**: the default branch. All AVANGUARD work is collected here.
  It is protected: changes only arrive through a pull request with one approving
  review and passing tests. After each sync, `master` is merged into `avanguard`
  (merge, not rebase, because the branch is shared).
- **Step branches**: one branch per plan step, named `fix/…`, `feat/…`,
  `refactor/…`, `test/…` or `docs/…`. Each becomes one pull request into
  `avanguard` and is squash-merged.
  - Start from `master` when the step is meant to go upstream and depends on
    no unmerged step, so the same branch can also be proposed to PyPSA/atlite.
  - Otherwise start from the branch it depends on, or from `avanguard` for
    fork-only steps.

## Pull requests

Each pull request description states:

- the plan step it implements (for example "Step A3"),
- its purpose,
- what stays unchanged for current atlite users,
- the test evidence.

Descriptions are written by a person; any longer AI-generated text is marked,
for example in a collapsed `<details>` block.

## Tags

Never push tags of the form `v*.*.*` to this fork: they start the release
workflow. Use reference tags such as `avanguard-m1` or `avanguard-2027.01`.

## Fork-only changes

These changes exist only in this fork and will not be proposed upstream. Expect
them when syncing with `PyPSA/atlite`, and keep them unless the reason no longer
applies.

| Step | File | Change | Why | Remove when |
|---|---|---|---|---|
| A0 | `.github/workflows/test.yaml` | Tests also run on `avanguard`; nightly schedule removed | The fork has no CDS credentials, so the nightly cutout refresh cannot run | The fork gets CDS credentials, or the fork is retired |
| A0 | `.github/workflows/test.yaml` | macOS removed from the test matrix | GitHub does not assign macOS runners to the fork, so these jobs are cancelled; upstream still tests on macOS | macOS runners become available, or the fork is retired |
| A0 | `FORK.md` | This file | Explains the fork | The fork is retired |

## Status of plan steps

| Step | Fork pull request | Upstream pull request or issue | State |
|---|---|---|---|
| A0 | | fork only | in review |
