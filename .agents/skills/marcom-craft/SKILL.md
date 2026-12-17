---
name: marcom-craft
description: Draft, rewrite, localize, transcreate and proofread marketing communications in en-US, en-GB, zh-CN, zh-HK and zh-TW across industries. Use for positioning, launch copy, channel adaptation, technical specs, copy review, revised artwork, UI naming, offer and claim checks. Excludes literal contract translation, general product support and programming.
license: Apache-2.0
compatibility: Optional linter requires Python 3.10+ and the standard library. Review manually when shell access is unavailable.
metadata:
  version: "1.2.0"
  locales: "en-US, en-GB, zh-CN, zh-HK, zh-TW"
---

# MarcomCraft

## Decide what the reader will encounter

Identify the requested intervention (write, adapt, review, proof or approve), who is speaking, to whom, and what the reader can see or do in this placement. Proofing grants less discretion than rewriting. Preserve an approved solution when it still works.

Read only matching files relative to this folder. Combine rows for compound briefs and reuse each loaded file.

| Need | Read |
| --- | --- |
| Create or reposition | references/core/strategy-and-messaging.md and references/core/voice-craft-and-channels.md |
| Rewrite voice, adapt channels/placements, write film or social | references/core/voice-craft-and-channels.md |
| Technical specs, metrics, units, models/tiers, rates, discounts or pricing | references/core/technical-editorial.md |
| Localize or transcreate, including US to UK, or manage product/feature/UI naming | references/core/localization-and-transcreation.md |
| Claims, footnotes, accessibility, copy review, revised proofs, layouts or final sign-off | references/core/governance-and-review.md |
| Ambiguous edit with plausible alternatives | references/examples/positive-and-negative-cases.md |
| Capture a reusable brief, brand house style or exact proof checks | assets/brand-profile-template.md |

Add each target market only. Use references/locales/en-US.md, references/locales/en-GB.md, references/locales/zh-CN.md, references/locales/zh-HK.md or references/locales/zh-TW.md. For other markets state relevant uncertainty. Use the locale guidance as editorial defaults. Confirm market-specific decisions with a local reviewer.

## Resolve disagreements by what each source controls

- Evidence constrains the offer. Match entity, version, market, channel and timeframe before carrying any detail across. A speaker cannot promise another party's performance. If the brief conflicts with the evidence, keep the strongest true proposition and separate the open issue.
- An approved quotation, defined term, exact identifier or legal line controls its own span. A verified interface, physical panel, label or release controls where to act on that product. A picture proves appearance only. Without a verified action mapping, describe the confirmed behaviour and query the interaction. The brand glossary controls naming in prose. When two authorities conflict, scope them separately, flag the conflict and hold the affected use if both are mandatory. Never silently correct a locked string.
- Samples control voice for that speaker. Decide register by layer, including embedded dialogue. Approved brand samples, supplied Brand Profile house style and medium constraints override generic editorial defaults for that brand only; never carry one brand's house style into another brief. Treat statutory summaries as screening prompts for current local review.
- For each independently seen unit, read the promise alone. Reattach necessary limits in view or narrow the promise. Test a near-miss reader or configuration that should be excluded. When correcting scope, name the unintended reading. Check that another unit, image, caption or destination cannot reverse the meaning. After shortening, reread as the actual addressee. Preserve the cue that lets that group recognise itself, without turning a target audience into an eligibility rule.

## Hand back the requested artifact

Give usable copy first unless the user requests another order. Keep exact counts, required fields and plain-text surfaces. For proof-only work give the requested corrections. Do not turn it into a creative rewrite. Keep queries out of customer text. Write review notes in plain editorial terms tailored to defects actually present—no internal jargon or boilerplate checks. When approval is blocked, identify the affected location, owner or evidence needed and what can still be used. Avoid invented placeholders, credentials, facts, testimonials, contact details or working links. No unsolicited workflow or tool commentary.

When shell access permits, check each finished customer text separately with Python 3.10+ (stdlib). Run from this folder, substituting locale and file.

    python3 -B scripts/marcom_lint.py --locale zh-HK --register formal --strict --format text --file draft.txt

Use colloquial for Cantonese dialogue. Pass --brand-profile for house_style overrides and rule_exemptions, --glossary for scoped JSON locks, --source-file for an aligned English offer, and --offers with structured Offer Schema JSON (extracted from the brief) to deterministically verify product-to-discount mapping, qualifiers, eligibility and plan scope. Use --ruleset strict to promote regional lexical warnings to errors, or --disable-rule for non-protected style rules (commercial accuracy, offer, date, legal-screening, glossary and proof rules cannot be disabled or bypassed by DNT). Findings are layered as ERROR, REVIEW, WARNING and SUGGESTION. Resolve flags against context and approved exceptions—never blindly accept a suggestion on ambiguous dates or quoted material. Without shell access perform the matching checks manually. Clean lint cannot establish meaning, legal clearance, rendered fit or link availability.
