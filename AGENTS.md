# Contributing to tax-paths

Keep domestic tax models in `taxpaths/countries/<code>/`, where `<code>` is the lowercase ISO 3166-1 alpha-2 country code. Read that directory's `AGENTS.md` before editing its model or evidence. [Norway](taxpaths/countries/no/AGENTS.md) is the first worked module.

When adding a country:

1. Add a package and its own `AGENTS.md`. Describe the input contract, tax years, currency, source authorities, evidence standard, model limits, and how to reproduce the examples and checks.
2. Put its model, input validation, CLI presentation, versioned rule corpora, fictional examples, tests, and any local research or tools in that package. Cite a source and effective period for each rule and identify assumptions explicitly.
3. Give its CLI a `configure_parser(parser)` function to register options and commands, and a `run(args)` function to execute them. Register that CLI in `taxpaths/__main__.py` under the uppercase country code. Validate the corpus jurisdiction and effective period before calculation. Raise `taxpaths.core.OutOfModel` for unsupported inputs.
4. Put test packages under the country directory and name test modules `checks_*.py` so the root suite discovers each once. Cover worked arithmetic independently and exercise evidence handling, unsupported inputs, and the public CLI. Run `python3 -B -m unittest discover -s tests -t .` from the repo root.

Shared code covers country selection, evidence and provenance, and comparisons. Keep tax formulas, local legal assumptions, currency formatting, and source acquisition inside the country that uses them. Keep research observations distinguishable from rules used in calculations. Norway is the compatibility default for the original CLI.
