# MarcomCraft (`v1.0.0`)

**An open-source, brand-agnostic, multilingual Marketing Communications (Marcom) Agent Skill** built on the [Agent Skills Open Specification](https://agentskills.io/specification).

[English](README.md) | [简体中文](README.zh-CN.md)

---

## Why MarcomCraft?

General-purpose LLMs routinely produce recognizable marketing defects—empty "AI slop" buzzwords, feature dumps disconnected from buyer outcomes, unsubstantiated claims that trigger advertising-law liability, literal translationese, cross-Chinese lexical bleed (`zh-CN` / `zh-HK` / `zh-TW`), US/UK orthographic drift (`en-US` / `en-GB`), and voice flattening that turns quirky or technical brands into polite corporate templates.

**MarcomCraft** packages mature Marcom methodology, regional linguistic & regulatory standards, editorial review triage, and a zero-dependency deterministic linter into a lean, progressive-disclosure Agent Skill:

- **Full-Lifecycle Capability**: Create, rewrite, position, localize, transcreate, adapt across channels, and perform P0–P3 editorial/compliance reviews.
- **Brand-Agnostic by Design**: Preserves distinctive brand voices (terse developer, witty indie, luxury editorial, institutional financial) instead of imposing one house style. User brand rules and glossaries always take precedence.
- **Five Locale Modules**: Separates universal Marcom judgment from five dedicated, isolated locale modules—**`en-US`**, **`en-GB`** (UK English; `en-UK` alias supported), **`zh-CN`**, **`zh-HK`**, and **`zh-TW`**.
- **Context-Efficient Progressive Disclosure**: `SKILL.md` is **85 lines** (~1,850 est. tokens) with a **349-character** catalog description (safe under DSH's 500-char catalog truncation and the 1,024-char Agent Skills spec). Agents load only the 2–4 reference modules matching the active task.
- **Deterministic Mechanical QA**: Includes a pure Python 3 stdlib linter (`marcom_lint.py`) checking locale punctuation, script purity, cross-Chinese lexical leaks, Hong Kong register mixing, US/UK spelling drift, glossary casing, and bilingual discount math (`20% off` → `8 折`).

---

## Development & Regression Evaluation

MarcomCraft includes archived development and regression examples, not an independent generalization benchmark. T01–T07 informed skill development; H01–H04 were used to identify and remediate defects. Their post-remediation scores therefore measure performance on known cases, not on an untouched holdout set. The original records are retained for transparency.

| Archived suite | Without skill | With skill | Mean difference |
| :--- | ---: | ---: | ---: |
| H01–H04 (post-remediation) | 7.18 | 8.60 | +1.43 |
| T01–T07 (development, mixed iterations) | 8.37 | 9.14 | +0.77 |

These are single-sample, model-judged results from one model family; baseline judge scores varied across iterations. They do not establish statistical significance or cross-model improvement. The en-GB module was not included in these paired quality evaluations.

Archived DSH trigger checks: 11/11 correct (7/7 positive, 4/4 negative). See [evaluation report](evals/EVAL_REPORT.md) and [raw examples and available judge records](evals/benchmark/). An untouched multi-model evaluation remains future work.

---

## Supported Locales

| Locale | Market | Key Standards Anchors |
| --- | --- | --- |
| **`en-US`** | United States | FTC Act §5, 16 CFR Parts 233/251/255/260, CAN-SPAM, PlainLanguage.gov, WCAG 2.2, CLDR |
| **`en-GB`** | United Kingdom *(CLI alias `en-UK`)* | UK ASA / CAP Code, DMCC Act 2024, FCA Consumer Duty / BCOBS / FSMA s.21, UK GDPR & PECR, GOV.UK Style Guide, CLDR |
| **`zh-CN`** | Mainland China | GB/T 15834-2011, GB/T 15835-2011, W3C `clreq`, PRC Advertising Law, SAMR 2023 Guidelines, 2022 Price Rules |
| **`zh-HK`** | Hong Kong | Track A (`港式書面語`) vs. Track B (`港式口語/粵文`), Cap. 362 Trade Descriptions Ordinance, Cap. 486, HK EDB, W3C `clreq` |
| **`zh-TW`** | Taiwan | Taiwan MOE《重訂標點符號手冊》, NAER《樂詞網》, Fair Trade Act Art. 21, Consumer Protection Act, W3C `clreq` |

---

## Installation & Harness Compatibility

The canonical skill bundle lives at **`.agents/skills/marcom-craft/`**.

| Agent Harness | Discovery / Install Path | Compatibility Status |
| :--- | :--- | :--- |
| **DeepSeek Harness (DSH)** | Auto-discovered at `<projectRoot>/.agents/skills/marcom-craft/` (or `~/.agents/skills/marcom-craft/`) | **Live runtime verified** (discovery, `skill` tool loading, selective reference reads, linter execution, 11/11 archived live trigger checks) |
| **OpenAI Codex** | `<repoRoot>/.agents/skills/marcom-craft/` or `~/.agents/skills/marcom-craft/` | Spec-aligned (`agentskills.io`); note Codex CLI `>=0.176.0` omits descriptions by default unless `$marcom-craft` is invoked or `omit_skill_descriptions = false` is set |
| **Gemini CLI** | `.agents/skills/marcom-craft/` (preferred alias) or `.gemini/skills/marcom-craft/` | Spec-aligned (`geminicli.com/docs/cli/skills/`); not runtime-executed here |
| **Claude Code** | Copy or symlink to `.claude/skills/marcom-craft` or `~/.claude/skills/marcom-craft` | Spec-aligned (`code.claude.com/docs/en/skills`); not runtime-executed here |
| **Google Antigravity** | `.agents/skills/marcom-craft/` | Spec-aligned (`antigravity.google/docs/skills/`); not runtime-executed here |

### Quick Install

Choose the destination for your harness. The examples below install from a local clone; choose a new clone directory or update an existing clone with Git. Existing installed skills are never deleted or overwritten automatically.

**macOS / Linux (POSIX shell):**

```bash
git clone https://github.com/FRDian/MarcomCraft.git
src="$PWD/MarcomCraft/.agents/skills/marcom-craft"
# Global install; for project scope, set dest to "$PWD/.agents/skills/marcom-craft".
# For Claude Code use "$HOME/.claude/skills/marcom-craft".
dest="$HOME/.agents/skills/marcom-craft"
if [ -e "$dest" ] || [ -L "$dest" ]; then
  printf 'Destination already exists: %s\nReview and back up your installed copy before replacing it.\n' "$dest"
else
  mkdir -p "$(dirname "$dest")" && cp -R "$src" "$dest"
fi
```

**Windows (PowerShell):**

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

To update or uninstall, review the exact installed directory and your local changes first. Restart or reload skills according to your harness documentation. The optional linter requires Python 3.10+; no third-party packages are required.

---

## Repository Layout

```text
MarcomCraft/
├── .agents/skills/marcom-craft/           # Self-contained, installable Agent Skill bundle
│   ├── SKILL.md                           # Lean router, precedence hierarchy & invariants (85 lines)
│   ├── references/
│   │   ├── core/                          # 4 task-cohesive methodology modules
│   │   │   ├── strategy-and-messaging.md
│   │   │   ├── voice-craft-and-channels.md
│   │   │   ├── localization-and-transcreation.md
│   │   │   └── governance-and-review.md
│   │   ├── locales/                       # 5 isolated BCP 47 locale guides
│   │   │   ├── en-US.md
│   │   │   ├── en-GB.md
│   │   │   ├── zh-CN.md
│   │   │   ├── zh-HK.md
│   │   │   └── zh-TW.md
│   │   └── examples/
│   │       └── positive-and-negative-cases.md
│   ├── assets/
│   │   └── brand-profile-template.md      # Optional YAML brand voice & glossary template
│   └── scripts/
│       └── marcom_lint.py                 # Zero-dependency Python 3 deterministic linter
├── docs/
│   ├── ARCHITECTURE.md                    # Architecture decision record (ADR)
│   └── SOURCES_AND_PROVENANCE.md          # Standards traceability & IP governance
├── evals/
│   ├── cases.json                         # Core Marcom test suite (T01–T07)
│   ├── trigger_queries.json               # Should-trigger & near-miss negative queries
│   ├── runs/                              # Archived T01–T07 baseline & with-skill outputs
│   ├── benchmark/                         # H01–H04 blind A/B outputs, judge logs & trigger results
│   └── EVAL_REPORT.md                     # Consolidated benchmark & evaluation report
├── tests/
│   ├── validate_skill.py                  # Spec, token-budget, link & hygiene validator
│   └── test_marcom_lint.py                # Deterministic linter unit & CLI tests (unit and CLI tests)
├── CHANGELOG.md
└── LICENSE                                # Apache License 2.0
```

---

## Using the Deterministic Linter & Validators

No `pip install` needed—Python 3 standard library only:

```bash
# Lint copy for a target locale (en-US | en-GB / en-UK | zh-CN | zh-HK | zh-TW)
python3 .agents/skills/marcom-craft/scripts/marcom_lint.py \
  --locale en-GB \
  --file draft.md \
  --format text

# Hong Kong formal vs. colloquial register check
python3 .agents/skills/marcom-craft/scripts/marcom_lint.py \
  --locale zh-HK --register formal --file hk_landing.md --format text

# Bilingual discount math parity + brand glossary verification
python3 .agents/skills/marcom-craft/scripts/marcom_lint.py \
  --locale zh-TW --source-file source_en.md --glossary glossary.json --file draft_tw.md --strict

# Validate skill specification compliance & run unit tests
python3 tests/validate_skill.py
python3 tests/test_marcom_lint.py
```

---

## IP Governance, Disclaimers & License

- **Public-Standards Knowledge Base**: Normative rules trace to public national/international standards, statutes, and established professional frameworks (see [`docs/SOURCES_AND_PROVENANCE.md`](docs/SOURCES_AND_PROVENANCE.md)).
- **Not Legal Advice**: Regulatory summaries (FTC, UK ASA/CAP/DMCC/FCA, PRC Advertising Law, HK Cap. 362, Taiwan Fair Trade Act) serve as early editorial risk screening, not formal legal counsel.
- **License**: Original project artifacts are licensed under the [**Apache License 2.0**](LICENSE). Cited external standards and statutes remain subject to their respective rights holders.
