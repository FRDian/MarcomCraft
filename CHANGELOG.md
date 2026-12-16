# Changelog

## [1.2.0] - 2026-12-16

- **Cross-industry knowledge architecture**: Replace narrow opt-in device rules with an automatically routed `references/core/technical-editorial.md` covering physical quantities, SI case/spacing discipline, nominal vs. measured values, peak/lab vs. continuous/typical ratings, life-sciences/clinical distinctions, standalone tile/badge scope, and pricing/rate/discount accuracy—while keeping pure creative briefs free of technical-spec overhead.
- **Decoupled universal, locale and brand layers**: Move slot-boundary punctuation into `voice-craft-and-channels.md`, control-label and standalone-link pairing into `localization-and-transcreation.md`, footnote governance and visual-order layout proofing into `governance-and-review.md`, public regional conventions into `references/locales/*.md`, and brand-specific house-style overrides into `assets/brand-profile-template.md`. Expand `references/examples/positive-and-negative-cases.md` with original industrial, coatings, automotive, SaaS/finance and life-sciences calibration pairs.
- **Hardened deterministic linter & test suite (`25 / 25` tests)**: Add and validate `required_terms` and `proof_lines` (with strict schema, numeric/currency boundary, inline comment/tag/URL handling, and word-bounded case-insensitive `forbidden_variants`), support Oxford `-ize` advisory warnings in `en-GB`, parse English discount ranges (`15%–25% off`), and eliminate cross-industry false positives across industrial, chemical, biotech, and financial terminology.
- **Transparent provenance & evaluation**: Keep locale review-date metadata without invented certification labels, preserve historical v1.0.0 results separately (`evals/EVAL_REPORT.md`), and publish the full v1.1.0 vs. v1.2.0 cross-industry blind evaluation and routing audit (`evals/v1.1.0_cross_industry/REPORT.md`).

## [1.1.0] - 2026-12-16

- Separate writing, copyediting and return proofs; compare approved copy, requested changes and revised artwork before flagging outstanding issues.
- Check each placement independently for claim limits, note references and actions; introduce optional `required_terms` and `proof_lines` glossary checks and the opt-in device editorial profile (superseded in 1.2.0).
- Simplify locale metadata to locale and review date without certification labels; add CI workflow and contributor guidance.

## [1.0.0] - 2026-12-16

### Release Highlights
- **Multilingual Marcom Agent Skill (`marcom-craft`)**: Lean hub-and-spoke Agent Skill bundle (`.agents/skills/marcom-craft/`) built on the [Agent Skills Open Specification](https://agentskills.io/specification) with progressive disclosure (`SKILL.md` under 85 lines, 342-char catalog description).
- **Four Core Methodology Modules**: `strategy-and-messaging.md`, `voice-craft-and-channels.md`, `localization-and-transcreation.md`, and `governance-and-review.md` covering positioning, anti-flattening brand voice craft, 4-mode transcreation, cross-channel adaptation, and P0–P3 editorial/compliance review.
- **Five Locale Modules**: Dedicated, isolated regional guides for **`en-US`**, **`en-GB`** (UK English; `en-UK` accepted as CLI alias), **`zh-CN`**, **`zh-HK`** (Track A formal written + Track B spoken Cantonese), and **`zh-TW`** grounded in public national standards and statutes.
- **Zero-Dependency Deterministic Linter (`scripts/marcom_lint.py`)**: Pure Python 3 stdlib mechanical validator checking locale punctuation, GB2312/Big5-verified Simplified/Traditional script purity, context-guarded cross-Chinese lexical purity, Hong Kong register discipline, US/UK spelling drift, bilingual decimal/Hanzi discount math (`20% off` → `8 折`), URL/Markdown/HTML span masking, and brand glossary enforcement.
- **Calibration Examples, Templates & Verification Suite**: Original cross-locale examples (`references/examples/positive-and-negative-cases.md`), optional brand-profile YAML template (`assets/brand-profile-template.md`), spec/hygiene validator (`tests/validate_skill.py`), 16 linter unit & CLI tests (`tests/test_marcom_lint.py`), and archived blind A/B benchmark & live trigger verification suites (`evals/`).
