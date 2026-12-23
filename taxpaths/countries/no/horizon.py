"""Over years: the holding company question, compared honestly.

The same surplus, already taxed in the operating company, is invested in directly held
listed shares and taken out to the owner in full at the end of the horizon, three ways:

  personal   paid out as dividend now; the owner invests what is left
  inside     the operating company invests it itself
  holding    paid as dividend to a holding company, which invests it

Returns are a projection, and the costs are the owner's estimate, so every result here is
conditional. All figures are nominal and undiscounted, like the rest of the sketch.
"""

from . import engine


def compare(company, corpus, amount, g, years, setup_cost, annual_cost):
    engine.check_scope(company, corpus)
    if years != int(years) or years < 1:
        raise engine.OutOfModel(f"the horizon must be a whole number of years, 1 or more, not {years}.")
    r = engine.Rules(corpus)
    div_rate = r["dividend_uplift"] * r["ordinary_income_rate"]          # 37.84 % in 2026
    gain_rate = r["personal_gain_uplift"] * r["ordinary_income_rate"]    # 37.84 % in 2026
    growth = (1 + g) ** years
    group = company["facts"].get("holding_owns_more_than_nine_tenths_at_year_end")
    if group not in ("established", "projected", "false"):
        raise engine.OutOfModel("holding_owns_more_than_nine_tenths_at_year_end must be stated "
                                "(established, projected or false); the three-percent rule depends on it.")
    in_group = group != "false"

    # Personal: dividend tax now; the owner holds qualifying shares, sold once at the end.
    invested = amount * (1 - div_rate)
    personal = invested * growth - gain_rate * invested * (growth - 1)

    # Inside the operating company: its gains on shares are exempt (§ 2-38 (2) a);
    # dividend tax is paid once, on the full amount, at the end.
    inside = amount * growth * (1 - div_rate)

    # Holding: the dividend up is exempt, less 3 % taxed unless the group condition holds
    # (§ 2-38 (6) a, c). Costs are paid from the portfolio as they fall due: setup at the
    # start, running costs at each year end, with no tax benefit assumed (§ 6-24 may give one).
    three_pct = 0.0 if in_group else 0.03 * amount * r["corporate_rate"]     # the holding is the one taxed
    value, ran_out = amount - three_pct - setup_cost, None
    for year in range(years + 1):
        if year:
            value = value * (1 + g) - annual_cost
        if value < 0:                       # its costs have eaten it: nothing left to grow, or to tax
            value, ran_out = 0.0, year
            break
    holding = value * (1 - div_rate)

    # The yearly running cost at which the holding exactly matches the owner investing,
    # from the same cash flows: value_N = (A - t - S)(1+g)^N - C * sum_{k<N} (1+g)^k.
    annuity = (growth - 1) / g if g else years
    break_even = ((amount - three_pct - setup_cost) * growth - personal / (1 - div_rate)) / annuity

    return {"return": g, "years": years, "personal": round(personal), "inside": round(inside),
            "holding": round(holding), "holding_vs_personal": round(holding - personal),
            "holding_vs_inside": round(holding - inside), "break_even_annual_cost": round(break_even),
            "group_condition": group,
            # The year the portfolio could no longer pay the holding's costs. What was still owed
            # that year, and any cost after it, is the owner's to find and is not in "holding".
            "holding_ran_out_in_year": ran_out}


def table(company, corpus):
    engine.check_scope(company, corpus)
    s = company["long_term_surplus"]
    rows = [compare(company, corpus, s["amount"], g, n, s["holding_setup_cost"], s["holding_annual_cost"])
            for g in s["returns"] for n in s["horizons"]]
    return s, rows


ASSUMES = [
    "an already valid structure from the start; inserting a holding above an existing company, and any cost "
    "or tax of that reorganisation, is outside scope",
    "qualifying Norwegian listed shares held directly, with no dividends from them, no sales and no withdrawals "
    "before the end; rates frozen at 2026; no shielding",
    "the holding's costs paid from its portfolio as they fall due, with no tax benefit",
    "the holding owns more than nine-tenths of the bakery's shares and votes at the end of the year it receives "
    "the dividend (§ 10-4 (1)), and the distributions are lawful",
]

EQUIVALENT = ("At one sale at the end, with no dividends from the shares and no shielding, an aksjesparekonto "
              "(ASK) gives the owner the same result as the 'owner invests' column. Dividends from the shares, "
              "interim sales or shielding would break that tie. A loss need not, if the account is closed at "
              "that sale; while an ASK stays open, a loss is only recognised when it is closed.")

NOT_PRICED = [
    "separating savings from the bakery can reduce their direct exposure to its creditors, subject to lawful "
    "distributions, guarantees and the like",
    "a sale of the bakery: a different tax comparison, not modelled here",
    "wealth tax, and any return earned by owners on money not invested",
    "fund units: only directly held shares are modelled",
]
