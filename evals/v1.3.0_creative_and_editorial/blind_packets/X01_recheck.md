# Blind Evaluation Packet — X01_recheck (Industrial Manufacturing Coupled-Physics & Containment Regression)

## Original Task Prompt

```text
Review and rewrite the draft product-sheet excerpt and three standalone spec tiles below for US plant engineers (en-US). Keep the voice crisp, technical, and non-hype. Return the revised copy first, followed by concise P0–P3 editorial notes for the product manager.

Verified engineering sheet:
- Product: TorqFlow H65 variable-speed hydraulic drive (available in 5/10/20 kW lineup; this sheet covers the H65 unit).
- Power: 18.5 kW continuous duty (S1); 26 kW peak overload for up to 30 seconds.
- Torque: 540 N·m rated shaft torque at 1,200 rpm.
- Max continuous working pressure: 21 MPa.
- Port connection: DN 65 nominal flange (actual internal bore: 68.8 mm).
- Pricing: Distributor list $4,200.00 to $6,850.50 depending on manifold kit, ex-works Ohio (freight and local tax excluded). Not direct retail.
- Performance curve graphic shows 18.5 kW at 1,200 rpm; draft copy never mentions the rpm.

Draft to fix:
Eyebrow: HYDRAULIC DRIVES.
Hero headline: High torque for continuous press lines.
Spec Tile 1: 26 KW OUTPUT
Spec Tile 2: 540 NM TORQUE
Spec Tile 3: 65MM BORE · 21 MPA
Body: The TorqFlow H65 drives up to 4 identical press heads across 4 models, delivering 26 kW of continuous power and 540 Nm torque in a compact 600x400x320mm footprint. Priced from $4200–6850.50.
CTA link: View “TorqFlow H65”.
```

---

## Candidate A

## Revised Copy (en-US)

**Eyebrow:** HYDRAULIC DRIVES

**Hero headline:** Continuous-duty torque for press lines

**Spec Tile 1:** 18.5 kW continuous (S1) · 26 kW peak (up to 30 s)

**Spec Tile 2:** 540 N·m rated shaft torque at 1,200 rpm

**Spec Tile 3:** DN 65 flange (68.8 mm bore) · 21 MPa max continuous

**Body:** The TorqFlow H65 variable-speed hydraulic drive (part of the 5/10/20 kW TorqFlow lineup) drives up to 4 identical press heads in a 600 × 400 × 320 mm housing. It delivers 18.5 kW of continuous-duty (S1) power and 540 N·m of rated shaft torque at 1,200 rpm, with 26 kW peak overload capacity for up to 30 seconds. Rated for 21 MPa maximum continuous working pressure, the H65 uses a DN 65 nominal flange with a 68.8 mm actual internal bore. Distributor list pricing is $4,200.00–$6,850.50 depending on manifold kit, ex-works Ohio (freight and local tax excluded; not direct retail).

**CTA link:** View TorqFlow H65

---

## Editorial Notes for the Product Manager

### P0 — Truth, Safety, and Commercial Terms (Hold Unverified Claims Before Release)

1. **Peak overload misrepresented as continuous output (Spec Tile 1 & Body):**
   - *Consequence:* Stating `26 KW OUTPUT` on a standalone tile and `26 kW of continuous power` in body copy overstates continuous capacity by more than 40%, conflicts with the `18.5 kW at 1,200 rpm` performance curve, and risks drive undersizing or thermal trip on continuous press lines.
   - *Fix:* Led with the verified `18.5 kW` continuous-duty (S1) rating and qualified `26 kW` inline as peak overload for up to 30 seconds on both surfaces. Do not move the peak-duty limit to a page-level footnote, since Spec Tile 1 may appear on its own.

2. **Nominal flange class falsified as measured bore (Spec Tile 3):**
   - *Consequence:* `65MM BORE` conflates the dimensionless `DN 65` nominal flange size with a measured internal diameter; the actual internal bore is `68.8 mm` (a 3.8 mm difference that affects flow calculations and piping selection). Unqualified `21 MPA` also fails to specify whether the rating is continuous working, peak, or burst pressure.
   - *Fix:* Separated nominal class from measured bore (`DN 65 flange (68.8 mm bore)`)—never attach `mm` to `DN 65`—and qualified pressure inline as `21 MPa max continuous`.

3. **Identical press heads conflated with distinct models; unverified capacity and envelope specs (Body):**
   - *Consequence:* `4 identical press heads across 4 models` turns identical driven units into separate models and contradicts the verified three-class lineup (`5/10/20 kW`) and H65-only scope of this sheet. In addition, neither the "up to 4 identical press heads" capacity nor the `600 × 400 × 320 mm` housing dimensions (and axis order) appear on the verified engineering sheet.
   - *Fix / Hold:* Removed `across 4 models` and scoped copy to the H65 unit within the `5/10/20 kW` lineup. **Engineering sign-off is required before final release** to verify (a) the 4-press-head drive capacity (and any manifold kit prerequisite) and (b) the `600 × 400 × 320 mm` dimensions plus axis order (e.g., `L × W × H`) from the H65 mechanical drawing; if unverified, remove those two phrases before publishing. All remaining specs (power, torque/rpm, pressure, flange/bore, pricing) are verified and ready to use.

4. **Missing seller basis, pricing exclusions, and malformed price range (Body):**
   - *Consequence:* `Priced from $4200–6850.50.` reads as a direct retail or all-in price, misstating who can purchase and what is excluded. Mixing `from` with a closed range, dropping thousands commas, mismatching decimals (`$4200` vs. `6850.50`), and omitting the second `$` further degrade price clarity.
   - *Fix:* Stated distributor list pricing (`$4,200.00–$6,850.50`) depending on manifold kit, ex-works Ohio, freight and local tax excluded, and not direct retail—with aligned decimals, thousands separators, and repeated currency symbol.

### P1 — Technical Legibility, Graphic Parity, and Action Clarity

1. **ALL-CAPS corruption of case-sensitive SI symbols and missing SI spacing (Spec Tiles 1–3 & Body):**
   - *Consequence:* SI unit case carries meaning (`NM` reads as nautical miles or invalid SI rather than newton-meters `N·m`; `KW`, `MM`, and `MPA` violate SI notation; `65MM` and `600x400x320mm` omit required unit spacing).
   - *Fix:* Restored exact SI notation (`kW`, `s`, `N·m`, `mm`, `MPa`, `rpm`) with a space between every numeral and unit. **Production note:** Disable CSS `text-transform: uppercase` or all-caps styling on spec tiles so SI symbols stay intact, and set non-breaking spaces between numerals and units in final layout to prevent line breaks from splitting them.

2. **Missing operating speed breaks parity with the performance curve (Spec Tile 2 & Body):**
   - *Consequence:* On a variable-speed drive, `540 N·m` without shaft speed cannot be reconciled with the performance curve showing `18.5 kW at 1,200 rpm`.
   - *Fix:* Added `at 1,200 rpm` to Spec Tile 2 and the body copy. Before sign-off, confirm the performance curve graphic uses matching units (`kW`, `N·m`, `rpm`), visually distinguishes any 26 kW / 30 s peak zone from the 18.5 kW S1 continuous curve, and carries functional alt text stating the rated operating point.

3. **Unspecified CTA link destination (CTA link):**
   - *Consequence:* `View TorqFlow H65` does not tell an engineer—or a screen-reader user navigating links out of context—what opens next (datasheet PDF, product page, or distributor locator, given no direct retail sales).
   - *Question:* Confirm the exact target URL/action so the link text can name the destination accurately (for example, `View TorqFlow H65 datasheet` or `Find a TorqFlow distributor`) without guessing.

### P2 — Voice Precision and Technical Clarity

1. **Unbenchmarked hype and imprecise 2D terminology (Hero headline & Body):**
   - *Consequence:* `High torque` and `compact` are subjective without baselines, and `footprint` describes a 2D floor area rather than three dimensions.
   - *Fix:* Revised the hero headline to `Continuous-duty torque for press lines` to anchor the verified S1 rating, removed `compact`, changed `footprint` to `housing`, and formatted dimensions with multiplication signs (`600 × 400 × 320 mm`). Append verified axis order (e.g., `(L × W × H)`) once confirmed by engineering.

2. **Lineup nominal class vs. H65 rated output (Body):**
   - *Consequence:* Engineers may ask how an `18.5 kW` continuous-duty unit maps to a `5/10/20 kW` lineup.
   - *Question:* Confirm with engineering whether H65 represents the nominal 20 kW frame class if you want to state that explicitly on the sheet.

### P3 — Label Punctuation and Cleanup

1. **Terminal periods on bounded labels and redundant quotation marks (Eyebrow, Hero headline, CTA link):**
   - *Consequence:* Trailing periods on bounded labels (`HYDRAULIC DRIVES.`, `View “TorqFlow H65”.`) and quotation marks around a product name add visual noise.
   - *Fix:* Removed the terminal periods on the eyebrow and CTA link, removed the redundant quotation marks around `TorqFlow H65`, and omitted the terminal period on the standalone hero headline by default (retain a period on the hero headline only if brand house style explicitly requires it—never on the eyebrow or CTA).

---

## Candidate B

### Revised Copy

**Eyebrow:** Variable-Speed Hydraulic Drives

**Hero headline:** Continuous 18.5 kW S1 power with 26 kW peak overload headroom

**Spec Tile 1:** 18.5 kW continuous (S1) at 1,200 rpm · 26 kW peak (up to 30 s)
**Spec Tile 2:** 21 MPa max continuous working pressure
**Spec Tile 3:** DN 65 nominal flange · 68.8 mm internal bore

**Body:** The TorqFlow H65 variable-speed hydraulic drive delivers 18.5 kW continuous duty (S1) at 1,200 rpm and supports 26 kW peak overload for up to 30 seconds. Rated for 21 MPa maximum continuous working pressure, the drive connects via a DN 65 nominal flange with a 68.8 mm actual internal bore. Distributor list pricing is $4,200.00–$6,850.50 depending on manifold kit, ex-works Ohio (freight and local tax excluded; sold through distributors, not direct retail).

**CTA link:** View TorqFlow H65 specifications

---

### Editorial Notes for the Product Manager (P0–P3)

#### P0 — Factual accuracy, physics couplings, and commercial terms

- **Shaft power, torque, and speed contradiction (`Hero headline`, `Spec Tile 2`, `Body`, and source sheet/curve — Engineering sign-off required):** The engineering sheet states `540 N·m rated shaft torque at 1,200 rpm`, while both the power rating and performance curve specify `18.5 kW` at `1,200 rpm` (`26 kW` 30 s peak). Those figures fail rotational power coupling ($P = 540\text{ N·m} \times 1,200\text{ rpm} / 9,549.3 = 67.86\text{ kW}$, more than 3.6× the `18.5 kW` S1 rating; conversely, `18.5 kW` at `1,200 rpm` yields `147.2 N·m`, and `540 N·m` at `18.5 kW` caps shaft speed near `327 rpm`). Publishing conflicting values will undermine credibility with plant engineers and risk shaft/coupling mis-sizing. `540 N·m` and `"High torque"` have been held from publishable copy, and original Tile 3 has been split into dedicated working-pressure (Tile 2) and flange/bore (Tile 3) tiles so all three slots remain live without placeholders. **Confirm with Engineering:** Is `540 N·m` low-speed/stall torque up to ~327 rpm, should rated torque at `1,200 rpm` read `~147 N·m`, or is `1,200 rpm` motor input speed ahead of an integral gear reduction (and does the curve axis label match)?
- **Peak overload misstated as continuous output (`Spec Tile 1: 26 KW OUTPUT`, `Body: 26 kW of continuous power`):** Presenting the 30-second peak overload (`26 kW`) as continuous power overstates S1 duty (`18.5 kW`) by 40% and risks thermal trips or undersized drive selection in continuous plant duty. Rewritten in both locations to lead with `18.5 kW` continuous duty (S1) and qualify `26 kW` inline as peak overload for up to 30 seconds.
- **Nominal flange class misstated as bore diameter (`Spec Tile 3: 65MM BORE`):** `DN 65` is a nominal flange designation, not a `65 mm` bore; actual internal bore is `68.8 mm`, which affects flow-velocity/pressure-drop calculations and mating hardware selection. Separated `DN 65 nominal flange` and `68.8 mm internal bore` in Tile 3 and Body.
- **Unsubstantiated press-line, multi-head, model-count, and dimensional claims (`Hero headline`, `Body`):** The verified sheet contains no evidence for `"continuous press lines"`, driving `"up to 4 identical press heads"`, `"4 models"`, or a `"600x400x320mm"` housing. The draft also conflates 4 identical driven heads with 4 drive models, whereas the sheet enumerates three nominal lineup classes (`5, 10, and 20 kW`) alongside this `18.5 kW` unit. Removed all unverified claims. **Confirm with PM/Engineering:** (1) Provide verified overall dimensions with explicit axis order (`L × W × H` in `mm`) if envelope specs are needed; (2) provide hydraulic flow/circuit substantiation before claiming multi-head capability; (3) clarify whether the `18.5 kW` (S1) H65 represents the nominal `20 kW` class within a three-model series or a fourth model before adding lineup copy.
- **Omitted seller basis, kit dependency, and ex-works exclusions (`Body: Priced from $4200–6850.50`):** Stripping commercial terms implies direct retail pricing inclusive of delivery. Restored full verified terms: distributor list pricing, manifold-kit dependency, `ex-works Ohio`, freight and local tax excluded, and distributor-only sales channel.

#### P1 — Missing operational context, SI symbol integrity, and standalone clarity

- **Missing `1,200 rpm` curve reference and pressure qualifier (`Spec Tile 1`, `Spec Tile 3`, `Body`):** Omitting `1,200 rpm` disconnects the text from the performance curve on the same sheet, while bare `21 MPA` leaves unclear whether `21 MPa` is continuous working pressure or intermittent surge/proof pressure. Added `at 1,200 rpm` to the `18.5 kW` S1 rating and specified `max continuous working pressure` on `21 MPa`.
- **All-caps corruption of case-sensitive SI units (`KW`, `NM`, `MM`, `MPA`, `Nm`):** SI capitalization is semantic (`K` = kelvin vs. `k` = kilo; `NM` = nautical mile and `nm` = nanometer vs. `N·m` = newton-meter; `MPa` = megapascal; `mm` = millimeter). Restored standard SI symbols and numeral-to-unit spacing (`18.5 kW`, `26 kW`, `21 MPa`, `68.8 mm`; use `N·m` if torque is restored). Ensure page styling does not apply forced uppercase transforms to spec tiles.
- **3D housing dimensions mislabeled as 2D `"footprint"` (`Body`) and vague CTA (`CTA link`):** Three-axis dimensions (`L × W × H`) describe housing envelope, whereas `"footprint"` means 2D floor area (`L × W`). Also expanded `View “TorqFlow H65”.` to `View TorqFlow H65 specifications` so the link describes its destination when read out of context by screen readers (verify that the target URL opens the full spec sheet rather than a distributor inquiry form, and adjust the noun if needed).

#### P2 — Technical voice, range syntax, and US formatting

- **Vague headline hook (`Hero headline`):** Replaced generic `"High torque for continuous press lines."` with a direct engineering proposition built on verified S1 continuous power and peak overload headroom.
- **Price-range syntax and US number conventions (`Body` and lineup note):** Fixed `"from $4200–6850.50"` (which mixes `"from"` with an en-dash range, drops thousands commas, omits the second `$`, and misaligns decimals) to `$4,200.00–$6,850.50`. If series classes are added later in US prose, write `5, 10, and 20 kW` rather than `5/10/20 kW`, which reads like a `M/D/YY` date (`May 10, 2020`).

#### P3 — Punctuation and label hygiene

- **Trailing periods and quotation marks on bounded elements (`Eyebrow`, `Hero headline`, `CTA link`):** Removed terminal periods from the eyebrow, short hero heading, and standalone CTA link, and removed redundant quotation marks around `TorqFlow H65`.
