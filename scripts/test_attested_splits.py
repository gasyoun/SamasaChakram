"""Freshness and cleanliness of drumam/src/attested_splits.js.

Compares the TABLE, not the manifest input hashes: the manifest hashes
drumam.js, so a hash check would fail on every edit to that file.
"""
import json
import unittest
from pathlib import Path

import build_attested_splits as gen

OUT_JS = Path(__file__).resolve().parents[1] / "drumam" / "src" / "attested_splits.js"


def committed_table():
    text = OUT_JS.read_text(encoding="utf-8")
    body = text.split("const ATTESTED_SPLITS = ", 1)[1]
    return json.JSONDecoder().raw_decode(body)[0]


class AttestedSplitsTest(unittest.TestCase):
    def test_no_member_carries_dash_commentary(self):
        bad = {word: pair for word, pair in committed_table().items()
               if any("—" in member for member in pair)}
        self.assertEqual(bad, {})

    def test_committed_table_equals_fresh_build(self):
        self.assertEqual(
            committed_table(), gen.build_table()[0],
            "stale table: run `python scripts/build_attested_splits.py` "
            "and `node scripts/build_drumam.mjs`")


if __name__ == "__main__":
    unittest.main()
