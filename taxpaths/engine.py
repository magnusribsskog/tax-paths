"""The M0 engine: formal consequences of lawful decisions, searched and compared.

The model proposes nothing here: every decision comes from the company file,
and every number from the rule corpus. The engine's job is the part an adviser
is paid for: walking the combinations and saying what follows, and how sure.
"""

import hashlib
import itertools
import json
from dataclasses import dataclass, field
from pathlib import Path

# Evidence classes, from the roadmap (section 5). Lower rank is weaker evidence.
SUPPORTED, CONDITIONAL, INTERPRETIVE, REJECTED = "supported", "conditional", "interpretive", "rejected"
RANK = {SUPPORTED: 3, CONDITIONAL: 2, INTERPRETIVE: 1, REJECTED: 0}


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def fingerprint(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


class Rules:
    """The corpus. Values are read only through here, so every use is traceable."""

    def __init__(self, corpus):
        self.corpus = corpus
        self.used = set()

    def __getitem__(self, name):
        self.used.add(name)
        return self.corpus["values"][name]["value"]

    def assumptions(self, names):
        out = []
        for n in sorted(names):
            v = self.corpus["values"][n]
            if v["status"] != "published":
                out.append({"value": n, "assumed": v["value"], "source": v["source"]})
        return out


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
    """A family member with no other income: the same arithmetic, salary only."""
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


def classify_fact(company, fact, label):
    state = company["facts"].get(fact, "unknown")
    if state == "established":
        return SUPPORTED, []
    if state == "false":
        return REJECTED, [f"{label}: the company file says this is not so ({fact}). The engine will not assume it."]
    return CONDITIONAL, [f"{label}: depends on a fact that is {state}, not established ({fact})."]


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
                if opt == "expense" and a["cost"] > r["direct_expense_limit"]:
                    status, reasons = REJECTED, reasons + [f"{a['label']} costs more than the direct-expense limit."]
                if opt == "short_life_expense" and status != REJECTED:
                    status = min(status, INTERPRETIVE, key=RANK.get)
                    reasons.append(f"{a['label']}: deducting it at once rests on its remaining life being under "
                                   "three years. That is a judgement (Skatte-ABC D-3-2); keep the evidence for it.")
            opts.append(Choice(f"{a['id']}={opt}", f"{a['label']}: {opt.replace('_', ' ')}", status, reasons, rules))
        if need != SUPPORTED:
            # Buying a needed asset is the business's call, not the engine's; an asset the
            # business has not shown it needs is simply left unbought.
            opts.append(Choice(f"{a['id']}=no", f"{a['label']}: not bought", SUPPORTED))
        out.append(opts)
    return out


def hire_choices(company):
    out = []
    for h in company["family_hires"]:
        status, why = classify_fact(company, f"family_member_performs_work:{h['id']}", h["label"])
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
        if opt == "buy_2027":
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

def evaluate(company, r, picked, wage, dividend):
    e = company["economy"]
    hires = {h["id"]: h for h in company["family_hires"]}
    family_wages = sum(hires[c.key.split("=")[0]]["salary"] for c in picked
                       if c.key.split("=")[0] in hires and c.key.endswith("=yes"))
    deduction, asset_cash, carried = asset_effects(company, r, picked)

    aga = r["employer_contribution_rate"]
    payroll = (wage + family_wages) * (1 + aga)
    taxable_profit = e["profit_before_owner_costs"] - payroll - deduction
    corp_tax = max(0.0, taxable_profit) * r["corporate_rate"]
    loss_carried = max(0.0, -taxable_profit)
    after_tax_profit = e["profit_before_owner_costs"] - payroll - corp_tax   # asset spend is not a cost of profit

    t = owner_tax(r, wage, dividend, e["share_basis"])
    owner_cash = wage + dividend - sum(t.values())
    family_net = family_wages - family_tax(r, family_wages) if family_wages else 0.0
    company_cash = e["opening_cash"] + after_tax_profit - asset_cash - dividend
    retained = after_tax_profit - dividend    # this year's addition to equity

    # Deferral, not saving: retained profit still owes dividend tax when it leaves the
    # company, and carried depreciation is tax relief that has not happened yet.
    latent_rate = r["dividend_uplift"] * r["ordinary_income_rate"]
    # A change, so it may be negative: a dividend from last year's equity also removes
    # the dividend tax that equity was carrying.
    latent_tax = retained * latent_rate
    future_relief = (carried + loss_carried) * r["corporate_rate"] * (1 - latent_rate)
    all_in = owner_cash + family_net + retained - latent_tax + future_relief

    total_tax_now = corp_tax + sum(t.values()) + payroll - wage - family_wages + (family_wages - family_net if family_wages else 0)
    return {
        "salary": wage, "dividend": dividend, "family_wages": family_wages,
        "owner_cash": round(owner_cash), "family_net": round(family_net),
        "corporate_tax": round(corp_tax), "owner_tax": {k: round(v) for k, v in t.items()},
        "employer_contribution": round((wage + family_wages) * aga),
        "tax_paid_this_year": round(total_tax_now),
        "retained_this_year": round(retained), "latent_dividend_tax": round(latent_tax),
        "deductions_carried_forward": round(carried + loss_carried),
        "company_cash_end": round(company_cash),
        "pension_earning_salary": round(min(wage, 7.1 * r["basic_amount_G"])),
        "all_in_value": round(all_in),
        "feasible": dividend <= e["distributable_equity"] and company_cash >= e["cash_buffer"],
        "meets_owner_need": owner_cash >= e["owner_cash_need"],
    }


def combine(company, r):
    """Every combination of discrete choices, with its weakest evidence and the reasons."""
    groups = asset_choices(company, r) + hire_choices(company)
    for picked in itertools.product(*groups):
        status = min((c.status for c in picked), key=RANK.get)
        yield list(picked), status


def pareto(points, keys):
    """Points not dominated on every key (all maximised)."""
    front = []
    for p in sorted(points, key=lambda p: tuple(-p[k] for k in keys)):
        if not any(all(q[k] >= p[k] for k in keys) and any(q[k] > p[k] for k in keys) for q in front):
            front.append(p)
    return front


def candidate_wages(r, step, wage_max):
    """The grid, plus every kink of the tax function the corpus defines.

    Personal tax is piecewise linear in salary, so the best salary lies on a kink or at
    an end. The kinks come from the rules (bracket thresholds, the social-security floor,
    where the minimum deduction reaches its cap), never from advice about where to stop.
    """
    kinks = {start for start, _ in r["bracket_tax"]}
    kinks.add(r["social_security_floor"])
    kinks.add(r["social_security_floor"] * r["social_security_phasein"]
              / (r["social_security_phasein"] - r["social_security_rate"]))  # phase-in meets the flat rate
    kinks.add(r["minimum_deduction_max"] / r["minimum_deduction_rate"])
    wages = set(range(0, wage_max + 1, step)) | {round(k) for k in kinks if 0 < k <= wage_max}
    return sorted(wages)


def search(company, corpus, step=10000, wage_max=1600000, tolerance=500):
    """Best path for every lawful combination of discrete choices.

    Within a combination, salary and dividend are searched on a grid. Paths that leave
    the owner short of cash are dropped. Paying a dividend now or leaving the profit in
    the company is worth the same at unchanged rates, so the engine does not pick one:
    it reports the range of dividends within `tolerance` kr of the best value.
    Returns the rules, one best path per combination (best first), and the refusals.
    """
    r = Rules(corpus)
    paths, refused = [], {}
    e = company["economy"]
    for picked, status in combine(company, r):
        if status == REJECTED:
            for c in picked:
                if c.status == REJECTED:
                    refused.setdefault(c.key, {"choice": c.key, "reasons": c.reasons})
            continue
        points = []
        for wage in candidate_wages(r, step, wage_max):
            for div in range(0, int(e["distributable_equity"]) + 1, step):
                m = evaluate(company, r, picked, wage, div)
                if m["feasible"] and m["meets_owner_need"]:
                    points.append(m)
        if not points:
            continue
        top = max(points, key=lambda m: (m["all_in_value"], -m["dividend"]))
        near = [m["dividend"] for m in points
                if m["salary"] == top["salary"] and m["all_in_value"] >= top["all_in_value"] - tolerance]
        top.update(choices=[c.key for c in picked], status=status, certainty=RANK[status],
                   reasons=[x for c in picked for x in c.reasons],
                   rules=sorted({"salary", "dividend", "retention"} | {x for c in picked for x in c.rules}),
                   dividend_range=[min(near), max(near)])
        paths.append(top)
    paths.sort(key=lambda m: (-m["all_in_value"], -m["certainty"]))
    return r, paths, list(refused.values())


def frontier(paths):
    """The paths nothing else beats on both value and certainty."""
    return pareto(paths, ["all_in_value", "certainty"])


def record(company, corpus, r, m):
    """The reproducible decision record (roadmap section 5) for one strategy."""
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
        "consequences": {k: m[k] for k in ("owner_cash", "family_net", "corporate_tax", "owner_tax",
                                           "employer_contribution", "tax_paid_this_year", "retained_this_year",
                                           "latent_dividend_tax", "deductions_carried_forward",
                                           "company_cash_end", "pension_earning_salary", "all_in_value")},
        "not_modelled": ["equity and solvency rules beyond a cash buffer", "mandatory occupational pension (OTP)",
                         "later years' rates, and the time value of deferral: deferred items are valued at 2026 rates, undiscounted",
                         "VAT", "wealth tax on the shares", "the value of pension rights and sick pay that salary earns"],
        "classes_are_not_guarantees": "These classes describe the evidence available to the engine, not "
                                      "acceptance by the tax authority.",
    }


def strategy_id(m):
    return fingerprint({"s": m["salary"], "d": m["dividend"], "c": m["choices"]})[:8]
