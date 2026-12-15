#!/usr/bin/env python3
"""Single source of truth for every verification gate (retro 15-12-2026).

Both entry points run this exact list, fail-fast, in order:

  - local:  `just check` (justfile recipe is a thin wrapper around this file)
  - CI:     .github/workflows/pytest.yml step "Run tests and verification gates"

Before this file there were two copies of the list (justfile + inline CI
steps) and they drifted: the justfile pointed pytest at a nonexistent
test file while CI stayed green running a different set under the same
check name. A python runner (not a `just` binary in CI) keeps the
single-source property without a tool-install step: on the GitHub
ubuntu runner `taiki-e/install-just-action` did not resolve
(PR #143, "repository not found"), and `just` is not preinstalled.

Stdlib only. Each gate is an argv list; `sys.executable` pins the
interpreter that launched this script (CI python 3.11, local python).
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

PY = sys.executable
GATES: list[list[str]] = [
    [PY, "-m", "pytest", "samasacakra/top1000/tests", "scripts/test_eval_sandhi_split.py", "-q"],
    [PY, "scripts/eval_sandhi_split.py"],
    [PY, "samasacakra/check_quiz.py"],
    [PY, "samasacakra/check_frequency.py"],
    [PY, "samasacakra/check_frequency.py", "--selftest"],
    [PY, "samasacakra/top1000/check_top1000.py"],
    [PY, "samasacakra/top1000/check_rules.py"],
    [PY, "klammerdiagramm/check_historical_plate.py"],
    ["node", "scripts/build_drumam.mjs", "--check"],
    ["node", "scripts/build_trainer.mjs", "--check"],
    ["node", "drumam/tests/clickthrough.test.mjs"],
    ["node", "drumam/tests/trainer.test.mjs"],
    [PY, "scripts/check_route_pilot.py"],
    [PY, "samasacakra/top1000/check_scharf_receipt.py"],
]


def main() -> int:
    for i, cmd in enumerate(GATES, 1):
        print(f"[{i}/{len(GATES)}] $ {' '.join(cmd)}", flush=True)
        rc = subprocess.run(cmd, cwd=REPO_ROOT).returncode
        if rc != 0:
            print(f"FAIL gate {i}/{len(GATES)} exited {rc}: {' '.join(cmd)}", file=sys.stderr)
            return rc
    print(f"all {len(GATES)} gates green")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
