# Samāsa Taxonomy Comparison: Textbooks vs. Leitan / SamasaChakram

**No — they are not identical.** While Kochergina, Bühler, and Zaliznyak teach the 6 macro-classes (*dvandva*, *tatpuruṣa*, *karmadhāraya*, *dvigu*, *bahuvrīhi*, *avyayībhāva*), **É. Z. Leitan's** taxonomy in `SamasaChakram` (`drumam/`, 24 result leaves) explicitly branches into Pāṇinian subtypes:

| Tradition | Scope & Subtypes |
| :--- | :--- |
| **Kochergina** (*Учебник санскрита*) | 6 macro-classes with descriptive Russian glosses and translation exercises; no formal decision tree. |
| **Bühler** (*Sanskrit Primer*) | Basic macro-classes as reading aids; omits fine-grained *aluk* / *upapada* / *nañ* / *rūpaka* sub-branches. |
| **Zaliznyak** (*Грамматический очерк*) | Concise formal-morphological summary of the macro-classes; no pedagogical drills. |
| **Knauer** (*Учебник санскрита*) | Pāṇinian definitions (`Pāṇ. 2.2.29` *dvandva*, *yasya saḥ* *bahuvrīhi*) in a Russian university grammar. |
| **Pāṇini** (*Aṣṭādhyāyī* / `study_order.tsv`) | Full generative sūtra system (`1.2.42` *karmadhāraya*, `2.4.1` *dvigu*, `2.4.26` *dvandva/tatpuruṣa*, `6.2.1` *bahuvrīhi*, `1.1.41` *avyayībhāva*). |
| **Leitan / SamasaChakram** (`drumam`) | 24 leaves: *dvandva* (*itaretara*, *samāhāra*, *ekaśeṣa*); *karmadhāraya* (*viśeṣaṇa*, *upamāna*, *rūpaka*, *avadhāraṇa*, *madhyamapadalopi*); *tatpuruṣa* (6 case-governed *vyadhikaraṇa* + *nañ*, *prādi*, *upapada*, *aluk*, *dvigu*); *bahuvrīhi*; *avyayībhāva*. |

## Worked Example Classification

| Example | **Kochergina** | **Bühler** | **Zaliznyak** | **SamasaChakram** (`drumam`) |
| :--- | :--- | :--- | :--- | :--- |
| ***rāmaputraḥ*** ("Rāma's son") | *Tatpuruṣa* (genitive) | *Tatpuruṣa* (genitive) | *Tatpuruṣa* (dependent) | `ask_dvandva` (No) → `ask_bv_role` (No) → `ask_same_case` (No) → `ask_tp_case` (Gen.) → **`r_tp_gen`** (*rāmasya putraḥ*) |
| ***pītāmbaraḥ*** ("having yellow garments") | *Bahuvrīhi* (possessive) | *Bahuvrīhi* (possessive) | *Bahuvrīhi* (exocentric) | `ask_dvandva` (No) → `ask_bv_role` (Yes) → **`r_bahuvrishi`** (*pītam ambaraṃ yasya saḥ*) |
| ***trilokaḥ*** ("the three worlds") | *Dvigu* | *Dvigu* (numeral) | *Dvigu* (numeral *karmadhāraya*) | `ask_dvandva` (No) → `ask_bv_role` (No) → `ask_same_case` (No) → `ask_tp_numeral` (Yes) → **`r_dvigu`** (*trayāṇāṃ lokānāṃ samāhāraḥ*) |

## Structural Differences

1. **Hierarchy vs. flat list**: Following Pāṇini (`1.2.42`: *tatpuruṣaḥ samānādhikaraṇaḥ karmadhārayaḥ*) and Leitan, `drumam` places *karmadhāraya* and *dvigu* inside the non-*dvandva*, non-*bahuvrīhi* (*tatpuruṣa*) branch, whereas `docs/drumam/samasa_trainer.html` exposes `karmadharaya` and `dvigu` as top-level filterable practice groups while still cross-checking every label 1:1 against `drumam`'s tree (`trainer.test.mjs`).
2. **Sūtra & *vigraha* grounding**: `drumam` pairs each leaf with explicit *vigraha*s and direct `ashtadhyayi.com` *sūtra* links (e.g., `Pāṇ. 2.1.24–41` for *tatpuruṣa* cases), complementing the descriptive glosses in Kochergina/Bühler/Zaliznyak.

## Edge-Case & Subtype Divergence Matrix

| Edge Case | **Textbooks (Kochergina / Bühler / Zaliznyak)** | **Pāṇini / Leitan (`drumam`)** |
| :--- | :--- | :--- |
| ***Karmadhāraya* status** | Often listed as a standalone class alongside *tatpuruṣa*. | Treated as *samānādhikaraṇa-tatpuruṣa* (`Pāṇ. 1.2.42`) inside the *tatpuruṣa* branch (`ask_same_case`). |
| ***Dvigu* status** | Standalone numeral class or *karmadhāraya* subtype. | Numeral *tatpuruṣa* (`ask_tp_numeral` → `r_dvigu`, `Pāṇ. 2.4.1` *samāhāra* singular). |
| ***Aluk*, *upapada*, *nañ*, *prādi*** | Mentioned briefly as exceptions or omitted. | Dedicated decision nodes (`ask_tp_aluk`, `ask_tp_special`, `ask_tp_prefix`) and distinct result leaves. |
| ***Rūpaka* vs. *dvandva*** | Rarely contrasted explicitly. | `drumam` explicitly diagnoses *rūpaka* identification (*eva*) vs. *dvandva* coordination (*ca*) at `findWrongStep()`. |

## Verification & Empirical Anchors

- **Leitan-anchored examples**: 189/189 canonical examples in `drumam` click through to their expected leaf (`node drumam/tests/clickthrough.test.mjs`).
- **Trainer parity**: 83 trainer entries in `docs/drumam/samasa_trainer.html` cross-checked 1:1 against `drumam`'s tree (`node drumam/tests/trainer.test.mjs`).
- **Pāṇinian dependency order**: `SanskritGrammar/data/panini_sutra_graph/study_order.tsv` places *karmadhāraya* (`1.2.42`), *dvigu* (`2.4.1`), *dvandva/tatpuruṣa* (`2.4.26`), and *bahuvrīhi* (`6.2.1`) in layer 1 and *avyayībhāva* (`1.1.41`) in layer 2, matching `TIER_ORDER` in `samasa_trainer.html`.



