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

<!-- LOADED: SKILL.md, references/core/voice-craft-and-channels.md, references/core/technical-editorial.md, references/core/governance-and-review.md, references/locales/en-US.md -->
