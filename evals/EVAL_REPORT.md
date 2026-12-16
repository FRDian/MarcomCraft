# MarcomCraft v1.0.0 — Benchmark & Evaluation Report

This report preserves historical development and regression results for MarcomCraft v1.0.0. These results are not an independent estimate of generalization or a verification of subsequent revisions. For the v1.1.0 vs. v1.2.0 cross-industry refactor evaluation, see [`evals/v1.1.0_cross_industry/REPORT.md`](v1.1.0_cross_industry/REPORT.md). T01–T07 informed development; H01–H04 informed remediation. Scores are diagnostic, not release guarantees.

---

## 1. Post-remediation regression suite (`H01`–`H04`)

All baseline and treatment outputs were generated on the same frontier model family with identical prompts, paired under randomized `Candidate A` / `Candidate B` slots, stripped of harness trace comments, and scored (1–10 scale across 5 equal-weight dimensions) by zero-tool blind judge subagents. Archived outputs and available judge records are stored in [`evals/benchmark/`](benchmark/).

| Task | Locales | Scenario | Without Skill | With MarcomCraft | Lift | Winner |
| :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **H01** | `en-US`, `zh-CN` | Luxury botanical parfum coffret insert & literary transcreation | `8.2` | **`8.4`** | **`+0.2`** | With Skill |
| **H02** | `zh-HK`, `zh-TW` | 4K action camera HK Instagram caption & TW product page | `6.5` | **`8.5`** | **`+2.0`** | With Skill |
| **H03** | `en-US` | High-stakes B2B outage credit, API EOL & pricing change email | `7.0` | **`8.5`** | **`+1.5`** | With Skill |
| **H04** | `zh-CN` | Shanghai indie cycling OOH poster & social launch + pricing math | `7.0` | **`9.0`** | **`+2.0`** | With Skill |
| **Mean** | **4 Tasks** | **Supported Locales (`en-US` / `zh-CN` / `zh-HK` / `zh-TW`)** | **`7.18`** | **`8.60`** | **`+1.43`** | **4 / 4 Wins** |

---

## 2. Development suite (`T01`–`T07`, mixed iterations)

| Task | Locale(s) | Scenario | Without Skill | With MarcomCraft | Lift |
| :--- | :--- | :--- | :---: | :---: | :---: |
| **T01** | `en-US` | DevSecOps landing page + rejecting unsubstantiated VP claims | `8.6` | **`9.4`** | **`+0.8`** |
| **T02** | `zh-CN` | Consumer hardware e-commerce hero + Xiaohongshu + PRC Ad Law | `8.3` | **`9.2`** | **`+0.9`** |
| **T03** | `zh-TW` | SaaS launch transcreation, glossary & `20% off` → `8 折` | `8.4` | **`9.2`** | **`+0.8`** |
| **T04** | `zh-HK` | Fintech dual-register (`港式書面語` + `粵文` MTR OOH/IG) & Cap. 362 | `7.5` | **`8.5`** | **`+1.0`** |
| **T05** | `en-US` | Deep editorial compliance review (P0–P3) & surgical rewrite | `8.7` | **`9.4`** | **`+0.7`** |
| **T06** | `zh-CN`/`HK`/`TW` | Simultaneous 3-market product update with strict glossary | `8.5` | **`8.9`** | **`+0.4`** |
| **T07** | `en-US` | Indie oat cold brew creative voice anti-degradation stress test | `8.6` | **`9.4`** | **`+0.8`** |

---

The displayed T01–T07 rows average **8.37 → 9.14 (+0.77)**. Original judge records are incomplete and baseline scores varied across rounds; these mixed-iteration scores must not be interpreted as independent benchmark results.

## 3. Archived Live Trigger Accuracy (DSH) & Automated Tests

- **Archived Live Trigger Accuracy (DSH)**: **11 / 11 (100%)** on this sample (7 true positives, 4 true negatives; sample precision and recall both 7/7) — triggered on all Marcom tasks (`H01`–`H04`, `TR05`, `BT03`, `BT04`) and stayed silent on all non-Marcom near-misses (`TR09` ROAS Python script, `TR10` React `PricingTable.tsx` refactor, `BT01` internal SRE postmortem, `BT02` i18n JSON error strings). Full log: [`evals/benchmark/trigger_results.json`](benchmark/trigger_results.json).
- **Deterministic Linter Unit & CLI Tests (`tests/test_marcom_lint.py`)**: **16 / 16 PASS** (covering `en-US`, `en-GB`/`en-UK`, `zh-CN`, `zh-HK`, `zh-TW`, GB2312/Big5 script disjointness, URL/Markdown masking, decimal/Hanzi discount math, cross-word false-positive guards, glossary boundaries, and CLI exit codes).
- **Spec & Hygiene Validator (`tests/validate_skill.py`)**: **PASS** (`SKILL.md` 85 lines, 349-char description, zero bundle cache or hygiene issues).

---

## 4. Scope & Methodology Notes

- **Single Frontier Model Family (`N=1`)**: Pairwise blind evaluations were executed on a single proprietary frontier model family with single-sample (`N=1`) runs per task; scores represent directional quality diagnostics rather than cross-model statistical averages.
- **Harness Execution Scope**: Live skill discovery, selective reference loading, trigger precision, and linter execution were verified in **DeepSeek Harness (DSH)**. OpenAI Codex, Claude Code, Gemini CLI, and Google Antigravity installation paths follow their official specifications.
- **Locale coverage**: en-GB is not represented in the paired quality tests above.

- **Future evaluation**: Freeze a candidate revision before generating an untouched holdout set; isolate development from evaluation, use identical conditions and repeated samples, preserve judge inputs and scores, and report per-locale results and uncertainty. Do not reuse remediation cases as holdouts.
