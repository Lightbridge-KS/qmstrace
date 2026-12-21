"""Each tag selects one manifest and changelog; no publication occurs in these checks."""

import os
import runpy
import subprocess
import tomllib
from pathlib import Path

import pytest
from ruamel.yaml import YAML


@pytest.fixture
def draft_steps():
    workflow = YAML(typ="safe").load(Path(".github/workflows/release.yml"))
    return workflow["jobs"]["draft"]["steps"]


def test_draft_checks_out_the_event_commit_and_preserves_tag_objects(draft_steps):
    checkout = next(s for s in draft_steps if s.get("uses", "").startswith("actions/checkout@"))
    assert checkout["with"].get("ref") == "${{ github.sha }}"
    assert checkout["with"]["fetch-depth"] == 0
    guard = next(s for s in draft_steps if s.get("id") == "verify-tag")
    metadata = next(s for s in draft_steps if s.get("id") == "release")
    assert draft_steps.index(checkout) < draft_steps.index(guard) < draft_steps.index(metadata)


@pytest.mark.skipif(os.name == "nt", reason="The release guard uses a POSIX shell")
def test_release_guard_requires_an_annotated_tag_and_matching_head(
    draft_steps, make_repo, tmp_path
):
    guard = next(s for s in draft_steps if s.get("id") == "verify-tag")
    assert guard["shell"] == "sh"
    (tmp_path / "file").write_text("fixture")
    repo = make_repo(tmp_path)

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=repo, text=True).strip()

    event = git("rev-parse", "HEAD")

    def verify(tag):
        return subprocess.run(
            ["sh", "-e", "-c", guard["run"]],
            cwd=repo,
            env={**os.environ, "GITHUB_REF": f"refs/tags/{tag}", "GITHUB_SHA": event},
            capture_output=True,
        ).returncode

    git("tag", "-a", "v1", "-m", "release")
    git("tag", "lightweight")
    assert verify("v1") == 0
    assert verify("lightweight") != 0
    assert verify("missing") != 0

    git("commit", "--allow-empty", "-qm", "another commit")
    git("tag", "-a", "v2", "-m", "another release")
    assert verify("v1") != 0  # wrong checkout
    git("checkout", "-q", "--detach", event)
    assert verify("v2") != 0  # wrong tag target
    assert verify("v1") == 0


@pytest.mark.parametrize(
    "package,prefix,manifest",
    [
        ("qmstrace", "v", "pyproject.toml"),
        (
            "qmstrace-lang-python",
            "qmstrace-lang-python-v",
            "packages/qmstrace-lang-python/pyproject.toml",
        ),
        (
            "qmstrace-lang-csharp",
            "qmstrace-lang-csharp-v",
            "packages/qmstrace-lang-csharp/pyproject.toml",
        ),
    ],
)
def test_release_notes_follow_the_selected_manifest(package, prefix, manifest):
    version = tomllib.loads(Path(manifest).read_text())["project"]["version"]
    tag = prefix + version
    prepare = runpy.run_path(str(Path("scripts/release_metadata.py")))["prepare"]
    actual, stated, notes = prepare(tag)
    assert (actual, stated) == (package, version)
    assert notes.strip() and "## [Unreleased]" not in notes
    with pytest.raises(ValueError):
        prepare(tag + ".wrong")
