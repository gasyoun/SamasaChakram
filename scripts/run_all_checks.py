#!/usr/bin/env python3
"""Single source of truth for every verification gate (retro 15-12-2026).

Both entry points run this exact list:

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

Execution (optimisation pass 15-12-2026, issue #150): gates are
independent read-only checks, so they run concurrently (default
--jobs 4) instead of sequentially; every gate always runs and every
failure is reported (exit code = first failing gate's, in list order).
Per-gate output is buffered and printed as one intact block per gate
as it finishes, headed by gate index, status and wall duration.
`--serial` (or `--jobs 1`) restores one-at-a-time execution for
bisecting a slow or flaky gate. Gate semantics are unchanged: same
list, same commands, same pass/fail per gate.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

PY = sys.executable
GATES: list[list[str]] = [
    [PY, "-m", "pytest", "samasacakra/top1000/tests", "scripts/test_eval_sandhi_split.py", "scripts/test_eval_samasachakram.py", "scripts/test_eval_iistart_reordering.py", "scripts/test_eval_lexicon_density.py", "scripts/test_atlas_comparisons.py", "scripts/test_atlas_lexicon.py", "scripts/test_stats.py", "scripts/test_eval_acl_diagnostics.py", "scripts/test_croissant_and_shape4.py", "scripts/test_eval_drumam_ood_hints.py", "scripts/test_para_subtype_links.py", "scripts/test_sittings.py", "scripts/test_check_example_pack.py", "scripts/test_attested_splits.py", "scripts/test_precommit_drumam.py", "scripts/test_m3_core8_bank.py", "-q"],
    [PY, "scripts/eval_sandhi_split.py"],
    [PY, "samasacakra/check_quiz.py"],
    [PY, "samasacakra/check_frequency.py"],
    [PY, "samasacakra/check_frequency.py", "--selftest"],
    [PY, "samasacakra/top1000/check_top1000.py"],
    [PY, "samasacakra/top1000/check_rules.py"],
    [PY, "klammerdiagramm/check_historical_plate.py"],
    ["node", "scripts/build_drumam.mjs", "--check"],  # both pages (TARGETS: index + trainer); duplicate build_trainer.mjs retired (GTD ZLP, issue #165)
    ["node", "scripts/hint_coverage_dashboard.mjs", "--check"],  # retro 16-12-2026 candidate 3: W1.4 report parity with the committed page
    ["node", "drumam/tests/clickthrough.test.mjs"],
    ["node", "drumam/tests/trainer.test.mjs"],
    ["node", "drumam/tests/m3_workflow.test.mjs"],
    ["node", "drumam/tests/attested_splits.test.mjs"],
    [PY, "scripts/check_route_pilot.py"],
    [PY, "samasacakra/top1000/check_scharf_receipt.py"],
    [PY, "scripts/check_example_pack.py"],
    [PY, "samasacakra/check_pilot.py"],
    [PY, "samasacakra/check_assessment.py"],
    ["node", "scripts/check_didactics_proto.mjs"],
    ["node", "drumam/tests/security_and_bloat.test.mjs"],
    [PY, "scripts/check_repo_truth.py"],
]


def _run_one(item: tuple[int, list[str]]) -> tuple[int, list[str], int, float, str, str]:
    i, cmd = item
    t0 = time.perf_counter()
    proc = subprocess.run(
        cmd, cwd=REPO_ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace"
    )
    return i, cmd, proc.returncode, time.perf_counter() - t0, proc.stdout, proc.stderr


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run all verification gates (single source; see module docstring).")
    parser.add_argument("--jobs", type=int, default=4, help="concurrent gates (default 4)")
    parser.add_argument("--serial", action="store_true", help="run one gate at a time")
    args = parser.parse_args(argv)
    jobs = 1 if args.serial else args.jobs
    if jobs < 1:
        parser.error("--jobs must be >= 1")

    # Retro 16-12-2026, candidate 4: AGENTS.md hand-states the gate count
    # ("the same N gates as local `just check`") and it drifted 13 -> 14
    # within hours of being written (#149/#151/#166). Fail here, in the
    # runner CI executes, instead of trusting the prose.
    agents_path = REPO_ROOT / "AGENTS.md"
    agents_text = agents_path.read_text(encoding="utf-8") if agents_path.exists() else ""
    count_match = re.search(r"same (\d+) gates", agents_text)
    if count_match is None or int(count_match.group(1)) != len(GATES):
        stated = count_match.group(1) if count_match else "absent"
        print(
            f"FAIL AGENTS.md gate count ({stated}) != len(GATES) ({len(GATES)}); "
            "update the AGENTS.md CI line (retro 16-12-2026)",
            file=sys.stderr,
        )
        return 2

    total = len(GATES)
    results: dict[int, tuple[list[str], int, float, str, str]] = {}
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        futures = {pool.submit(_run_one, (i, cmd)): i for i, cmd in enumerate(GATES, 1)}
        for fut in as_completed(futures):
            i, cmd, rc, dur, out, err = fut.result()
            results[i] = (cmd, rc, dur, out, err)
            status = "OK" if rc == 0 else f"FAIL rc={rc}"
            print(f"[{i}/{total}] {status} {dur:.1f}s $ {' '.join(cmd)}", flush=True)
            if out:
                print(out, end="" if out.endswith("\n") else "\n", flush=True)
            if err:
                print(err, file=sys.stderr, end="" if err.endswith("\n") else "\n", flush=True)

    failures = [i for i in sorted(results) if results[i][1] != 0]
    if failures:
        print(f"FAIL {len(failures)}/{total} gate(s) failed: {failures}", file=sys.stderr)
        return results[failures[0]][1]
    print(f"all {total} gates green")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
