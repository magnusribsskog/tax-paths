# Contributing to tax-paths

Keep domestic tax models in `taxpaths/countries/<code>/`, where `<code>` is the lowercase ISO 3166-1 alpha-2 country code. Read the target country's `AGENTS.md` before editing its model or evidence. If the module is new, use [Norway](taxpaths/countries/no/AGENTS.md) to find where files go and start the legal research with the target jurisdiction.

## Turn a local rule into a contribution

1. Start with one decision the country's sources can support. Name the taxpayer, entity, transaction, currency, and effective period. Read the applicable law and official guidance. Record the provision, direct source link, and effective date for each rule you encode. For a threshold, state what amount it measures and when it is measured.
2. Put dated rule corpora, model and input checks, CLI output, fictional examples, tests, and any research or tools inside the country package. Keep sourced rules, supplied facts, and assumptions distinguishable in the output. If an eligibility condition is supplied as an assumption, say so. If the missing evidence would change the calculation, narrow the case to one you can support or leave that calculation out and record the source gap.
3. Add or update the country's `AGENTS.md` with the input contract, tax years, source authorities, model limits, and exact commands for the example and tests. A new country's CLI provides `configure_parser(parser)` and `run(args)`. Register it in `taxpaths/__main__.py` under the uppercase country code. Validate corpus jurisdiction and effective period before calculation. Use `taxpaths.core.OutOfModel` for unsupported inputs.

## Verify the new calculation

- Add a country test package with `__init__.py` and name its test modules `checks_*.py` so the repository suite finds them. Work out an expected result from the source and example independently of the code. For each new eligibility threshold, test just below, at, and just above it using the amount the rule actually measures. For example, when a rate applies only up to a dividend allowance, include a case where the dividend fits even though profit before company tax exceeds the allowance.
- Run the country example through its documented CLI command, such as `python3 -B -m taxpaths --country <CODE> demo`, and run `python3 -B -m unittest discover -s tests -t .` from the repo root. The suite checks that every registered country has a guide and discoverable tests. Report the supported case, its sources, and what you ran.

Shared code covers country selection, evidence and provenance, and comparisons. Keep tax formulas, local legal assumptions, currency formatting, and source acquisition inside the country that uses them. Keep research observations distinguishable from rules used in calculations. Norway is the compatibility default for the original CLI.
