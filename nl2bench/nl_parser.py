# Copyright 2024 Mohamed Gaber
# SPDX-License-Identifier: Apache-2.0
# Code partially adapted from Verilog Backend of:
#
# yosys -- Yosys Open SYnthesis Suite
#
# Copyright (C) 2012  Claire Xenia Wolf <claire@yosyshq.com>
#
# Permission to use, copy, modify, and/or distribute this software for any
# purpose with or without fee is hereby granted, provided that the above
# copyright notice and this permission notice appear in all copies.
#
# THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES
# WITH REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF
# MERCHANTABILITY AND FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR
# ANY SPECIAL, DIRECT, INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES
# WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN
# ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF
# OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.

import shlex
from dataclasses import dataclass, field
from pathlib import Path

from pyosys import libyosys as ys


@dataclass
class Instance:
    name: str
    kind: str
    io: dict[str, str] = field(default_factory=dict)


@dataclass
class Port:
    name: str
    direction: str = "Unknown"
    msb: int | None = None
    lsb: int | None = None


@dataclass
class Netlist:
    module: str = ""
    ports: dict[str, Port] = field(default_factory=dict)
    instances: list[Instance] = field(default_factory=list)
    assignments: list[tuple[str, str | int]] = field(default_factory=list)


def _clean_str(id: ys.IdString):
    string_id = id.str()
    string_id = string_id.removeprefix("\\")
    return string_id


def _dump_sigchunk(chunk: ys.SigChunk):
    assert chunk.width == 1, "splitnets did not split this mf net"
    if chunk.is_wire():
        wire_name = _clean_str(chunk.wire.name)
        if chunk.width == chunk.wire.width:
            return wire_name
        else:
            if chunk.wire.upto:
                return f"{wire_name}[{chunk.wire.width - (chunk.offset - 1) + chunk.wire.start_offset}]"
            else:
                return f"{wire_name}[{chunk.offset + chunk.wire.start_offset}]"
    else:
        state = chunk.data[0]
        if state == ys.State.S1:
            return "__NL2BENCH_HI__"
        else:
            return "__NL2BENCH_LO__"


def _dump_sigbit(bit: ys.SigBit):
    if bit.is_wire():
        if bit.wire.width == 1:
            return _clean_str(bit.wire.name)
        else:
            return f"{_clean_str(bit.wire.name)}[{bit.offset}]"
    else:
        assert bit.data in [ys.State.S1, ys.State.S0], "unknown constants not supported"
        if bit.data == ys.State.S1:
            return 1
        elif bit.data == ys.State.S0:
            return 0


def parse(verilog_netlist: Path):
    d = ys.Design()
    ys.run_pass(f"read_verilog {shlex.quote(str(verilog_netlist))}", d)
    ys.run_pass("hierarchy -auto-top", d)
    ys.run_pass("flatten", d)
    ys.run_pass("splitnets", d)
    ys.run_pass("opt_clean -purge", d)
    ys.run_pass("setundef -zero -undriven", d)

    ys_module = d.top_module()

    ports: dict[str, Port] = {
        # just to keep declaration order
        _clean_str(port): Port(name=_clean_str(port))
        for port in ys_module.ports
    }

    for wire_idstr in ys_module.wires_:
        wire = ys_module.wire(wire_idstr)
        if wire.port_id == 0:
            continue
        port_name = _clean_str(wire.name)

        msb = None
        lsb = None
        upto = wire.upto == 1
        offset = wire.start_offset
        width = wire.width
        if width > 1:
            msb = offset + width - 1
            lsb = offset
            if upto:
                msb, lsb = lsb, msb
        ports[port_name] = Port(
            port_name,
            "input" if wire.port_input else "output",
            msb,
            lsb,
        )

    assignments: list[tuple[str, int | str]] = [
        ("__NL2BENCH_HI__", 1),
        ("__NL2BENCH_LO__", 0),
    ]
    for conn_from, conn_to in ys_module.connections_:
        for i in range(conn_from.size()):
            bit_from = conn_from.extract(i).as_bit()
            bit_to = conn_to.extract(i).as_bit()
            assignments.append((_dump_sigbit(bit_from), _dump_sigbit(bit_to)))

    instances: list[Instance] = []
    for cell_idstr in ys_module.cells_:
        cell = ys_module.cell(cell_idstr)
        instance_io = {}
        for port_idstr, spec in cell.connections_.items():
            instance_io[_clean_str(port_idstr)] = _dump_sigchunk(spec.as_chunk())
        cell_name = _clean_str(cell.name)
        cell_type = _clean_str(cell.type)
        instances.append(Instance(cell_name, cell_type, instance_io))

    return Netlist(_clean_str(ys_module.name), ports, instances, assignments)
