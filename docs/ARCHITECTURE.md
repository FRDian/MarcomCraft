# MarcomCraft architecture

The installable unit is [marcom-craft](../.agents/skills/marcom-craft/). Keep the entry point, references, assets and script together. The agent can work without a shell.

## How the agent selects guidance

[SKILL.md](../.agents/skills/marcom-craft/SKILL.md) identifies the requested intervention and target markets. Read each relevant file once. For a return proof in a single language, start with governance and the target locale. Add localization when comparing a translation, or voice guidance when rewriting is in scope.

| Path inside the bundle | Decision |
| --- | --- |
| `references/core/strategy-and-messaging.md` | Which promise will the evidence support for this audience? |
| `references/core/voice-craft-and-channels.md` | What can the reader see, hear and do here? |
| `references/core/technical-editorial.md` | Which unit, measurement, configuration, rate or pricing rules protect technical and commercial accuracy? |
| `references/core/localization-and-transcreation.md` | Which details must survive verbatim, and where can a creative effect move? |
| `references/core/governance-and-review.md` | What changed, what could mislead a reader and who can resolve it? |
| `references/locales/` | Which terms, writing conventions and regional checks apply? |
| `references/examples/positive-and-negative-cases.md` | How does changing one fact change the edit? |
| `assets/brand-profile-template.md` | Which brand house-style overrides, decisions and exact proof strings apply to this project? |

Automatic routing follows the task's actual judgment needs rather than internal profile names. A pure brand-story or social-voice brief loads voice and locale guidance without `technical-editorial.md`; any brief with specs, measurements, model/tier configurations, rates, discounts or pricing loads `technical-editorial.md` automatically regardless of industry. Brand-specific house style (such as headline terminal stops, UK quote/dash choices, CJK parenthesis style or compact unit spacing) stays in the user-supplied Brand Profile rather than inside shared defaults.

## A revised advertisement

An approved product page advertises an annual plan. A banner crops out the plan name and keeps the saving. The reviewer checks the banner alone, then compares it with the approved page and the requested crop. Restoring the plan name may solve the problem. A footnote on the original page cannot tell the banner reader which plan qualifies.

Run [the linter](../.agents/skills/marcom-craft/scripts/marcom_lint.py) on each placement separately. Findings use four severity tiers: `ERROR` (mechanical, locked glossary/proof, and commercial math/offer errors), `REVIEW` (evidence, legal screening, ambiguous dates, and unmapped multi-discount checks), `WARNING` (regional lexical tendencies and style drift), and `SUGGESTION` (expression naturalness and cliché clusters). Pass `--brand-profile` for brand house-style overrides, `--offers` for deterministic Offer Schema verification, `--ruleset strict` to promote regional lexicon warnings to errors, and `--disable-rule` for non-protected style rules (commercial accuracy, offer, date, legal-screening, glossary, and proof rules are protected). In `--strict` mode the script exits with 0 for no errors, 1 for `ERROR` findings, and 2 for input or configuration errors.

## Adding a locale

1. Create a file under `references/locales/` with a BCP 47 tag as the filename and the same tag in the `locale` field. Include the language name and review date. Give examples where purpose or audience changes the edit.
2. Link the file directly in `SKILL.md`. Update its description and locale list. Keep shared editorial and technical principles in core modules and brand-specific typography or punctuation choices in user-supplied Brand Profiles.
3. If the linter supports the new locale, add it to the CLI choices and test both a real defect and a legitimate exception. Until then, state the manual review scope.
4. Run the [repository checks](../README.md#verify-and-extend). Compare outputs on new briefs under identical conditions and retain counterexamples. Report human review and model results separately.
