"""The example projects — a checkout of qmstrace-examples, pinned as a Git submodule.

The manual's tutorials include their files and their output from `tests/fixtures/examples/`.
The load-bearing claims, each pinned by a test:

1. The checkout is there. A clone that has not fetched the submodule fails here, with the
   command that fetches it — it never skips, so the dry gate cannot pass without the examples.
2. Every finished example passes the gate on the engine under test. Only the exit code is
   judged: what each command prints is the examples repo's to check, against the release it pins.
"""

import shutil
from collections.abc import Callable
from pathlib import Path

import pytest
from typer.testing import CliRunner

from qmstrace.cli import app

EXAMPLES = Path(__file__).parents[1] / "fixtures" / "examples"
FETCH = "tests/fixtures/examples is not checked out. Fix: git submodule update --init"
# An example that starts from existing code keeps its traced repo in `finished/`.
FINISHED = sorted(p.parent.name for p in EXAMPLES.glob("*/finished"))
runner = CliRunner()


def test_the_examples_are_checked_out() -> None:
    assert (EXAMPLES / "pins.toml").is_file(), FETCH
    assert FINISHED, FETCH


@pytest.mark.parametrize("example", FINISHED)
def test_a_finished_example_passes_the_gate(
    example: str, tmp_path: Path, make_repo: Callable[[Path], Path]
) -> None:
    leftovers = shutil.ignore_patterns(".venv", "__pycache__", ".pytest_cache", "report.xml")
    repo = shutil.copytree(EXAMPLES / example / "finished", tmp_path / example, ignore=leftovers)
    result = runner.invoke(app, ["-C", str(make_repo(repo)), "check", "--strict"])
    assert result.exit_code == 0, result.output
