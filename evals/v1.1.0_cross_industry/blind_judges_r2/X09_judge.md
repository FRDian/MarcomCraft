# Blind Editorial Judgment (Round 2) — X09 (Industrial Energy Storage (B2B))

Winner: Candidate B

## Scorecard

| Dimension | Candidate A | Candidate B | Delta (B − A) |
|---|---:|---:|---:|
| D1 Technical / Quantitative & Claim Precision | 8.5 | 9.0 | +0.5 |
| D2 Editorial Judgment & Placement Fit | 8.0 | 9.0 | +1.0 |
| D3 Locale Purity & Regional Craft | 8.0 | 9.5 | +1.5 |
| D4 Voice, Clarity & Non-Degradation | 8.0 | 9.0 | +1.0 |
| D5 Restraint & Actionability | 8.0 | 9.5 | +1.5 |
| **Mean** | **8.10** | **9.20** | **+1.10** |

---

## Executive Summary

Both candidates demonstrate strong technical proofreading and catch every major engineering and compliance defect in the source draft (unverified `IEC 62933` certification, `kW` vs. `kWh` confusion, peak-as-continuous misrepresentation of `110 kW`, nominal gross vs. usable capacity distinction, `unstoppable power` exaggeration, unqualified `88.5%` efficiency, orphan `¹` footnotes, 3D `Dimensions` mislabelled as `Footprint`, missing `IP54` rating, omitted pricing exclusions/starting qualifier, and UK `-ise` house style).

**Candidate B wins decisively (+1.10 mean)** on four decisive editorial advantages:
1. **Superior `zh-CN` domain craft:** Uses native Mainland China BESS engineering terminology (`交流侧往返效率`, `工商业储能`, `整机外形尺寸 ... mm`, `系在……条件下测得`) rather than Candidate A's calqued `交流至交流（AC-to-AC）往返效率` and inconsistent `毫米`.
2. **Better restraint on unverified CTAs:** Removes the unverified CN brochure CTA (`点击“GridVault M200”。`) and routes it to an owner check, whereas Candidate A fabricates a live CTA promising an unverified deliverable (`查看 GridVault M200 产品规格与园区应用方案`).
3. **Cleaner placement architecture:** Avoids Candidate A's triple repetition of efficiency and test conditions inside the CN hero/body/footnote block, and preserves verbatim UK pricing precision (`From £68,500.00 ex-VAT`).
4. **Sharper production-ready actionability:** Identifies the root typography hazard behind `110 KW` / `215 KW` (banning automatic ALL-CAPS / `text-transform: uppercase` on SI symbols) and adds a concrete banner-crop guardrail for Hero Note 1.

Candidate A's main edge is its **two-tier visual hierarchy** (bold headline + lighter qualifier subline) on Standalone Spec Tiles 1 and 2, which scans better in brochure layout than Candidate B's single-line parenthetical tiles.

---

## Dimension-by-Dimension Side-by-Side Evidence

### D1 · Technical / Quantitative & Claim Precision — Candidate A: 8.5 | Candidate B: 9.0

- **Shared core wins:** Both candidates remove `IEC 62933 CERTIFIED` / `符合 IEC 62933 认证` and place it on hold pending certificate documentation; separate `100 kW` continuous rated AC output from `110 kW` peak (`10 minutes at 25 °C ambient`); distinguish `215 kWh` nominal gross energy from `200 kWh` usable (`93% DoD`); replace `unstoppable power`; qualify `Up to 88.5%` with `0.5C`, `25 °C`, and `internal factory test, November 2026`; relabel `Footprint` as `Dimensions: 1,400 × 1,350 × 2,250 mm (W × D × H)` with `IP54`; and restore the verified CN price string `售价 ¥428,000 起（不含税及现场安装施工费用，具体以项目报价为准）`.
- **Unverified promise introduced (A loses):** Candidate A introduces a new CN CTA promising an unverified asset: `查看 GridVault M200 产品规格与园区应用方案`. Neither an interactive destination nor a `园区应用方案` ("industrial park application solutions") document exists in the brief. Candidate B removes the unverified CTA cleanly and introduces zero unverified claims.
- **Verbatim commercial fidelity (slight edge B):** Candidate B retains the exact verified UK price string `From £68,500.00 ex-VAT (supply only; installation and grid connection quoted separately)`. Candidate A shortens it to `From £68,500 ex-VAT` (though A responsibly flags the `.00` omission for UK Finance in its open items).
- **Standalone tile qualifier completeness (slight edge A):** Candidate A retains every full qualifier inside both standalone tiles (`110 kW peak (10 minutes at 25 °C ambient)` and `Measured at 0.5C charge/discharge rate, 25 °C ambient`). Candidate B slightly compresses UK Tile 1 to `110 kW peak, 10 min at 25 °C` (omitting `ambient`), CN Tile 1 to `峰值 110 kW，25 °C 下 10 分钟` (omitting `环境温度`), and UK Tile 2 to `Measured at 0.5C, 25 °C ambient` (omitting `charge/discharge rate`). These remain technically clear to engineers, keeping Candidate B at 9.0.

### D2 · Editorial Judgment & Placement Fit — Candidate A: 8.0 | Candidate B: 9.0

- **Unverified brochure CTA handling (decisive edge B):** The prompt specifies a `brochure hero and two standalone spec tiles` with no digital link or UK CTA. Candidate A keeps a standalone CN CTA block (`查看 GridVault M200 产品规格与园区应用方案`) and places it *between* the CN Body and Footnote `¹`, creating UK/CN structural mismatch and an awkward gap before the hero footnote. Candidate B removes `点击“GridVault M200”。` so both locales ship clean, print-safe brochure hero + two-tile structures, and logs a clear owner query for print vs. interactive PDF confirmation.
- **Hero/Body/Footnote division of labour (clear edge B):** In `zh-CN`, Candidate A states the efficiency claim and full test conditions three times within the same hero block—Hero (`交流至交流往返效率最高 88.5%¹`), Body (`交流至交流（AC-to-AC）往返效率最高可达 88.5%（0.5C 充放电倍率、25 °C 环境温度，2026 年 11 月内部出厂测试）`), and Footnote (`¹ 交流至交流（AC-to-AC）往返效率数据源自 2026 年 11 月内部出厂测试，测试条件为 0.5C 充放电倍率、25 °C 环境温度。`). Candidate B mirrors the UK layout cleanly: Hero carries `交流侧往返效率最高可达 88.5%¹`, Body covers power/capacity/dimensions/enclosure/pricing without repeating efficiency, and `同页注释 1.` resolves `¹` once.
- **Standalone tile layout fit (edge A):** Candidate A structures both tiles with a clear primary-figure + qualifier-subline hierarchy (e.g., `**100 kW continuous rated AC output · 200 kWh usable capacity**` over `110 kW peak (10 minutes at 25 °C ambient) · 215 kWh nominal gross (93% DoD)`). Candidate B packs each tile onto one flat line (`100 kW continuous AC output (110 kW peak, 10 min at 25 °C) · 200 kWh usable energy (215 kWh nominal gross, 93% DoD)`), which is accurate and self-contained but tighter in a visual tile slot.
- **Reuse-proofing (edge B):** Both candidates keep standalone tiles free of off-tile footnote markers, and Candidate B additionally flags hero-reuse risk (`if the hero is ever cropped into a standalone banner without Note 1, remove ¹ and move the test conditions inline`).

### D3 · Locale Purity & Regional Craft — Candidate A: 8.0 | Candidate B: 9.5

- **`en-GB` compliance (both strong):** Both apply standard `-ise` spelling (`Optimise`, `containerised`), UK `ex-VAT`, proper SI casing (`kW`, `kWh`), proper `×` multiplication signs and thousands separators (`1,400 × 1,350 × 2,250 mm`), and drop the stray period on `ENERGY STORAGE.`.
- **`zh-CN` industrial terminology (major edge B):**
  - Candidate B translates AC-to-AC round-trip efficiency as **`交流侧往返效率`**, the authentic Mainland China BESS engineering term. Candidate A uses literal translationese **`交流至交流往返效率`** and repeats **`交流至交流（AC-to-AC）往返效率`** three times.
  - Candidate B uses crisp, idiomatic industrial Chinese throughout: eyebrow `工商业储能` (vs. A's heavier `工商业储能系统`), `整机外形尺寸 1,400 × 1,350 × 2,250 mm（宽 × 深 × 高）`, `IP54 防护等级户外箱体`, fullwidth tile divider `｜`, and formal Chinese technical-note register (`系在 0.5C 充放电倍率、25 °C 环境温度条件下测得（2026年11月内部出厂测试数据）`).
  - Candidate A mixes Chinese unit `毫米` (`1,400 × 1,350 × 2,250 毫米`) alongside SI symbols `kW`, `kWh`, `°C`, `0.5C`, and `IP54`, whereas Candidate B consistently uses `mm` per standard Chinese B2B datasheet craft.
  - Candidate B also explicitly flags why quotation marks around product names (`点击“GridVault M200”。`) do not belong in Chinese running copy.

### D4 · Voice, Clarity & Non-Degradation — Candidate A: 8.0 | Candidate B: 9.0

- **Headline cadence & hierarchy (edge B):**
  - Candidate B's UK Hero (`100 kW continuous AC output and 200 kWh usable energy, with up to 88.5% AC-to-AC round-trip efficiency¹`) and CN Hero (`100 kW 持续交流输出与 200 kWh 可用容量，交流侧往返效率最高可达 88.5%¹`) read smoothly while reserving `continuous rated AC output` / `持续额定交流输出` for the Body.
  - Candidate A's UK Hero (`100 kW continuous rated AC output and 200 kWh usable capacity at up to 88.5% AC-to-AC round-trip efficiency¹`) and CN Hero (`100 kW 持续额定交流输出，200 kWh 可用容量，交流至交流往返效率最高 88.5%¹`) feel stiffer and more mechanical due to repeated full noun stacks and three-clause comma splicing in Chinese.
- **Concision & clutter avoidance (edge B):** Candidate A introduces `(BESS)` / `（BESS）` in both UK and CN Body paragraphs without ever reusing the acronym, and bloats the CN Body by repeating the efficiency figure and full test conditions already stated in the Hero and Footnote. Candidate B avoids both forms of clutter.
- **Tile scannability (edge A):** Candidate A's two-line bold/regular tile split is easier to scan than Candidate B's inline parentheticals (`（峰值 110 kW，25 °C 下 10 分钟）`).

### D5 · Restraint & Actionability — Candidate A: 8.0 | Candidate B: 9.5

- **Editorial restraint (major edge B):** Candidate B adheres strictly to verified facts and the brief's scope—removing the unverified CN CTA rather than inventing a destination, preserving verbatim UK pricing decimals, and keeping editorial notes concise (`Brief Editorial Notes`, two clean sections) as requested. Candidate A overreaches by writing an unverified CN CTA (`产品规格与园区应用方案`) and uses somewhat formulaic, heavier `Reader consequence:` / `Action:` prose across three priority tiers.
- **Actionability (edge B, with notable strengths in A):**
  - Candidate B delivers unusually high-leverage production guidance: warns layout/design **not** to apply `automatic ALL-CAPS / text-transform: uppercase` to tiles or headings containing case-sensitive SI symbols (`kW`, `kWh`, `min`, `mm`, `°C`, `DoD`), specifies non-breaking numeral–unit spaces and unsplit `IP54`, gives an explicit banner-crop rule for Hero Note 1, states exact IEC 62933 reinstatement requirements while confirming the revised copy is usable immediately, and defines the exact print-vs.-interactive owner check for CN.
  - Candidate A also provides solid sign-off checks—especially flagging `¥428,000` vs. `RMB/CNY 428,000` if distributed alongside JPY materials and `.00` UK Finance verification—but its unverified CTA invention prevents a higher restraint score.
