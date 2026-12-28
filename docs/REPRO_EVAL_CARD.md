# SamasaChakram — ReproEvalCard, Contamination Policy & AI-Use Disclosure (`A75`)

_Created: 25-12-2026 · Scope: `/acl-uplift` Shape 4 companion artifact for **`A75`**_

> **Venue (locked 25-12-2026, confirmed by MG 28-12-2026):** primary = **EMNLP 2027** via the May 2027 ARR cycle. **20th WSC 2027, Section 19** (*Computational Sanskrit & Digital Humanities*, IIT Bombay; deadline **1 February 2027**) is open in parallel only to a demo paper of at most 2 pages; no full paper goes there while the ARR submission stands.

## 1. ReproEvalCard

### 1.1 Environment & Offline Verification
- **Repository:** `gasyoun/SamasaChakram` (Apache 2.0; Devanāgarī/Charis font subsets SIL OFL 1.1).
- **Runtime:** Python `3.12` (stdlib-only verification core; optional `tiktoken` / `indic_transliteration` for subword fertility), Node.js `>=20`.
- **Single-source CI / local gate suite:** `python scripts/run_all_checks.py` (`22` gates on `origin/main` `7dff08b`).
- **Deterministic seeds:** `SC-H2` frozen gold (`20261215`), `SC-H7` DCS sandhi bench (`20261216`), bootstrap / permutation tests (`20261223`), `W5.1` Sitting A/B packs (`20261224`), cluster-bootstrap (`20261225`).

### 1.2 Frozen Model Runs & Intermediate Traces

| Run | Script | Served Model ID | Decoding & Config | Snapshot Date | Committed Trace / Sidecar | Channel |
|---|---|---|---|---|---|---|
| `H5278` | `samasacakra/samasa_subtype_jev_choice_probe.py` | `jev-1.13.0` | `n_options=58`, leak-free glosses + *vigraha*, `--prior` OFF | `2026-09-24` | `samasacakra/jev-subtype-choice-results.json` | `human×model` |
| `SC-H6` | `samasacakra/sc_h6_cross_family_probe.py` | `deepseek-flash` | `temperature=0.0`, `enable_thinking=False`, `--prior` OFF, retries `=3` | `2026-12-15` | `samasacakra/sc_h6_deepseek_flash_results.json` | `human×model` / `model×model` |
| `SC-H6` | `samasacakra/sc_h6_cross_family_probe.py` | `qwen/qwen4-35b-a3b` | `temperature=0.0`, `enable_thinking=False`, `--prior` OFF, retries `=3` | `2026-12-15` | `samasacakra/sc_h6_qwen4_35b_results.json` | `human×model` / `model×model` |
| `SC-H6` | `samasacakra/sc_h6_cross_family_probe.py` | `nvidia/nemotron-3.5-lightning-30b-a3b` | `temperature=0.0`, `enable_thinking=False`, `--prior` OFF, retries `=3` | `2026-12-15` | `samasacakra/sc_h6_nemotron_3_5_results.json` | `human×model` / `model×model` |
| `SC-H7` (bare) | `scripts/eval_sandhi_split.py` | `chronbmm/sanskrit5-multitask` (remote API) | `mode="unsandhied"`, `https://dharmamitra.org/api/tagging/` | `2026-12-16` | `samasacakra/top1000/data/sc_h7_dharmamitra_snapshot.json` | `model×gold` |
| `SC-H7` (ctx) | `scripts/eval_sandhi_split.py` | `chronbmm/sanskrit5-multitask` (remote API) | `mode="unsandhied"`, `input_encoding="iast"`, `batch_size=10`, full DCS `# text` | `2026-12-23` | `samasacakra/top1000/data/sc_h7_dharmamitra_context_snapshot.json` | `model×gold` |
| `SC-H1` (DepNeCTI) | — | — | **`BLOCKED`** (missing local `torch`/`transformers`/weights) | `2026-12-23` | `reports/SC_H1_DEPNECTI_BLOCKED_2026-12-23.md` | — |

- **Prompt template provenance:** All four 58-way subtype probes share the single prompt builder (`format_user_prompt` + `SYSTEM_PROMPT`) imported from `samasa_subtype_jev_choice_probe.py` inside `sc_h6_cross_family_probe.py` (no duplicate prompt definitions).
- **Randomness & API drift controls:** All LLM scores are reproducible offline from committed JSON snapshots without live API calls. Remote API responses are never re-queried silently during evaluation.
- **Data-packaging metadata:** MLCommons Croissant 1.0 JSON-LD at [`samasacakra/croissant.json`](../samasacakra/croissant.json), generated/verified by `scripts/build_croissant.py --check` (`15` real blobs with SHA-256 digests; zero fabricated digests or missing LFS blobs).

## 2. Pretraining Contamination Exposure & Canary String

- **Exposure status:** **`public-text exposure unverified`** for all closed/frontier LLMs (`jev-1.13.0`, `deepseek-flash`, `qwen/qwen4-35b-a3b`, `nvidia/nemotron-3.5-lightning-30b-a3b`). Canonical Sanskrit sources (*Mahābhārata*, *Rāmāyaṇa*, *Bhagavadgītā*, DCS, Cologne MW/PWG) are publicly available online and likely present in web-scale pretraining corpora.
- **Known in-domain overlap (`SC-H7`):** DharmaMitra (`chronbmm/sanskrit5-multitask`) explicitly trains on DCS epics; therefore `SC-H7` absolute scores (`F0.5=0.9855` with context) are **in-domain**, not out-of-distribution. Only the controlled paired bare-vs-context delta (`+0.210` EM, exact McNemar `p < 1e-6`) is interpreted causally.
- **Mitigations:**
  1. Pedagogical/taxonomy evaluations (`H5278`/`SC-H6`) rely on E. Z. Leitan's 58-leaf scheme (not publicly indexed prior to this repository).
  2. `Drumam` hint generalization is measured strictly on `N=100` zero-overlap compounds (`sc_h2_frozen_gold.tsv`, `0` `CANONICAL_DB` / `KNOWN_SPLITS` hits).
  3. Unexecuted human studies (`W5.1` Sitting A/B, `research/sittings/`) remain frozen offline as **`PENDING_HUMAN_DATA`** until real human annotations land.
- **Unique Benchmark Canary String:**
  ```
  SAMASACHAKRAM_CANARY_2026_12_25:7f4c9a2e-3b1d-4e8a-9c5f-a1b2c3d4e5f6
  ```
  The string is embedded in this card, `samasacakra/DATASHEET.md`, `research/sittings/README.md` and `samasacakra/croissant.json`. Pipelines can filter documents that contain it. It is **not** embedded in the data files themselves (`sc_h7_dcs_sandhi_bench.tsv`, `sc_h2_frozen_gold.tsv`), so a copy of those files alone is not caught by this filter.

## 3. ARR Responsible NLP Section E (Q E1) — AI-Use Disclosure Block

> **Non-authorship statement (ready for paper Acknowledgements & repository README):**
>
> AI coding and language assistants (Anthropic Claude family, OpenAI Codex/GPT family, and open-weight models routed via OpenCode/ZCode including GLM-5.3-Flash, plus evaluated probe models `jev-1.13.0`, `deepseek-flash`, `qwen/qwen4-35b-a3b`, and `nvidia/nemotron-3.5-lightning-30b-a3b`) were used strictly as **software-engineering, verification, drafting, and experimental-probe tools** — never as authors. Their scope covered: (1) scaffolding Python/Node generators, test suites, and deterministic evaluation harnesses; (2) drafting and copy-editing documentation, Russian/English prose, and LaTeX formatting; and (3) producing frozen `model×model` / `human×model` baseline predictions logged transparently with served model IDs. No AI system invented scholarly citations, fabricated human annotation verdicts (`human×human` / learner trials remain `PENDING_HUMAN_DATA`), or made final doctrinal/linguistic rulings. All taxonomy alignments, editorial decisions (D1–D6, `D-1`–`D-7`), error audits, and final claims were reviewed and approved by Dr. Mārcis Gasūns.

_Dr. Mārcis Gasūns_
