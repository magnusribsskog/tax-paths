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
    r = engine.Rules(corpus)
    div_rate = r["dividend_uplift"] * r["ordinary_income_rate"]          # 37.84 % in 2026
    gain_rate = r["personal_gain_uplift"] * r["ordinary_income_rate"]    # assumed equal
    growth = (1 + g) ** years
    # A planned holding is assumed to meet the group condition; a false fact means it will not.
    in_group = company["facts"].get("holding_owns_more_than_nine_tenths_at_year_end", "unknown") != "false"

    # Personal: dividend tax now, then the owner's own gain is taxed when sold.
    invested = amount * (1 - div_rate)
    personal = invested * growth - gain_rate * invested * (growth - 1)

    # Inside the operating company: its gains on shares are exempt (§ 2-38 (2) a);
    # dividend tax is paid once, at the end.
    inside = amount * growth * (1 - div_rate)

    # Holding: the dividend up is exempt, less 3 % taxed unless the group condition holds
    # (§ 2-38 (6) a, c); gains exempt; the holding's costs come out of what is extracted.
    three_pct = 0.0 if in_group else 0.03 * amount * r["corporate_rate"]
    holding = ((amount - three_pct) * growth - setup_cost - annual_cost * years) * (1 - div_rate)

    # The annual cost at which the holding exactly matches the owner investing personally:
    # the number to hold up against a real quote.
    break_even = ((amount - three_pct) * growth - setup_cost - personal / (1 - div_rate)) / years
    return {"return": g, "years": years, "personal": round(personal), "inside": round(inside),
            "break_even_annual_cost": round(break_even),
            "holding": round(holding), "holding_vs_personal": round(holding - personal),
            "holding_vs_inside": round(holding - inside), "group_condition_assumed": in_group}


def table(company, corpus):
    s = company["long_term_surplus"]
    rows = [compare(company, corpus, s["amount"], g, n, s["holding_setup_cost"], s["holding_annual_cost"])
            for g in s["returns"] for n in s["horizons"]]
    return s, rows


NOT_PRICED = [
    "creditor risk: savings inside the operating company stand behind the bakery's debts; in a holding they do not",
    "selling the bakery: a holding's gain on the operating company's shares is exempt (§ 2-38 (2) a), a personal "
    "sale is not; the sketch has no sale",
    "wealth tax, the shielding deduction, dividends paid out along the way, and the time value of every cost",
    "fund units (only directly held shares are modelled) and the 2026 amendment to § 2-38, which was not inspected",
]
