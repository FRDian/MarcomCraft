# Campaign decisions

Use only fields that matter. Keep product or legal evidence with its owner.

```yaml
brand_name: ""
speaker: ""                     # e.g. peer engineer, quiet craftsperson, wry insider
audience_and_next_action: ""
placement_and_lifetime: ""
voice_samples: []
voice_moves_to_keep: []
house_style:  # optional brand-specific overrides only; omit to keep locale defaults
  headline_terminal_stop: ""      # e.g. omit | preserve source | brand rule per locale
  quotation_marks: ""             # e.g. UK single-outer vs double-outer
  dash_style: ""                  # e.g. closed em — | spaced en – | spaced em —
  en_gb_verb_suffix: ""           # default -ise; set -ize for Oxford house style
  four_digit_grouping: ""         # default comma-grouped in en-US/en-GB/zh-HK/zh-TW; note if ungrouped
  cjk_parentheses: ""             # default full-width （）; note if brand uses ASCII ()
  cjk_latin_spacing: ""           # keep consistent per hierarchy; specify single space or closed
  compact_unit_spacing: ""        # default SI space (20 W, 50 mm); note brand exceptions
  footnote_marker_sequence: ""    # e.g. 1, 2, 3 | *, †, ‡
  footnote_marker_placement: ""   # e.g. before vs after CJK sentence stop
  feature_name_delimiters: ""     # e.g. unmarked in prose, stripped in headings/links
claims: []  # exact variant, result, comparator, evidence and limits
terms: []   # market, product/release, entity, role, approved form and source
proof: []   # revision, outstanding question, location, owner
```

## Optional checks for one approved surface

Supply a JSON object to `--glossary` (or embed it inside `--brand-profile profile.json`). Restrict the file to one locale, version and view. Unknown keys are rejected strictly. This is a minimal example for a leaflet.

```json
{
  "do_not_translate": ["Color Dock"],
  "forbidden_variants": ["Colour Dock"],
  "required_terms": ["Color Dock"],
  "proof_lines": ["Up to 9 hours¹", "¹ Audio only.", "© 2027 Sitka Works"],
  "rule_exemptions": {
    "LEX-TW-001": ["激光干涉儀"]
  }
}
```

`do_not_translate` enforces exact casing and exempts only surface/language rules (spelling, script, regional lexicon, punctuation)—it never masks commercial accuracy, discount/offer, date, or legal-screening checks. Use `rule_exemptions` for narrow per-rule exceptions on non-protected style or lexicon rules. Only `required_terms` demands that a term appear.

## Brand Profile & Offer Schema JSON for the linter

Pass `--brand-profile profile.json` to connect brand house style directly to `marcom_lint.py` (`quotation_marks`: `curved`|`corner`|`single`|`double`; `en_gb_verb_suffix`: `-ise`|`-ize`; `dash_style`: `spaced_em`|`closed_em`|`spaced_en`|`double_em`; `cjk_parentheses`: `full-width`|`ascii`; plus optional `disabled_rules`, `rule_exemptions`, `glossary`, and `offers`). Unknown keys are rejected; protected commercial, offer, date, legal-screening, glossary, and proof rules cannot be disabled or exempted.

```json
{
  "brand_name": "Acme TW",
  "house_style": {
    "quotation_marks": "curved",
    "en_gb_verb_suffix": "-ise"
  },
  "disabled_rules": ["STYLE-SLOP-001"]
}
```

For a surface check, pass `--offers offers.json` (array or `{"offers": [...]}`; allowed keys: `product`, `discount_type` [`percentage_off`|`amount_off`|`fixed_price`|`zhe`], `discount_value` [number or `[low, high]`], `currency`, `qualifier` [`exact`|`up_to`|`from`|`starting_at`], `eligibility`, `plan`, `conditions`) to flag unexpected local numbers, missing qualifiers and missing terms. These are text cues. Only the editor can determine what they modify.

```json
[
  {
    "product": "Product A",
    "discount_type": "percentage_off",
    "discount_value": 20,
    "qualifier": "up_to",
    "eligibility": ["new customers", "new to us"],
    "plan": ["annual", "yearly"]
  }
]
```

For a return proof, use proof_lines only for approved single lines expected exactly once. Include the marker in both the qualified line and its matching note. Compare each independent crop separately. For flexible copy, inspect the relationship manually. Supply plain, visible text: outer whitespace, HTML tags/comments and fenced code blocks are ignored while visible text and visible URLs are checked verbatim. Missing items point to the start of the input. The check cannot prove semantic fit, correct order, visual proximity or the absence of unlisted claims.

## Paired offer facts

For a complex offer, use a standalone `--offers` file with `--source-file` and the current target (`--file` or stdin). This form works in either direction. The agent or editor supplies both readings. For example, the following pair should report a changed purchase threshold.

```json
{
  "comparisons": [
    {
      "id": "tea",
      "source": {"evidence": "Buy 3, save 20%.", "minimum_quantity": 3, "discount_percent": 20},
      "target": {"evidence": "买两件享八折。", "minimum_quantity": 2, "discount_percent": 20}
    }
  ]
}
```

Use one unique `id` per offer. Each side needs a verbatim, contiguous `evidence` excerpt from plain visible copy and at least one fact. Use the same canonical labels and units for equivalent meanings across languages. Record every material field independently. Omit a field if absent from that side. Use `null` for a fact whose meaning is uncertain, including when both readings are unclear.

| Optional fields | Values |
| --- | --- |
| `product`, `benefit`, `eligibility`, `plan` | Nonblank strings. Keep product identity separate from what receives the discount, e.g. `shipping` or `second_item`. |
| `affirmed`, `minimum_quantity` | Boolean for whether the statement affirms the benefit, positive integer for the minimum number purchased. |
| `discount_percent`, `qualifier` | Actual saving in 0–100 or increasing [low, high] range. Convert 八折 to 20. Use `exact`, `up_to`, `from` or `starting_at`. |
| `price`, `amount_off`, `currency` | Non-negative amounts with a shared currency code. Record the selling price separately from the amount saved. |
| `conditions` | Set of nonblank strings, supplied as an array. Include material limits such as a closing date. |
| `billing_phases` | Chronological array with one entry per price change. Use the first month as month 1 and the same currency and billing interval labels on both sides. |

For “首月免费，次月起每月 30 元” with confirmed CNY pricing, the value of `billing_phases` is

```json
[
  {"start_month": 1, "price": 0, "currency": "CNY", "interval": "month"},
  {"start_month": 2, "price": 30, "currency": "CNY", "interval": "month"}
]
```

Differences, one-sided fields and missing excerpts produce errors. Unknown facts require review. The script checks supplied values and excerpt presence only. It cannot detect an incorrect interpretation shared by both sides or an offer left out of both records.
