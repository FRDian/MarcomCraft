# Optional linter

Writing and editing need no Python. For repeatable checks, run the following examples from the repository root with Python 3.10 or later. No extra packages are required.

<details>
<summary>Check a proof</summary>

Put the visible copy in `draft.txt` and save this as `proof.json`. Start with `Color Dock` and `Annual plans only.` on separate lines. Run the check, delete the second line, and run it again to see the missing condition flagged.

```json
{
  "do_not_translate": ["Color Dock"],
  "required_terms": ["Color Dock"],
  "proof_lines": ["Annual plans only."]
}
```

```bash
python3 -B .agents/skills/marcom-craft/scripts/marcom_lint.py \
  --locale en-GB --file draft.txt --glossary proof.json --strict --format text
```

`do_not_translate` protects the spelling. `required_terms` catches a missing name. Each entry in `proof_lines` must appear exactly once on its own line, ignoring outer whitespace. [More settings](../.agents/skills/marcom-craft/assets/brand-profile-template.md)

</details>

“Buy 3, save 20%” became “买两件享八折”. The saving is right. The minimum purchase just dropped from three items to two.

<details>
<summary>Check an offer</summary>

Save the [paired facts example](../.agents/skills/marcom-craft/assets/brand-profile-template.md#paired-offer-facts) as `facts.json`. Put `Buy 3, save 20%.` in `source.txt` and `买两件享八折。` in `draft.txt`, including punctuation. Expect a `minimum_quantity` error.

```bash
python3 -B .agents/skills/marcom-craft/scripts/marcom_lint.py \
  --locale zh-CN --source-file source.txt --file draft.txt --offers facts.json --strict --format text
```

The script checks the excerpts and the facts you recorded. An editor still needs to verify their meaning and completeness. Even with `--strict`, a `REVIEW` alone exits 0. Check `summary.needs_review` in JSON.

</details>

For full configuration and interpretation, see the [brand profile template](../.agents/skills/marcom-craft/assets/brand-profile-template.md) and [architecture notes](ARCHITECTURE.md#offer-review-and-automation).
