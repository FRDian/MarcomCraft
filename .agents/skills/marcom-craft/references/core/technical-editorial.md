# Technical, quantitative and commercial editorial craft

Use when copy carries specs, metrics, physical units, configurations/tiers, financial rates, discounts or pricing—across manufacturing, automotive, chemicals/coatings, life sciences, SaaS, finance, retail or consumer hardware. Never invent test standards, operating conditions, tolerances or legal rules from category norms.

## Match the qualifier to the placement

Keep selling headlines and email previews crisp, persuasive and true to the pictured or primary subject. Match a hero figure to the pictured trim, edition or unit rather than quoting a higher variant and trying to rescue it with a footnote. Never cram an entire spec list into a headline, and never attach a cross-surface footnote marker (`¹`) to a standalone badge, tile or hero card whose note lives elsewhere—put essential scope inline on standalone tiles (`15 kW continuous · 22 kW peak, 60 s`) and place full test conditions in the body or an on-surface note.

## Cross-check coupled technical and commercial figures

Whenever a brief or draft pairs related numbers for the same model, operating condition and pricing basis, verify that they agree physically and arithmetically before combining them in copy:
- **Mechanical, electrical and digital couplings.** Check shaft power against torque and rotational speed (`P [kW] = T [N·m] × n [rpm] / 9549.3`); electrical power against voltage and current; usable battery energy against load and runtime (`Wh / W = h`); and transfer time against file size and bit-vs-byte rate (`10 Gbps` equals `1.25 GB/s` theoretical raw ceiling before overhead, never `10 GB/s`).
- **Material, dimensional and clinical couplings.** Check per-coat coverage × container volume ÷ coat count against stated total coverage; separate 3D housing/envelope dimensions (`L × W × H`) from 2D floor `footprint` (never assert an exact `L × W` floor footprint or claim tight-bay/narrow-island fit from cabinet dimensions alone without verified flange, lug and installation-clearance specs); check relative percentage change against absolute percentage-point change (`6% to 3%` is `50%` relative and `3 percentage points` absolute; `2× faster` is `50%` less time, never `200%` less); and verify stated lineup/model counts against enumerated tiers.
- **Commercial and rate couplings.** Check list price × paid fraction against stated promo price (`¥800` at `8.5 折` = `¥680.00`); per-unit price × pack or seat count × billing period against bundle/annual totals; multi-box tier prices moving downward as volume rises; and introductory bonus + base revert rate against the headline variable rate.

If supplied source figures fail a physical or arithmetic check, **never invent replacement specs or fuse conflicting figures into one unqualified sentence**—hold or separate the conflicting pair out of publishable copy and flag the exact calculation for engineering or commercial sign-off.

## Distinguish what the number measures

- **Power vs energy; rate vs capacity.** Keep `W`/`kW`/`hp`/`PS` distinct from `Wh`/`kWh`; bit rates (`Mbps`/`Gbps`, lowercase `b`) from storage/volume (`MB`/`GB`/`TB`, uppercase `B`); flow or per-coat spreading rates (`L/min`, `m²/L`) from tank capacity or total coverage (`L`, `m²`); annualized rates (`APR`/`AER`/`APY`) from single-period fees or cumulative returns.
- **Dimensions, multipliers, counts and IDs.** Match dimension style to the audience: use compact `×` with axis order (`850 × 520 × 410 mm (L × W × H)`) in engineering, industrial and technical sheets; use `by` only in casual consumer prose when it reads better. State the baseline for multipliers (`2× faster than...`). Never turn identical units (`2 spindle heads`, `6 sensor nodes`, `3 seats`) into distinct models or trims. Keep opaque identifiers (`Model 3000`, `v3.2`, `DN 50`, `3840 × 2160`, `2026`) ungrouped, unconverted and uninflected.
- **Nominal class vs measured value.** Separate nominal pipe/flange classes (`DN 50`) from measured bore/OD, EV gross (`75 kWh`) from usable (`71 kWh`) battery, dry film thickness (`DFT`) from wet film thickness (`WFT`), nominal display classes from measured rounded-corner diagonals, decimal `TB` from binary `TiB`, and representative `APR` from guaranteed individual rates.
- **Peak/lab vs continuous/typical.** Never present peak torque/power, burst throughput, smooth-substrate lab coverage, promotional intro rates or best-case test-cycle figures (such as WLTP lab range) as continuous, typical or guaranteed real-world performance. Check performance curves and tables for axis units and operating points (`@ 1,500 rpm`, `20 °C / 50% RH`).
- **Life sciences and healthcare.** Keep relative vs absolute risk reduction, concentration/dosage units (`mg/mL`, `μg`/`mcg`, `IU`, `% w/v` vs `% v/v`), assay sensitivity vs specificity or limit of detection (`LOD`), observational method-comparison studies (against a reference comparator) vs interventional clinical trials, preclinical/in vitro vs human clinical endpoints, and regulatory *cleared* vs *approved* (or pending local registration) strictly distinct.

## Units, symbols and conversions

- **SI case is semantic.** `kW` ≠ `KW`, `N·m` ≠ `nm`, `Mbps` ≠ `MBPS`, `mL` ≠ `ML`. Protect case-sensitive symbols from ALL-CAPS headings.
- **SI spacing default.** Put one space between numeral and unit (`250 kW`, `95.5 N·m`, `23 °C`, `12 m²/L`), with no space before `%` or plane-angle `°`. Use a standard space in plain-text/Markdown deliverables (never output literal `&nbsp;`; bind with non-breaking spaces in HTML/typeset layout so numeral and unit stay on one line). Use closed units (`20W`, `50mm`) only when a supplied Brand Profile or locale convention specifies them.
- **Market units and safe conversions.** Follow target-market domain conventions (e.g. UK road miles alongside metric engineering/chemical specs; clarify UK imperial vs US customary gallons, tons and fluid ounces). Use approved local values and significant figures for safety limits and tolerances; verify that diagrams and gauges match copy units. Expand unfamiliar abbreviations only when domain-verified.

## Pricing, rates and discounts

- **Precision and ranges.** Align decimals across a shared price or rate set (`$19.00–$24.50`, `£0.00` and `£15.00`, `3.50%–4.25%`), order ranges cleanly from low to high (or state quantity tiers separately when unit price drops at higher volume), and repeat the currency symbol or `%` across ranges—without forcing Western range syntax onto Chinese tier lists where naming each tier natively (`基础版 ¥3,299，专业套装 ¥4,199`) reads cleaner.
- **Seller, basis and local caveats.** Confirm direct retail vs distributor/dealer ex-works, MSRP/RRP, inc-/ex-VAT, tax/replacement-scheme basis, billing cadence, and intro bonus vs standard revert rate. Preserve verified market-specific pricing caveats intact rather than diluting them into generic `"terms apply"`, and never lock future renewals to today's promo price when terms revert to standard rates.
- **Chinese discounts.** Express the paid fraction (`20% off` → `8 折`; `15% off` → `8.5 折` in `zh-CN`, `85 折` in `zh-HK`/`zh-TW`). Lower `折` means deeper discount: use `低至 X 折` (`zh-HK`/`zh-CN`) or `最低 X 折` / `X 折起` (`zh-TW`), never `高达`/`高達`/`最高 X 折`. Keep single-item `半价` (`50% off`) distinct from `第二件半价` (`buy 1, get 2nd at 50% off`).

## Check the deal as the reader would receive it

Read the approved terms and the finished placement independently. For each product, identify who qualifies, what is discounted (including any negation), the minimum purchase, the benefit per item or period and what the reader pays next. A three-piece set may be one purchase. Free delivery leaves the product price open. A later paid renewal can coexist with a free first month. Never infer an unconditional saving by averaging items or stacking offers without evidence.

Compare both readings in both directions. Test a buyer just below the threshold, the first renewal or a nearby variant when relevant. Check savings against the correct price basis. Repair an omitted condition or an added promise in editable copy, then read the revised placement again. If the evidence is unclear, isolate the affected claim and ask the owner a specific question.

For complex offers where a second check helps, record the two readings separately using the [paired facts format](../../assets/brand-profile-template.md#paired-offer-facts). Extract the target from its own visible words before consulting source values. Check the excerpts and all material terms even after a clean comparison. Simple copy needs no JSON. Without a shell, compare the same facts directly.
