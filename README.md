# MarcomCraft

[English](README.md) · [简体中文](README.zh-CN.md)

**Write the line people remember. Catch the edit that changes the deal.**

MarcomCraft is an [Agent Skill](.agents/skills/marcom-craft/SKILL.md) for writing, adapting, and proofing marketing copy in US and UK English and in Chinese for mainland China, Hong Kong, and Taiwan.

Take a window poster for a late-night bookshop in London. Customers leave their phones by the door and listen to whole albums on vinyl.

| Draft | Window headline |
| --- | --- |
| Visit us for an unforgettable sensory journey! | **Leave your phone in the felt tray. Stay for Side B.** |

The first line could sell a spa day. The second tells you what to do when you walk in and gives you a reason to stay. [Read the full Nightjar example](evals/v1.3.0_creative_and_editorial/runs/v1.3.0/C05.md).

```bash
npx skills add FRDian/MarcomCraft --skill marcom-craft
```

[Try a brief](#try-a-brief) · [Other ways to install](#install) · [Check a proof](#check-a-proof)

## Try a brief

Paste this into your agent. Give it one detail a customer would notice and tell it where the words will appear.

```text
$marcom-craft Write a window headline and one line underneath it for Nightjar,
a bookshop and vinyl listening room in Soho. Catch someone walking home
after a loud day at work. Phones go in a felt tray by the door. We play
whole albums. We're open Tuesday to Sunday, 6 pm to midnight.
```

Already have a draft? Add a line you like, a line you hate, and anything that’s been signed off. For a final proof, attach the approved copy, the requested changes, and the new version.

## What changes on the page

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

## Install

If your agent discovers `.agents/skills/`, open this checkout to use the local version. Otherwise, use the [Skills CLI](https://github.com/vercel-labs/skills/blob/main/docs/commands.md) above or copy the entire [marcom-craft folder](.agents/skills/marcom-craft/) to your agent’s skills directory. Reload skills after installation. Writing and editing work without Python.

<details>
<summary>Manual installation for macOS, Linux, or Windows</summary>

Run from a directory where you want a fresh clone. These commands leave an existing skill installation intact.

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

</details>

## Check a proof

For a quick review, ask your agent to flag only the changes the printer still needs to make. If a name or legal line must survive exactly, the optional Python 3.10+ script can verify it on each placement. It uses only the standard library.

<details>
<summary>Check an approved name and a required line</summary>

From the repository root, put the visible copy for one placement in `draft.txt`. For a UK proof with a fixed product name and an approved condition, save this as `proof.json`.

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

`do_not_translate` protects a name when present. `required_terms` catches an omission. Each entry in `proof_lines` must appear once on its own line after trimming outer whitespace. Inspect the [template](.agents/skills/marcom-craft/assets/brand-profile-template.md) for more options.

Use `--brand-profile` for house style and `--ruleset strict` to promote regional lexical warnings to errors. Only non-protected style checks can be disabled. Protected checks remain active on glossary terms.

</details>

## Check an offer

“Buy 3, save 20%” became “买两件享八折”. The saving is right. The minimum purchase just dropped from three items to two.

Ask the agent to read each version independently and check who qualifies, what they get, and what they’ll pay next. Simple offers need no JSON.

<details>
<summary>Compare recorded facts for a complex offer</summary>

- With an English source, `--source-file` screens for discount numbers and qualifiers. An `--offers` list checks local numbers and supplied terms near product names.
- For complex offers, use the [paired facts example](.agents/skills/marcom-craft/assets/brand-profile-template.md#paired-offer-facts) with source and target files in any supported languages. To try it, save the example JSON as `facts.json`. Put `Buy 3, save 20%.` in `source.txt` and `买两件享八折。` in `draft.txt`, including the punctuation. Expect a `minimum_quantity` error.

```bash
python3 -B .agents/skills/marcom-craft/scripts/marcom_lint.py \
  --locale zh-CN --source-file source.txt --file draft.txt --offers facts.json --strict --format text
```

The script checks excerpts and supplied values. The editor verifies their meaning and completeness. In 1.3.1, ambiguous terms such as “free” can produce `REVIEW` instead of a hard error. With `--strict`, review alone still exits 0. Check `summary.needs_review` in JSON before sign-off.

</details>

## Verify and extend

The [creative and editorial evaluation](evals/v1.3.0_creative_and_editorial/REPORT.md) includes the briefs, both drafts, and the judges’ notes. The 1.3.0 candidate scored higher on creative judgment in all seven new briefs and lower on factual precision in three. One model wrote and scored the copy. Each scored pair contains one sample per version. Check the facts and the final layout before publishing.

```bash
python3 -B tests/validate_skill.py
python3 -B tests/test_marcom_lint.py
```

[Earlier evaluations](evals/EVAL_REPORT.md) · [Cross-industry cases](evals/v1.1.0_cross_industry/REPORT.md) · [Editorial sources](docs/SOURCES_AND_PROVENANCE.md) · [Add a locale](docs/ARCHITECTURE.md#adding-a-locale) · [Contribute](CONTRIBUTING.md)

[1.3.1 changelog](CHANGELOG.md) · [Apache 2.0](LICENSE)
