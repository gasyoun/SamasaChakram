"""Offline contract for the wheel's first comparative atlas slice."""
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


def assert_leaf_key_set(expected, meta):
    actual = {key for key, row in meta.items() if row["kind"] == "leaf"}
    missing = sorted(expected - actual)
    extra = sorted(actual - expected)
    if missing or extra:
        raise AssertionError(f"atlas leaf keys: missing={missing!r}; extra={extra!r}")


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
        taxonomy = json.loads((WHEEL / "samasacakra-taxonomy.json").read_text(encoding="utf-8"))
        cls.taxonomy_leaf_keys = {
            "--".join((group["id"], family["id"], leaf["id"]))
            for group in taxonomy["classes"]
            for family in group["families"]
            for leaf in family["leaves"]
        }

    def test_both_public_leaf_key_sets_match_taxonomy(self):
        for page, html in zip(("wheel", "docs"), self.pages):
            with self.subTest(page=page):
                assert_leaf_key_set(self.taxonomy_leaf_keys, json_declaration(html, "META"))

    def test_same_count_replacement_reports_missing_and_extra(self):
        meta = {"leaf-a": {"kind": "leaf"}, "leaf-foreign": {"kind": "leaf"}}
        with self.assertRaises(AssertionError) as caught:
            assert_leaf_key_set({"leaf-a", "leaf-b"}, meta)
        self.assertEqual(str(caught.exception),
                         "atlas leaf keys: missing=['leaf-b']; extra=['leaf-foreign']")

    @staticmethod
    def read_diagram(name):
        return (ROOT / "klammerdiagramm" / name).read_text(encoding="utf-8")

    def test_both_public_entry_points_keep_the_same_pilot_and_quiz(self):
        expected = self.build(self.config, self.pack, self.meta, self.read_diagram)
        self.assertEqual(expected["stage"], "editorial-pilot")
        keys = [expected["anchor"]["id"], *(row["id"] for row in expected["choices"])]
        self.assertEqual(len(set(keys)), 4)
        for page in self.pages:
            self.assertEqual(json_declaration(page, "STUDENT_ATLAS"), expected)
            self.assertEqual(len([row for row in json_declaration(page, "META").values()
                                  if row["kind"] == "leaf"]), 58)
            for key in keys:
                self.assertIn(f'data-id="{key}"', page)
            self.assertIn(f'href="#k={keys[0]}" id="atlas-entry"', page)
            self.assertIn('id="quizbtn"', page)
            self.assertIn('id="btn-deva"', page)

    def test_existing_route_reader_can_still_parse_wheel_metadata(self):
        # The native route gate expects META immediately before GAL.
        for page in self.pages:
            raw = re.search(r"const META = (\{.*?\});\nconst GAL", page, re.DOTALL)
            self.assertIsNotNone(raw)
            self.assertEqual(json.loads(raw.group(1)), self.meta)

    def test_only_the_own_diagram_and_editorial_restoration(self):
        result = self.build(self.config, self.pack, self.meta, self.read_diagram)
        rows = [result["anchor"], *result["choices"]]
        ids = []
        for row, spec in zip(rows, [self.config["anchor"], *self.config["choices"]], strict=True):
            self.assertEqual(row["diagram"].count("<svg "), 1)
            ids.extend(re.findall(r'\bid="([^"]+)"', row["diagram"]))
            self.assertIn(f'#L{spec["source_line"]}', row["source"])
            self.assertIn(f'/{self.config["source_revision"]}/teaching-pack/', row["source"])
            self.assertIn(f'| \x60{spec["record"]}\x60 | ✅ approved |', self.pack_lines[spec["source_line"] - 1])
        self.assertTrue(ids)
        self.assertEqual(len(ids), len(set(ids)))
        restored = rows[-1]
        self.assertEqual(restored["surface"], "śākapārthivaḥ")
        self.assertEqual(restored["surface_deva"], "शाकपार्थिवः")
        self.assertEqual(restored["restored"], "priya")
        self.assertIn("śākapārthivaḥ", restored["diagram"])
        self.assertNotIn("abhijñānaśākuntalam", restored["diagram"])

    def test_missing_duplicate_and_self_neighbors_fail(self):
        variants = []
        for change in ("missing", "duplicate", "self"):
            config = copy.deepcopy(self.config)
            if change == "missing":
                config["choices"].pop()
            elif change == "duplicate":
                config["choices"][1] = config["choices"][0]
            else:
                config["choices"][1] = config["anchor"]
            variants.append((change, config))
        for change, config in variants:
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, "three different"):
                self.build(config, self.pack, self.meta, self.read_diagram)

    def test_withheld_or_changed_vigraha_fails(self):
        pack = copy.deepcopy(self.pack)
        record = next(row for row in pack["examples"] if row["id"] == self.config["choices"][0]["record"])
        record["review_status"] = "withheld"
        with self.assertRaisesRegex(ValueError, "approved teaching-pack"):
            self.build(self.config, pack, self.meta, self.read_diagram)
        bad_meta = copy.deepcopy(self.meta)
        bad_meta[self.config["choices"][0]["id"]]["vigraha"] += " X"
        with self.assertRaisesRegex(ValueError, "vigraha or translation changed"):
            self.build(self.config, self.pack, bad_meta, self.read_diagram)

    def test_other_leaf_plate_and_missing_distinction_fail(self):
        bad_meta = copy.deepcopy(self.meta)
        bad_meta[self.config["choices"][-1]["id"]]["diagram"] = bad_meta[self.config["anchor"]["id"]]["diagram"]
        with self.assertRaisesRegex(ValueError, "leaf's own example diagram"):
            self.build(self.config, self.pack, bad_meta, self.read_diagram)
        config = copy.deepcopy(self.config)
        config["choices"][0]["difference"] = " "
        with self.assertRaisesRegex(ValueError, "incomplete comparison"):
            self.build(config, self.pack, self.meta, self.read_diagram)


if __name__ == "__main__":
    unittest.main()
