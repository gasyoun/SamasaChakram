"""Scharf (2003) Ramopakhyana compound glossary extractor & cleared-branch gold builder.

H8602 / W3.3 (Z67):
- Blocked branch shipped zero rows until permission verdict was cleared.
- Cleared branch (`scharf-ramopakhyana-2003-compounds`, PDF pp. 2-23 = printed pp. 38-59)
  emits `samasacakra/top1000/data/scharf_gold.tsv` with full provenance, normalized
  `form_key`, edition-specific `source_id`, and deterministic byte-identical output.
"""

from __future__ import annotations

import csv
import random
import re
import unicodedata
from pathlib import Path

EDITION_ID = "scharf-ramopakhyana-2003-compounds"
CLEARED_COLUMNS = (
    "id",
    "form",
    "form_key",
    "coarse",
    "type_fine",
    "vigraha",
    "page_or_section",
    "source_id",
    "provenance",
    "confidence",
    "ambiguous",
)

LABELS = [
    (re.compile(r"ṣaṣṭhī|tatpuruṣa|upapada|nañ|gati|prādi", re.IGNORECASE), "tatpurusa"),
    (re.compile(r"karmadhāraya|dvigu", re.IGNORECASE), "karmadharaya"),
    (re.compile(r"dvandva", re.IGNORECASE), "dvandva"),
    (re.compile(r"bahuvrīhi", re.IGNORECASE), "bahuvrihi"),
]

# Every explicitly classified compound in Scharf-Ramopakhyana-2003_compounds.pdf
# (PDF pp. 12-22 = printed pp. 48-58). Tuple fields:
#   (pdf_page, item_idx, printed_page, section, form, type_fine, vigraha, locus, confidence, pdf_probe)
CLEARED_FRAGMENT_RECORDS: tuple[tuple[int, int, int, str, str, str, str, str, str, str], ...] = (
    (12, 1, 48, "§IID3eii", "rāma-lakṣmaṇa-śatrughna", "itaretara-dvandva", "rāmaḥ ca lakṣmaṇaḥ ca śatrughnaḥ ca", "Ramopakhyana 258.7", "high", "258.7"),
    (13, 1, 49, "§IID3eii", "caturdaśa", "samāhāra-dvandva", "catvāraḥ ca daśa ca, teṣāṃ samāhāraḥ", "Ramopakhyana 261.42 (in caturdaśa-sahasra)", "high", "261.42"),
    (13, 2, 49, "§IID3eiii", "maharṣi", "karmadhāraya", "mahān ṛṣiḥ", "Ramopakhyana 257.3", "high", "257.3"),
    (13, 3, 49, "§IID3eiii", "dṛṣṭa-pūrva", "karmadhāraya", "dṛṣṭaḥ ca asau pūrvaḥ ca", "Ramopakhyana 257.10", "high", "257.10"),
    (13, 4, 49, "§IID3eiii", "brahmarṣi", "karmadhāraya", "brahmā ca asau ṛṣiḥ ca", "Ramopakhyana 260.1", "high", "260.1"),
    (13, 5, 49, "§IID3eiii", "nara-vyāghra", "upamāna-karmadhāraya", "vyāghraḥ iva naraḥ", "Ramopakhyana 257.1 (Pa. 2.1.56)", "high", "257.1"),
    (14, 1, 50, "§IID3eiv", "trikūṭa", "samāhāra-dvigu", "trayaḥ kūṭāḥ samāhṛtāḥ", "Ramopakhyana 261.53", "high", "261.53"),
    (14, 2, 50, "§IID3eva", "muni-gaṇa", "ṣaṣṭhī-tatpuruṣa", "munīnāṃ gaṇaḥ", "Ramopakhyana 257.2", "high", "257.2"),
    (14, 3, 50, "§IID3eva", "duḥkha-mūrchita", "tṛtīyā-tatpuruṣa", "duḥkhena mūrchitaḥ", "Ramopakhyana 257.2", "high", "257.2"),
    (14, 4, 50, "§IID3evb", "dharmajña", "upapada-tatpuruṣa", "dharmaṃ jānāti", "Ramopakhyana 257.5 (Pa. 3.2.3, 2.2.19)", "high", "257.5"),
    (15, 1, 51, "§IID3evc", "anṛta", "nañ-tatpuruṣa", "na ṛtaḥ", "Ramopakhyana 257.5 (Pa. 2.2.6)", "high", "257.5"),
    (15, 2, 51, "§IID3evd", "prāpya", "gati-tatpuruṣa", "pra+āp-ya", "Ramopakhyana 257.1 (Pa. 1.4.60, 2.2.18; glossary enters pra+āp)", "medium", "257.1"),
    (16, 1, 52, "§IID3evd", "anuvyacalat", "gati-tatpuruṣa", "", "PMBh 1.417.5-6 (Pa. 2.2.18 ext.)", "high", "anuvyacalat"),
    (16, 2, 52, "§IID3evd", "anuprāviśat", "gati-tatpuruṣa", "", "PMBh 1.417.5-6 (Pa. 2.2.18 ext.)", "high", "anupravisat"),
    (16, 3, 52, "§IID3evd", "su-carita", "gati-tatpuruṣa", "suṣṭhu caritaḥ", "Ramopakhyana 257.6", "high", "257.6"),
    (17, 1, 53, "§IID3evd", "purohita", "gati-tatpuruṣa", "", "Ramopakhyana 261.7 (puras+√dhā, Pa. 1.4.67)", "high", "261.7"),
    (17, 2, 53, "§IID3evd", "jarjarīkṛ", "gati-tatpuruṣa", "", "Ramopakhyana 263.4", "high", "jarjar"),
    (17, 3, 53, "§IID3evd", "kapilīkṛ", "gati-tatpuruṣa", "", "Ramopakhyana 268.28", "high", "268.28"),
    (17, 4, 53, "§IID3eve", "prapitāmaha", "prādi-tatpuruṣa", "pragataḥ pitāmahaḥ", "Ramopakhyana 259.28", "high", "259.28"),
    (17, 5, 53, "§IID3evi", "mūḍhabuddhi", "bahuvrīhi", "mūḍhā buddhiḥ yasya saḥ", "Ramopakhyana 257.7", "high", "257.7"),
    (18, 1, 54, "§IID3evi", "sumadhyamā", "bahuvrīhi", "śobhanaṃ madhyamaṃ yasyāḥ sā", "Ramopakhyana 259.5", "high", "259.5"),
    (18, 2, 54, "§IID3evi", "rāmādi", "bahuvrīhi", "rāmaḥ ādiḥ yeṣāṃ te", "Ramopakhyana 261.1", "high", "261.1"),
    (19, 1, 55, "§IID3evii.a", "dūṣaṇānuja", "upapada-tatpuruṣa", "dūṣaṇam anujāyate", "Ramopakhyana 270.29 (Pa. 3.2.100; alt. ṣaṣṭhī-tp noted)", "medium", "270.29"),
    (19, 2, 55, "§IID3evii.a", "dūṣaṇāvaraja", "ṣaṣṭhī-tatpuruṣa", "dūṣaṇasya avarajaḥ", "Ramopakhyana 270.27 (Pa. 2.2.8; alt. upapada noted)", "medium", "270.27"),
    (20, 1, 56, "§IID3evii.a", "rāvaṇānuga", "ṣaṣṭhī-tatpuruṣa", "rāvaṇasya anugaḥ", "Ramopakhyana 269.1 (Pa. 2.2.8; alt. upapada noted)", "medium", "269.1"),
    (20, 2, 56, "§IID3evii.a", "amitrakarṣaṇa", "ṣaṣṭhī-tatpuruṣa", "amitrasya karṣaṇaḥ", "Ramopakhyana 259.31 (Pa. 2.2.8; alt. upapada noted)", "medium", "259.31"),
    (20, 3, 56, "§IID3evii.b", "ekādaśa", "samāhāra-dvandva", "", "PMBh 1.434.26-435.3 (Pa. 2.2.29, 6.2.35)", "high", "ekadasa"),
    (20, 4, 56, "§IID3evii.b", "dvādaśa", "samāhāra-dvandva", "", "PMBh 1.434.26-435.3 (Pa. 2.2.29, 6.2.35)", "high", "dvadasa"),
    (21, 1, 57, "§IID3evii.b", "śatasahasra", "dvigu", "", "Ramopakhyana 267.8 (in koṭiśatasahasra; Kaiyata ṣaṣṭhī-tp noted)", "medium", "267.8"),
    (21, 2, 57, "§IID3evii.b", "koṭiśatasahasra", "ṣaṣṭhī-tatpuruṣa", "", "Ramopakhyana 267.8 (Kaiyata smaller-first principle)", "medium", "267.8"),
    (21, 3, 57, "§IID3evii.b", "caturdaśasahasrāṇi", "karmadhāraya", "", "Ramopakhyana 261.42 (plural rules out dvigu, Pa. 2.4.1)", "high", "261.42"),
    (22, 1, 58, "§IID3evii.b", "tridaśa", "bahuvrīhi", "", "Ramopakhyana 273.31 (Pa. 2.2.25)", "high", "273.31"),
)


def form_key(form: str) -> str:
    """Normalize an IAST compound form to a lowercase ASCII dedup key."""
    folded = unicodedata.normalize("NFKD", form.lower().strip())
    stripped = "".join(ch for ch in folded if not unicodedata.combining(ch))
    return re.sub(r"[^a-z]", "", stripped)


def coarse_of(fine: str) -> str:
    for pattern, coarse in LABELS:
        if pattern.search(fine):
            return coarse
    return "unknown"


def extract_scharf(text: str) -> list:
    out = []
    for line in text.splitlines():
        if "—" not in line:
            continue
        compound, label = (p.strip() for p in line.split("—", 1))
        if not compound or " " in compound:
            continue
        ambiguous = "ambiguous" in label.lower() or "/" in label
        coarse = "unknown" if ambiguous else coarse_of(label)
        out.append({"compound": compound, "fine": label, "coarse": coarse,
                    "ambiguous": ambiguous})
    return out


def build_cleared_rows() -> list[dict[str, str]]:
    """Return the cleared-branch Scharf fragment gold rows with full provenance."""
    rows: list[dict[str, str]] = []
    for pdf_page, item_idx, printed_page, section, form, type_fine, vigraha, locus, conf, _ in CLEARED_FRAGMENT_RECORDS:
        source_id = f"{EDITION_ID}#p{pdf_page}.{item_idx}"
        rows.append(
            {
                "id": source_id,
                "form": form,
                "form_key": form_key(form),
                "coarse": coarse_of(type_fine),
                "type_fine": type_fine,
                "vigraha": vigraha,
                "page_or_section": f"p.{printed_page} (PDF p.{pdf_page}) {section}",
                "source_id": source_id,
                "provenance": f"{locus} | Scharf 2003 excerpt p.{printed_page}",
                "confidence": conf,
                "ambiguous": "False",
            }
        )
    return rows


def write_cleared_tsv(out_path: Path) -> list[dict[str, str]]:
    """Write cleared-branch TSV deterministically (LF newlines) and return rows."""
    rows = build_cleared_rows()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8", newline="\n") as fh:
        writer = csv.DictWriter(fh, fieldnames=CLEARED_COLUMNS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return rows


def spot_check_sample(rows: list[dict[str, str]], n: int = 20, seed: int = 20261205) -> list[dict[str, str]]:
    """Return a deterministic seeded spot-check sample (all rows if len < n)."""
    if len(rows) <= n:
        return list(rows)
    copy = list(rows)
    random.Random(seed).shuffle(copy)
    return copy[:n]


def verify_records_against_pdf(pdf_path: Path) -> list[str]:
    """Verify every CLEARED_FRAGMENT_RECORDS probe token appears on its cited PDF page."""
    from pypdf import PdfReader

    reader = PdfReader(str(pdf_path))
    errors: list[str] = []
    for pdf_page, item_idx, _, _, form, _, _, _, _, probe in CLEARED_FRAGMENT_RECORDS:
        if pdf_page < 1 or pdf_page > len(reader.pages):
            errors.append(f"p{pdf_page}.{item_idx} ({form}): page out of range (1..{len(reader.pages)})")
            continue
        page_text = (reader.pages[pdf_page - 1].extract_text() or "").lower()
        if probe.lower() not in page_text:
            errors.append(f"p{pdf_page}.{item_idx} ({form}): probe {probe!r} not found on PDF p.{pdf_page}")
    return errors


def load_scharf(path: Path) -> list:
    with Path(path).open(encoding="utf-8") as fh:
        return [r for r in csv.DictReader(fh, delimiter="\t") if r.get("ambiguous") != "True"]


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description="Scharf (2003) cleared-branch gold TSV builder.")
    ap.add_argument("--pdf", type=Path, default=None, help="Optional local PDF to verify or parse.")
    ap.add_argument("--emit-cleared", action="store_true", help="Emit deterministic cleared-branch data/scharf_gold.tsv.")
    ap.add_argument("--verify-pdf", action="store_true", help="Verify all CLEARED_FRAGMENT_RECORDS against --pdf.")
    ap.add_argument("--out", type=Path, default=Path(__file__).with_name("data") / "scharf_gold.tsv")
    args = ap.parse_args()

    if args.verify_pdf:
        if not args.pdf:
            raise SystemExit("--verify-pdf requires --pdf <path>")
        errs = verify_records_against_pdf(args.pdf)
        if errs:
            for e in errs:
                print("FAIL:", e)
            raise SystemExit(1)
        print(f"OK: {len(CLEARED_FRAGMENT_RECORDS)}/{len(CLEARED_FRAGMENT_RECORDS)} records verified against {args.pdf.name}")
    elif args.emit_cleared:
        emitted = write_cleared_tsv(args.out)
        print(f"wrote {args.out} ({len(emitted)} rows)")
    elif args.pdf:
        from pypdf import PdfReader

        text = "\n".join(p.extract_text() or "" for p in PdfReader(args.pdf).pages)
        rows = extract_scharf(text)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("w", encoding="utf-8", newline="\n") as fh:
            fh.write("compound\tfine\tcoarse\tambiguous\n")
            for r in rows:
                fh.write(f'{r["compound"]}\t{r["fine"]}\t{r["coarse"]}\t{r["ambiguous"]}\n')
        print("wrote", args.out, len(rows), "rows")
    else:
        ap.print_help()
