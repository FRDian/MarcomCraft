# Contributing to MarcomCraft

Contributions are welcome. Keep changes focused on a demonstrated user need, with evidence and examples. Read [architecture](docs/ARCHITECTURE.md) and [source and provenance policy](docs/SOURCES_AND_PROVENANCE.md).

- Use public, verifiable and appropriately licensed sources. Do not contribute confidential material, personal data, credentials or unlicensed third-party text.
- For a locale change, explain the target market, register, source, exceptions and counterexamples. Do not promote model-generated review to human expert verification. Prefer contextual advice over hard-coded rules unless the rule is mechanically testable.
- Add regression cases for linter changes. For skill-quality claims, separate development cases from untouched evaluation cases and preserve evaluation conditions, outputs and limitations.
- Run from the repository root with Python 3.10+: `python -B tests/validate_skill.py` and `python -B tests/test_marcom_lint.py`. Describe what you tested and what remains unverified in the pull request.
- Keep the installable bundle self-contained; avoid new dependencies or redundant instructions without a demonstrated benefit.

By contributing, you agree that your original contributions may be distributed under the repository's Apache-2.0 license. External material retains its own license.
