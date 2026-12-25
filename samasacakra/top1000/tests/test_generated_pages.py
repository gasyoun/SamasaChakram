"""Freshness gates for generated pages that had none (infra defect 2).

Each generator renders into a temporary folder (never into the tree: gates run
concurrently) and the committed page must equal that render. Newlines are
normalised by text-mode reading, so CRLF checkouts compare equal.
"""

import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "samasacakra"))

import build_pilot



def assert_fresh(out_root, rel, generator):
    committed = (REPO / rel).read_text(encoding="utf-8")
    rendered = (out_root / rel).read_text(encoding="utf-8")
    # compare a bool: pytest's diff of two half-megabyte pages takes minutes
    fresh = committed == rendered
    assert fresh, (f"{rel} diverged from the generator - rerun "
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


@pytest.mark.parametrize("rel", ["docs/index.html", "samasacakra/samasacakra-wheel.html"])
def test_wheel_page_is_generator_output(wheel_out, rel):
    assert_fresh(wheel_out, rel, "build_samasacakra.py")


@pytest.mark.parametrize("rel", ["docs/uroki/index.html", "docs/paragrafy/index.html"])
def test_pilot_page_is_generator_output(pilot_out, rel):
    assert_fresh(pilot_out, rel, "build_pilot.py")
