# Knowledge Sources, Traceability & IP Governance

MarcomCraft is an open-source project released under the **Apache License 2.0**. Every normative rule, editorial standard, regulatory guardrail, and locale convention in this repository is authored from **publicly accessible, authoritative standards, statutes, and established professional literature**, without reproducing proprietary corporate prose, examples, or trademark lists.

---

## 1. Knowledge Traceability Matrix

| MarcomCraft Module | Knowledge Domain | Authoritative Public Sources & Standards | Usage & Licensing Basis |
| :--- | :--- | :--- | :--- |
| `SKILL.md` | Agent Skill structure, progressive disclosure, description limits | [Agent Skills Open Specification](https://agentskills.io/specification); `@deepseek-ai/dsh-skill-filesystem` & `@deepseek-ai/dsh-tool-skill` runtime contracts | Open technical specification (Apache-2.0 / CC-BY-4.0 docs); original implementation |
| `references/core/strategy-and-messaging.md` | Positioning, buyer awareness stages, JTBD value framing, proof hierarchy | Publicly established marketing strategy frameworks: April Dunford (*Obviously Awesome* positioning components), Eugene Schwartz (*Breakthrough Advertising* 5 awareness stages), Clayton Christensen / Bob Moesta (Jobs-to-be-Done) | Conceptual synthesis in original prose; no copyrighted text reproduced |
| `references/core/voice-craft-and-channels.md` | Plain language, scannability, tone dimensions, cross-channel craft | [PlainLanguage.gov](https://www.plainlanguage.gov/guidelines/) (U.S. Federal Plain Language Guidelines); [USWDS Content Guide](https://designsystem.digital.gov/documentation/content-guide/); Nielsen Norman Group empirical reading/scanning & 4 tone-of-voice dimensions | Public domain (U.S. federal guidance) & synthesized public UX research concepts |
| `references/core/localization-and-transcreation.md` | Translation vs. localization vs. transcreation, QA error taxonomy | **ISO 17100:2015** (Translation services); **ISO 18587** (Post-editing); **MQM** (Multidimensional Quality Metrics open error typology); **Unicode CLDR / BCP 47** | International standards & open quality framework terminology |
| `references/core/governance-and-review.md` | Claim substantiation, truth-in-advertising, accessibility, inclusive writing | **U.S. FTC Act Section 5** (15 U.S.C. § 45), FTC Policy Statements on Deception & Substantiation, **FTC Endorsement Guides** (16 CFR Part 255), **FTC Green Guides** (16 CFR Part 260), **FTC .com Disclosures**; **W3C WCAG 2.2** & **W3C COGA** | Public statutory/regulatory law & W3C open accessibility standards |
| `references/locales/en-US.md` | U.S. English Marcom conventions, regulatory traps, typography | FTC Guides (16 CFR Parts 233, 251, 255, 260); CAN-SPAM Act; PlainLanguage.gov; Unicode CLDR `en-US`; standard U.S. editorial conventions (CMOS / AP principles) | Public law, CLDR open data, and general editorial principles |
| `references/locales/en-GB.md` | UK English Marcom conventions, ASA/CAP/DMCC/FCA guardrails, typography | UK ASA & CAP Code; UK DMCC Act 2024; UK FCA Consumer Duty / BCOBS / FSMA s.21; UK GDPR & PECR; GOV.UK Content Design Style Guide; Unicode CLDR `en-GB` | Public UK statutory/regulatory law, GOV.UK Open Government Licence, and CLDR open data |
| `references/locales/zh-CN.md` | Mainland China typography, numerals, ad compliance, natural idiom | **GB/T 15834-2011**《标点符号用法》; **GB/T 15835-2011**《出版物上数字用法》; **W3C `clreq`** (中文排版需求); **《中华人民共和国广告法》** (2015/2021); SAMR《广告绝对化用语执法指南》(2023); 《明码标价和禁止价格欺诈规定》(2022); 《互联网广告管理办法》(2023) | PRC national standards, statutory law, and W3C Software & Document License (`clreq`) |
| `references/locales/zh-HK.md` | Hong Kong dual-register Marcom, orthography, consumer protection | HK Education Bureau (EDB)《常用字字形表》; CUHK 漢語多功能字庫 (reference); **W3C `clreq`** (HK conventions); **Trade Descriptions Ordinance (Cap. 362 / 《商品說明條例》)**; **Personal Data (Privacy) Ordinance (Cap. 486)** Part 6A | Public HK statutory law, public educational orthography standards, and W3C `clreq` |
| `references/locales/zh-TW.md` | Taiwan typography, NAER terminology, Fair Trade compliance, register | Taiwan Ministry of Education (MOE)《重訂標點符號手冊（修訂版）》; MOE《國字標準字體》; National Academy for Educational Research (NAER)《樂詞網》; **W3C `clreq`** (TW conventions); **《公平交易法》第21條**; **《消費者保護法》第22–23條** | Public Taiwan national standards, open terminology reference, statutory law, and W3C `clreq` |

---

## 2. Explicit Scope Boundaries & Applicability Limitations

1. **Not Legal Advice**: Regulatory summaries (FTC Guides, PRC Advertising Law, HK Cap. 362, Taiwan Fair Trade Act, EU UCPD, etc.) are editorial risk-screening guardrails to help writers and AI agents catch common compliance hazards early. They do **not** constitute legal advice and do not replace qualified in-market legal counsel, particularly in regulated sectors (healthcare/pharma, financial services, alcohol, children's products, environmental claims).
2. **Locale scope**: Each supported locale has its own reference module and public standards. The paired model evaluations did not cover en-GB.
3. **Brand Neutrality**: Core MarcomCraft methodology does not embed any specific company's trademark rules, product nomenclature, or proprietary voice. Users supply their own brand guide or glossary at runtime, which always takes precedence over MarcomCraft's neutral defaults.

---

## 3. Third-Party Material & IP Exclusion Governance

- **Project License Boundary**: Original files authored in this repository are licensed under **Apache-2.0** (see [`LICENSE`](../LICENSE)). Third-party statutes, national standards (GB/T, MOE, ISO, W3C, CLDR), and external references cited for traceability remain subject to their respective rights holders and public/official terms and are **not** relicensed under Apache-2.0.
- **Exclusion of Unauthorized / Confidential Materials**: Any proprietary, copyright-restricted ("All rights reserved"), or confidentiality-marked third-party corporate style guides (including local reference PDFs without public redistribution authorization) are **strictly excluded** from MarcomCraft's knowledge base, examples, scripts, tests, and Git history. Automated validation (`tests/validate_skill.py`) guards against accidental inclusion of proprietary or confidential identifiers.
