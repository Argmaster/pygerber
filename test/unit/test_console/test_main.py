from __future__ import annotations

import logging
import os
import subprocess
import sys

import pytest
from click.testing import CliRunner

from pygerber.console.commands import main


def test_double_under_main_file() -> None:
    result = subprocess.run(  # noqa: S603
        [sys.executable, "-m", "pygerber"],
        executable=sys.executable,
        env={**os.environ, "COVERAGE_PROCESS_START": ".coveragerc"},
        check=False,
        capture_output=True,
    )

    logging.info(result.stdout.decode())
    logging.error(result.stderr.decode())

    assert b"--version" in result.stdout
    assert b"--help" in result.stdout
    assert result.returncode == 0


@pytest.mark.parametrize(
    ("args", "expected", "exit_code"),
    [
        (["--help"], "--version", 0),
        (["--version"], "version", 0),
        (["is-language-server-available"], "Language server is", 0),
        (["--invalid-option"], "No such option", 2),
    ],
)
def test_main_options(args: list[str], expected: str, exit_code: int) -> None:
    result = CliRunner().invoke(main, args)
    assert result.exit_code == exit_code
    assert expected in result.output
