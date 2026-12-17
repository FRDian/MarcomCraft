# Campaign decisions

Use only fields that matter. Keep product or legal evidence with its owner.

```yaml
brand_name: ""
speaker: ""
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

Pass `--brand-profile profile.json` to connect brand house style directly to `marcom_lint.py` (`quotation_marks`, `en_gb_verb_suffix`, `dash_style`, `cjk_parentheses`, plus optional `disabled_rules`, `rule_exemptions`, `glossary`, and `offers`). Protected commercial, offer, date, legal-screening, glossary, and proof rules cannot be disabled or exempted.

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

For multi-product or qualified promotions, pass `--offers offers.json` (array or `{"offers": [...]}`; the agent can extract this from the brief) to verify product-to-discount alignment, ceiling qualifiers (`up_to`), eligibility, plan scope, and required conditions deterministically across all 5 locales:

```json
[
  {
    "product": "Product A",
    "discount_type": "percentage_off",
    "discount_value": 20,
    "qualifier": "up_to",
    "eligibility": "new customers",
    "plan": "annual"
  }
]
```

For a return proof, use proof_lines only for approved single lines expected exactly once. Include the marker in both the qualified line and its matching note. Compare each independent crop separately. For flexible copy, inspect the relationship manually. Supply plain, visible text. The check ignores outer whitespace, URL contents, code and comments, and does not parse a rendered page. Missing items point to the start of the input. The check cannot prove semantic fit, correct order, visual proximity or the absence of unlisted claims.
