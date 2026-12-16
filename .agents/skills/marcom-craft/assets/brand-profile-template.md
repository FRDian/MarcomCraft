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

Supply a JSON object to --glossary. A nested glossary object is also supported. Restrict the file to one locale, version and view. This is a minimal example for a leaflet.

```json
{
  "do_not_translate": ["Color Dock"],
  "forbidden_variants": ["Colour Dock"],
  "required_terms": ["Color Dock"],
  "proof_lines": ["Up to 9 hours¹", "¹ Audio only.", "© 2027 Sitka Works"]
}
```

Keep-in-English terms protect exact spelling and case when present. Only required_terms demands that a term appear. Include a protected control or product label in both lists when it must be present and exempt from ordinary spelling checks. Do not exempt ordinary prose or protected terms from unrelated claims review.

For a return proof, use proof_lines only for approved single lines expected exactly once. Include the marker in both the qualified line and its matching note. Compare each independent crop separately. For flexible copy, inspect the relationship manually. Supply plain, visible text. The check ignores outer whitespace, URL contents, code and comments, and does not parse a rendered page. Missing items point to the start of the input. The check cannot prove semantic fit, correct order, visual proximity or the absence of unlisted claims.
