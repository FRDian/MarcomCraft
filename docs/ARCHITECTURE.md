# MarcomCraft architecture

The installable unit is [marcom-craft](../.agents/skills/marcom-craft/). Keep the entry point, references, assets and script together. The agent can work without a shell.

## How the agent selects guidance

[SKILL.md](../.agents/skills/marcom-craft/SKILL.md) identifies the requested intervention and target markets. Read each relevant file once. For a return proof in a single language, start with governance and the target locale. Add localization when comparing a translation, or voice guidance when rewriting is in scope.

| Path inside the bundle | Decision |
| --- | --- |
| `references/core/strategy-and-messaging.md` | Which value layer, differentiation angle and proof currency fit this audience and brief? |
| `references/core/voice-craft-and-channels.md` | How does the copy earn attention, resonance and memory in this placement—and compress without losing the hook? |
| `references/core/technical-editorial.md` | Do coupled specs, units, configurations, rates and prices agree physically/arithmetically and stay scoped? |
| `references/core/localization-and-transcreation.md` | What stays locked verbatim, and what should be re-created natively for local audience insight and culture? |
| `references/core/governance-and-review.md` | How much editorial latitude applies, what could mislead, and what must stay out of publishable copy? |
| `references/locales/` | Which terms, writing conventions and regional checks apply? |
| `references/examples/positive-and-negative-cases.md` | How does changing one constraint or fact shift the creative or editorial choice? |
| `assets/brand-profile-template.md` | Which brand house-style overrides, decisions and exact proof strings apply to this project? |

Automatic routing follows the task's actual judgment needs rather than internal profile names. A pure brand-story or social-voice brief loads voice and locale guidance without `technical-editorial.md`; any brief with specs, measurements, model/tier configurations, rates, discounts or pricing loads `technical-editorial.md` automatically regardless of industry. Brand-specific house style (such as headline terminal stops, UK quote/dash choices, CJK parenthesis style or compact unit spacing) stays in the user-supplied Brand Profile rather than inside shared defaults.

## A revised advertisement

An approved product page advertises an annual plan. A banner crops out the plan name and keeps the saving. The reviewer checks the banner alone, then compares it with the approved page and the requested crop. Restoring the plan name may solve the problem. A footnote on the original page cannot tell the banner reader which plan qualifies.

## Offer review and automation

The agent reads the source and the final placement independently, resolves what each condition modifies and checks what a buyer actually pays. Apply the same reasoning without a shell. Keep the [linter](../.agents/skills/marcom-craft/scripts/marcom_lint.py) local and dependency-free.

- **Text checks.** English `--source-file` scans discount notation. Existing `--offers` lists, including Brand Profile offers, flag unexpected numbers and missing terms near product names. Nearby wording is only a clue to scope. Free text cannot establish equivalence between a bundle and a minimum purchase or allocate a discount across periods.
- **Paired facts.** For complex cases the editor supplies a [comparisons object](../.agents/skills/marcom-craft/assets/brand-profile-template.md#paired-offer-facts) to `--offers` along with the source and target. This replaces English source scanning for that run. Brand Profile checks still run. The script checks excerpts against unmasked visible spans and compares the supplied values, including decimal amounts. Missing or changed fields and stale excerpts raise errors. Explicitly unknown values require review. Material terms missing from both readings remain the editor's responsibility.
- **Automation.** `ERROR` flags discrepancies, `REVIEW` requires a decision, `WARNING` identifies potential style drift and `SUGGESTION` offers optional edits. With `--strict`, the exit codes are 0 for no errors, 1 for errors and 2 for invalid input. JSON `summary.pass` still means zero errors. Check `summary.needs_review` separately, even if the exit code is 0. Text output displays `[REVIEW]` when review is pending without errors. Protected commercial, glossary, proof, date and legal screening rules cannot be disabled.

Test mechanical checks with known input pairs, including contradictory values, missing evidence and unknowns. Evaluate agent extraction separately against new briefs, inspecting the readings and revised copy. Keep historical evaluation outputs tied to the versions tested.

## Adding a locale

1. Create a file under `references/locales/` with a BCP 47 tag as the filename and the same tag in the `locale` field. Include the language name and review date. Give examples where purpose or audience changes the edit.
2. Link the file directly in `SKILL.md`. Update its description and locale list. Keep shared editorial and technical principles in core modules and brand-specific typography or punctuation choices in user-supplied Brand Profiles.
3. If the linter supports the new locale, add it to the CLI choices and test both a real defect and a legitimate exception. Until then, state the manual review scope.
4. Run the [repository checks](../README.md#verify-and-extend). Compare outputs on new briefs under identical conditions and retain counterexamples. Report human review and model results separately.
