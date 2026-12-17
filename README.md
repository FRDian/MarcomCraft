# MarcomCraft

[English](README.md) · [简体中文](README.zh-CN.md) · [繁體中文（香港）](README.zh-HK.md) · [繁體中文（台灣）](README.zh-TW.md)

**Write the line people remember. Catch the edit that changes the deal.** An [Agent Skill](.agents/skills/marcom-craft/SKILL.md) for marketing copy in US and UK English and Chinese for mainland China, Hong Kong, and Taiwan.

[![GitHub stars](https://img.shields.io/github/stars/FRDian/MarcomCraft?style=flat)](https://github.com/FRDian/MarcomCraft/stargazers) [![Skill validation](https://github.com/FRDian/MarcomCraft/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/FRDian/MarcomCraft/actions/workflows/ci.yml)

Take a window poster for a late-night bookshop in London. Customers leave their phones by the door and listen to whole albums on vinyl.

| Draft | Window headline |
| --- | --- |
| Visit us for an unforgettable sensory journey! | **Leave your phone in the felt tray. Stay for Side B.** |

The first line could sell a spa day. The second tells you what to do when you walk in and gives you a reason to stay. [Read the full Nightjar example](evals/v1.3.0_creative_and_editorial/runs/v1.3.0/C05.md).

```bash
npx skills add FRDian/MarcomCraft --skill marcom-craft
```

[Claude Code](#claude-code) · [Codex](#codex) · [Cursor](#cursor) · [Gemini CLI](#gemini-cli) · [More ways to install](#installation)

**No terminal?** For a quick trial, paste the [writing instructions](.agents/skills/marcom-craft/SKILL.md) and the [voice guide](.agents/skills/marcom-craft/references/core/voice-craft-and-channels.md) into a chat, then add the brief below without `$marcom-craft`. The [full skill](.agents/skills/marcom-craft/) includes the market guides and optional checks.

## Try it

Tell your agent who will see the copy, where they’ll see it, and what you want them to do. Try the bookshop brief.

```text
$marcom-craft Write a window headline and one line underneath it for Nightjar,
a bookshop and vinyl listening room in Soho. Catch someone walking home
after a loud day at work. Phones go in a felt tray by the door. We play
whole albums. We're open Tuesday to Sunday, 6 pm to midnight.
```

## What changes

### Find the reason to care

A wind-up desk timer has no screen, batteries, or app. The person buying it already owns a perfectly good timer. It’s on the phone they’re trying to put down.

> **Keep time without waking a screen**

That [US launch headline](evals/v1.3.0_creative_and_editorial/runs/v1.3.0/C01.md) sells a moment of quiet. For a musician comparing metronomes, the same product has a more useful opening.

> **Set the tempo from 40 to 208 BPM.** Flip the lever to silence the tick and follow the brass pendulum.

### Keep the offer intact when space runs out

The brand is already on the UK ad. The headline gets 40 characters, with no caption.

| Copy | Who would expect the discount? |
| --- | --- |
| Save 20% on your annual plan | Existing subscribers, too. |
| **New customers: 20% off first annual plan** | New customers buying their first annual plan. All 40 characters earn their place. |

If a required deadline won’t fit, MarcomCraft can propose a different headline or flag the space needed for the full offer.

### Write for the person speaking

A music app lets people play downloaded playlists offline. Here’s how the same feature might sound on a station poster, in a conversation, and on a help screen.

| Placement | Example copy |
| --- | --- |
| US subway poster · `en-US` | Take your playlist underground. Download it before you ride. |
| UK station poster · `en-GB` | No signal in the tunnel? Good thing you downloaded the playlist. |
| Mainland China push notification · `zh-CN` | 趁有信号，先把歌单下载好。 |
| Hong Kong dialogue · `zh-HK` | 「入隧道都聽到？」「我一早下載咗成張歌單啦。」 |
| Taiwan help screen · `zh-TW` | 先下載播放清單，離線時也能播放。 |

For a Hong Kong campaign, ask for spoken Cantonese in the dialogue and formal written Chinese in the offer terms. Supply [brand preferences](.agents/skills/marcom-craft/assets/brand-profile-template.md) when your team has its own names, punctuation, or tone of voice.

### Know what to leave alone

In a [UK speaker leaflet proof](evals/v1.3.0_creative_and_editorial/runs/v1.3.0/C04.md), the approved headline was **Small box. Proper room.** It stayed. The banner promising 25% off *every* speaker needed the missing trade-in condition back.

For a [fleet charger](evals/v1.3.0_creative_and_editorial/runs/v1.3.0/C07.md), the draft promised 100 kWh in 20 minutes. That would take an average of 300 kW from a 120 kW unit. The revised copy dropped the claim and sent the calculation to engineering for review.

## Match your brand’s voice

Give the agent a piece you’ve already published in the same format. Mark the line you’d keep even if the rest changed. The sample sets the rhythm. Only the new brief can supply this campaign’s prices, dates, and promises.

```text
$marcom-craft Rewrite the draft in our voice. Keep the approved product name.
Voice sample only: [paste a published example]
Current facts: [paste the approved terms]
Draft: [paste the copy]
```

## Usage

| What you need | What to ask |
| --- | --- |
| New copy | Write a headline and one line of body copy. Give me the copy only. |
| A local version | Adapt this for Hong Kong. Write the dialogue in Cantonese and the terms in formal written Chinese. |
| An edit | Rewrite the lead. Tell me which product detail you chose and why. |
| A final proof | Compare the approved copy, change list, and new proof. List only outstanding corrections. |

In Codex, use `$marcom-craft`. In other tools, select `marcom-craft` from the skills menu if available. For recurring work, save approved names and style preferences in a [brand profile](.agents/skills/marcom-craft/assets/brand-profile-template.md).

## Installation

Choose your agent. These [Skills CLI](https://github.com/vercel-labs/skills/blob/main/docs/commands.md) commands install the skill across projects. Omit `--global` for the current project only.

### Claude Code

```bash
npx skills add FRDian/MarcomCraft --skill marcom-craft --global --agent claude-code
```

### Codex

```bash
npx skills add FRDian/MarcomCraft --skill marcom-craft --global --agent codex
```

### Cursor

```bash
npx skills add FRDian/MarcomCraft --skill marcom-craft --global --agent cursor
```

### Gemini CLI

```bash
npx skills add FRDian/MarcomCraft --skill marcom-craft --global --agent gemini-cli
```

### Other agents and manual installation

If your agent reads `.agents/skills/`, open this repository as a project. Otherwise, [download the ZIP](https://github.com/FRDian/MarcomCraft/archive/refs/heads/main.zip), unzip it, and copy the entire [`.agents/skills/marcom-craft` folder](.agents/skills/marcom-craft/) into your [agent’s skills directory](https://github.com/vercel-labs/skills/blob/main/docs/agents.md). Keep `SKILL.md`, `references/`, `assets/`, and `scripts/` together. Reload skills.

## How it works

MarcomCraft reads a line the way a customer will see it. A headline next to a price table can lean on that table. A retailer who crops the headline for a banner takes that context away. The [skill](.agents/skills/marcom-craft/SKILL.md) draws on five guides as needed.

### Five questions behind an edit

1. [What does the reader have to gain?](.agents/skills/marcom-craft/references/core/strategy-and-messaging.md)
2. [Would this brand say it that way, in this space?](.agents/skills/marcom-craft/references/core/voice-craft-and-channels.md)
3. [Will a local reader know what to do next?](.agents/skills/marcom-craft/references/core/localization-and-transcreation.md)
4. [Do the numbers describe the same product and conditions?](.agents/skills/marcom-craft/references/core/technical-editorial.md)
5. [What changed since sign-off, and what still needs fixing?](.agents/skills/marcom-craft/references/core/governance-and-review.md)

## Full example

The UK team asked for three changes to the speaker leaflet. Add the trade-in offer, update the price to £299, and change the studio to Covent Garden. Retailers will also run the banner on its own.

<details>
<summary>Compare the printer’s proof and the corrected leaflet</summary>

**Printer’s proof**

```text
Top promo banner: Save 25% on every Sound Loom until 30/06/2027
Headline: Small box. Proper room.
Body: SoundLoom fills a study without taking over the shelf. Up to 18 hours of playback per charge.¹ Now £299.
Price line: £279 (inc. VAT). Free UK delivery.
Retail line: Hear it at Sound Loom Studio Covent Garden.
Legal line: © 2027 Loom Acoustics Ltd.
```

**Corrected copy**

```text
Top promo banner: Save 25% on Sound Loom when you trade in an eligible wired or Bluetooth speaker by 30 June 2027.
Headline: Small box. Proper room.
Body: Sound Loom fills a study without taking over the shelf. Up to 18 hours of playback per charge.¹
Price line: £299 (inc. VAT). Free UK delivery.
Retail line: Hear it at Sound Loom Studio Covent Garden.
Footnote: ¹Tested at 50% volume with ANC on. Actual battery life varies by content and settings.
Legal line: © 2027 Loom Acoustics Ltd.
```

The headline and studio line stayed. The edit restored the trade-in requirement, the space in the product name, and the battery footnote. It also resolved the two conflicting prices. [Read the production notes](evals/v1.3.0_creative_and_editorial/runs/v1.3.0/C04.md) for the eligibility question that still needs sign-off.

</details>

## Optional checks

Writing and editing need no Python. For repeatable checks, run the following examples from the repository root with Python 3.10 or later. No extra packages are required.

<details>
<summary>Check a proof</summary>

Put the visible copy in `draft.txt` and save this as `proof.json`. Start with `Color Dock` and `Annual plans only.` on separate lines. Run the check, delete the second line, and run it again to see the missing condition flagged.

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

`do_not_translate` protects the spelling. `required_terms` catches a missing name. Each entry in `proof_lines` must appear exactly once on its own line, ignoring outer whitespace. [More settings](.agents/skills/marcom-craft/assets/brand-profile-template.md)

</details>

“Buy 3, save 20%” became “买两件享八折”. The saving is right. The minimum purchase just dropped from three items to two.

<details>
<summary>Check an offer</summary>

Save the [paired facts example](.agents/skills/marcom-craft/assets/brand-profile-template.md#paired-offer-facts) as `facts.json`. Put `Buy 3, save 20%.` in `source.txt` and `买两件享八折。` in `draft.txt`, including punctuation. Expect a `minimum_quantity` error.

```bash
python3 -B .agents/skills/marcom-craft/scripts/marcom_lint.py \
  --locale zh-CN --source-file source.txt --file draft.txt --offers facts.json --strict --format text
```

The script checks the excerpts and the facts you recorded. An editor still needs to verify their meaning and completeness. Even with `--strict`, a `REVIEW` alone exits 0. Check `summary.needs_review` in JSON.

</details>

## Evidence and limits

In a [comparison with 1.2.0](evals/v1.3.0_creative_and_editorial/REPORT.md), the 1.3.0 candidate scored higher on creative judgment in all seven new briefs and lower on factual precision in three. One model wrote and judged the copy. Each comparison used one sample per version. These results do not measure the 1.3.1 offer checks.

Before publication, verify new claims, local requirements, and the final layout with the people responsible for sign-off.

### Verify and extend

```bash
python3 -B tests/validate_skill.py
python3 -B tests/test_marcom_lint.py
```

[Earlier evaluations](evals/EVAL_REPORT.md) · [Cross-industry cases](evals/v1.1.0_cross_industry/REPORT.md) · [Add a locale](docs/ARCHITECTURE.md#adding-a-locale) · [Contribute](CONTRIBUTING.md)

## Sources

The [editorial reference index](docs/SOURCES_AND_PROVENANCE.md) links each guide to its sources, from positioning and advertising craft to measurement standards and local writing conventions.

## Version history

[Changelog](CHANGELOG.md)

## License

[Apache 2.0](LICENSE)
