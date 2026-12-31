"""The M0 engine: formal consequences of lawful decisions, searched and compared.

The model proposes nothing here: every decision comes from the company file,
and every number from the rule corpus. The engine's job is the part an adviser
is paid for: walking the combinations and saying what follows, and how sure.
"""

import itertools
import math
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal

from ...core import (
    CONDITIONAL, INTERPRETIVE, RANK, REJECTED, SUPPORTED, OutOfModel, Rules,
    classify_fact, fingerprint, load_json, pareto,
)


# --- personal and corporate arithmetic -------------------------------------

def social_security(r, wage):
    if wage <= r["social_security_floor"]:
        return 0.0
    return min(r["social_security_rate"] * wage, r["social_security_phasein"] * (wage - r["social_security_floor"]))


def bracket_tax(r, personal_income):
    steps = r["bracket_tax"]
    tax = 0.0
    for i, (start, rate) in enumerate(steps):
        end = steps[i + 1][0] if i + 1 < len(steps) else float("inf")
        if personal_income > start:
            tax += (min(personal_income, end) - start) * rate
    return tax


def owner_tax(r, wage, dividend, share_basis):
    """Tax on the owner's salary and dividend together: they share one personal allowance."""
    min_ded = min(r["minimum_deduction_rate"] * wage, r["minimum_deduction_max"])
    shielding = share_basis * r["shielding_rate"] if dividend > 0 else 0.0
    taxable_dividend = max(0.0, dividend - shielding) * r["dividend_uplift"]
    ordinary = max(0.0, wage - min_ded + taxable_dividend - r["personal_allowance"])
    return {
        "bracket": bracket_tax(r, wage),
        "social_security": social_security(r, wage),
        "ordinary": ordinary * r["ordinary_income_rate"],
    }


def family_tax(r, wage):
    """One family member, assumed to have no other income in the year: salary only."""
    t = owner_tax(r, wage, 0, 0)
    return sum(t.values())


# --- the strategy space -------------------------------------------------------

@dataclass
class Choice:
    """One discrete decision: an asset option or a family hire, with its evidence."""
    key: str
    label: str
    status: str
    reasons: list = field(default_factory=list)
    rules: list = field(default_factory=list)
    optional: bool = False      # an asset that can also be left unbought, so its price is part of the choice


def asset_choices(company, r):
    """Every lawful way to treat each asset, each with its evidence class."""
    out = []
    for a in company["assets"]:
        need, why = classify_fact(company, f"asset_commercially_needed:{a['id']}", a["label"])
        opts = []
        for opt in a["options"]:
            status, reasons, rules = need, list(why), ["saldo_depreciation"]
            if opt == "expense" or opt == "short_life_expense":
                rules = ["direct_expense"]
                if opt == "expense" and a["cost"] >= r["direct_expense_limit"]:
                    # Durable assets qualify by price only when they cost strictly less (Skatte-ABC D-3).
                    status, reasons = REJECTED, reasons + [f"{a['label']} does not cost less than the direct-expense limit."]
                if opt == "short_life_expense" and status != REJECTED:
                    status = min(status, INTERPRETIVE, key=RANK.get)
                    reasons.append(f"{a['label']}: deducting it at once rests on its remaining life being under "
                                   "three years. That is a judgement (Skatte-ABC D-3-2); keep the evidence for it.")
            if need == CONDITIONAL:
                reasons.append(f"{a['label']}: the score counts its whole price as spent. What it would be worth "
                               "to the business is not in the model.")
            opts.append(Choice(f"{a['id']}={opt}", f"{a['label']}: {opt.replace('_', ' ')}", status, reasons, rules,
                               optional=need != SUPPORTED))
        if need != SUPPORTED:
            # Buying a needed asset is the business's call, not the engine's; an asset the
            # business has not shown it needs is simply left unbought.
            opts.append(Choice(f"{a['id']}=no", f"{a['label']}: not bought", SUPPORTED))
        out.append(opts)
    return out


def hire_choices(company):
    out = []
    for h in company["family_hires"]:
        status, why = SUPPORTED, []
        for fact in (f"family_member_performs_work:{h['id']}", f"family_member_paid_market_rate:{h['id']}"):
            s, w = classify_fact(company, fact, h["label"])
            status, why = min(status, s, key=RANK.get), why + w
        out.append([
            Choice(f"{h['id']}=no", f"{h['label']}: no", SUPPORTED),
            Choice(f"{h['id']}=yes", f"{h['label']}: {h['salary']:,} kr", status, why, ["family_salary"]),
        ])
    return out


def asset_effects(company, r, picked):
    """Deduction this year, cash out this year, tax basis carried into later years."""
    by_id = {a["id"]: a for a in company["assets"]}
    deduction = cash = carried = 0.0
    for c in picked:
        aid, opt = c.key.split("=")
        if aid not in by_id:
            continue
        a = by_id[aid]
        if opt == "no":
            continue                        # not bought: no cash, no deduction, no basis
        if opt.startswith("acquire_") and opt != f"acquire_{company['income_year']}":
            carried += a["cost"]            # bought next year: the whole basis is still ahead
            continue
        cash += a["cost"]
        if opt in ("expense", "short_life_expense"):
            deduction += a["cost"]
        else:
            first = a["cost"] * r["depreciation_rates"][a["group"]]
            deduction += first
            carried += a["cost"] - first
    return deduction, cash, carried


# --- evaluation -----------------------------------------------------------------

def margin(have, want):
    """What is left of `have` beyond `want`, to the øre: below 0 is too little.

    Every question of whether there is enough money goes through here. A computer's decimals can put an exact
    match a hair on the wrong side, so that hair is taken off first. Short by less than half an øre is enough,
    and short by half an øre is short. That holds for sums up to a billion kroner; far above it the stored
    decimals are too coarse to tell half an øre from a little less, and exact decimals would be needed throughout.
    """
    left = round(have - want, 6)
    if abs(left) >= 1e15:                   # beyond any money, and beyond what has an øre in it
        return left
    return float(Decimal(str(left)).quantize(Decimal("0.01"), ROUND_HALF_UP)) + 0.0     # and never -0.0


def evaluate(company, r, picked, wage, dividend):
    e = company["economy"]
    hires = {h["id"]: h for h in company["family_hires"]}
    hired = [hires[c.key.split("=")[0]]["salary"] for c in picked
             if c.key.split("=")[0] in hires and c.key.endswith("=yes")]
    family_wages = sum(hired)
    deduction, asset_cash, carried = asset_effects(company, r, picked)

    aga = r["employer_contribution_rate"]
    payroll = (wage + family_wages) * (1 + aga)
    taxable_profit = e["profit_before_owner_costs"] - payroll - deduction
    corp_tax = max(0.0, taxable_profit) * r["corporate_rate"]
    loss_carried = max(0.0, -taxable_profit)
    after_tax_profit = e["profit_before_owner_costs"] - payroll - corp_tax   # asset spend is not a cost of profit

    t = owner_tax(r, wage, dividend, e["share_basis"])
    owner_cash = wage + dividend - sum(t.values())
    family_net = sum(w - family_tax(r, w) for w in hired)        # each person taxed separately
    # A company pays this year's tax in two parts, 15 February and 15 April of the year after. At year end
    # the money is still in the account, and already spoken for: so both figures are given.
    cash_after_tax = e["opening_cash"] + after_tax_profit - asset_cash - dividend
    company_cash = cash_after_tax + corp_tax
    over_buffer = margin(cash_after_tax, e["cash_buffer"])
    retained = after_tax_profit - dividend    # this year's addition to equity

    # Deferral, not saving: retained profit still owes dividend tax when it leaves the
    # company, and carried depreciation is tax relief that has not happened yet.
    latent_rate = r["dividend_uplift"] * r["ordinary_income_rate"]
    # Every path buys the assets the business needs, so their price cancels out and is left out.
    # One it can do without is bought on some paths only, and there the price has to count.
    # The full price is deducted first, and what the company has left is then valued net of the dividend
    # tax it still owes: (retained - optional_cost) * (1 - latent_rate).
    costs = {a["id"]: a["cost"] for a in company["assets"]}
    optional_cost = sum(costs[c.key.split("=")[0]] for c in picked if c.optional)
    spent = optional_cost * (1 - latent_rate)
    # A change, so it may be negative: a dividend from last year's equity also removes
    # the dividend tax that equity was carrying.
    latent_tax = retained * latent_rate
    future_relief = (carried + loss_carried) * r["corporate_rate"] * (1 - latent_rate)
    all_in = owner_cash + family_net + retained - latent_tax + future_relief - spent

    total_tax = corp_tax + sum(t.values()) + payroll - wage - family_wages + (family_wages - family_net if family_wages else 0)
    return {
        "salary": wage, "dividend": dividend, "family_wages": family_wages,
        "owner_cash": round(owner_cash), "family_net": round(family_net),
        "corporate_tax": round(corp_tax), "owner_tax": {k: round(v) for k, v in t.items()},
        "employer_contribution": round((wage + family_wages) * aga),
        "tax_for_the_year": round(total_tax),
        "retained_this_year": round(retained), "latent_dividend_tax": round(latent_tax),
        "deductions_carried_forward": round(carried + loss_carried),
        "loss_this_year": round(loss_carried),
        "company_cash_end": round(company_cash),
        "company_cash_after_tax": round(cash_after_tax),
        # The owner and the company alone, leaving out the family's pay (which is theirs).
        "owner_and_company": round(owner_cash + retained - latent_tax + future_relief - spent),
        "optional_assets_bought": optional_cost,
        "pension_earning_salary": round(min(wage, 7.1 * r["basic_amount_G_average"])),
        "score": round(all_in),
        # Only the model's screens: last year's distributable equity, and a cash buffer that must still
        # be there when this year's company tax has been paid.
        # Not the solvency and prudence tests of aksjeloven §§ 3-4, 8-1 and 8-2.
        "passes_modeled_constraints": dividend <= e["distributable_equity"] and over_buffer >= 0,
        "cash_over_buffer": over_buffer,
        "meets_owner_need": margin(owner_cash, e["owner_cash_need"]) >= 0,
    }


def combine(company, r):
    """Every combination of discrete choices, with its weakest evidence and the reasons."""
    groups = asset_choices(company, r) + hire_choices(company)
    for picked in itertools.product(*groups):
        # A company with nothing to buy and no one to hire has one combination, the empty one:
        # it is salary and dividend alone, and as sure as the corpus.
        status = min((c.status for c in picked), key=RANK.get, default=SUPPORTED)
        yield list(picked), status


def candidate_wages(r, step, wage_max):
    """The grid, plus every kink of the tax function the corpus defines.

    Personal tax is piecewise linear in salary, so without other limits the best salary lies on a
    kink or at an end. Where the cash buffer is what stops it, the best is between two points of the
    grid, and the grid gives the nearest one below. The kinks come from the rules (bracket thresholds, the social-security floor,
    where the minimum deduction reaches its cap, where ordinary income starts), never from advice about where to stop.
    """
    kinks = {start for start, _ in r["bracket_tax"]}
    kinks.add(r["social_security_floor"])
    kinks.add(r["social_security_floor"] * r["social_security_phasein"]
              / (r["social_security_phasein"] - r["social_security_rate"]))  # phase-in meets the flat rate
    kinks.add(r["minimum_deduction_max"] / r["minimum_deduction_rate"])
    # Where ordinary income starts to be taxed, on salary alone. A dividend above the shielding
    # moves this point down, and there the grid has to do.
    free = r["personal_allowance"] / (1 - r["minimum_deduction_rate"])
    if free * r["minimum_deduction_rate"] > r["minimum_deduction_max"]:
        free = r["personal_allowance"] + r["minimum_deduction_max"]
    kinks.add(free)
    wages = set(range(0, min(wage_max, FINE_GRID_TO) + 1, step)) | {round(k) for k in kinks if 0 < k <= wage_max}
    if wage_max > FINE_GRID_TO:         # above the last bracket nothing bends any more: at most forty points
        wages |= set(range(FINE_GRID_TO, wage_max, max(step, math.ceil((wage_max - FINE_GRID_TO) / 40)))) | {wage_max - 1, wage_max}
    return sorted(wages)


FINE_GRID_TO = 1_600_000


def most_salary(company, r):
    """No salary above this leaves the company its buffer, even with nothing else to pay.

    One krone on the high side on purpose, since the division can land just under a whole number:
    evaluate decides whether the last krone fits.
    """
    e = company["economy"]
    return max(0, math.floor((e["opening_cash"] + e["profit_before_owner_costs"] - e["cash_buffer"])
                             / (1 + r["employer_contribution_rate"])) + 1)


def salary_for_the_need(company, r):
    """The lowest salary that alone leaves the owner the cash they need, to the krone."""
    need = company["economy"]["owner_cash_need"]

    def too_low(wage):
        return margin(wage - sum(owner_tax(r, wage, 0, 0).values()), need) < 0

    low, high = 0, 1
    while too_low(high):
        low, high = high, high * 2
    while high - low > 1:
        mid = (low + high) // 2
        if too_low(mid):
            low = mid
        else:
            high = mid
    return high


def candidate_dividends(r, e, step):
    """The grid, plus the point where this year's shielding deduction is fully used."""
    shield = e["share_basis"] * r["shielding_rate"]
    top = int(e["distributable_equity"])
    return sorted(set(range(0, top + 1, step)) | {0, top} | {round(shield)} - {x for x in [round(shield)] if x > top})


KNOWN_OPTIONS = {"saldo", "short_life_expense", "expense"}
REQUIRED_ECONOMY = ("profit_before_owner_costs", "opening_cash", "cash_buffer", "distributable_equity",
                    "share_basis", "owner_other_income", "owner_cash_need", "opening_unused_shielding")
AGES = (18, 69)         # above 69 the social-security rate is another one, which the corpus does not have
FIELDS = {
    "company": {"name", "income_year", "facts", "economy", "assets", "family_hires", "long_term_surplus", "note"},
    "economy": {*REQUIRED_ECONOMY, "owner_age", "employer_contribution_zone", "note"},
    "asset": {"id", "label", "cost", "group", "options", "note"},
    "hire": {"id", "label", "salary", "age", "other_earnings", "hours", "hourly_rate", "note"},
}
FACTS = {"owner_works_in_company", "holding_owns_more_than_nine_tenths_at_year_end", "investment_return", "holding_costs"}
FACTS_ABOUT = {"asset_commercially_needed", "family_member_performs_work", "family_member_paid_market_rate"}


def fields(thing, kind, where):
    """A JSON object with exactly the fields the model reads: one it does not know is refused by name."""
    if not isinstance(thing, dict):
        raise OutOfModel(f"{where} must be a JSON object, not {thing!r}.")
    unknown = sorted(set(thing) - FIELDS[kind])
    if unknown:
        raise OutOfModel(f"{where}: unknown field(s) {unknown}. The model would leave them out of the answer, so it "
                         f"refuses them. Known: {sorted(FIELDS[kind])}.")


def number(thing, key, where, least=None):
    x = thing.get(key)
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
        raise OutOfModel(f"{where}: {key} must be a number, not {x!r}." if key in thing else f"{where}: {key} is missing.")
    if least is not None and x < least:
        raise OutOfModel(f"{where}: {key} must be {least} or more, not {x}.")
    return x


def text(thing, key, where):
    x = thing.get(key)
    if not isinstance(x, str) or not x.strip():
        raise OutOfModel(f"{where}: {key} must be text." if key in thing else f"{where}: {key} is missing.")
    return x


def check_shape(company):
    """That every field is there and of the right kind, before anything is worked out from it."""
    fields(company, "company", "the company file")
    text(company, "name", "the company file")
    if not isinstance(company.get("facts"), dict):
        raise OutOfModel("the company file needs facts, a JSON object (it may be empty: every fact is then unknown).")
    odd = sorted(f for f in company["facts"] if f not in FACTS
                 and not (f.partition(":")[0] in FACTS_ABOUT and f.partition(":")[2].strip()))
    if odd:
        raise OutOfModel(f"facts: unknown {odd}. Known: {sorted(FACTS)}, and {sorted(FACTS_ABOUT)} followed by a "
                         "colon and an id.")
    if "economy" not in company:
        raise OutOfModel("the company file needs economy.")
    fields(company["economy"], "economy", "economy")
    for k, kind in (("assets", "asset"), ("family_hires", "hire")):
        if not isinstance(company.get(k), list):
            raise OutOfModel(f"the company file needs {k}, a list (it may be empty).")
        for i, x in enumerate(company[k], 1):
            fields(x, kind, f"{k}, number {i}")
            for key in ("id", "label"):
                text(x, key, f"{k}, number {i}")
            if "=" in x["id"]:
                raise OutOfModel(f"{k}, number {i}: an id cannot contain =, which separates it from the choice made.")


def check_scope(company, corpus):
    """Match a Norwegian corpus to the company income year."""
    if corpus.get("jurisdiction") != "NO":
        raise OutOfModel("the Norwegian model requires a rule corpus for jurisdiction NO.")
    year = corpus["income_year"]
    if company.get("income_year") != year:
        raise OutOfModel(f"the company file is for {company.get('income_year')}; the corpus covers {year} only.")


def check_inputs(company, corpus):
    """The input contract. Anything outside it is refused, never silently ignored."""
    check_shape(company)
    check_scope(company, corpus)
    year = corpus["income_year"]
    e = company["economy"]
    missing = [k for k in REQUIRED_ECONOMY if k not in e]
    if missing:
        raise OutOfModel("missing economy fields (state them, even as 0): " + ", ".join(missing))
    for k in REQUIRED_ECONOMY:
        number(e, k, "economy", 0 if k in ("cash_buffer", "owner_cash_need") else None)
    if not AGES[0] <= number(e, "owner_age", "economy") <= AGES[1]:
        raise OutOfModel(f"owner_age is {e['owner_age']}: the model covers owners from {AGES[0]} to {AGES[1]} at the end "
                         "of the income year. Social security has another rate above that.")
    if e.get("employer_contribution_zone") != "I":
        raise OutOfModel('employer_contribution_zone must be stated, and must be "I": the only rate in the corpus is '
                         "14.1 %. In the other zones it is between 0 and 14.1 %, and the answer would be wrong.")
    if e["owner_other_income"]:
        raise OutOfModel("owner_other_income must be 0: the owner's tax assumes salary and dividend from "
                         "this company are the only income.")
    if e["opening_unused_shielding"]:
        raise OutOfModel("opening_unused_shielding must be 0: the sketch does not carry shielding forward.")
    for k in ("distributable_equity", "share_basis"):
        if e[k] < 0:
            raise OutOfModel(f"{k} must be 0 or more, not {e[k]}: with nothing to distribute, state 0.")
    known = KNOWN_OPTIONS | {f"acquire_{year}", f"acquire_{year + 1}"}
    ids = [x["id"] for x in company["assets"] + company["family_hires"]]
    twice = sorted({i for i in ids if ids.count(i) > 1})
    if twice:
        raise OutOfModel(f"id(s) used more than once across assets and hires: {twice}; each choice is named by "
                         "its id, so a repeated one would count one item's costs for another.")
    for a in company["assets"]:
        where = f"asset {a['id']}"
        number(a, "cost", where)
        if not isinstance(a.get("options"), list) or not a["options"] or not all(isinstance(o, str) for o in a["options"]):
            raise OutOfModel(f"{where}: options must be a list with at least one of {sorted(known)}.")
        text(a, "group", where)
        bad = set(a["options"]) - known
        if bad:
            raise OutOfModel(f"asset {a['id']}: unknown option(s) {sorted(bad)}; known: {sorted(known)}")
        if a["cost"] < 0:
            raise OutOfModel(f"asset {a['id']}: the cost must be 0 or more, not {a['cost']}.")
        if a["group"] not in corpus["values"]["depreciation_rates"]["value"]:
            raise OutOfModel(f"asset {a['id']}: unknown depreciation group {a['group']!r}")
    for h in company["family_hires"]:
        where = f"hire {h['id']}"
        for k in ("salary", "hours", "hourly_rate"):
            number(h, k, where, 0)
        if number(h, "age", where) > AGES[1]:
            raise OutOfModel(f"{where}: over {AGES[1]} the social-security rate is lower, and it is not in the corpus.")
        if h["age"] < AGES[0]:
            raise OutOfModel(f"hire {h['id']}: only adults are modelled (rules for young workers and their "
                             "employer contribution are not in the corpus).")
        if h.get("other_earnings", None) != 0:
            raise OutOfModel(f"hire {h['id']}: other_earnings must be stated as 0; each hire is taxed as "
                             "having no other income.")
        # As written, not as a computer stores them: 7.2 × 275.40 is 1982.88 and not 1982.8799999999999.
        if Decimal(str(h["hours"])) * Decimal(str(h["hourly_rate"])) != Decimal(str(h["salary"])):
            raise OutOfModel(f"hire {h['id']}: salary must equal hours × hourly_rate, so the work is stated.")


def search(company, corpus, step=10000, wage_max=None, tolerance=500):
    """Best sampled path for every combination of discrete choices, per evidence branch.

    Salary and dividend are sampled (a 10 000 kr grid, the ends, and every kink the corpus
    defines); a point missing from the sample proves nothing about feasibility. Evidence
    is applied before score: within each combination the engine keeps the best salaried
    path *and* the best zero-salary path, because when the owner's work is not established
    the zero-salary path is the better-evidenced one, and pruning by score first would
    discard it. In the same way a path that ends the year with a loss, whose worth depends on
    later profits, never hides the best one without. Returns the rules, the paths (best first) and the refusals.
    """
    check_inputs(company, corpus)
    r = Rules(corpus)
    paths, refused = [], {}
    e = company["economy"]
    owner_status, owner_why = classify_fact(company, "owner_works_in_company", "owner's salary")
    if wage_max is None:
        wage_max = most_salary(company, r)
    wages = candidate_wages(r, step, wage_max)
    enough = salary_for_the_need(company, r)
    if 0 < enough <= wage_max:
        wages = sorted({*wages, enough})
    if owner_status == REJECTED:
        refused["salary>0"] = {"choice": "salary>0", "reasons": owner_why}
        wages = [0]
    dividends = candidate_dividends(r, e, step)
    for picked, status in combine(company, r):
        if status == REJECTED:
            for c in picked:
                if c.status == REJECTED:
                    refused.setdefault(c.key, {"choice": c.key, "reasons": c.reasons})
            continue
        branches = {"salary": [], "no salary": []}
        for wage in wages:
            for div in dividends:
                m = evaluate(company, r, picked, wage, div)
                if m["passes_modeled_constraints"] and m["meets_owner_need"]:
                    branches["salary" if wage > 0 else "no salary"].append(m)
        for branch, points in branches.items():
            rank = lambda m: (m["score"], -m["dividend"])
            sound = max((m for m in points if not m["loss_this_year"]), key=rank, default=None)
            losing = max((m for m in points if m["loss_this_year"]), key=rank, default=None)
            if sound and losing and losing["score"] <= sound["score"]:
                losing = None
            for top in filter(None, (sound, losing)):
                near = [m["dividend"] for m in points
                        if m["salary"] == top["salary"] and m["score"] >= top["score"] - tolerance]
                st, why = status, [x for c in picked for x in c.reasons]
                if branch == "salary":
                    st, why = min(status, owner_status, key=RANK.get), why + owner_why
                if top["loss_this_year"]:
                    st = min(st, CONDITIONAL, key=RANK.get)
                    why = why + [f"The company ends the year with a tax loss of {kr(top['loss_this_year'])} kr. The score counts "
                                 "the relief for it as fully used, which takes profits in later years."]
                top.update(choices=[c.key for c in picked], branch=branch, status=st, certainty=RANK[st],
                           reasons=why,
                           rules=sorted({"retention"} | ({"dividend"} if top["dividend"] else set())
                                        | ({"salary"} if branch == "salary" else set())
                                        | {x for c in picked for x in c.rules}),
                           dividend_range=[min(near), max(near)])
                paths.append(top)
    paths.sort(key=lambda m: (-m["score"], -m["certainty"]))
    return r, paths, list(refused.values())


def kr(x):
    return f"{x:,.0f}".replace(",", " ")


def kr_ore(x):
    """With the øre when there are any."""
    return kr(x) if round(x, 2) == round(x) else f"{x:,.2f}".replace(",", " ")


def why_no_path(company, corpus):
    """What stood in the way, when the search found nothing."""
    r, e = Rules(corpus), company["economy"]
    open_ = [picked for picked, status in combine(company, r) if status != REJECTED]
    if not open_:
        dead = [c for group in asset_choices(company, r) if all(c.status == REJECTED for c in group) for c in group]
        return " ".join(["None of the options given for an asset can be used."]
                        + list(dict.fromkeys(x for c in dead for x in c.reasons)))
    most = max(evaluate(company, r, picked, 0, 0)["cash_over_buffer"] for picked in open_)
    if most < 0:        # the same figure the search itself goes by
        return (f"The company cannot keep its cash_buffer of {kr_ore(e['cash_buffer'])} kr: with no salary and no dividend at "
                f"all it is left with {kr_ore(e['cash_buffer'] + most)} kr when this year's company tax is paid.")
    return (f"The owner needs {kr_ore(e['owner_cash_need'])} kr after tax, and no sampled salary and dividend gives that while "
            f"the company keeps its cash_buffer of {kr_ore(e['cash_buffer'])} kr and pays no more dividend than its "
            f"distributable_equity of {kr(e['distributable_equity'])} kr.")


def frontier(paths):
    """The paths nothing else beats on both value and certainty."""
    return pareto(paths, ["score", "certainty"])


def record(company, corpus, r, m):
    """The reproducible decision record (roadmap section 5) for one strategy."""
    year = corpus["income_year"]
    values_used = set()
    for rule in m["rules"]:
        values_used |= set(corpus["rules"][rule].get("uses", []))
    return {
        "strategy": strategy_id(m),
        "company": company["name"], "company_fingerprint": fingerprint(company),
        "corpus": f'{corpus["jurisdiction"]}-{corpus["income_year"]}', "corpus_fingerprint": fingerprint(corpus),
        "proposed": {"salary": m["salary"], "dividend": m["dividend"], "choices": m["choices"]},
        "evidence_class": m["status"],
        "why_this_class": m["reasons"] or ["Every fact it relies on is established, and every rule is in the corpus."],
        "rules": {k: corpus["rules"][k]["summary"] for k in m["rules"]},
        "anti_avoidance_to_check": {k: corpus["rules"][k]["anti_avoidance"] for k in m["rules"]
                                    if "anti_avoidance" in corpus["rules"][k]},
        "assumed_values": r.assumptions(values_used),
        "branch": m["branch"],
        "consequences": {k: m[k] for k in ("owner_cash", "owner_and_company", "family_net", "corporate_tax", "owner_tax",
                                           "employer_contribution", "tax_for_the_year", "loss_this_year", "retained_this_year",
                                           "latent_dividend_tax", "deductions_carried_forward",
                                           "optional_assets_bought", "company_cash_end", "company_cash_after_tax",
                                           "pension_earning_salary",
                                           "score")},
        "passes_modeled_constraints": "dividend within last year's distributable equity, and the cash buffer kept "
                                      "after this year's company tax is paid",
        "not_checked": ["the dividend's solvency and prudence tests, aksjeloven §§ 3-4, 8-1 and 8-2",
                        "mandatory occupational pension (OTP)", "VAT", "wealth tax on the shares"],
        "score_assumes": ["an illustrative nominal sum: owner's and family's after-tax cash, plus this year's "
                          f"retained operating surplus valued as if paid out later at {year} rates, plus every "
                          f"future deduction fully used at {year} rates; undiscounted",
                          "'retained' is operating surplus after tax and dividend, not accounting equity",
                          "year-end cash assumes the profit turns into cash, with no other flows; the year's company "
                          "tax is still owed then, and falls due on 15 February and 15 April of the year after",
                          "all employer contribution is counted as paid within the year, though the part for November "
                          "and December falls due on 15 January",
                          "no unused shielding from earlier years; this year's unused shielding, which carries "
                          "forward, is not priced",
                          "a family hire is an adult paid in the income year for documented hours at market "
                          "pay, with no other earnings; holiday pay (feriepenger) is not modelled, and the "
                          "value of the work to the business is held out of the score",
                          "a dividend is validly declared and paid in the income year; the year-end cash screen "
                          "does not attest to cash on the decision or payment date",
                          "administrative cost is not modelled: a dividend resolution may cost more than a "
                          "small shielding gain",
                          f"an asset acquired in {year + 1} is planned, not an existing carryforward; operations and the "
                          "asset's own economics are held fixed"],
        "classes_are_not_guarantees": "These classes describe the evidence available to the engine, not "
                                      "acceptance by the tax authority.",
    }


def strategy_id(m):
    return fingerprint({"s": m["salary"], "d": m["dividend"], "c": m["choices"]})[:8]
