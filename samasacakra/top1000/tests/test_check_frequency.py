"""H8752 — the structured frequency canary is wired into the suite.

`samasa-cakra/check_frequency.py` is the single command that proves the five
measured rows of docs/chastotnosti/index.html match pilot_data.json exactly
(tag set, count, share, rank, scope) and that the page regenerates byte for
byte. These tests keep the canary itself honest:

  * the committed page passes every check (exit 0);
  * --selftest refuses all six mutations (wrong share, extra row, missing
    row, an estimate carrying a band, wrong denominator, wrong corpus N)
    and passes the
    unmutated control — a
    canary that cannot fail is not a gate.
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "samasacakra" / "check_frequency.py"


def _run(*args):
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def test_the_page_passes_every_frequency_check():
    proc = _run()
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "frequency checks pass" in proc.stdout


def test_selftest_refuses_every_mutation_and_passes_the_control():
    proc = _run("--selftest")
    assert proc.returncode == 0, proc.stdout + proc.stderr
    lines = proc.stdout.splitlines()
    refused = [ln for ln in lines if ln.startswith("PASS  refused:")]
    # Six mutations since unit A3: the five H8752 originals + wrong corpus N
    # (the corpus-population parse-back check added in SC_H5, 16-12-2026).
    assert len(refused) == 6, proc.stdout
    assert any("wrong corpus N" in ln for ln in refused), proc.stdout
    assert any(ln.startswith("PASS  control:") for ln in lines), proc.stdout
    assert "selftest: PASS" in proc.stdout
