# MarcomCraft Architecture Decision Record (ADR)

## 1. Architectural Goal

Design a portable, maintainable, context-efficient Multilingual Marketing Communications Agent Skill conforming to the [Agent Skills Open Specification](https://agentskills.io/specification) that improves real-world Marcom creation, localization, transcreation, cross-channel adaptation, and editorial review across models and harnesses—without imposing a single brand's house style or bloating agent context windows.

---

## 2. Candidate Architectures Evaluated

Before implementation, three substantively different Skill architectures were evaluated against context budgets, compound workflow ergonomics, trigger precision, locale scalability, and cross-harness portability:

| Dimension | Option A: Unified Hub-and-Spoke (`marcom-craft`) **(Selected)** | Option B: Multi-Skill Suite (`marcom-copy`, `marcom-localize`, `marcom-review`, `marcom-brand`) | Option C: Monolithic Single-File (`SKILL.md` with inline locales) |
| :--- | :--- | :--- | :--- |
| **Always-loaded catalog tax (Level 1)** | ~120–130 tokens (1 skill, ≤480-char description) | ~480–540 tokens (4 skills competing for catalog budget) | ~120–130 tokens |
| **Triggered instructions (Level 2)** | Lean router `SKILL.md` (86 lines, ~1,720 body tokens) | Duplicated shared invariants across 2–4 skill bodies | ~10,000–20,000+ tokens; exceeds `<500 lines / <5,000 tokens` spec guideline by locale #3 |
| **Selective context loading (Level 3)** | **1–3 reference files** for single-locale tasks; `1–2 core + K locales` for multi-locale tasks | High risk of partial triggering on compound tasks ("review EN draft and transcreate to zh-TW & zh-HK") | Zero selectivity; all locales loaded simultaneously |
| **Cross-locale attention hygiene** | **Isolated per locale file** — prevents `zh-CN` / `zh-HK` / `zh-TW` lexical bleed | Shared-rule drift across siblings; cross-skill relative paths break partial installs | Severe cross-locale interference & instruction dilution |
| **DSH 500-char catalog truncation safety** | Single crisp description ≤480 chars (zero truncation) | Each sibling burns 100–150 chars disambiguating itself from siblings | Same L1, but false-positive trigger dumps massive L2 payload |
| **Locale scalability (+N locales)** | `+0` L1 tokens, `+1` routing row per locale; zero core edits | Ambiguous ownership across skills | Merge-conflict hotspot; linear context explosion |
| **Cross-harness installation** | Single folder `.agents/skills/marcom-craft/` | 4 folders must stay synchronized | Single folder, but fails spec size ceilings |

### Decision

**Selected: Option A — Single Unified Hub-and-Spoke Skill (`marcom-craft`)** located at the canonical open-standard path `.agents/skills/marcom-craft/`.

**Evolution Path**: Proprietary company-specific brand guidelines or disjoint disciplines (e.g., programmatic ad bidding, technical SEO schema generation) can coexist cleanly as separate companion skills without modifying `marcom-craft`, governed by `marcom-craft`'s explicit precedence hierarchy:
> **User Brand Voice / Glossary / Legal Constraints > Target Locale Norms > Universal Marcom Principles**

---

## 3. Progressive Disclosure & Module Boundaries

MarcomCraft separates knowledge by **task cohesion** rather than splitting mechanically one-file-per-topic (which causes multi-turn read storms) or dumping everything into `SKILL.md`:

```text
.agents/skills/marcom-craft/
├── SKILL.md                                     # Level 2: Router, universal invariants, precedence, workflow (<250 lines)
├── references/
│   ├── core/
│   │   ├── strategy-and-messaging.md            # Positioning, buyer awareness, value prop, proof tiers, premise challenge
│   │   ├── voice-craft-and-channels.md          # Voice/tone spectrum, anti-slop craft, cross-channel matrix, anti-flattening
│   │   ├── localization-and-transcreation.md    # 4-mode decision matrix, cultural adaptation, terminology, MQM QA
│   │   └── governance-and-review.md             # P0-P3 editorial triage, claim substantiation, inclusive & accessible writing
│   ├── locales/
│   │   ├── en-US.md                             # U.S. English standards, FTC watchouts, formatting, pitfalls
│   │   ├── en-GB.md                             # UK English ASA/CAP/DMCC/FCA standards, British orthography & tone
│   │   ├── zh-CN.md                             # Mainland China GB/T 15834/15835, PRC Ad Law, anti-translationese
│   │   ├── zh-HK.md                             # Hong Kong Track A (書面語) vs Track B (粵文), Cap. 362, HK lexicon
│   │   └── zh-TW.md                             # Taiwan MOE punctuation, NAER lexicon, Fair Trade Act, tone
│   └── examples/
│       └── positive-and-negative-cases.md       # Original cross-locale before/after examples (loaded only when needed)
├── assets/
│   └── brand-profile-template.md                # Optional brand voice & glossary intake template
└── scripts/
    └── marcom_lint.py                           # Optional stdlib-only Python 3 deterministic linter (advisory JSON)
```

### Navigation Discipline
- **Flat 1-hop discovery**: Every reference file is linked directly from `SKILL.md`'s conditional routing table. Reference files do not require multi-hop chaining.
- **Anti-dump rule**: `SKILL.md` explicitly instructs the agent to load *only* the core and locale files matching the active task (typically 2–3 files for single-locale work), never bulk-reading unrelated locales.
- **Deterministic vs. Judgment Boundary**: `scripts/marcom_lint.py` handles mechanical, high-precision checks (locale quotation marks, half-width punctuation in CJK, unambiguous cross-Chinese lexical leaks, HK register mixing, US/UK spelling drift, `20% off` vs `8折` discount math, glossary casing, and advisory regulatory watchlists). Creative persuasion, voice calibration, and strategic judgment remain strictly with the LLM.

---

## 4. Cross-Harness Compatibility & Verification Transparency

MarcomCraft uses only portable `agentskills.io` frontmatter fields (`name`, `description`, `license`, `compatibility`, `metadata`) and keeps `description` under 480 characters so it is never truncated by harnesses with tighter catalog caps (notably DSH's default `catalogDescriptionMaxLength: 500`).

| Harness | Discovery Path(s) | Frontmatter / Spec Notes | Verification Status |
| :--- | :--- | :--- | :--- |
| **DeepSeek Harness (DSH)** | `.dsh/skills/<name>/SKILL.md` (rank 100), `.agents/skills/<name>/SKILL.md` (rank 200) | Verified from `@deepseek-ai/dsh-skill-filesystem` & `@deepseek-ai/dsh-tool-skill` source: 500-char catalog cap, kebab-case `name`, live watch | **Live runtime verified** (discovery, tool loading, reference reads, linter execution, and A/B evals executed in DSH) |
| **OpenAI Codex** | `.agents/skills/<name>/SKILL.md`, `~/.agents/skills/<name>/SKILL.md` | Agent Skills open standard | **Spec-aligned / documented** (not runtime-executed in this environment) |
| **Gemini CLI** | `.agents/skills/<name>/SKILL.md` (preferred alias), `.gemini/skills/<name>/SKILL.md` | Verified from `geminicli.com/docs/cli/skills/` | **Spec-aligned / documented** (not runtime-executed in this environment) |
| **Claude Code** | `.claude/skills/<name>/SKILL.md`, `~/.claude/skills/<name>/SKILL.md` | Verified from `code.claude.com/docs/en/skills`; requires symlink or copy from `.agents/skills/marcom-craft` | **Spec-aligned / documented** (not runtime-executed in this environment) |
| **Google Antigravity** | `.agents/skills/<name>/SKILL.md` | Documented at `antigravity.google/docs/skills/` | **Spec-aligned / documented** (not runtime-executed in this environment) |

Repo-level maintenance tools (`tests/validate_skill.py`, `tests/test_marcom_lint.py`, `evals/`, `docs/`) intentionally live **outside** `.agents/skills/marcom-craft/` so copying or installing the skill bundle remains lightweight and self-contained.
