from pathlib import Path


def test_extract_known_labels_and_ambiguous():
    from scharf import coarse_of, extract_scharf

    text = (
        "rājaputraḥ — ṣaṣṭhī-tatpuruṣa\n"
        "śītoṣṇam — karmadhāraya\n"
        "rāmakṛṣṇau — dvandva\n"
        "vidyādhanaḥ — ambiguous (tatpuruṣa / bahuvrīhi)\n"
    )
    rows = extract_scharf(text)
    assert [(r["compound"], r["coarse"], r["ambiguous"]) for r in rows] == [
        ("rājaputraḥ", "tatpurusa", False),
        ("śītoṣṇam", "karmadharaya", False),
        ("rāmakṛṣṇau", "dvandva", False),
        ("vidyādhanaḥ", "unknown", True),
    ]
    assert coarse_of("ṣaṣṭhī-tatpuruṣa") == "tatpurusa"


def test_cleared_rows_determinism_and_spot_check(tmp_path: Path):
    from scharf import build_cleared_rows, form_key, load_scharf, spot_check_sample, write_cleared_tsv

    rows = build_cleared_rows()
    assert len(rows) == 32
    ids = [r["id"] for r in rows]
    assert len(ids) == len(set(ids))
    assert form_key("rāma-lakṣmaṇa-śatrughna") == "ramalaksmanasatrughna"

    p1 = tmp_path / "run1.tsv"
    p2 = tmp_path / "run2.tsv"
    write_cleared_tsv(p1)
    write_cleared_tsv(p2)
    assert p1.read_bytes() == p2.read_bytes()
    assert len(load_scharf(p1)) == 32

    sample = spot_check_sample(rows, n=20, seed=20261205)
    assert len(sample) == 20
    assert sample == spot_check_sample(rows, n=20, seed=20261205)
