# MarcomCraft 1.2.0

[English](README.md) · [简体中文](README.zh-CN.md)

MarcomCraft is an [Agent Skill](.agents/skills/marcom-craft/SKILL.md) for writing, adapting and proofing marketing copy in US and UK English and Chinese for mainland China, Hong Kong and Taiwan.

## Try it on a campaign

> $marcom-craft Write a subject line and a 40-character ad for UK customers. New customers save 20% on their first annual plan. The ad runs without a caption. Keep the offer accurate in both places.

The subject can say **New customers save 20% on their first annual plan**. If the ad cannot fit all the conditions, a line such as **Explore annual plans for new customers** gives readers a next step without promising a discount to everyone. If the offer must appear, request more space or an approved shorter line.

| Task | What to supply | What to check |
| --- | --- | --- |
| Write or adapt | Audience, speaker, channel, evidence and a voice sample | Each placement makes sense on its own. |
| Localize or transcreate | Locale, approved names, screenshots and any visual cue | The local line preserves the action, eligibility and intended payoff. |
| Proof a revision | Signed-off copy, requested edits and the new proof | Review omissions, new claims and notes attached to the wrong text. |

Use `en-US`, `en-GB`, `zh-CN`, `zh-HK` or `zh-TW`. For Hong Kong dialogue, specify the speaker and register. Technical, quantitative and commercial rules in [technical-editorial.md](.agents/skills/marcom-craft/references/core/technical-editorial.md) load automatically when a brief involves specs, units, configurations, rates or pricing—across manufacturing, automotive, chemicals, life sciences, SaaS, finance, retail and consumer hardware—while pure creative briefs skip them. Supply brand-specific house style (headline stops, quotation style, dash spacing, parenthesis or unit-spacing overrides) via the [brand profile template](.agents/skills/marcom-craft/assets/brand-profile-template.md).

## Install

Open this repository in an agent that discovers `.agents/skills/`, or copy the entire `marcom-craft` folder to your agent's skills directory. Reload skills after installing. The examples below install for your account from a fresh clone and leave an existing installation intact.

**macOS / Linux (Bash)**

```bash
git clone https://github.com/FRDian/MarcomCraft.git
src="$PWD/MarcomCraft/.agents/skills/marcom-craft"
# Global install. For project scope, set dest to "$PWD/.agents/skills/marcom-craft".
# For Claude Code use "$HOME/.claude/skills/marcom-craft".
dest="$HOME/.agents/skills/marcom-craft"
if [ -e "$dest" ] || [ -L "$dest" ]; then
  printf 'Destination already exists: %s\nReview and back up your installed copy before replacing it.\n' "$dest"
else
  mkdir -p "$(dirname "$dest")" && cp -R "$src" "$dest"
fi
```

**Windows (PowerShell)**

```powershell
git clone https://github.com/FRDian/MarcomCraft.git
$src = Join-Path $PWD 'MarcomCraft/.agents/skills/marcom-craft'
$dest = Join-Path $HOME '.agents/skills/marcom-craft'
# For project scope, use $PWD instead of $HOME; for Claude Code use .claude/skills.
if (Test-Path -LiteralPath $dest) {
    Write-Warning "Destination exists; review and back up your installed copy before replacing it."
} else {
    New-Item -ItemType Directory -Force -Path (Split-Path $dest) | Out-Null
    Copy-Item -LiteralPath $src -Destination $dest -Recurse
}
```

## Check a proof

The optional linter uses Python 3.10+ with no external packages. From the repository root, put the visible copy for one placement in `draft.txt`. For a UK proof with a fixed product name and an approved condition, save this as `proof.json`.

```json
{
  "do_not_translate": ["Color Dock"],
  "required_terms": ["Color Dock"],
  "proof_lines": ["Annual plans only."]
}
```

```bash
python3 -B .agents/skills/marcom-craft/scripts/marcom_lint.py \
  --locale en-GB --file draft.txt --glossary proof.json --strict --format text
```

`do_not_translate` protects a name when present. `required_terms` catches an omission. Each entry in `proof_lines` must appear once on its own line after trimming outer whitespace. Inspect the [template](.agents/skills/marcom-craft/assets/brand-profile-template.md) for more options. For an English offer translated into Chinese, add `--source-file offer.txt` and choose the target locale. Match each discount to its product by hand.

To apply brand house-style overrides (such as curved quotes in `zh-TW` or Oxford `-ize` in `en-GB`), pass `--brand-profile profile.json`, `--ruleset standard|strict`, or `--disable-rule <RULE_ID>` (non-protected style rules only; commercial accuracy, offer, date, legal-screening, glossary, and proof rules cannot be disabled or bypassed by `do_not_translate`). For multi-product or qualified offers, pass `--offers offers.json` to deterministically verify product-to-discount alignment, qualifiers (`up_to`), eligibility, and plan scope.

## Verify and extend

```bash
python3 -B tests/validate_skill.py
python3 -B tests/test_marcom_lint.py
```

The checks cover bundle structure and selected mechanical errors. A clean result cannot establish that a claim is true or a layout fits. The [v1.0.0 evaluation archive](evals/EVAL_REPORT.md) covers version 1.0.0; the [v1.2.0 cross-industry evaluation](evals/v1.1.0_cross_industry/REPORT.md) compares version 1.1.0 against the refactored 1.2.0 release candidate. See [architecture](docs/ARCHITECTURE.md) for module boundaries and [editorial references](docs/SOURCES_AND_PROVENANCE.md) for review scope.

[Apache License 2.0](LICENSE)
