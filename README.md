# tax-paths · M0 (the first milestone)


An offline sketch of a corporate tax strategy engine for small Norwegian companies: it compares sampled paths that pass its modelled checks, says what each costs and defers, and labels how sure it is. It comes with an essay, [What the adviser knew](ESSAY.md), and the [roadmap](ROADMAP.md) it implements the first milestone of.

Alongside it is a research catalogue, [`taxpaths/countries/no/research/LEVERS.md`](taxpaths/countries/no/research/LEVERS.md): lawful planning open to a small company, closed holes in the government's own words, arrangements still open, and the places where public information stops, each entry marked by how it was verified. Its tools read statute text from Lovdata (`taxpaths/countries/no/tools/lovdata.py`) and triage amendment dates for unusual boundaries (`taxpaths/countries/no/tools/fingerprints.py`).

The essay's position, in one line: this does not fix inequality; it makes the system readable, so open arrangements can be seen sooner and the debate has numbers.

**Not tax advice.** The rule corpus is sixteen values, twelve of them from the government's 2026 table, and one statute (skatteloven § 2-38 with § 10-4), read by hand and not reviewed by a tax professional, and the example company is fictional.

## Run it

Python 3.10 or newer, standard library only. Clone or download the repository and run the commands from its folder.

```sh
python3 -B -m taxpaths demo                 # a narrated run on the bundled fictional bakery (only)
python3 -B -m taxpaths strategies           # sampled paths that pass the modelled checks, best first; * marks the frontier
python3 -B -m taxpaths record <id>          # the decision record for one path, as JSON
python3 -B -m taxpaths rejected             # what was refused, and why
python3 -B -m taxpaths holding              # over years, for the bundled bakery: holding company vs the bakery vs the owner investing
python3 -B -m unittest discover -s tests -t .
```

Two words you will meet: **saldo** is Norway's declining-balance depreciation, where a fixed share of what is left is deducted each year. **Shielding** is the part of a dividend the owner receives free of dividend tax, worked out from what the shares cost.

## Your own company

Copy the bakery and change it:

```sh
cp taxpaths/countries/no/examples/fjellbakst.json mine.json
python3 -B -m taxpaths --company mine.json strategies        # --company goes before the command
python3 -B -m taxpaths --company mine.json rejected
```

- **`facts`**: mark each one `established`, `projected`, `unknown` or `false`. An asset needs `asset_commercially_needed:<id>`; a family hire needs `family_member_performs_work:<id>` and `family_member_paid_market_rate:<id>`.
- **`economy`**: kroner for the income year. All fields must be there.
  - `profit_before_owner_costs`: the year's profit before the owner's pay, before pay to the family hires you list, and before any deduction for the assets you list. Depreciation on what the company already has is taken off first.
  - `opening_cash`: cash on 1 January, less the company tax still owed for the year before.
  - `cash_buffer`: what must be left when *this* year's company tax has been paid.
  - `owner_other_income` and `opening_unused_shielding` must be 0; the sketch does not model anything else.
  - `owner_age`: 18 to 69 at the end of the year. Over 69 the social-security rate is another one.
  - `employer_contribution_zone`: must be `"I"`, which is 14.1 %. In the other zones the rate is between 0 and 14.1 %, and the sketch would give a wrong answer.
- **`assets`**: `cost` is without VAT if the company can deduct it, and with VAT if it cannot. `options` are what you want compared, from `acquire_2026`, `acquire_2027`, `saldo`, `expense` and `short_life_expense`.
- **`group`** is the depreciation group in skatteloven § 14-41: `a` office machines, `b` acquired goodwill, `c` lorries, buses, vans and taxis, `d` cars, tractors, machinery and equipment, `e` ships and rigs, `f` aircraft, `g` electricity transmission and distribution plant, `h` buildings and hotels, `i` commercial buildings, `j` technical installations in buildings. The statute's own wording decides: `python3 -I taxpaths/countries/no/tools/lovdata.py 14-41` prints it.

A field the model does not know is refused by name, and when no path passes the checks, the program says what stood in the way.

`demo` and `holding` tell the bakery's story and refuse other files. The result is a sketch to ask questions with, not advice to act on.

## Country modules

[**Norway (NO)**](taxpaths/countries/no/AGENTS.md) is the only included model. The commands above select it by default. To select it explicitly, run `python3 -B -m taxpaths --country NO demo`. For Norway's analytical commands, `--company` and `--rules` still accept custom JSON files. The corpus must identify Norway and cover the company's income year.

Each country module owns its tax formulas, input checks, rule corpus, examples, output and research tools. Shared code handles country selection, evidence labels, provenance and comparisons. To add a country, follow the [contributor instructions](AGENTS.md).

## Research tools for Norway

```sh
python3 -I taxpaths/countries/no/tools/lovdata.py 10-11 13-2                 # print statute sections verbatim from lovdata.no
python3 -I taxpaths/countries/no/tools/fingerprints.py --fetch DIR           # download every chapter of skatteloven into DIR; takes minutes, and resumes if stopped
python3 -I taxpaths/countries/no/tools/fingerprints.py DIR                   # list unusual application boundaries in the amendment notes
```

`taxpaths/countries/no/research/sources/` holds a dated snapshot of the sections the catalogue cites. What `fingerprints.py` finds is an unusual effect date, not a closed loophole; only the amending act and its proposition can say that.

## What it does

- **`taxpaths/countries/no/rules/no-2026.json`** is the corpus. Each value carries its source and a status: *published*, or *assumed* where the official figure is not yet set or not confirmed for 2026. Each rule names the values it uses, the facts it needs and the anti-avoidance condition to check.
- **`taxpaths/countries/no/examples/fjellbakst.json`** is the company. Every fact is *established*, *projected*, *unknown* or *false*.
- **The engine** forms every combination of discrete choices: how and when to take each asset, each family hire. A choice that needs a false fact is refused. One that needs a projected or unknown fact is *conditional*. One that rests on a judgement is *interpretive*. For each remaining combination it samples the owner's salary (from 0 to the most the company can pay: a 10 000 kr grid up to 1.6 million and a coarser one above it, the salary that alone covers what the owner needs, and every point where the corpus's tax function bends) and dividend, keeps the best salaried path *and* the best zero-salary path (so a better-evidenced alternative is never pruned by score), keeps the best path without a tax loss beside a better-scored one with, which is never more than *conditional*, keeps the paths that pass the modelled constraints (last year's distributable equity, and a cash buffer once the year's company tax is paid, not the solvency tests of aksjeloven §§ 3-4, 8-1, 8-2) and leave the owner the cash they need, and reports the best. Inputs the model does not cover, such as other income for the owner, are refused rather than ignored.
- **Two cash figures.** A company pays its tax on 15 February and 15 April of the year after, so at year end the money is still in the account. The program gives the cash at year end, and the cash left once that tax is paid. The second is the one the buffer is held against.
- **The score** is an illustrative nominal sum: the owner's and family's after-tax cash, plus this year's retained operating surplus *net of the dividend tax it still owes*, plus every future deduction fully used, all at 2026 rates and undiscounted. That is how it tells deferral from saving in nominal terms. The price of an asset the business needs is left out, because every path pays it. An asset it has not shown it needs can also be left unbought, so there the whole price is counted as spent, and what the asset would be worth to the business is not. It does not count what deferral is worth over time, and a family member's pay is theirs, not the owner's. The demo prints the assumed values and unchecked dividend tests beside its numbers; every assumption is in the decision record (`record <id>`).
- **The frontier** is the paths nothing beats on both value and certainty.

## Limits

One owner with no other income, one company, one income year, adults up to 69 only, and employer contribution in zone I only. It does not know the lower income tax for people living in Finnmark and Nord-Troms. The input contract is checked: a wrong year, an unknown field or asset option, a missing economy field, a minor or a hire with other earnings is refused with a reason. Employer contribution for November and December is counted as paid in the year, though it falls due on 15 January. No mandatory occupational pension, VAT, wealth tax, or equity rules beyond a cash buffer. The part of the salary that earns pension rights is reported; what those rights are worth is not worked out, and not counted. The 2026 shielding rate is not published until the year ends, so 2025's 3.6 % stands in. A grid search, not a solver. The roadmap's M1–M5 are where these go.

## License

MIT. Given away; use it reasonably.
