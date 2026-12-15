# SC-H6 Cross-Family Subtype Agreement & Calibration Report

_Date: 15-12-2026 · Repo: `gasyoun/SamasaChakram` · Hypothesis: `SC-H6` (+ cross-model `SC-H1` / `SC-H11`)_

## 1. Verdict & Key Findings

- **`SC-H6` Hypothesis Verdict: CONFIRMED.** On non-*tatpuruṣa* compounds (`N=6`: `loc-bv`, `adi`, `itaretara`, `samahara-dv`, `yatha`, `sasthyartha`), **all 6 pairwise `model×model` cross-family comparisons** stay below $\kappa = 0.65$ (range `0.1176–0.6250`; 4-rater nominal Krippendorff's $\alpha = 0.3664$ on non-*tatpuruṣa*, `0.4415` overall across all 18 compounds).
- **Bug Fix in `scripts/eval_cross_family_kappa.py`:** Prior to 15-12-2026, `eval_cross_family_kappa.py` used a substring heuristic (`NON_TATPURUSA_PREFIXES`) that accidentally matched `"dv"` inside `"samahare-dvigu"` (*tatpuruṣa* / *dvigu*) while missing `"itaretara"` (*dvandva*) and `"sasthyartha"` (*bahuvrīhi*). That produced a spurious `n=5, kappa=1.0000` figure for `jev-1.13.0` non-*tatpuruṣa* agreement. Taxonomy-grounded lookup (`samasacakra-taxonomy.json`, with legacy alias `ekadesin -> prathama`) corrects this to **`n=6`, `4/6 (66.7%)`, `kappa=0.6250`, `alpha=0.6452`**.
- **Two Systematic Label-Bias Modes Discovered:**
  1. **Majority-subtype collapse (`sasthi` / `sasthyartha`):** `deepseek-flash` predicted `sasthi` on 6 of 9 errors (including non-*tatpuruṣa* `loc-bv`, `itaretara`, `yatha`); `qwen/qwen4-35b-a3b` predicted `sasthi`/`sasthyartha` on 11/18 items (`38.9%` fine accuracy).
  2. **First-option position bias (`prathama`, index 0):** `nvidia/nemotron-3.5-lightning-30b-a3b` achieved the highest 4-class coarse accuracy (`16/18 = 88.9%`, `kappa=0.7551`) and matched `jev-1.13.0` on fine accuracy (`11/18 = 61.1%`), yet placed 5 of its 7 fine errors on `prathama` (the first candidate listed).
- **`SC-H1` Depth Decay Replicates, While `SC-H11` Confidence Gate Fails Under Self-Reported LLM Confidences:** All 4 families show positive depth-vs-error correlation (`Spearman rho = 0.3401–0.5289`; `80–100%` at `d=1` vs. `18.2–45.5%` at `d >= 3`). However, H5278's `conf >= 0.60 -> 100%` gated precision holds **only** for `jev-1.13.0` (`ECE=0.0106`, `11/11`); self-reported generative confidences are severely overconfident (`ECE=0.3372–0.5406`, `gate_060_cov=100%`, `gate_060_prec=38.9–61.1%`).

---

## 2. Models & Protocol

All 4 systems answered the exact same leak-free 58-way subtype prompt (`samasa_subtype_jev_choice_probe.py`: `STATES`, `GOLD`, `QUESTION_TEXT`, ADR 0006 `--prior` OFF), scored against curator taxonomy gold labels (`N=18`, `n_options=58`):

| System | Family / Transport | Thinking Mode | Result Sidecar | Exact 58-Way Acc | Macro-F1 | Coarse 4-Class Acc |
|---|---|---|---|---:|---:|---:|
| `jev-1.13.0` | TypeSafe Jev System One (H5278 baseline) | structured `choice` | [`samasacakra/jev-subtype-choice-results.json`](../samasacakra/jev-subtype-choice-results.json) | `11/18 (61.1%)` | `0.5263` | `12/18 (66.7%)` |
| `deepseek-flash` | DeepSeek (`https://api.deepseek.com`, `temp=0`) | default | [`samasacakra/sc_h6_deepseek_flash_results.json`](../samasacakra/sc_h6_deepseek_flash_results.json) | `9/18 (50.0%)` | `0.4444` | `13/18 (72.2%)` |
| `qwen/qwen4-35b-a3b` | Alibaba Qwen 4 (NVIDIA NIM, `temp=0`) | `enable_thinking=False` | [`samasacakra/sc_h6_qwen4_35b_results.json`](../samasacakra/sc_h6_qwen4_35b_results.json) | `7/18 (38.9%)` | `0.3241` | `12/18 (66.7%)` |
| `nvidia/nemotron-3.5-lightning-30b-a3b` | NVIDIA Nemotron 3.5 (NVIDIA NIM, `temp=0`) | `enable_thinking=False` | [`samasacakra/sc_h6_nemotron_3_5_results.json`](../samasacakra/sc_h6_nemotron_3_5_results.json) | `11/18 (61.1%)` | `0.5344` | `16/18 (88.9%)` |

*(Transport note: `OPENROUTER_API_KEY` returned `HTTP 403` with a `$0.00` monthly workspace limit on 15-12-2026; direct DeepSeek and NVIDIA NIM endpoints ran live instead, using `sc_h6_cross_family_probe.py`.)*

---

## 3. Channel-Separated Agreement Tables (`eval_cross_family_kappa.py`)

### 3.1 `human (curator gold) × model`

| Model | All (`N=18`) Agree / $\kappa$ / $\alpha$ | Non-*tatpuruṣa* (`N=6`) Agree / $\kappa$ / $\alpha$ | *Tatpuruṣa* (`N=12`) Agree / $\kappa$ / $\alpha$ | Coarse 4-Class (`N=18`) Agree / $\kappa$ / $\alpha$ |
|---|---|---|---|---|
| `jev-1.13.0` | `11/18 (61.1%)` · `0.5896` · `0.5977` | `4/6 (66.7%)` · `0.6250` · `0.6452` | `7/12 (58.3%)` · `0.5588` · `0.5677` | `12/18 (66.7%)` · `0.4732` · `0.4737` |
| `deepseek-flash` | `9/18 (50.0%)` · `0.4706` · `0.4697` | `3/6 (50.0%)` · `0.4545` · `0.4500` | `6/12 (50.0%)` · `0.4627` · `0.4733` | `13/18 (72.2%)` · `0.4194` · `0.4337` |
| `qwen/qwen4-35b-a3b` | `7/18 (38.9%)` · `0.3529` · `0.3430` | `2/6 (33.3%)` · `0.2500` · `0.2542` | `5/12 (41.7%)` · `0.3684` · `0.3661` | `12/18 (66.7%)` · `0.3415` · `0.3578` |
| `nemotron-3.5-lightning` | `11/18 (61.1%)` · `0.5882` · `0.5882` | `4/6 (66.7%)` · `0.6250` · `0.6393` | `7/12 (58.3%)` · `0.5455` · `0.5508` | `16/18 (88.9%)` · `0.7551` · `0.7595` |

### 3.2 `model × model` (Pairwise + 4-Rater $\alpha$)

| Pair | All (`N=18`) Agree / $\kappa$ / $\alpha$ | Non-*tatpuruṣa* (`N=6`) Agree / $\kappa$ / $\alpha$ | *Tatpuruṣa* (`N=12`) Agree / $\kappa$ / $\alpha$ | Coarse 4-Class (`N=18`) Agree / $\kappa$ / $\alpha$ |
|---|---|---|---|---|
| `jev-1.13.0 × deepseek-flash` | `8/18 (44.4%)` · `0.4194` · `0.4128` | `3/6 (50.0%)` · `0.4194` · `0.4310` | `5/12 (41.7%)` · `0.3957` · `0.3970` | `11/18 (61.1%)` · `0.3668` · `0.3570` |
| `jev-1.13.0 × qwen4-35b` | `8/18 (44.4%)` · `0.4175` · `0.4037` | `2/6 (33.3%)` · `0.2500` · `0.2542` | `6/12 (50.0%)` · `0.4783` · `0.4672` | `11/18 (61.1%)` · `0.3762` · `0.3766` |
| `jev-1.13.0 × nemotron-3.5` | `11/18 (61.1%)` · `0.5869` · `0.5861` | `4/6 (66.7%)` · `0.6250` · `0.6393` | `7/12 (58.3%)` · `0.5489` · `0.5525` | `12/18 (66.7%)` · `0.4518` · `0.4309` |
| `deepseek-flash × qwen4-35b` | `12/18 (66.7%)` · `0.5955` · `0.6045` | `4/6 (66.7%)` · `0.5385` · `0.5600` | `8/12 (66.7%)` · `0.6098` · `0.6198` | `12/18 (66.7%)` · `0.2895` · `0.3069` |
| `deepseek-flash × nemotron-3.5` | `7/18 (38.9%)` · `0.3714` · `0.3452` | `2/6 (33.3%)` · `0.2941` · `0.2667` | `5/12 (41.7%)` · `0.3913` · `0.3808` | `13/18 (72.2%)` · `0.3284` · `0.3421` |
| `qwen4-35b × nemotron-3.5` | `6/18 (33.3%)` · `0.3165` · `0.2771` | `1/6 (16.7%)` · `0.1176` · `0.0833` | `5/12 (41.7%)` · `0.3913` · `0.3636` | `12/18 (66.7%)` · `0.2603` · `0.2683` |
| **4-model nominal $\alpha$** | **`0.4415`** | **`0.3664`** | — | **`0.3528`** |

---

## 4. Depth Stratification & Confidence Calibration (`SC-H1` / `SC-H11`)

Computed via `python scripts/eval_samasachakram.py --probe <json> --json`:

| Model | Spearman $\rho$ (depth vs. err) | `d==1` Acc (`N=5`) | `d==2` Acc (`N=2`) | `d>=3` Acc (`N=11`) | Mean Conf | ECE | `conf>=0.60` Cov / Prec |
|---|---:|---:|---:|---:|---:|---:|---:|
| `jev-1.13.0` | `0.5289` | `1.0000` (`5/5`) | `0.5000` (`1/2`) | `0.4545` (`5/11`) | `0.6217` | `0.0106` | `0.6111` / **`1.0000`** |
| `deepseek-flash` | `0.3401` | `0.8000` (`4/5`) | `0.5000` (`1/2`) | `0.3636` (`4/11`) | `0.8789` | `0.3789` | `1.0000` / `0.5000` |
| `qwen/qwen4-35b-a3b` | `0.4501` | `0.8000` (`4/5`) | `0.5000` (`1/2`) | `0.1818` (`2/11`) | `0.9294` | `0.5406` | `1.0000` / `0.3889` |
| `nemotron-3.5-lightning` | `0.5289` | `1.0000` (`5/5`) | `0.5000` (`1/2`) | `0.4545` (`5/11`) | `0.9483` | `0.3372` | `1.0000` / `0.6111` |

**Engineering / Pedagogical Implication:** Never wire generative self-reported confidence (`"confidence": 0.9x`) into learner hint/auto-classification gates without post-hoc calibration (temperature scaling or calibrated probability distribution like `jev-1.13.0`), and mitigate 58-way prompt position bias (`prathama` index-0 anchor) via hierarchical 4-class $\rightarrow$ subtype routing or randomized option order.

## 5. Verification Commands

```bash
python scripts/eval_cross_family_kappa.py --other samasacakra/sc_h6_deepseek_flash_results.json --other samasacakra/sc_h6_qwen4_35b_results.json --other samasacakra/sc_h6_nemotron_3_5_results.json
python scripts/eval_samasachakram.py --probe samasacakra/sc_h6_deepseek_flash_results.json --json
python -m pytest samasacakra/top1000/tests/test_cross_family_kappa.py -v
```

_Dr. Mārcis Gasūns_
