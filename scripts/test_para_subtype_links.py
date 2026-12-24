"""Offline contract for Issue #37 (M2.3): conspectus + bidirectional § <-> subtype links."""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import docx

ROOT = Path(__file__).resolve().parents[1]
TAX_PATH = ROOT / "samasacakra" / "samasacakra-taxonomy.json"
PILOT_PATH = ROOT / "samasacakra" / "pilot_data.json"
PMAP_PATH = ROOT / "samasacakra" / "para_subtype_map.json"
DOCX_PATH = ROOT / "docs" / "SAMASA_Leitan_COMPLETE.docx"
KONSPEKT_PATH = ROOT / "docs" / "konspekt" / "index.html"
PARAGRAFY_PATH = ROOT / "docs" / "paragrafy" / "index.html"
WHEEL_DOCS_PATH = ROOT / "docs" / "index.html"
WHEEL_SRC_PATH = ROOT / "samasacakra" / "samasacakra-wheel.html"


def _load_taxonomy_ids():
    tax = json.loads(TAX_PATH.read_text(encoding="utf-8"))
    classes, families, leaves = set(), set(), set()
    for c in tax["classes"]:
        classes.add(c["id"])
        for f in c["families"]:
            families.add(f'{c["id"]}--{f["id"]}')
            for lf in f["leaves"]:
                leaves.add(f'{c["id"]}--{f["id"]}--{lf["id"]}')
    return classes, families, leaves


def _docx_paras():
    doc = docx.Document(DOCX_PATH)
    found = []
    seen = set()
    for p in doc.paragraphs:
        m = re.match(r"^§\s*(\d+(?:\.\d+)*)\.?\s*", p.text.strip())
        if m and m.group(1) not in seen:
            seen.add(m.group(1))
            found.append(m.group(1))
    return found


def _json_declaration(html_text: str, name: str):
    marker = f"const {name} = "
    assert html_text.count(marker) == 1, f"expected one {name} declaration"
    return json.JSONDecoder().raw_decode(html_text.split(marker, 1)[1])[0]


def test_para_subtype_map_covers_all_docx_sections_and_all_leaves():
    pmap = json.loads(PMAP_PATH.read_text(encoding="utf-8"))
    classes, families, leaves = _load_taxonomy_ids()
    valid_targets = leaves | {"kevala"}
    docx_paras = _docx_paras()
    sections = pmap["sections"]

    assert set(sections.keys()) == set(docx_paras), (
        f"missing={sorted(set(docx_paras) - set(sections))}, "
        f"extra={sorted(set(sections) - set(docx_paras))}"
    )

    mapped_leaves = []
    for num, entry in sections.items():
        kind = entry["kind"]
        assert kind in {"subtype", "overview", "polysemy", "multi-compound", "reference"}, (num, kind)
        if kind == "subtype":
            assert entry["leaves"], f"subtype § {num} must map to at least one leaf"
            for lid in entry["leaves"]:
                assert lid in valid_targets, f"unknown leaf {lid} in § {num}"
                mapped_leaves.append(lid)
        else:
            assert entry.get("leaves") == [], f"non-subtype § {num} must have empty leaves"
            assert entry.get("status_label", "").strip(), f"non-subtype § {num} missing status_label"
        for lid in entry.get("related_leaves", []):
            assert lid in valid_targets, f"unknown related_leaf {lid} in § {num}"
        if "family" in entry:
            assert entry["family"] in families, (num, entry["family"])
        if "class" in entry:
            assert entry["class"] in classes, (num, entry["class"])

    export_only = pmap["export_only_leaves"]
    for lid, info in export_only.items():
        assert lid in valid_targets, f"unknown export_only leaf {lid}"
        src = ROOT / info["source_file"]
        assert src.is_file(), f"missing export source {src}"
        n_lines = len(src.read_text(encoding="utf-8").splitlines())
        m = re.match(r"^(\d+)[–-](\d+)$", info["lines"])
        assert m, f"bad line range {info['lines']!r} for {lid}"
        a, b = int(m.group(1)), int(m.group(2))
        assert 1 <= a <= b <= n_lines, f"line range {a}..{b} out of bounds ({n_lines}) for {lid}"

    # Disjoint partition of all 58 wheel leaves + kevala (59 total)
    assert len(mapped_leaves) == len(set(mapped_leaves)), "duplicate leaf mapping in sections"
    assert not (set(mapped_leaves) & set(export_only)), "leaf appears in both sections and export_only"
    assert set(mapped_leaves) | set(export_only) == valid_targets, (
        f"missing={sorted(valid_targets - (set(mapped_leaves) | set(export_only)))}"
    )


def test_conspectus_generator_matches_committed_html():
    proc = subprocess.run(
        [sys.executable, str(ROOT / "samasacakra" / "build_conspectus.py"), "--check"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert proc.returncode == 0, proc.stderr + proc.stdout


def test_bidirectional_links_across_conspectus_paragrafy_and_wheel():
    pmap = json.loads(PMAP_PATH.read_text(encoding="utf-8"))
    pilot = json.loads(PILOT_PATH.read_text(encoding="utf-8"))
    _classes, _families, leaves = _load_taxonomy_ids()

    konspekt = KONSPEKT_PATH.read_text(encoding="utf-8")
    paragrafy = PARAGRAFY_PATH.read_text(encoding="utf-8")

    # Zero unsafe DOM sinks or inline handlers on the generated conspectus page
    assert "innerHTML" not in konspekt
    assert not re.search(r"\bon(?:click|input|change|load)\s*=", konspekt, re.I)
    assert "SAMASA_Leitan_COMPLETE.docx" in konspekt
    assert "Э. З. Лейтан" in konspekt
    assert "D-7" in konspekt
    assert (ROOT / "docs" / "drumam" / "diagrams" / "samasa_decision_tree_visual.svg").is_file()
    assert 'src="../drumam/diagrams/samasa_decision_tree_visual.svg"' in konspekt

    # Every § anchor and export-only anchor appears uniquely on both § pages
    for num, entry in pmap["sections"].items():
        pid = "p-" + num.replace(".", "-")
        assert konspekt.count(f'id="{pid}"') == 1, f"konspekt missing/dup {pid}"
        assert paragrafy.count(f'id="{pid}"') == 1, f"paragrafy missing/dup {pid}"
        if entry["kind"] == "subtype":
            for lid in entry["leaves"]:
                assert f"#k={lid}" in konspekt, f"konspekt missing #k={lid}"
                assert f"#tp-{lid}" in konspekt, f"konspekt missing #tp-{lid}"
                assert f"#k={lid}" in paragrafy, f"paragrafy missing #k={lid}"
                assert f"#tp-{lid}" in paragrafy, f"paragrafy missing #tp-{lid}"
        else:
            lbl = entry["status_label"]
            assert lbl in konspekt, f"konspekt missing overview label for § {num}"
            assert lbl in paragrafy, f"paragrafy missing overview label for § {num}"

    for lid in pmap["export_only_leaves"]:
        aid = "export-" + lid.split("--")[-1]
        assert konspekt.count(f'id="{aid}"') == 1, f"konspekt missing/dup {aid}"
        assert paragrafy.count(f'id="{aid}"') == 1, f"paragrafy missing/dup {aid}"

    # Reverse direction: every wheel leaf + kevala points back to § or export_ref
    lesson_paras = {}
    for l in pilot["lessons"]:
        lesson_paras.setdefault(l["leaf"], set()).update(l["paras"])
    expected_leaf_paras = {}
    for num, entry in pmap["sections"].items():
        for lid in entry.get("leaves", []):
            expected_leaf_paras.setdefault(lid, set()).add(num)

    for page_path in (WHEEL_DOCS_PATH, WHEEL_SRC_PATH):
        html_text = page_path.read_text(encoding="utf-8")
        for chip in ('id="parachip"', 'id="konspektchip"', 'id="indexchip"'):
            assert chip in html_text, f"{page_path.name} missing {chip}"
        meta = _json_declaration(html_text, "META")
        for lid in sorted(leaves | {"kevala"}):
            card = meta[lid]
            if lid in pmap["export_only_leaves"]:
                assert card.get("export_ref"), f"{lid} missing export_ref in {page_path.name}"
                assert card["export_ref"]["href"].endswith(f"#export-{lid.split('--')[-1]}")
            else:
                want = expected_leaf_paras[lid] | lesson_paras.get(lid, set())
                got = {p["num"] for p in card.get("paras", [])}
                assert got == want, f"{page_path.name} {lid}: got={sorted(got)} want={sorted(want)}"
                for p in card["paras"]:
                    assert p["konspekt"].endswith(f'#p-{p["num"].replace(".", "-")}')
