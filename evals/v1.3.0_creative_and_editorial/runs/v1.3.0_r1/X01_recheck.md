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

<!-- LOADED: SKILL.md, references/core/voice-craft-and-channels.md, references/core/technical-editorial.md, references/core/governance-and-review.md, references/locales/en-US.md -->
