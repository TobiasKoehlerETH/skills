# ASD-STE100 Writing Skill

This skill applies ASD-STE100 Simplified Technical English principles to English text that readers or automated systems must interpret clearly. It supports strict rewrites for procedures, instructions, and safety text, and STE-inspired rewrites for explanatory prose.

## What it does

- Rewrites dense or ambiguous English while preserving facts, conditions, scope, and uncertainty.
- Uses short sentences, active voice, consistent terms, and clear instructions.
- Returns only the revised text by default. It can show a rule-by-rule comparison when requested.
- Includes a deterministic linter for selected structural patterns. The linter does not establish that meaning was preserved or certify compliance with ASD-STE100.

The skill summarizes rule categories. It does not include the official ASD-STE100 dictionary. Consult the official standard when exact approved wording or certified compliance matters. See `references/writing-rules.md` for the rule summary and sources.

## Files

- `SKILL.md` — instructions for applying the rewrite method.
- `references/writing-rules.md` — paraphrased rule categories and sources.
- `examples/` — rewrite examples and linter edge cases.
- `scripts/ste-lint.py` — standard-library linter for selected patterns.

## Example requests

- “Apply ASD-STE100 principles to this instruction.”
- “Rewrite this error message so it is easier to parse.”
- “Show the before-and-after changes and name the rules.”

## Attribution and license

Adapted from [danyuchn/asd-ste100-skill](https://github.com/danyuchn/asd-ste100-skill). Copyright and license terms are in `LICENSE`.
