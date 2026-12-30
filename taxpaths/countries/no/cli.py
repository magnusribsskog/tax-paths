"""Command-line presentation of the Norwegian scenarios."""

import argparse
import json
import shlex
import sys
from pathlib import Path

from . import engine, horizon

HERE = Path(__file__).resolve().parent
DEFAULT_COMPANY = HERE / "examples" / "fjellbakst.json"
DEFAULT_RULES = HERE / "rules" / "no-2026.json"


def kr(x):
    return f"{x:>11,.0f}".replace(",", " ")


def short(choices):
    keep = [c for c in choices if not c.endswith("=no")]
    return ", ".join(keep)


def drange(m):
    lo, hi = m["dividend_range"]
    return kr(lo).strip() if lo == hi else f"{kr(lo).strip()}–{kr(hi).strip()}"


def table(paths, n, front=()):
    ids = {engine.strategy_id(m) for m in front}
    print(f"   {'id':8}  {'class':12} {'salary':>10} {'dividend':>9} {'year tax':>10} {'score':>10}  choices")
    for m in paths[:n]:
        star = "*" if engine.strategy_id(m) in ids else " "
        print(f" {star} {engine.strategy_id(m)}  {m['status']:12} {kr(m['salary']).strip():>10} "
              f"{kr(m['dividend']).strip():>9} {kr(m['tax_for_the_year']).strip():>10} "
              f"{kr(m['score']).strip():>10}  {short(m['choices'])}")


def twin(paths, m, a, b, same_pay=False):
    """The path that differs from m only by choice a -> b (in the same salary branch)."""
    want = sorted(c.replace(a, b) for c in m["choices"])
    for x in paths:
        if sorted(x["choices"]) == want and x["branch"] == m["branch"]:
            if same_pay and (x["salary"], x["dividend"]) != (m["salary"], m["dividend"]):
                continue
            return x
    return None


def compare(title, x, y, rows, verdict):
    print(f"   {title}")
    for label, key in rows:
        print(f"     {label:<26}{kr(x[key])} vs {kr(y[key])}   ({x[key] - y[key]:+,.0f})".replace(",", " "))
    print(f"     evidence{'':<18}{x['status']:>11} vs {y['status']:>11}")
    for line in verdict:
        print(f"     {line}")


CASH = [("tax for the year", "tax_for_the_year"), ("company cash at year end", "company_cash_end"),
        ("  once its tax is paid", "company_cash_after_tax"),
        ("owner's cash", "owner_cash"), ("owner and company (scored)", "owner_and_company")]


def demo(company, corpus):
    r, paths, refused = engine.search(company, corpus)
    front = engine.frontier(paths)
    e = company["economy"]
    print(f"{company['name']}, income year {company['income_year']}. A fictional bakery: every number below")
    print("is this company's, under this sketch's model, not a general rule.")
    print(f"Profit before the owner's pay: {kr(e['profit_before_owner_costs']).strip()} kr. "
          f"The owner needs {kr(e['owner_cash_need']).strip()} kr to live on this year.\n")

    print(f"1. {len(paths)} paths: for each combination of the company's choices that passes the modelled")
    print("   checks, the best sampled salary-and-dividend, once with a salary and once without.")
    print("   * marks the paths nothing beats on both score and evidence.")
    print("   The best eight; `strategies` shows them all.\n")
    table(paths, 8, front)

    s = next(m for m in paths if m["status"] == engine.SUPPORTED)
    print(f"\n2. The best path whose facts are all established: {engine.strategy_id(s)}.")
    print(f"   Salary {kr(s['salary']).strip()} kr: exactly where the 4th bracket-tax step begins. For this owner,")
    print("   with no other income, salary below it costs less than the same krone as dividend after")
    print("   corporate tax, and more above it. That much any free salary-or-dividend calculator will")
    print("   tell you. What follows is what a calculator does not do: the choices together.")
    print(f"   (Its dividend, {kr(s['dividend']).strip()} kr, uses this year's shielding allowance: about 400 kr in")
    print("   this score, with unused future shielding unpriced. A resolution could cost more; M0 does not")
    print("   estimate that cost.)")

    print("\n3. What the score hides.")
    base = next((m for m in paths if f"oven=acquire_{company['income_year']}" in m["choices"]
                 and m["status"] == engine.SUPPORTED and m["branch"] == "salary"), None)
    y0, y1 = f"acquire_{company['income_year']}", f"acquire_{company['income_year'] + 1}"
    jan = base and twin(paths, base, f"oven={y0}", f"oven={y1}", same_pay=True)
    if base and jan:
        compare("Oven delivered in December rather than January:", base, jan, CASH, [
            "The tax for the year falls, but the oven costs far more cash than that. The company pays its tax in",
            "February and April of the year after, so at year end the whole price of the oven is gone.",
            "The scores tie only if every later deduction is used at this year's rates: that is the",
            "model's assumption. The annual difference is the solid part."])
    hire = base and twin(paths, base, "daughter=no", "daughter=yes", same_pay=True)
    if base and hire:
        compare("Paying the daughter for 300 hours, or not:", hire, base,
                CASH + [("daughter's own net pay", "family_net"), ("household score", "score")], [
            "The household score rises only because her pay, which is hers, is counted in it.",
            "For the owner and the company alone it is a cost, before valuing the work she does.",
            "So the hire has to be justified by the work, not by the tax. The path is conditional:",
            "the hours have not been worked yet."])

    a = paths[0]
    if a is not s:
        print(f"\n4. The highest score, {engine.strategy_id(a)}, rests on weaker evidence ({a['status']}):")
        for reason in dict.fromkeys(a["reasons"]):
            print(f"   - {reason}")
    if engine.classify_fact(company, "owner_works_in_company", "")[0] != engine.SUPPORTED:
        z = next((m for m in paths if m["branch"] == "no salary"), None)
        if z:
            print(f"\n   The owner's work is not established, so the zero-salary path {engine.strategy_id(z)} is kept:")
            print(f"   dividend {kr(z['dividend']).strip()} kr, owner's cash {kr(z['owner_cash']).strip()} kr, {z['status']}.")

    print("\n5. Refused, whatever they would have saved:")
    for x in refused:
        for reason in dict.fromkeys(x["reasons"]):
            print(f"   - {reason}")

    rec = engine.record(company, corpus, r, s)
    assumed = "; ".join(f"{a_['value']} = {a_['assumed']}" for a_ in r.assumptions(r.used))
    print(f"\nAssumed rather than read: {assumed}.")
    print("Not checked: " + "; ".join(rec["not_checked"]) + ".")
    print("The score is an illustrative nominal sum, and salary and dividend are sampled, not solved.")
    print(f"Every assumption, for any path:  python3 -B -m taxpaths record {engine.strategy_id(s)}")


def holding(company, corpus):
    engine.check_inputs(company, corpus)
    s, rows = horizon.table(company, corpus)
    print(f"{kr(s['amount']).strip()} kr of the bakery's surplus, already taxed, invested in listed shares and")
    print("paid out to the owner in full at the end. What the owner ends up with, after the modelled taxes:\n")
    print(f"   {'return':>6} {'years':>5}  {'owner invests':>13} {'bakery invests':>14} {'holding':>10}"
          f"  {'holding vs owner':>16} {'holding vs bakery':>17} {'pays below, per year':>20}")
    for x in rows:
        be = kr(x['break_even_annual_cost']) if x['break_even_annual_cost'] > 0 else "     never"
        print(f"   {x['return']:>6.0%} {x['years']:>5}  {kr(x['personal']):>13} {kr(x['inside']):>14} "
              f"{kr(x['holding']):>10}  {x['holding_vs_personal']:>+16,.0f} {x['holding_vs_inside']:>+17,.0f} "
              f"{be:>20}".replace(",", " "))
    print(f"\n   The holding pays {kr(s['holding_setup_cost']).strip()} kr to set up and "
          f"{kr(s['holding_annual_cost']).strip()} kr at each year end, from its portfolio: the owner's")
    print("   estimate, fictional. 'Pays below' is the yearly cost, paid the same way, under which the holding")
    print("   beats the owner investing. Every row is conditional: returns and costs are projections.\n")
    print("   The firm result: for the same qualifying shares and a full final dividend at the same rates,")
    print("   the bakery investing and a holding investing get the same tax result. Before costs, with a fully")
    print("   exempt dividend up to the holding, they tie at every return. A holding differs only by its own")
    print("   costs and any tax on that dividend.")
    print("   Against the owner investing, the holding's edge is the tax on the owner's own gains, and it")
    print("   has to outrun the holding's yearly costs, which also stop earning once paid.\n")
    print("   " + horizon.EQUIVALENT.replace(". ", ".\n   ", 1) + "\n")
    print("   The comparison assumes:")
    for x in horizon.ASSUMES:
        print(f"   - {x}")
    print("   Not priced here:")
    for x in horizon.NOT_PRICED:
        print(f"   - {x}")


def how_many(text):
    n = int(text)
    if n < 0:
        raise argparse.ArgumentTypeError("must be 0 or more")
    return n


def configure_parser(p):
    p.description = __doc__
    p.add_argument("--company", default=DEFAULT_COMPANY)
    p.add_argument("--rules", default=DEFAULT_RULES)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("demo", help="a narrated run on the fictional bakery")
    s = sub.add_parser("strategies", help="the paths that pass the checks, best first; * marks the frontier")
    s.add_argument("-n", type=how_many, default=15, help="how many paths to show (default: %(default)s)")
    rec = sub.add_parser("record", help="the decision record for one strategy, as JSON")
    rec.add_argument("id")
    sub.add_parser("rejected", help="combinations refused, and why")
    sub.add_parser("holding", help="over years: holding company, the bakery investing, or the owner investing")


def load(path):
    try:
        data = engine.load_json(path)
    except OSError as err:
        sys.exit(f"{path}: {err.strerror or err}")
    except ValueError as err:
        sys.exit(f"{path}: not valid JSON ({err})")
    if not isinstance(data, dict):
        sys.exit(f"{path}: must be a JSON object, in braces.")
    return data


def run(a):
    company, corpus = load(a.company), load(a.rules)
    if a.cmd == "demo":
        # The narration is written for the bundled bakery. Run on any other file it would tell
        # that bakery's story about someone else's numbers, so it refuses other inputs.
        if Path(a.company).resolve() != DEFAULT_COMPANY or Path(a.rules).resolve() != DEFAULT_RULES:
            sys.exit("demo narrates the bundled fictional bakery and rules only; "
                     "use strategies, record or rejected for other files.")
        return demo(company, corpus)
    if a.cmd == "holding":
        # Narrated for the bundled bakery, like demo: its text describes that scenario.
        if Path(a.company).resolve() != DEFAULT_COMPANY or Path(a.rules).resolve() != DEFAULT_RULES:
            sys.exit("holding narrates the bundled fictional bakery and rules only.")
        return holding(company, corpus)
    r, paths, rejected = engine.search(company, corpus)
    if not paths and a.cmd != "rejected":
        sys.exit("No path: " + engine.why_no_path(company, corpus))
    if a.cmd == "strategies":
        table(paths, a.n, engine.frontier(paths))
        if len(paths) > a.n:
            print(f"\n   Showing {a.n} of {len(paths)} paths; -n {len(paths)} shows them all.")
        assumed = ", ".join(x["value"] for x in r.assumptions(r.used))
        print(f"\n   Paths pass the modelled constraints only; the dividend's company-law tests are not checked.")
        print(f"   Assumed values: {assumed}. Score: illustrative, nominal, undiscounted.")
        files = "".join(f" {flag} {shlex.quote(str(given))}" for flag, given, default in
                        (("--company", a.company, DEFAULT_COMPANY), ("--rules", a.rules, DEFAULT_RULES))
                        if Path(given).resolve() != default)
        print(f"   Full assumptions: python3 -B -m taxpaths{files} record <id>")
    elif a.cmd == "record":
        hit = [m for m in paths if engine.strategy_id(m) == a.id]
        if not hit:
            sys.exit(f"no path {a.id}")
        print(json.dumps(engine.record(company, corpus, r, hit[0]), indent=2, ensure_ascii=False))
    elif a.cmd == "rejected":
        print(json.dumps(rejected, indent=2, ensure_ascii=False))
