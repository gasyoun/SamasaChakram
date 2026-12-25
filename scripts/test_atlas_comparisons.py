"""Offline contract for the wheel's comparative atlas (Month-2 complete: 58/174)."""
import ast
import copy
import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WHEEL = ROOT / "samasacakra"
PACK = ROOT / "teaching-pack"


def json_declaration(html, name):
    marker = f"const {name} = "
    assert html.count(marker) == 1, f"expected one {name} declaration"
    return json.JSONDecoder().raw_decode(html.split(marker, 1)[1])[0]


class AtlasComparisonsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # The wheel generator writes pages at top level. Exercise its actual
        # pure validator without importing or rerunning the generator here.
        path = WHEEL / "build_samasacakra.py"
        src = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        fn, = [node for node in src.body
               if isinstance(node, ast.FunctionDef) and node.name == "atlas_pilot_payload"]
        scope = {"re": re}
        exec(compile(ast.Module(body=[fn], type_ignores=[]), str(path), "exec"), scope)
        cls.build = staticmethod(scope[fn.name])
        cls.config = json.loads((WHEEL / "atlas_comparisons.json").read_text(encoding="utf-8"))
        cls.pack = json.loads((PACK / "example_pack_manifest.json").read_text(encoding="utf-8"))
        cls.pack_lines = (PACK / "EXAMPLE_PACK.md").read_text(encoding="utf-8").splitlines()
        cls.pages = [
            (WHEEL / "samasacakra-wheel.html").read_text(encoding="utf-8"),
            (ROOT / "docs" / "index.html").read_text(encoding="utf-8"),
        ]
        cls.meta = json_declaration(cls.pages[0], "META")

    @staticmethod
    def read_diagram(name):
        return (ROOT / "klammerdiagramm" / name).read_text(encoding="utf-8")

    def test_both_public_entry_points_keep_the_same_atlas_and_quiz(self):
        expected_inline = self.build(self.config, self.pack, self.meta, self.read_diagram, inline_diagrams=True)
        expected_lazy = self.build(self.config, self.pack, self.meta, self.read_diagram, inline_diagrams=False)
        for expected in (expected_inline, expected_lazy):
            self.assertEqual(expected["stage"], "month2-complete")
            self.assertEqual(len(expected["comparisons"]), 58)
            self.assertEqual(len(expected["cards"]), 58)
            self.assertEqual(sum(len(v) for v in expected["comparisons"].values()), 174)
            default_anchor = expected["default_anchor"]
            self.assertIn(default_anchor, expected["comparisons"])
            for anchor_id, choices in expected["comparisons"].items():
                keys = [anchor_id, *(item["id"] for item in choices)]
                self.assertEqual(len(set(keys)), 4)
                for key in keys:
                    self.assertIn(key, expected["cards"])
        # Self-contained wheel keeps inline SVGs; GitHub Pages copy lazy-loads docs/diagrams/*.svg.
        self.assertEqual(json_declaration(self.pages[0], "STUDENT_ATLAS"), expected_inline)
        self.assertEqual(json_declaration(self.pages[1], "STUDENT_ATLAS"), expected_lazy)
        for card in expected_lazy["cards"].values():
            self.assertNotIn("diagram", card)
            self.assertTrue((ROOT / "docs" / card["diagram_src"]).is_file(), card["diagram_src"])
        default_anchor = expected_inline["default_anchor"]
        for page in self.pages:
            self.assertEqual(len([row for row in json_declaration(page, "META").values()
                                  if row["kind"] == "leaf"]), 58)
            for key in expected_inline["cards"]:
                self.assertIn(f'data-id="{key}"', page)
            self.assertIn(f'href="#k={default_anchor}" id="atlas-entry"', page)
            self.assertIn('id="quizbtn"', page)
            self.assertIn('id="btn-deva"', page)

    def test_existing_route_reader_can_still_parse_wheel_metadata(self):
        # The native route gate expects META immediately before GAL.
        for page in self.pages:
            raw = re.search(r"const META = (\{.*?\});\nconst GAL", page, re.DOTALL)
            self.assertIsNotNone(raw)
            parsed = json.loads(raw.group(1))
            self.assertEqual(set(parsed), set(self.meta))
            if page is self.pages[0]:
                self.assertEqual(parsed, self.meta)

    def test_only_own_diagrams_unique_svg_ids_and_editorial_restoration(self):
        result = self.build(self.config, self.pack, self.meta, self.read_diagram)
        ids = []
        default_rev = self.config["source_revision"]
        specs_by_id = {}
        for entry in self.config["comparisons"]:
            rev = entry.get("source_revision") or default_rev
            for spec in [entry["anchor"], *entry["choices"]]:
                specs_by_id.setdefault(spec["id"], (spec, rev))

        for lid, card in result["cards"].items():
            spec, rev = specs_by_id[lid]
            self.assertEqual(card["diagram"].count("<svg "), 1)
            ids.extend(re.findall(r'\bid="([^"]+)"', card["diagram"]))
            self.assertIn(f'#L{spec["source_line"]}', card["source"])
            self.assertIn(f'/{rev}/teaching-pack/', card["source"])
            self.assertIn(f'| \x60{spec["record"]}\x60 | ✅ approved |', self.pack_lines[spec["source_line"] - 1])
        self.assertTrue(ids)
        self.assertEqual(len(ids), len(set(ids)))

        restored = result["cards"]["tatpurusa--tp-special--madhyamapadalopin"]
        self.assertEqual(restored["surface"], "śākapārthivaḥ")
        self.assertEqual(restored["surface_deva"], "शाकपार्थिवः")
        self.assertEqual(restored["restored"], "priya")
        self.assertIn("śākapārthivaḥ", restored["diagram"])
        self.assertNotIn("abhijñānaśākuntalam", restored["diagram"])
        self.assertIn("source_expansion", result["cards"]["tatpurusa--dvigu--uttarapade"])
        self.assertIn("saḥ", result["cards"]["tatpurusa--dvigu--uttarapade"]["source_expansion"])
        self.assertIn("source_expansion", result["cards"]["avyayibhava--av--yatha"])

    def test_missing_duplicate_self_and_duplicate_anchor_fail(self):
        for change in ("missing", "duplicate", "self", "dup-anchor"):
            config = copy.deepcopy(self.config)
            if change == "missing":
                config["comparisons"][0]["choices"].pop()
                pattern = "three different"
            elif change == "duplicate":
                config["comparisons"][0]["choices"][1] = config["comparisons"][0]["choices"][0]
                pattern = "three different"
            elif change == "self":
                config["comparisons"][0]["choices"][1] = config["comparisons"][0]["anchor"]
                pattern = "three different"
            else:
                config["comparisons"].append(copy.deepcopy(config["comparisons"][0]))
                pattern = "duplicate anchor"
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, pattern):
                self.build(config, self.pack, self.meta, self.read_diagram)

    def test_withheld_or_changed_vigraha_fails(self):
        pack = copy.deepcopy(self.pack)
        target = self.config["comparisons"][0]["choices"][0]["record"]
        record = next(row for row in pack["examples"] if row["id"] == target)
        record["review_status"] = "withheld"
        with self.assertRaisesRegex(ValueError, "approved teaching-pack"):
            self.build(self.config, pack, self.meta, self.read_diagram)
        bad_meta = copy.deepcopy(self.meta)
        bad_meta[self.config["comparisons"][0]["choices"][0]["id"]]["vigraha"] += " X"
        with self.assertRaisesRegex(ValueError, "vigraha or translation changed"):
            self.build(self.config, self.pack, bad_meta, self.read_diagram)

    def test_other_leaf_plate_and_missing_distinction_fail(self):
        entry = self.config["comparisons"][0]
        bad_meta = copy.deepcopy(self.meta)
        bad_meta[entry["choices"][-1]["id"]]["diagram"] = bad_meta[entry["anchor"]["id"]]["diagram"]
        with self.assertRaisesRegex(ValueError, "leaf's own example diagram"):
            self.build(self.config, self.pack, bad_meta, self.read_diagram)
        config = copy.deepcopy(self.config)
        config["comparisons"][0]["choices"][0]["difference"] = " "
        with self.assertRaisesRegex(ValueError, "incomplete comparison"):
            self.build(config, self.pack, self.meta, self.read_diagram)


if __name__ == "__main__":
    unittest.main()
