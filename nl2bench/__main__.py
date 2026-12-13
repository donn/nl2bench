# Copyright 2024 Mohamed Gaber
# SPDX-License-Identifier: Apache-2.0
from collections.abc import Iterable
from pathlib import Path

import click

from .nl2bench import verilog_netlist_to_bench


@click.command()
@click.option(
    "-o", "--output", default=None, help="If not set, replacing .v with .bench"
)
@click.option(
    "-l",
    "--lib-file",
    "lib_files",
    multiple=True,
    type=click.Path(file_okay=True, exists=True),
)
@click.option(
    "-b",
    "--bypassing",
    "bypassed_ports",
    multiple=True,
    type=str,
)
@click.option(
    "--msb-first/--lsb-first",
    default=False,
    type=bool,
)
@click.argument(
    "netlist_in",
    type=click.Path(file_okay=True, exists=True),
)
def cli(
    output: str,
    netlist_in: str,
    bypassed_ports: Iterable[str],
    lib_files: Iterable[str],
    msb_first: bool,
):
    if output is None:
        output = netlist_in
        output = output.removesuffix(".v")
        output = f"{output}.bench"
    with open(output, "w", encoding="utf8") as f:
        verilog_netlist_to_bench(
            Path(netlist_in),
            lib_files,
            f,
            bypass_ios=set(bypassed_ports),
            msb_first=msb_first,
        )
    print(f"Successfully saved to {output}.")


if __name__ == "__main__":
    cli()
