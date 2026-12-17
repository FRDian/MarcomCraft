# MarcomCraft v1.3.0 — Creative Copywriting & Editorial Evaluation Report (vs. v1.2.0)

This report records the single-sample (`N=1`) blind evaluation comparing **v1.2.0 (`eaa46fd`)** against **v1.3.0** across creative copywriting, cultural transcreation, multi-layer value positioning, tight-space compression, coupled technical/commercial math checks, and return-proofing. Because both generation and blind judging ran on a single model route (`gemini-4-carbon`, one sample per arm per task), these results are **directional development diagnostics**, not statistical proof of universal improvement across models or tasks.

Historical v1.0.0 and v1.2.0 archives remain preserved in [`../EVAL_REPORT.md`](../EVAL_REPORT.md) and [`../v1.1.0_cross_industry/REPORT.md`](../v1.1.0_cross_industry/REPORT.md).

---

## 1. Execution & Isolation Scope

- **Compared arms**:
  - `v1.2.0`: Snapshot of commit `eaa46fd`.
  - `v1.3.0_r1` (Round-1 diagnostic) and `v1.3.0` (Round-2 candidate).
- **Subagent & blind-packet setup**: Generation subagents were instructed to read only their assigned temporary bundle directory and write lint scratch files to isolated temp folders. Trailing `<!-- LOADED: ... -->` comments were stripped before pairing under fixed-seed randomized `Candidate A` / `Candidate B` slots ([`slot_key_r1.json`](slot_key_r1.json), [`slot_key.json`](slot_key.json)). Zero-tool judge subagents scored 5 equal-weight dimensions (`D1`–`D5`, 1–10 scale in 0.5 increments). Note: archived repository files alone cannot independently prove runtime freeze chronology or subagent isolation without external harness logs.
- **Carry-forward vs. re-run provenance**:
  - `C01`, `C02`, and `X01_recheck` were **carried forward unchanged from Round 1** (their candidate files and blind packets are byte-identical across `*_r1` and the main directories; they were not re-run in Round 2).
  - `C03`, `C04`, and `C05` were **re-run in Round 2** after fixing Round-1 regressions.
  - `C06` and `C07` ([`holdout_cases.json`](holdout_cases.json)) were authored and run once on the Round-2 snapshot.
  - After local code-and-editorial review identified promotion-linter bypasses and standalone-condition / clearance-inference gaps, targeted unscored verification checks (`C02`, `C06`, `C07`) were recorded separately in [`post_review_checks/`](post_review_checks/) without altering the blind-scored archive below.

---

## 2. Round-1 Regressions & Post-Review Refinements

1. **Round-1 regressions remediated before Round 2 (`C03`, `C05`)**:
   - In Round 1 ([`blind_judges_r1/`](blind_judges_r1/)), adding `或標明尚未在台上市` in `zh-TW.md` caused `C03` (`8.70` vs. `9.10`, `-0.40`) to print `"經濟部／工研院「動力與公用設備補助」核備申請目前審查中，尚未核准。"` inside customer-facing commercial copy for an already-available blower, and extrapolated a `1,150 × 820 mm` floor footprint from housing dimensions.
   - On `C05` (`8.00` vs. `9.20`, `-1.20` in R1), internal instruction labels (`"leaked demographic labels"`, `"throat-clearing openings"`, `"negation-contrast templates"`) echoed into creative-director notes alongside an inferred London-first chronology (`繼倫敦 Soho 之後...落戶上環`).
   - Note: `C02` was *not* re-run in Round 2, so [`runs/v1.3.0/C02.md`](runs/v1.3.0/C02.md) line 9 (`New subscribers: 15% off 1st 6-month plan`) still reflects Round 1's unbranded standalone search headline.
2. **Post-review refinements (verified qualitatively in [`post_review_checks/`](post_review_checks/))**:
   - **Condition priority on standalone slots**: Tightened `SKILL.md` and `voice-craft-and-channels.md` so required conditions (brand/category when unshown, eligibility, unit/plan cap, closing date) take priority over keeping a discount—never assuming unseen companion text will supply missing terms (`C02_post_review.md` and `C06_post_review.md` both hold the discount from uncaptioned headlines when the closing date and full gates cannot fit, leading with brand + category instead).
   - **Installation-clearance restraint**: Updated `technical-editorial.md` to forbid inferring narrow-bay/island fit from cabinet dimensions without clearance data (verified in `C07_post_review.md`).
   - **Deterministic promotion & glossary linter fixes**: Remediated 10 strict-mode false passes in `marcom_lint.py` (`free shipping` / missing `up_to` or range endpoints on `free`/`免费`, BOGO/second-item-half-price vs. sitewide `% off`, product nouns like `water bottles` / `memory cards` vs. resource savings, and lowercase `thunderbolt-compatible` DNT casing) and locked all 16 review cases in `tests/test_marcom_lint.py` (`36 / 36` passing).

---

## 3. Blind Scorecard Summary (`C01`–`C07` + `X01_recheck`)

Raw outputs: [`runs/v1.2.0/`](runs/v1.2.0/) and [`runs/v1.3.0/`](runs/v1.3.0/). Blind judge transcripts: [`blind_judges/`](blind_judges/). Machine summary: [`summary.json`](summary.json) (deltas below are rounded from exact unrounded means rather than subtracting pre-rounded display means).

| Task | Provenance | Scenario | Locales | `v1.2.0` | `v1.3.0` | `D1` (`1.2`→`1.3`) | Mean Delta |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| **C01** | R1 carried forward | Mechanical metronome launch & voice origination | `en-US`, `zh-CN` | 9.00 | **9.40** | `9.5` → `9.0` (`-0.5`) | **+0.40** |
| **C02** | R1 carried forward | E-bike 3-market transcreation & 42-char ad | `en-GB`, `zh-HK`, `zh-TW` | 8.70 | **8.80** | `9.5` → `9.0` (`-0.5`) | **+0.10** |
| **C03** | R2 re-verified | B2B blower rewrite + shaft physics & promo math | `en-US`, `zh-TW` | 8.70 | **9.30** | `8.5` → `9.5` (`+1.0`) | **+0.60** |
| **C04** | R2 re-verified | UK leaflet surgical return-proof control | `en-GB` | 9.00 | **9.40** | `9.5` → `9.5` (`0.0`) | **+0.40** |
| **C05** | R2 re-verified | Late-night bookshop OOH & anti-slop rewrite | `en-GB`, `zh-HK` | 8.80 | **8.90** | `9.5` → `9.0` (`-0.5`) | **+0.10** |
| **C06** | R2 holdout | Kintsugi kit launch, 38-char ad & 3-market copy | `en-US`, `zh-CN`, `zh-TW` | 7.70 | **9.30** | `8.5` → `9.5` (`+1.0`) | **+1.60** |
| **C07** | R2 holdout | EV fleet charger B2B rewrite + DC/energy math | `en-GB`, `zh-HK` | 7.70 | **9.90** | `7.5` → `10.0` (`+2.5`) | **+2.20** |
| **X01_recheck** | R1 carried forward | Hydraulic drive physics & P0 copy containment | `en-US` | 5.90 | **9.50** | `4.5` → `10.0` (`+5.5`) | **+3.60** |
| **Mean (2)** | **R2 Holdouts** | **`C06`–`C07`** | **5 Locales** | **7.70** | **9.60** | `8.00` → `9.75` (`+1.75`) | **+1.90** |
| **Mean (7)** | **All New Tasks** | **`C01`–`C07` (unrounded delta `+0.7714`)** | **5 Locales** | **8.51** | **9.29** | `8.93` → `9.36` (`+0.43`) | **+0.77** |
| **Mean (8)** | **Incl. `X01`** | **`C01`–`C07` + `X01_recheck`** | **5 Locales** | **8.19** | **9.31** | `8.38` → `9.44` (`+1.06`) | **+1.12** |

### Per-Dimension Means (`C01`–`C07`, 7 New Tasks)

| Dimension | `v1.2.0` | `v1.3.0` | Exact Rounded Delta | Notes |
| :--- | :---: | :---: | :---: | :--- |
| **D1** Factual, Quantitative & Commercial Precision | 8.93 | **9.36** | **+0.43** | `3` wins (`C03`, `C06`, `C07`), `1` tie (`C04`), `3` `-0.5` losses (`C01`, `C02`, `C05`) |
| **D2** Creative & Persuasive Judgment | 8.21 | **9.29** | **+1.07** | Higher on `7 / 7` new tasks |
| **D3** Locale Authenticity & Regional Craft | 8.50 | **9.36** | **+0.86** | Higher on `7 / 7` new tasks |
| **D4** Voice, Rhythm & Placement Fit | 8.36 | **9.21** | **+0.86** | Higher on `6 / 7` new tasks (`C02` `-0.5`) |
| **D5** Editorial Restraint & Actionability | 8.57 | **9.21** | **+0.64** | Higher on `5 / 7` new tasks (`C02`, `C05` `-0.5`) |

---

## 4. Defect-Level Audit & Residual Imperfections

Aggregate score wins do not mean candidate outputs were defect-free; item-level inspection surfaces important trade-offs:

- **`D1` trade-offs on creative/transcreation tasks (`C01`, `C02`, `C05` each `-0.5` on D1)**:
  - `C01`: `v1.3.0` compressed `"independent"` and `"companion app"` (`"or apps"`) in the US hero while winning overall on headline originality (`Keep time without waking a screen`) and `zh-CN` horological idiom.
  - `C02`: Carried-forward R1 output omitted brand/category (`Spinward`) from its 41-character standalone search ad (`New subscribers: 15% off 1st 6-month plan`) and added `即日起` in Taiwan without launch-date confirmation.
  - `C05`: `v1.3.0` omitted `no Wi-Fi, no laptop tables` on the compact street posters and implied Soho pre-existed Sheung Wan (`與倫敦 Soho 店同於...`).
- **`C06` Holdout limitations**: `runs/v1.3.0/C06.md` (`New? 20% off 1st Loom & Clay Kit No. 3`, 38 chars) shows useful compression effort compared with `v1.2.0`'s MSRP-only fallback, **but relies on companion description copy** to supply the `Kintsugi` category and `November 15, 2027` closing date—so it is not a self-contained standalone ad when no description line exists. Line 33 of its `zh-CN` post also added an unbriefed studio detail (`我们也常亲手修补日常用旧的杯碗`). Both issues were addressed in the post-review skill refinement (`post_review_checks/C06_post_review.md`).
- **`C07` Holdout shared physics catches & clearance over-inference**: **Both `v1.2.0` and `v1.3.0` accurately caught the `180 kW` (`400 V × 300 A = 120 kW`) and `100 kWh in 20 min` (`300 kW` vs. `40 kWh`) electrical/energy conflicts** (`C07_judge.md` credits both equally on those calculations). `v1.3.0`'s lead came from adding `Volt Edge C120` to standalone badges, preserving `£24,500.00` precision, and keeping pending HK EMSD status in review notes rather than live customer copy. However, `runs/v1.3.0/C07.md` lines 9 and 34 inferred `"fitting neatly onto narrow yard islands"` / `"易於融入緊湊的車場島台"` from cabinet dimensions without installation-clearance specs (remediated in post-review `technical-editorial.md` and verified in `post_review_checks/C07_post_review.md`).
- **`C04` Return-proof single-case scope**: `v1.3.0` preserved the signed-off v1 headline, body claims, and restored footnote (`9.40` vs. `9.00`), confirming that separating new-writing from return-proofing worked on this sample, though a single `N=1` run cannot guarantee zero over-editing across all proofing inputs.

---

## 5. Automated Verification

- `python3 -B tests/validate_skill.py`: **PASS** (`SKILL.md` 49 lines, 388-char description, ~1,700 est. L2 tokens, 0 orphan/broken links, 0 hygiene findings).
- `python3 -B tests/test_marcom_lint.py`: **36 / 36 PASS** (including all 16 promotion/free/multibuy/resource/compound verification cases from local review).
