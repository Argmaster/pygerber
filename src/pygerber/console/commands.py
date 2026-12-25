"""Command line commands of PyGerber."""

from __future__ import annotations

import click

import pygerber
from pygerber.console.gerber import gerber


@click.group("pygerber", invoke_without_command=True)
@click.version_option(version=pygerber.__version__)
@click.pass_context
def main(ctx: click.Context) -> None:
    """Command line interface of PyGerber, python implementation of Gerber X3/X2
    standard with 2D rendering engine.
    """
    if ctx.invoked_subcommand is None:
        click.echo(ctx.get_help())


@main.command("is-language-server-available")
def _is_language_server_available() -> None:
    from pygerber.gerber.language_server.status import (  # noqa: PLC0415
        is_language_server_available,
    )

    if is_language_server_available():
        click.echo("Language server is available.")
    else:
        click.echo("Language server is not available.")


main.add_command(gerber)
