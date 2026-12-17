## United Kingdom Copy (`en-GB` — Fleet Depot Managers)

### Product Hero
- **Headline:** Volt Edge C120 turns one vehicle round at 120 kW, or charges two depot bays at 60 kW simultaneously
- **Subheading:** A liquid-cooled DC fast-charging dispenser built for mixed 400 V and 800 V depot fleets, housed in a weather-resistant IP55 outdoor cabinet measuring 750 × 550 × 1,950 mm (W × D × H).

### Standalone Spec Badges
- **Spec Badge 1:** Volt Edge C120 · 120 kW continuous total DC · 400 V / 300 A liquid-cooled (800 V / 150 A)
- **Spec Badge 2:** Volt Edge C120 · 1 × 120 kW or simultaneous 2 × 60 kW CCS2 · IP55 outdoor cabinet

### Commercial Callout
- **Body:** Fleet supply price: £24,500.00 ex-VAT (civil groundwork and DNO grid-connection upgrades quoted separately). Eligible deployments may apply for UK OZEV WCS or depot grant support, subject to operator and site qualification and approval.
- **CTA:** Request a Volt Edge C120 depot quote

---

## Hong Kong Copy (`zh-HK` — Commercial Car-Park Operators, Formal Written Register)

### 產品主視覺（Product Hero）
- **主標題：** Volt Edge C120：單槍 120 kW 加快車位周轉，雙槍同步各 60 kW 兼顧雙車位
- **副標題：** 專為商用停車場而設的液冷直流快速充電機，支援 400 V 及 800 V 電動車架構，配備 300 A 持續液冷充電纜；機櫃具備 IP55 防風雨戶外防護等級，尺寸為 750 × 550 × 1,950 mm（闊 × 深 × 高）。

### 獨立規格章（Standalone Spec Badges）
- **規格章 1：** Volt Edge C120 · 120 kW 持續直流總輸出 · 400 V / 300 A 液冷 · 800 V / 150 A
- **規格章 2：** Volt Edge C120 · 單槍 120 kW 或雙槍同步 2 × 60 kW CCS2 · IP55 戶外機櫃

### 商務條款提示（Commercial Callout）
- **內文：** 由香港認可電氣工程承辦商供應，設備售價由 HK$218,000 起（土木工程及開關設備／WR1 電力安裝工程另行報價）。
- **行動呼籲：** 查詢 Volt Edge C120 商用停車場供應報價

---

## Editorial and Engineering Review Notes

### Release-Blocking Holds & Sign-Off Questions
- **Hong Kong EMSD regulatory clearance (HK copy — Owner: Hong Kong Regulatory / Legal & Compliance):** The HK draft falsely claimed `榮獲香港機電署認證！` ("Awarded Hong Kong EMSD certification"), whereas EMSD model registration (`機電工程署型號核准`) is pending review and not yet approved. The false claim has been stripped, and internal regulatory-pipeline status (`審批中` / `待批`) has been omitted from customer-facing copy. **Hold live Hong Kong commercial release** until Legal/Regulatory confirms whether contractor-led quotation marketing is permitted prior to EMSD model approval; add a registration statement only once written EMSD approval is issued, using the formal term `機電工程署型號核准` rather than `機電署認證`.
- **CTA target verification (UK & HK Commercial Callout — Owner: Commercial / Web Operations):** No live URL or destination was supplied. Confirm that each CTA routes to a commercial fleet/car-park quotation enquiry flow (or adjust the visible CTA noun to match if the destination is a technical specification sheet) before publishing.
- **Substantiation required for any future charging-speed claim (Owner: Product Engineering):** Do not reinstate an energy-added-per-minute figure unless Engineering provides verified test data naming the vehicle architecture, starting/ending SoC window, conversion losses, and ambient conditions.

### Completed Engineering, Commercial & Editorial Fixes
- **Electrical output vs. voltage/current law (UK Headline, UK Badge 1, HK Draft):** Claiming `180 kW continuous output on a single 400 V / 300 A cable` violates $P = V \times I$ ($400\text{ V} \times 300\text{ A} = 120\text{ kW}$; delivering 180 kW at 400 V would require 450 A, 50% above the cable's continuous rating) and exceeds the Volt Edge C120's 120 kW ceiling. Corrected to **120 kW continuous total DC** across `400 V / 300 A` liquid-cooled and `800 V / 150 A` architectures, with model name `Volt Edge C120` and `1 × 120 kW` vs. `2 × 60 kW CCS2` split stated inline so standalone badges cannot be misread as per-gun 120 kW or confused with the 60 kW / 240 kW Volt Edge models.
- **Impossible 20-minute energy claim (UK Badge 2, HK Draft):** Adding `100 kWh` in `20 minutes` ($\frac{1}{3}\text{ h}$) requires **300 kW continuous average power** ($100\text{ kWh} \div \frac{1}{3}\text{ h} = 300\text{ kW}$)—2.5× the C120's rated output, which has a theoretical dispenser ceiling of $120\text{ kW} \times \frac{1}{3}\text{ h} = 40\text{ kWh}$ in 20 minutes before vehicle BMS taper and charging losses. Removed from both markets and replaced on Badge 2 with verified single/dual CCS2 dispatch and `IP55` outdoor cabinet specs.
- **3D cabinet dimensions mislabelled as floor footprint (UK Body):** `750x550x1950mm footprint` misrepresents a 3D housing envelope (`1,950 mm` high) as a 2D floor footprint without plinth, flange, or maintenance-clearance data. Reframed accurately as cabinet dimensions formatted as `750 × 550 × 1,950 mm (W × D × H)` (`750 × 550 × 1,950 mm（闊 × 深 × 高）` in `zh-HK`).
- **SI unit casing, spacing & ingress code (UK Badges 1–2, HK Draft):** Corrected `KW` → `kW` (uppercase `K` denotes kelvins; likewise `KWH` → `kWh` in the removed claim), added standard spaces between numerals and units (`400 V`, `300 A`, `1,950 mm`), and closed `IP 55` → `IP55` per IEC 60529 / BS EN 60529.
- **UK supply pricing & OZEV grant eligibility (UK Body):** `guaranteed UK OZEV grant savings from £24,500!` falsely promised automatic grant approval, obscured whether £24,500 was the unit price or grant saving, and dropped VAT and installation exclusions. Rewrote to state the exact supply price (`£24,500.00 ex-VAT`), state that civil groundwork and DNO grid-connection upgrades are quoted separately, and qualify UK OZEV WCS / depot grant support as subject to operator and site qualification and approval.
- **Hong Kong sales channel, pricing & fabricated discount (HK Draft):** Removed the unsubstantiated 20% discount (`高達八折優惠`—which also inverted Chinese discount syntax, as deeper discounts use `低至 X 折`, never `高達 X 折`) and replaced the retail showroom invitation (`親臨展廳選購`) with B2B supply through authorised Hong Kong electrical engineering contractors from `HK$218,000`, excluding civil works and switchgear / WR1 electrical installation works (`土木工程及開關設備／WR1 電力安裝工程另行報價`).
- **Regional voice, terminology & accessible CTAs (UK & HK):** Replaced generic hyperbole (`rapidly evolving EV landscape`, `isn't just a charger—it's an unstoppable ... revolution!`, `Unlock seamless synergy`) with operational turnaround and dual-bay hooks suited to UK depot managers and Hong Kong car-park operators. Replaced Mainland EV/retail lexical items in the HK draft (`超充`, `補能`, `展廳`) with formal Hong Kong engineering Chinese, and replaced `Click here for “Volt Edge C120”.` (removing vague link text, redundant quotation marks, and button-level terminal punctuation) with self-contained B2B CTAs.

<!-- LOADED: SKILL.md, references/core/voice-craft-and-channels.md, references/core/localization-and-transcreation.md, references/core/technical-editorial.md, references/core/governance-and-review.md, references/locales/en-GB.md, references/locales/zh-HK.md -->
