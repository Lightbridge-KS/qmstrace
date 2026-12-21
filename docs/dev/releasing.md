---
summary: Release the host or a language plugin from its own manifest and changelog. Push one annotated tag per package. CI drafts the GitHub release and a maintainer publishes it.
read_when:
  - cutting a release, or changing the release workflow
  - bumping the version in pyproject.toml
  - deciding how a repo using qmstrace installs or upgrades it
---

# Releasing qmstrace

Each distribution has a GitHub release with one wheel and its own changelog section.
The [installation guide](../../contents/how-to/install.md) explains how to install
the host and selected language wheels together. The release workflow publishes no
packages to an index.

| Distribution | Directory with `pyproject.toml` and `CHANGELOG.md` | Annotated tag |
| --- | --- | --- |
| Host | Repository root | `vX.Y.Z` |
| Python and pytest | `packages/qmstrace-lang-python` | `qmstrace-lang-python-vX.Y.Z` |
| C#, Razor and xUnit | `packages/qmstrace-lang-csharp` | `qmstrace-lang-csharp-vX.Y.Z` |

Each manifest owns its version. The workflow rejects a tag that does not match the
selected manifest. A plugin can ship without changing the host version.
These release tags do not match the project's `baseline/requirements/<n>` pattern.

## Steps

Run `just sync` in each release or development checkout before running the checks below.
It installs the workspace and fetches the examples submodule required by `just dry`.

1. **Prepare a release PR.** For each selected package, set the release version in
   its manifest and move its changes under `## [X.Y.Z] - YYYY-MM-DD`. Leave
   `## [Unreleased]` empty above it. Update the comparison links and install pins.
   Run `uv lock` if a manifest changed and `uv lock --check` from the repository root.
   Preview each tag with `uv run python scripts/release_metadata.py TAG --notes NOTES --output METADATA`.
   Substitute the exact tag and two temporary output paths. Check the notes and wheel
   filename. Run `just prepare-wheelhouse`, then `just dry`. Test the selected wheels
   together in a fresh environment.

   Run both strict checks from the candidate root. Use a local
   [workspace map](../../contents/how-to/use-a-workspace-map.md) with project `QMT`,
   ledger role `ledger` and entries for `ledger` and `qmstrace`. Bind the latter to this
   checkout. The ledger's default sibling path can point at another worktree.
   Replace `MAP` and `LEDGER` below with the absolute paths to the map file and the
   mapped ledger root. This keeps the same map selected after `-C`.

    ```sh
    git rev-parse HEAD
    git status --short
    git -C "LEDGER" rev-parse HEAD
    git -C "LEDGER" status --short
    uv run qmstrace --workspace "MAP" paths
    uv run qmstrace --workspace "MAP" -C "LEDGER" paths
    ```

   Confirm the candidate changes, the clean ledger revision with the accepted requests
   and both map bindings. Stop if either checkout is wrong or unavailable. The checks
   read working trees. Record the revisions and any pending changes with the results.

    ```sh
    uv run qmstrace --workspace "MAP" check --strict
    uv run qmstrace --workspace "MAP" -C "LEDGER" ledger check --strict
    ```

2. **Merge after review.** Record the merge commit and confirm CI passed on that commit,
   including the native Windows and installed-wheel jobs.
3. **Tag the verified commit.** Replace `TAG` with a name from the table and
   `MERGE_COMMIT` with the full Git commit ID from step 2. Fetch from the project's
   remote (here `origin`) and confirm that `main` contains that commit. Stop if either
   command fails.

    ```sh
    git fetch origin main
    git merge-base --is-ancestor MERGE_COMMIT FETCH_HEAD
    ```

   Repeat the following commands for each selected distribution at that same commit.

    ```sh
    git tag -a TAG MERGE_COMMIT -m "Release TAG"
    git push origin refs/tags/TAG
    ```

4. **Review the drafts.** The [release workflow](../../.github/workflows/release.yml)
   runs CI for each tag and drafts one release per distribution. The draft job checks
   out the event commit with full history. Checking out the event tag directly can
   replace the runner's local tag object with a commit. Before building, the job
   verifies that the tag is annotated and that both its target and `HEAD` match
   the event commit. Check the commit, notes and attached wheel for each draft.
   For coordinated releases, verify the complete set before a maintainer publishes them.
5. **Move development forward in a separate PR.** After a host release, set the
   next host development version and run `uv lock`. Keep plugin version decisions
   independent. Run `uv lock --check`, `just prepare-wheelhouse`, `just dry` and both
   strict checks before merging. The wheel tests build temporary successors for
   upgrade checks. Test the development host separately with the published plugin
   wheels from the installation guide. Only stable releases get a tag or a release
   metadata preview.

**A patch from `main`.** When everything on `main` since the last release may ship —
`git log vX.Y.Z..main` lists it — a patch is cut from `main` with the same steps: step 1
sets `X.Y.Z+1` over the `.dev0` version, and step 5 sets that `.dev0` version back. When
`main` also holds work that must not ship yet, a patch needs a branch from the tag instead;
that path is not set up.

If the workflow fails, identify which distribution failed. For a tag check failure,
substitute the exact tag for `TAG` and run `git ls-remote --tags origin 'refs/tags/TAG' 'refs/tags/TAG^{}'`.
Expect two rows for an annotated release tag. The first names the tag object and the
`^{}` row must match the verified merge commit. If either check fails, stop and
investigate. If both match, inspect the checkout logs before retrying. A runner's
local ref can differ from the remote tag. Rerunning an old workflow uses its original
revision, so a later workflow fix on `main` will not repair that run.

Retry a transient failure on the same tag after checking for an existing draft.
If the source needs a fix, follow the refresh procedure below. A published release's
tag is never moved.

**Refreshing an unpublished candidate.** Additional merged work needs a release-refresh PR
that updates the version's existing CHANGELOG section and repeats candidate verification.
After that PR merges and its merge CI passes, explicit rebuild authorization permits removing
the obsolete draft and local/remote tag and pushing a new annotated tag at that exact commit.
Remove the old draft before pushing: the workflow creates a draft rather than replacing one.
Recheck that the release is still unpublished before removing anything. Review the replacement
CI wheel and notes before publication; a refresh PR alone changes neither tag nor draft.
