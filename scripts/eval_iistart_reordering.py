#!/usr/bin/env python3
"""SC-H13: II_START position vs. translation clause reordering (Kendall's tau).

Reads `klammerdiagramm/*.json` (`II_START`, `tokens`) and
`teaching-pack/example_pack_manifest.json` (`aligned_translation`),
and compares token-to-gloss order alignment between:
  - non-final head (II_START < len(tokens) - 1)
  - final head / right-branching (II_START == len(tokens) - 1)
"""

from __future__ import annotations

import json
import re
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = REPO_ROOT / "teaching-pack" / "example_pack_manifest.json"


def _kendall_tau(order: list[int]) -> float:
    n = len(order)
    if n < 2:
        return 1.0
    concordant = 0
    discordant = 0
    for i in range(n):
        for j in range(i + 1, n):
            if order[i] < order[j]:
                concordant += 1
            elif order[i] > order[j]:
                discordant += 1
    total = concordant + discordant
    return (concordant - discordant) / total if total else 1.0


def _token_gloss_order(tokens: list[str], trans_text: str) -> list[int]:
    """Approximate position of each Sanskrit token's stem/substring in translation."""
    low = trans_text.lower()
    positions: list[tuple[int, int]] = []
    for idx, tok in enumerate(tokens):
        stem = re.sub(r"[ḥṃaāiīuū]$", "", tok.lower())
        pos = low.find(stem[:4]) if len(stem) >= 4 else low.find(stem)
        positions.append((pos if pos >= 0 else 10**6 + idx, idx))
    return [idx for _, idx in sorted(positions)]


def main() -> None:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    approved = [e for e in manifest.get("examples", []) if e.get("review_status") == "approved"]

    non_final: list[float] = []
    final_head: list[float] = []

    for ex in approved:
        cfg_rel = ex.get("provenance", {}).get("config", "")
        if not cfg_rel:
            continue
        cfg_path = REPO_ROOT / cfg_rel
        if not cfg_path.exists():
            continue
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        tokens = cfg.get("tokens", [])
        ii_start = cfg.get("II_START")
        if not tokens or ii_start is None:
            continue
        trans = ex.get("aligned_translation", {}).get("text", "")
        tau = _kendall_tau(_token_gloss_order(tokens, trans))
        if ii_start < len(tokens) - 1:
            non_final.append(tau)
        else:
            final_head.append(tau)

    def _mean(xs: list[float]) -> float:
        return sum(xs) / len(xs) if xs else 0.0

    print("# SC-H13: II_START Position vs. Translation Reordering (Kendall's tau)")
    print(f"Non-final head (II_START < len-1): n={len(non_final)} | mean tau = {_mean(non_final):.4f}")
    print(f"Final head     (II_START == len-1): n={len(final_head)} | mean tau = {_mean(final_head):.4f}")


if __name__ == "__main__":
    main()
