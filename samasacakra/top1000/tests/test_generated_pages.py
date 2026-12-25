"""Freshness gates for generated pages that had none (infra defect 2).

Each generator renders into a temporary folder (never into the tree: gates run
concurrently) and every file it writes must equal the committed one. CRLF is
normalised to LF, so CRLF checkouts compare equal.
"""

import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "samasacakra"))

import build_pilot


def lf_bytes(path):
    return path.read_bytes().replace(b"\r\n", b"\n") if path.is_file() else None


def assert_fresh(out_root, required, generator):
    rendered = {p.relative_to(out_root).as_posix(): p for p in out_root.rglob("*") if p.is_file()}
    assert required <= rendered.keys(), f"{generator} no longer writes {required - rendered.keys()}"
    # report names only: pytest's diff of two half-megabyte pages takes minutes
    stale = sorted(rel for rel, p in rendered.items() if lf_bytes(p) != lf_bytes(REPO / rel))
    assert not stale, (f"{stale} diverged from the generator - rerun "
                       f"`python samasacakra/{generator}` instead of hand-editing")


@pytest.fixture(scope="module")
def wheel_out(tmp_path_factory):
    out = tmp_path_factory.mktemp("wheel")
    proc = subprocess.run(
        [sys.executable, str(REPO / "samasacakra" / "build_samasacakra.py"),
         "--out-root", str(out)],
        capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert proc.returncode == 0, proc.stderr
    return out


@pytest.fixture(scope="module")
def pilot_out(tmp_path_factory):
    out = tmp_path_factory.mktemp("pilot")
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(build_pilot, "DOCS", str(out / "docs"))
        build_pilot.build_index()
        build_pilot.build_lessons()
    return out


def test_wheel_outputs_are_generator_output(wheel_out):
    assert_fresh(wheel_out, {"docs/index.html", "samasacakra/samasacakra-wheel.html",
                             "samasacakra/samasacakra-wheel.svg"}, "build_samasacakra.py")


def test_pilot_outputs_are_generator_output(pilot_out):
    assert_fresh(pilot_out, {"docs/uroki/index.html", "docs/paragrafy/index.html"}, "build_pilot.py")
