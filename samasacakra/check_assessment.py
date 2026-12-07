#!/usr/bin/env python3
"""Acceptance checks for the H8813 assessed-pilot set, rubric and readout.

    python samasacakra/check_assessment.py            # exit 0 = all checks pass
    python samasacakra/check_assessment.py -v         # print every check

Fail-closed: any FAIL exits 1.

The checks are of two kinds.
  1. Positive: the committed data satisfies every contract rule; the rendered
     page and CSV re-render byte for byte from assessment_data.json.
  2. Negative controls: validate() is run against deliberately broken copies of
     the data (a missing source pin, an unknown taxonomy leaf, a classifier
     score, a percentage on an item declared unavailable, an unseen item copied
     from a taught lesson, confirmed teacher time with an unconfirmed gate).
     Each mutation MUST be refused — a validator that cannot refuse proves
     nothing.
"""
import os
import re
import sys
import json
import copy
import html

sys.stdout.reconfigure(encoding="utf-8")

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DOCS = os.path.join(ROOT, "docs")
DATA_PATH = os.path.join(HERE, "assessment_data.json")
PAGE = os.path.join(DOCS, "ocenka", "index.html")
CSV = os.path.join(DOCS, "ocenka", "readout_template.csv")

DATA = json.load(open(DATA_PATH, encoding="utf-8"))
PILOT = json.load(open(os.path.join(HERE, "pilot_data.json"), encoding="utf-8"))
TAX = json.load(open(os.path.join(HERE, "samasacakra-taxonomy.json"), encoding="utf-8"))

VERBOSE = "-v" in sys.argv
RESULTS = []

REQUIRED_TIERS = ["simple", "nested", "context", "unseen"]
REQUIRED_SOURCE_FIELDS = ["edition", "locator", "occurrence_id", "pinned_in"]
REQUIRED_TIME_FIELDS = ["prep", "instruction", "marking"]
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")


def check(name, ok, detail=""):
    RESULTS.append((bool(ok), name, detail))
    if VERBOSE or not ok:
        print(("PASS  " if ok else "FAIL  ") + name + ("  — " + detail if detail else ""))
    return ok


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def taxonomy_leaves():
    out = {}
    for c in TAX["classes"]:
        for f in c.get("families", []):
            for l in f.get("leaves", []):
                out[f'{c["id"]}--{f["id"]}--{l["id"]}'] = l
    return out


def frequency_entries():
    return {e["tag"]: e for e in PILOT["frequency"]["entries"]}


# ---------------------------------------------------------------- validation

def validate(data, leaves=None, freq=None):
    """Return a list of contract violations. Empty list = data is acceptable."""
    leaves = taxonomy_leaves() if leaves is None else leaves
    freq = frequency_entries() if freq is None else freq
    err = []
    meta = data.get("meta", {})
    rubric = data.get("rubric", {})
    items = data.get("items", [])
    readout = data.get("teacher_readout", {})
    time = data.get("teacher_time", {})
    gates = data.get("gates", [])

    for key in ("id", "version", "created", "handoff", "status"):
        if not meta.get(key):
            err.append(f"meta.{key} missing")
    if meta.get("version") and not SEMVER.match(str(meta["version"])):
        err.append("meta.version is not semver")

    # rubric
    skills = rubric.get("skills", [])
    if len(skills) != 2:
        err.append("rubric must score exactly two skills")
    if rubric.get("total_max") != sum(s.get("max", 0) for s in skills):
        err.append("rubric.total_max != sum of skill maxima")
    if not rubric.get("partial_credit"):
        err.append("rubric.partial_credit missing")
    if "никогда не выставляет" not in rubric.get("classifier_rule", ""):
        err.append("rubric.classifier_rule must forbid classifier scoring")
    if not SEMVER.match(str(rubric.get("version", ""))):
        err.append("rubric.version is not semver")
    for s in skills:
        pts = [c.get("points") for c in s.get("criteria", [])]
        if pts != list(range(0, s.get("max", 0) + 1)):
            err.append(f"rubric skill {s.get('id')} criteria are not 0..{s.get('max')}")

    # items
    tiers = [i.get("tier") for i in items]
    if sorted(tiers) != sorted(REQUIRED_TIERS):
        err.append(f"item tiers are {tiers}, expected {REQUIRED_TIERS}")
    occ, refs = set(), set()
    for it in items:
        iid = it.get("id", "?")
        src = it.get("source", {})
        for f in REQUIRED_SOURCE_FIELDS:
            if not src.get(f):
                err.append(f"{iid}: source.{f} missing")
        if src.get("occurrence_id") in occ:
            err.append(f"{iid}: duplicate occurrence_id")
        occ.add(src.get("occurrence_id"))
        ref = it.get("systema_ref", "")
        if not ref.startswith("systema://") or f"/{rubric.get('version')}/" not in ref:
            err.append(f"{iid}: systema_ref must carry the rubric version")
        if ref in refs:
            err.append(f"{iid}: duplicate systema_ref")
        refs.add(ref)
        if not it.get("accepted"):
            err.append(f"{iid}: no accepted analysis")
        for a in it.get("accepted", []):
            if a.get("class_leaf") not in leaves:
                err.append(f"{iid}/{a.get('id')}: class_leaf {a.get('class_leaf')} not in taxonomy")
            if not a.get("vigraha") or not a.get("formula"):
                err.append(f"{iid}/{a.get('id')}: vigraha or formula missing")
        for bad in ("auto_score", "score_by_classifier", "classifier_score"):
            if bad in it:
                err.append(f"{iid}: classifier field {bad} present — a classifier may not score")

        fr = it.get("frequency", {})
        if fr.get("available"):
            tag = fr.get("tag")
            if tag not in freq:
                err.append(f"{iid}: frequency tag {tag} not in pilot_data")
            else:
                src_e = freq[tag]
                if fr.get("kind") == "share":
                    if fr.get("count") != src_e.get("count") or fr.get("pct") != src_e.get("pct"):
                        err.append(f"{iid}: frequency numbers disagree with pilot_data {tag}")
                if src_e.get("target") != fr.get("target_leaf"):
                    err.append(f"{iid}: frequency target_leaf disagrees with pilot_data {tag}")
            if not fr.get("denominator"):
                err.append(f"{iid}: measured frequency without a denominator")
        else:
            if not fr.get("value_text"):
                err.append(f"{iid}: unavailable frequency must say so explicitly")
            if "%" in str(fr.get("value_text", "")):
                err.append(f"{iid}: unavailable frequency carries a percentage")
            if not fr.get("denominator"):
                err.append(f"{iid}: unavailable frequency must explain why")

    # the unseen item must not be a taught form
    taught_blob = re.sub(r"[\s-]", "", json.dumps(PILOT["lessons"], ensure_ascii=False))
    taught_leaves = {l.get("leaf") for l in PILOT["lessons"]}
    for it in items:
        if it.get("tier") == "unseen":
            flat = re.sub(r"[\s-]", "", it.get("form", ""))
            if flat and flat in taught_blob:
                err.append("unseen item duplicates a taught lesson form")
            if it.get("lesson") is not None:
                err.append("unseen item must not point at a taught lesson")
    if not any(a.get("class_leaf") in taught_leaves for it in items for a in it.get("accepted", [])):
        err.append("no item ties back to a taught lesson leaf — scope is not the approved lessons")

    # teacher time and gates (Q188, handoff fail condition)
    fields = [f.get("id") for f in time.get("fields", [])]
    if fields != REQUIRED_TIME_FIELDS:
        err.append(f"teacher_time fields are {fields}, expected {REQUIRED_TIME_FIELDS}")
    if not time.get("status"):
        err.append("teacher_time.status missing")
    tt_gate = [g for g in gates if g.get("id") == "teacher-time"]
    if not tt_gate:
        err.append("teacher-time gate row missing")
    elif time.get("status") != "confirmed" and tt_gate[0].get("status") == "confirmed":
        err.append("teacher time unconfirmed but the gate claims confirmed")
    if time.get("status") == "confirmed" and not all(f.get("confirmed") for f in time.get("fields", [])):
        err.append("teacher time confirmed without per-field confirmation")

    # readout (Q185, Q194, Q200)
    cols = [c.get("id") for c in readout.get("columns", [])]
    for need in ("learner_code", "segmentation_class", "vigraha", "frequency_opened", "attempt_no"):
        if need not in cols:
            err.append(f"readout column {need} missing")
    if "learner_code" in cols and "обезличенный" not in " ".join(c.get("ru", "") for c in readout["columns"]):
        err.append("readout must state that learner codes are de-identified")
    return err


def selftest():
    base = validate(DATA)
    check("positive control: committed data validates clean", base == [], "; ".join(base[:3]))

    leaves = taxonomy_leaves()
    freq = frequency_entries()

    def mutate(name, fn):
        d = copy.deepcopy(DATA)
        fn(d)
        errs = validate(d, leaves, freq)
        check(f"negative control refuses: {name}", len(errs) > 0,
              errs[0] if errs else "validator accepted broken data")

    mutate("missing source locator",
           lambda d: d["items"][0]["source"].pop("locator"))
    mutate("unknown taxonomy leaf",
           lambda d: d["items"][0]["accepted"][0].__setitem__("class_leaf", "tatpurusa--vibhakti--saptami2"))
    mutate("classifier assigns a score",
           lambda d: d["items"][1].__setitem__("auto_score", 6))
    mutate("unavailable frequency carries a percentage",
           lambda d: d["items"][3]["frequency"].__setitem__("value_text", "≈3%"))
    mutate("drifted measured frequency",
           lambda d: d["items"][0]["frequency"].__setitem__("count", 1))
    mutate("unseen item copied from a taught lesson",
           lambda d: d["items"][3].update({"form": "rāja-bhāryā", "lesson": 1}))
    mutate("gate claims confirmed teacher time that the record calls unconfirmed",
           lambda d: [g for g in d["gates"] if g["id"] == "teacher-time"][0].__setitem__("status", "confirmed"))
    mutate("teacher time confirmed without per-field confirmation",
           lambda d: d["teacher_time"].__setitem__("status", "confirmed"))
    mutate("rubric total out of step with its skills",
           lambda d: d["rubric"].__setitem__("total_max", 5))
    mutate("readout loses the frequency-opened column",
           lambda d: d["teacher_readout"].__setitem__(
               "columns", [c for c in d["teacher_readout"]["columns"] if c["id"] != "frequency_opened"]))
    mutate("classifier allowed to score in the rubric text",
           lambda d: d["rubric"].__setitem__("classifier_rule", "классификатор выставляет оценку"))
    mutate("two skills collapsed into one", 
           lambda d: d["rubric"].__setitem__("skills", d["rubric"]["skills"][:1]))


# ---------------------------------------------------------------- page checks

def check_page():
    page = read(PAGE)
    csv_text = read(CSV)

    import build_assessment as B
    check("page re-renders byte for byte", page == B.build(), "hand-edited HTML would be refused here")
    check("csv re-renders byte for byte", csv_text == B.build_csv())

    check("page lang is ru", '<html lang="ru">' in page)
    check("dataset version on the page", DATA["meta"]["version"] in page)
    check("rubric version on the page", DATA["rubric"]["version"] in page)
    check("readout version on the page", DATA["teacher_readout"]["version"] in page)

    for it in DATA["items"]:
        check(f"anchor #{it['id'].lower()} present", f'id="{it["id"].lower()}"' in page)
        check(f"{it['id']}: occurrence id on the page", it["source"]["occurrence_id"] in page)
        check(f"{it['id']}: systema ref on the page", it["systema_ref"] in page)
        for a in it["accepted"]:
            check(f"{it['id']}/{a['id']}: leaf id on the page", a["class_leaf"] in page)
            check(f"{it['id']}/{a['id']}: vigraha on the page", html.escape(a["vigraha"], quote=False) in page)

    na = [i for i in DATA["items"] if not i["frequency"].get("available")]
    check("unavailable frequency is named on the page", len(na) >= 1 and "сопоставимой доли нет" in page)
    check("measured share is printed on the page", "40.56" in page and "26 097" in page)
    check("estimate is marked as an estimate, not a share",
          "оценка, не измеренная доля" in page)

    check("teacher time is flagged unconfirmed on the page", "НЕ ПОДТВЕРЖДЕНО" in page)
    for g in DATA["gates"]:
        check(f"gate {g['id']} on the page", g["id"] in page)

    check("csv header matches the readout columns",
          csv_text.strip() == ",".join(c["id"] for c in DATA["teacher_readout"]["columns"]))
    check("csv carries no attempt rows", csv_text.count("\n") == 1)

    # links
    for href in set(re.findall(r'href="([^"]+)"', page)):
        if href.startswith("#") or href.startswith("http"):
            continue
        target = os.path.normpath(os.path.join(os.path.dirname(PAGE), href.split("#")[0]))
        check(f"link resolves: {href}", os.path.exists(target), target)

    # no personal data reaches the page
    check("no learner identifiers on the page",
          not re.search(r"(ученик|student)\s*[:=]\s*[A-ZА-Я][a-zа-я]+", page))


def check_data_files():
    check("assessment_data.json parses", isinstance(DATA, dict))
    check("items count is four (three cases + one unseen)", len(DATA["items"]) == 4)
    for rel in ("docs/SAMASA_LEARNING_ARCHITECTURE.md", "samasacakra/pilot_data.json",
                "samasacakra/samasacakra-taxonomy.json", "teaching-pack/example_pack_manifest.json"):
        check(f"pinned file exists: {rel}", os.path.exists(os.path.join(ROOT, rel)))
    pack = json.load(open(os.path.join(ROOT, "teaching-pack", "example_pack_manifest.json"), encoding="utf-8"))
    approved = {e["id"] for e in pack["examples"] if e["review_status"] == "approved"}
    unseen = [i for i in DATA["items"] if i["tier"] == "unseen"]
    check("unseen item comes from an approved example-pack entry",
          any("sitosna" in approved for _ in unseen) and "sitosna" in unseen[0]["source"]["pinned_in"])


def main():
    check_data_files()
    selftest()
    check_page()
    failed = [r for r in RESULTS if not r[0]]
    print(f"\n{len(RESULTS) - len(failed)}/{len(RESULTS)} checks passed")
    if failed:
        for _, name, detail in failed:
            print("FAILED:", name, detail)
        print("RESULT: FAIL")
        return 1
    print("RESULT: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
