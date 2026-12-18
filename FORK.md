<!--
SPDX-FileCopyrightText: Contributors to atlite <https://github.com/pypsa/atlite>

SPDX-License-Identifier: CC-BY-4.0
-->

# About this fork

This repository is the Open Energy Transition fork of
[PyPSA/atlite](https://github.com/PyPSA/atlite), used for the AVANGUARD project
(climate projections and hydropower modelling).

It is **not** the official atlite. To use atlite, install the official release.

## Branches

- **`master`**: an exact mirror of `PyPSA/atlite` `master`. Never commit to it
  directly. It is updated with GitHub's "Sync fork" button at least once a week.
- **`avanguard`**: the default branch. All AVANGUARD work is collected here.
  It is protected: changes only arrive through a pull request with one approving
  review and passing tests. After each sync, `master` is merged into `avanguard`
  (merge, not rebase, because the branch is shared).
- **Working branches**: one branch per change, named `fix/…`, `feat/…`,
  `refactor/…`, `test/…` or `docs/…`. Each becomes one pull request into
  `avanguard` and is squash-merged.
  - Start from `master` when the change is meant to go upstream and depends on
    no unmerged change, so the same branch can also be proposed to PyPSA/atlite.
  - Otherwise start from the branch it depends on, or from `avanguard` for
    fork-only changes.

## Pull requests

Each pull request description states:

- its purpose,
- what stays unchanged for current atlite users,
- the test evidence.

Descriptions are written by a person; any longer AI-generated text is marked,
for example in a collapsed `<details>` block.

## Tags

Never push tags of the form `v*.*.*` to this fork: they start the release
workflow. Use reference tags such as `avanguard-2027.01`.

## Changes with respect to upstream

This section lists how `avanguard` differs from `PyPSA/atlite` `master`. Each
pull request that adds a difference adds a bullet here; remove the bullet once
upstream includes the change or the fork drops it. Bullets under "Other changes"
end with their upstream status.

Fork only:

- **Tests run on `avanguard`** (`.github/workflows/test.yaml`): pushes and pull
  requests to `avanguard` start the tests, as for `master`.
- **No nightly test run** (`.github/workflows/test.yaml`): it refreshes the
  cached ERA5 cutouts, which needs CDS credentials that the fork does not have.
- **No tests on macOS** (`.github/workflows/test.yaml`): GitHub does not assign
  macOS runners to the fork, so these jobs were cancelled without running.
  Upstream still tests on macOS.
- **This file** (`FORK.md`).

Other changes:

- **Synthetic test data** (`test/synthetic.py`, `test/test_synthetic.py` and
  fixtures in `test/conftest.py`): one week of synthetic weather, hourly or
  three-hourly, and synthetic river basins, so that tests run without CDS
  credentials. Upstream: not proposed.
