# MarcomCraft

[English](README.md) · [简体中文](README.zh-CN.md) · [繁體中文（香港）](README.zh-HK.md) · [繁體中文（台灣）](README.zh-TW.md)

**Write the line people remember. Catch the edit that changes the deal.** An [Agent Skill](.agents/skills/marcom-craft/SKILL.md) for marketing copy in US and UK English and Chinese for mainland China, Hong Kong, and Taiwan.

[![GitHub stars](https://img.shields.io/github/stars/FRDian/MarcomCraft?style=flat)](https://github.com/FRDian/MarcomCraft/stargazers) [![Skill validation](https://github.com/FRDian/MarcomCraft/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/FRDian/MarcomCraft/actions/workflows/ci.yml) [![skills.sh installs](https://skills.sh/b/frdian/marcomcraft)](https://www.skills.sh/frdian/marcomcraft/marcom-craft)

## Installation

**Install with Vercel’s [Skills CLI](https://github.com/vercel-labs/skills/blob/main/docs/commands.md) (recommended)**

```bash
npx skills add FRDian/MarcomCraft -g -y
```

`-g` installs MarcomCraft globally across projects. `-y` lets your agent skip Skills CLI confirmation prompts.

For unattended installs, use `npx --yes skills add FRDian/MarcomCraft -g -y`. The `--yes` flag tells `npx` to skip its own prompt to download the CLI.

Omit `-g` for the current project only. To target [a specific agent](https://github.com/vercel-labs/skills/blob/main/docs/agents.md), append its identifier, such as `--agent codex`.

For manual installation, copy the entire [skill folder](.agents/skills/marcom-craft/) into your agent’s skills directory and reload skills.

## What it does

- **Creative copywriting:** find a distinctive angle, write headlines and adapt copy to the channel.
- **Localization & transcreation:** adapt voice, terminology and register for `en-US`, `en-GB`, `zh-CN`, `zh-HK` and `zh-TW`.
- **Editorial review:** protect claims, technical specifications, offer conditions and approved copy.

## Three examples

### Creative copywriting

Take a window poster for a late-night bookshop in London. Customers leave their phones by the door and listen to whole albums on vinyl.

| Draft | Window headline |
| --- | --- |
| Visit us for an unforgettable sensory journey! | **Leave your phone in the felt tray. Stay for Side B.** |

The first line could sell a spa day. The second tells you what to do when you walk in and gives you a reason to stay. [Read the full Nightjar example](evals/v1.3.0_creative_and_editorial/runs/v1.3.0/C05.md).

### Keep the offer intact

The brand is already on the UK ad. The headline gets 40 characters, with no caption.

| Copy | Who would expect the discount? |
| --- | --- |
| Save 20% on your annual plan | Existing subscribers, too. |
| **New customers: 20% off first annual plan** | New customers buying their first annual plan. All 40 characters earn their place. |

If a required deadline won’t fit, MarcomCraft can propose a different headline or flag the space needed for the full offer.

### Adapt to the market and channel

A music app lets people play downloaded playlists offline. Here’s how the same feature might sound on a station poster, in a conversation, and on a help screen.

| Placement | Example copy |
| --- | --- |
| US subway poster · `en-US` | Take your playlist underground. Download it before you ride. |
| UK station poster · `en-GB` | No signal in the tunnel? Good thing you downloaded the playlist. |
| Mainland China push notification · `zh-CN` | 趁有信号，先把歌单下载好。 |
| Hong Kong dialogue · `zh-HK` | 「入隧道都聽到？」「我一早下載咗成張歌單啦。」 |
| Taiwan help screen · `zh-TW` | 先下載播放清單，離線時也能播放。 |

For a Hong Kong campaign, ask for spoken Cantonese in the dialogue and formal written Chinese in the offer terms. Supply [brand preferences](.agents/skills/marcom-craft/assets/brand-profile-template.md) when your team has its own names, punctuation, or tone of voice.

## Try it

```text
$marcom-craft Write a window headline and one line underneath it for Nightjar,
a bookshop and vinyl listening room in Soho. Catch someone walking home
after a loud day at work. Phones go in a felt tray by the door. We play
whole albums. We're open Tuesday to Sunday, 6 pm to midnight.
```

In Codex, use `$marcom-craft`. In other agents, select the skill or mention its name. For recurring work, supply a published voice sample and a [brand profile](.agents/skills/marcom-craft/assets/brand-profile-template.md). Keep current facts and terms separate from the voice sample.

## Documentation

[More examples](docs/EXAMPLES.md) · [Optional linter](docs/LINTER.md) · [How the skill works](docs/ARCHITECTURE.md) · [Editorial sources](docs/SOURCES_AND_PROVENANCE.md) · [Changelog](CHANGELOG.md)

## Evidence and limits

In a [comparison with 1.2.0](evals/v1.3.0_creative_and_editorial/REPORT.md), the 1.3.0 candidate scored higher on creative judgment in all seven new briefs and lower on factual precision in three. One model wrote and judged the copy. Each comparison used one sample per version. These results do not measure the 1.3.1 offer checks.

Before publication, verify new claims, local requirements, and the final layout with the people responsible for sign-off.

### Verify and extend

```bash
python3 -B tests/validate_skill.py
python3 -B tests/test_marcom_lint.py
```

[Earlier evaluations](evals/EVAL_REPORT.md) · [Cross-industry cases](evals/v1.1.0_cross_industry/REPORT.md) · [Add a locale](docs/ARCHITECTURE.md#adding-a-locale) · [Contribute](CONTRIBUTING.md)

## License

[Apache 2.0](LICENSE)
