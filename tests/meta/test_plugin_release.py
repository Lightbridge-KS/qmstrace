"""Each tag selects one manifest and changelog; no publication occurs in these checks."""

import os
import runpy
import subprocess
import tomllib
from pathlib import Path

import pytest
from packaging.version import Version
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
def test_release_notes_follow_the_selected_manifest(
    package, prefix, manifest, tmp_path, monkeypatch
):
    prepare = runpy.run_path("scripts/release_metadata.py")["prepare"]
    # Keep checking real changelogs whenever a distribution has a release version.
    version = tomllib.loads(Path(manifest).read_text())["project"]["version"]
    if Version(version).is_devrelease:
        with pytest.raises(ValueError, match="manifest release version"):
            prepare(prefix + version)
    else:
        actual, stated, notes = prepare(prefix + version)
        assert (actual, stated) == (package, version)
        assert notes.strip() and "## [Unreleased]" not in notes

    # Exercise both paths even while the host and plugins are on different schedules.
    monkeypatch.chdir(tmp_path)
    path = Path(manifest)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.with_name("CHANGELOG.md").write_text(
        "## [Unreleased]\nFuture work\n## [1.2.3.dev0]\nPreview\n## [1.2.3]\nStable notes\n"
    )
    path.write_text('[project]\nversion = "1.2.3"\n')
    assert prepare(prefix + "1.2.3") == (package, "1.2.3", "Stable notes\n")
    with pytest.raises(ValueError, match="manifest release version"):
        prepare(prefix + "1.2.4")
    with pytest.raises(ValueError, match="manifest release version"):
        prepare(prefix + "1.2.3.dev0")
    path.write_text('[project]\nversion = "1.2.3.dev0"\n')
    with pytest.raises(ValueError, match="manifest release version"):
        prepare(prefix + "1.2.3.dev0")


@pytest.mark.parametrize(
    "current,expected",
    [("1.2.9", "1.2.10.dev0"), ("1.2.3.dev0", "1.2.3.dev1"), ("1.2.3.dev9", "1.2.3.dev10")],
)
def test_wheel_fixture_is_a_newer_development_build(current, expected):
    successor = runpy.run_path("tests/check_plugin_wheels.py")["successor_version"]
    assert successor(current) == expected
    assert Version(expected) > Version(current)
