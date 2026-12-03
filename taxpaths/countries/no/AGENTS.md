# Norway

This module models a fictional one-owner Norwegian AS in the 2026 income year. It uses NOK and an offline, standard-library-only core. From the repository root, run `python3 -B -m taxpaths --country NO demo` or `python3 -B -m taxpaths --country NO holding`. Both narrated commands are bound to the bundled Fjellbakst example and rules. Use `strategies`, `record`, and `rejected` for custom inputs accepted by the model.

- `engine.py` owns the domestic input contract, choices, search, arithmetic, and decision record. `horizon.py` compares the three ways to invest the bakery's surplus. `cli.py` owns the narration and output.
- `rules/no-2026.json` carries sourced rule values and their published or assumed status. Keep income years explicit. Check legal changes against the act and its application provisions. Use official rate tables, legislation, and Skatteetaten guidance for what the model computes. Label assumptions about future rates or deductions.
- `examples/fjellbakst.json` holds the fictional inputs and their fact statuses. Preserve the zero-salary branch when pay depends on weaker evidence. Keep unchecked company-law conditions visible with the results. The score is illustrative, nominal, and undiscounted.
- `research/LEVERS.md` keeps the planning catalogue and its evidence. `research/sources/` holds statute snapshots. An unusual date from `tools/fingerprints.py` is a lead. Read the amending act and proposition before classifying it as a closure, clarification or relief, and distinguish who could use an arrangement from evidence of its actual use.
- `tests/` contains worked arithmetic and regressions. From the repository root, run `python3 -B -m unittest discover -s taxpaths/countries/no/tests -t . -p 'checks_*.py'`.

See the [project README](../../../README.md) for the boundaries of the sketch and the Lovdata tool commands.
