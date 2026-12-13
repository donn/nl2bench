import gzip
import subprocess

import pytest

from nl2bench.nl2bench import verilog_netlist_to_bench


@pytest.mark.parametrize(
    ("scl", "design"),
    [
        ("osu035", "s298"),
        ("osu035", "spm"),
        ("osu035", "aes128"),
        ("sky130_fd_sc_hd", "picorv32"),
    ],
)
def test_basic(
    scl,
    design,
):
    design_dir = pytest.test_root / "designs" / design / scl
    netlist = design_dir / "nl.v.gz"
    expected = design_dir / "nl.bench.gz"
    lib = pytest.test_root / "tech" / f"{scl}.lib"

    runs_dir = pytest.test_root / "runs"
    run_dir = runs_dir / f"{design}_{scl}"
    run_dir.mkdir(parents=True, exist_ok=True)

    expected_x = run_dir / "expected.bench"
    with gzip.open(expected, "rb") as f_in, open(expected_x, "wb") as f_out:
        f_out.write(f_in.read())

    got = run_dir / "got.bench"

    with open(got, "w") as f:
        verilog_netlist_to_bench(netlist, [lib], f)
        f.flush()
        subprocess.check_call(["quaigh", "equiv", expected_x, f.name])
