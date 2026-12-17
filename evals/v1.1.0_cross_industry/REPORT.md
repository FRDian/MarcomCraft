# MarcomCraft v1.2.0 RC — Cross-Industry Refactor Evaluation Report (vs. v1.1.0)

This report records the controlled comparison between **v1.1.0** (which gated technical/layout guidance inside an opt-in `device-editorial.md` profile) and the **refactored v1.2.0 release candidate** (which decouples universal, locale, technical-editorial, and user-supplied Brand Profile house-style layers).

Historical v1.0.0 results remain archived separately in [`../EVAL_REPORT.md`](../EVAL_REPORT.md) and are not cited as validation of v1.1.0 or v1.2.0.

---

## 1. Methodology & Isolation Controls

- **Compared arms**:
  - `v1.1.0_draft`: Pre-refactor working tree with opt-in `device-editorial.md`.
  - `v1.1.0_rc` (Round 1) and `v1.1.0_rc_r2` (Round 2, post-remediation frozen candidate): Refactored bundle with automatic task-driven `technical-editorial.md`, decoupled core/locale modules, user-supplied `house_style` template, and hardened `marcom_lint.py`.
- **Execution isolation**: Each task ran in fresh isolated subagents restricted to its own skill directory (`SKILL.md` + routing-selected relative files only). No generation subagent had access to `evals/`, `docs/`, or the competing arm.
- **Blind scoring**: Only the trailing `<!-- LOADED: ... -->` routing trace line was removed before pairing. Candidate A / Candidate B slot assignments were balanced and randomized via fixed-seed Python scripts (`slot_key.json` for Round 1, `slot_key_r2.json` for Round 2). Independent blind judge subagents read only their assigned packet and scored 5 equal-weight dimensions (`D1`–`D5`, 1–10 scale).
- **Untouched holdouts**: `X08` (Life Sciences / Clinical Diagnostics) and `X09` (B2B Industrial Energy Storage) were authored and run **after** freezing `v1.1.0_rc_r2` and never informed skill edits.

---

## 2. Automatic Module Routing Audit (`9 / 9` Exact Match)

Full trace log: [`routing_audit_r2.json`](routing_audit_r2.json).

| Task | Industry | Locales | Technical Module Needed? | `v1.1.0_draft` Loaded `device-editorial.md` | `v1.1.0_rc_r2` Loaded `technical-editorial.md` | Exact Match |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| **X01** | Industrial Manufacturing | `en-US` | Yes | No | **Yes** | Pass |
| **X02** | Chemical / Coatings | `zh-CN` | Yes | No | **Yes** | Pass |
| **X03** | Automotive | `en-GB`, `zh-HK` | Yes | No | **Yes** | Pass |
| **X04** | SaaS | `en-US`, `zh-TW` | Yes | No | **Yes** | Pass |
| **X05** | Financial Services | `en-GB` | Yes | No | **Yes** | Pass |
| **X06** | Consumer Electronics | `en-US`, `zh-CN` | Yes | No | **Yes** | Pass |
| **X07** | Creative Control (Coffee) | `en-US`, `zh-CN` | **No** | No | **No** | Pass |
| **X08** | Life Sciences *(Holdout)* | `en-US`, `zh-TW` | Yes | No | **Yes** | Pass |
| **X09** | Energy Storage *(Holdout)* | `en-GB`, `zh-CN` | Yes | No | **Yes** | Pass |

`v1.1.0_draft` loaded `device-editorial.md` on **0 / 8** technical tasks (including consumer electronics `X06`) because callers do not know internal profile names. `v1.1.0_rc_r2` achieved **9 / 9 (100%)** routing precision—automatically loading `technical-editorial.md` on all 8 technical/commercial industries while skipping it on pure creative brand writing (`X07`).

---

## 3. Round-1 Diagnostic Run & Adversarial Remediation

An initial blind comparison (`X01`–`X07`, archived in [`blind_judges/`](blind_judges/)) surfaced an important regression on the first refactor draft (**`8.47` vs. `9.00`, `-0.53`**, winning only `X07` creative control `9.30` vs. `9.20`):

1. **Over-prescriptive formatting rules**: `technical-editorial.md` initially encouraged consumer prose `"by"` dimensions (penalized on industrial datasheet `X01`) and range-style pricing that clashed with native Chinese tier naming (`X06`).
2. **Headline over-stuffing & cross-surface footnotes**: Dense qualification wording led agents to pack spec lists or orphaned `¹` markers into hero headlines, email previews, and standalone badges (`X02`, `X03`, `X05`, `X06`).
3. **Internal phrasing leakage**: Abstract terms (`structural slot`, `back-expansion test`) leaked into stakeholder review notes (`X02`).
4. **Adversarial code & architecture review**: Independently uncovered 2 Critical and 4 High issues in `marcom_lint.py` and skill modules—mixed top-level/nested glossary silent drop, `proof_lines` `\x00` mismatch on comments/URLs, numeric/currency boundary bypass in `required_terms`, unguarded `forbidden_variants`, `en-GB` Oxford `-ize` conflict, Chinese cross-industry lexical false positives (`閉環`, `木质素`/`角质素`, `細胞內存在`, `激活`, `小數位`, `对公分账`, Simplified `折页`/`折线`/`折屏`, English discount ranges `15%–25% off`), and remaining house-style/UI wording inconsistencies across locale files.

All diagnostic and adversarial findings were remediated before freezing `v1.1.0_rc_r2` (`technical-editorial.md` trimmed from ~1,553 to ~1,165 estimated tokens while adding explicit placement-appropriate qualification and life-sciences quantitative distinctions; all linter defects fixed and locked with 25 automated regression tests).

---

## 4. Round-2 Re-Verification & Untouched Post-Freeze Holdouts

Raw outputs: [`runs/v1.1.0_draft/`](runs/v1.1.0_draft/) and [`runs/v1.1.0_rc_r2/`](runs/v1.1.0_rc_r2/). Full blind judge transcripts: [`blind_judges_r2/`](blind_judges_r2/) and [`blind_judges/X07_judge.md`](blind_judges/X07_judge.md). Machine summary: [`summary_r2.json`](summary_r2.json).

| Task | Split | Industry | Locales | `v1.1.0_draft` | `v1.1.0_rc_r2` | Delta | Winner |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **X01** | Re-verify | Industrial Manufacturing | `en-US` | **8.90** | 8.20 | -0.70 | Draft |
| **X02** | Re-verify | Chemical / Coatings | `zh-CN` | 8.40 | **8.80** | **+0.40** | **RC** |
| **X03** | Re-verify | Automotive | `en-GB`, `zh-HK` | **8.40** | 8.20 | -0.20 | Draft |
| **X04** | Re-verify | SaaS | `en-US`, `zh-TW` | 8.50 | **9.10** | **+0.60** | **RC** |
| **X05** | Re-verify | Financial Services | `en-GB` | **9.00** | 8.60 | -0.40 | Draft |
| **X06** | Re-verify | Consumer Electronics | `en-US`, `zh-CN` | 8.20 | **9.00** | **+0.80** | **RC** |
| **X07** | Creative Control | Specialty Coffee | `en-US`, `zh-CN` | 9.20 | **9.30** | **+0.10** | **RC** |
| **X08** | **Holdout** | Life Sciences / Diagnostics | `en-US`, `zh-TW` | **9.00** | 8.90 | -0.10 | Draft *(near-tie)* |
| **X09** | **Holdout** | Industrial Energy Storage | `en-GB`, `zh-CN` | 8.10 | **9.20** | **+1.10** | **RC** |
| **Mean** | **All 9 Tasks** | **8 Industries + Creative** | **All 5 Locales** | **8.63** | **8.81** | **+0.18** | **5 / 9 Wins** |
| **Mean** | **Holdouts (2)** | **Untouched Post-Freeze** | `en-US/GB/CN/TW` | **8.55** | **9.05** | **+0.50** | **1 Win, 1 Near-Tie** |

### Per-Dimension Means (All 9 Tasks)

| Dimension | `v1.1.0_draft` | `v1.1.0_rc_r2` | Delta |
| :--- | :---: | :---: | :---: |
| **D1** Technical / Quantitative & Claim Precision | 8.89 | 8.89 | +0.00 |
| **D2** Editorial Judgment & Placement Fit | 8.39 | **8.67** | **+0.28** |
| **D3** Locale Purity & Regional Craft | 8.78 | 8.78 | +0.00 |
| **D4** Voice, Clarity & Non-Degradation | 8.28 | **8.83** | **+0.56** |
| **D5** Restraint & Actionability | 8.83 | **8.89** | **+0.06** |

### Key Diagnostic Observations
- **No consumer-electronics regression**: `X06` swung from `-0.60` (Round 1) to **`+0.80`** (`9.00` vs. `8.20`) without the user ever naming a device profile.
- **No creative degradation or context bloat**: `X07` skipped `technical-editorial.md` completely and won `9.30` vs. `9.20`.
- **Untouched holdout lift**: Post-freeze holdouts averaged **`9.05` vs. `8.55` (`+0.50`)**, with a decisive `+1.10` win on B2B energy storage (`X09`) and a `9.5` vs. `9.0` D1 clinical-precision lead inside the `8.90` vs. `9.00` near-tie on life sciences (`X08`).
- **Remaining variance**: Single-sample (`N=1`) frontier runs still show execution-level variance on individual tasks (e.g. `X01` left one flagged claim in revised copy despite leading D4 `9.0` vs. `8.0`; `X03` recovered `+1.20` from Round 1 and led D2/D4 while omitting one HK caveat string).
- **Post-audit errata on `X01` (documented during v1.3.0 review)**:
  1. *Prompt physics inconsistency*: `cases.json` (`X01`) listed `18.5 kW continuous duty (S1)` (and `18.5 kW at 1,200 rpm` on the performance curve, inside a `5/10/20 kW` nominal lineup) alongside `540 N·m rated shaft torque at 1,200 rpm`. On a direct shaft, `P = T × ω = 540 × 1,200 / 9,549.3 ≈ 67.9 kW` (not `18.5 kW`, which corresponds to `~147.2 N·m` at `1,200 rpm` unless an unstated ~3.67:1 reduction stage applies). All historical `v1.1.0_*` files and blind-judge scores above are kept unmodified as an immutable record.
  2. *Skill root causes remediated in v1.3.0*: `v1.1.0_rc_r2` trailed on `X01` (`8.20` vs. `8.90`) because `technical-editorial.md` lacked an explicit coupled-quantity check (`P = Tω`, rate × time, price × discount), embedded `X01`-specific example literals (`4 press heads`, `600 × 400 × 320 mm`) that primed the model to retain unverified draft claims in publishable copy, and needed stronger P0 clean-copy containment in `governance-and-review.md` / `SKILL.md` (alongside correcting the `15 kW` / `95.5 N·m @ 1,500 rpm` industrial pump case in `positive-and-negative-cases.md`).

---

## 5. Automated Verification & Scope Limitations

- `python3 -B tests/validate_skill.py`: **PASS** (`SKILL.md` 46 lines, 351-char description, ~1,219 est. L2 tokens, 0 orphan/broken links, 0 hygiene findings).
- `python3 -B tests/test_marcom_lint.py`: **25 / 25 PASS** (including dedicated regressions for `required_terms`, `proof_lines`, mixed/malformed glossary schemas, numeric/currency boundaries, `forbidden_variants`, `en-GB` Oxford `-ize`, Title Case spelling, English discount ranges, and cross-industry technical/biotech/financial compounds).
- **Limitations**: All blind runs used a single frontier model family (`N=1` per cell) in DeepSeek Harness (DSH). Pairwise judge scores are diagnostic rather than statistical cross-model estimates or human native-editor sign-off.
