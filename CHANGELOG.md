# Changelog

All notable changes to **MarcomCraft** follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

- Simplify locale metadata and remove redundant certification categories.

- Reclassify historical A/B results as development/regression evidence and correct aggregate reporting; clarify evaluation scope.
- Add regression coverage for decimal/Chinese-digit discounts, 100% discounts, and ambiguous multi-offer mappings; require contextual editorial judgment for lint findings.
- Add non-destructive cross-platform installation instructions, repository hygiene, CI and contributor guidance.

## [1.0.0] - 2026-12-16

### Release Highlights
- **Multilingual Marcom Agent Skill (`marcom-craft`)**: Lean hub-and-spoke Agent Skill bundle (`.agents/skills/marcom-craft/`) built on the [Agent Skills Open Specification](https://agentskills.io/specification) with progressive disclosure (`SKILL.md` under 85 lines, 342-char catalog description).
- **Four Core Methodology Modules**: `strategy-and-messaging.md`, `voice-craft-and-channels.md`, `localization-and-transcreation.md`, and `governance-and-review.md` covering positioning, anti-flattening brand voice craft, 4-mode transcreation, cross-channel adaptation, and P0–P3 editorial/compliance review.
- **Five Locale Modules**: Dedicated, isolated regional guides for **`en-US`**, **`en-GB`** (UK English; `en-UK` accepted as CLI alias), **`zh-CN`**, **`zh-HK`** (Track A formal written + Track B spoken Cantonese), and **`zh-TW`** grounded in public national standards and statutes.
- **Zero-Dependency Deterministic Linter (`scripts/marcom_lint.py`)**: Pure Python 3 stdlib mechanical validator checking locale punctuation, GB2312/Big5-verified Simplified/Traditional script purity, context-guarded cross-Chinese lexical purity, Hong Kong register discipline, US/UK spelling drift, bilingual decimal/Hanzi discount math (`20% off` → `8 折`), URL/Markdown/HTML span masking, and brand glossary enforcement.
- **Calibration Examples, Templates & Verification Suite**: Original cross-locale examples (`references/examples/positive-and-negative-cases.md`), optional brand-profile YAML template (`assets/brand-profile-template.md`), spec/hygiene validator (`tests/validate_skill.py`), 16 linter unit & CLI tests (`tests/test_marcom_lint.py`), and archived blind A/B benchmark & live trigger verification suites (`evals/`).
