"""tax-paths: python3 -B -m taxpaths [--company FILE] [--rules FILE] COMMAND"""

import argparse
import json
import sys
from pathlib import Path

from . import engine

HERE = Path(__file__).resolve().parent.parent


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
    print(f"   {'id':8}  {'class':12} {'salary':>10} {'dividend':>9} {'tax now':>10} {'score':>10}  choices")
    for m in paths[:n]:
        star = "*" if engine.strategy_id(m) in ids else " "
        print(f" {star} {engine.strategy_id(m)}  {m['status']:12} {kr(m['salary'])[1:]} {kr(m['dividend'])[2:]:>9} "
              f"{kr(m['tax_paid_this_year'])[1:]} {kr(m['score'])[1:]}  {short(m['choices'])}")


def twin(paths, m, a, b):
    """The path that differs from m only by choice a -> b."""
    want = sorted(c.replace(a, b) for c in m["choices"])
    return next((x for x in paths if sorted(x["choices"]) == want), None)


def compare(title, x, y, verdict):
    print(f"   {title}")
    print(f"     tax paid this year  {kr(x['tax_paid_this_year'])} vs {kr(y['tax_paid_this_year'])}")
    print(f"     score               {kr(x['score'])} vs {kr(y['score'])}")
    print(f"     evidence            {x['status']:>11} vs {y['status']:>11}")
    print(f"     {verdict}")


def demo(company, corpus):
    r, paths, refused = engine.search(company, corpus)
    front = engine.frontier(paths)
    e = company["economy"]
    print(f"{company['name']}, income year {company['income_year']}.")
    print(f"Profit before the owner's pay: {kr(e['profit_before_owner_costs']).strip()} kr. "
          f"The owner needs {kr(e['owner_cash_need']).strip()} kr to live on this year.\n")

    print(f"1. {len(paths)} combinations of the company's choices that pass the modelled checks (assets,")
    print("   their timing and treatment, family hires), each searched for its best salary and dividend:")
    print("   a 10 000 kr grid plus every point where the corpus's tax function bends. The score is an")
    print("   illustrative nominal sum (see the end). * marks the paths nothing beats on score and certainty.\n")
    table(paths, 8, front)

    s = next(m for m in paths if m["status"] == engine.SUPPORTED)
    print(f"\n2. The best fully supported path is {engine.strategy_id(s)}: salary {kr(s['salary']).strip()} kr.")
    print("   That is exactly the 4th bracket-tax threshold. For this modelled owner, with no other")
    print("   income, a krone of salary above it costs more than the same krone taken as dividend after")
    print("   corporate tax; below it, less. Nobody told the engine where to stop: it found the break")
    print("   among the points where the hand-transcribed 2026 table bends.")
    lo, hi = s["dividend_range"]
    print(f"   Its dividend, {kr(s['dividend']).strip()} kr, is the amount that uses this year's shielding deduction")
    print(f"   in full. Sampled dividends from {kr(lo).strip()} to {kr(hi).strip()} kr score within 500 kr of it, subject")
    print("   to the dividend checks the sketch does not make. Profit left in the company still owes")
    print("   dividend tax when it leaves, so paying out now or later changes this year's tax far more")
    print("   than the nominal total. The engine leaves that choice to the owner.")

    print("\n3. Saving, or deferral?")
    base = next((m for m in paths if "oven=acquire_2026" in m["choices"] and m["status"] == engine.SUPPORTED), None)
    other = base and twin(paths, base, "oven=acquire_2026", "oven=acquire_2027")
    if base and other:
        compare("Taking delivery of the oven in December rather than January:", base, other,
                "Less tax this year; the same nominal score only if every later deduction is used at\n     2026 rates. The difference this year is solid; the full-life tie is the model's assumption.")
    m2 = base
    m1 = m2 and twin(paths, m2, "mixer=saldo", "mixer=short_life_expense")
    if m1 and m2:
        compare("Deducting the used mixer at once rather than depreciating it:", m1, m2,
                "Again deferral, and on a judgement about the mixer's remaining life: interpretive.")

    a = paths[0]
    if a is not s:
        print(f"\n4. The highest score, {engine.strategy_id(a)}, rests on weaker evidence ({a['status']}):")
        for reason in a["reasons"]:
            print(f"   - {reason}")
        print(f"   It scores {kr(a['score'] - s['score']).strip()} kr more than {engine.strategy_id(s)}, if that holds, and only because")
        print("   the son's pay, which is his, is counted in a joint household score.")

    print("\n5. Refused, whatever they would have saved:")
    for x in refused:
        for reason in x["reasons"]:
            print(f"   - {reason}")

    print(f"\nEvery path has a decision record:  python3 -B -m taxpaths record {engine.strategy_id(s)}")
    rec = engine.record(company, corpus, r, s)
    print("\nBeside every result:")
    print("   Values assumed rather than read:")
    for a_ in r.assumptions(r.used):
        print(f"   - {a_['value']} = {a_['assumed']}: {a_['source']}")
    print("   Not checked: " + "; ".join(rec["not_checked"]) + ".")
    print("   The score assumes:")
    for x in rec["score_assumes"]:
        print(f"   - {x}")


def main(argv=None):
    p = argparse.ArgumentParser(prog="taxpaths", description=__doc__)
    p.add_argument("--company", default=HERE / "examples" / "fjellbakst.json")
    p.add_argument("--rules", default=HERE / "rules" / "no-2026.json")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("demo", help="a narrated run on the fictional bakery")
    s = sub.add_parser("strategies", help="the frontier, as a table")
    s.add_argument("-n", type=int, default=15)
    rec = sub.add_parser("record", help="the decision record for one strategy, as JSON")
    rec.add_argument("id")
    sub.add_parser("rejected", help="combinations refused, and why")
    a = p.parse_args(argv)

    company, corpus = engine.load_json(a.company), engine.load_json(a.rules)
    if a.cmd == "demo":
        try:
            return demo(company, corpus)
        except engine.OutOfModel as err:
            sys.exit(f"out of model: {err}")
    try:
        r, paths, rejected = engine.search(company, corpus)
    except engine.OutOfModel as err:
        sys.exit(f"out of model: {err}")
    if a.cmd == "strategies":
        table(paths, a.n, engine.frontier(paths))
        assumed = ", ".join(x["value"] for x in r.assumptions(r.used))
        print(f"\n   Paths pass the modelled constraints only; the dividend's company-law tests are not checked.")
        print(f"   Assumed values: {assumed}. Score: illustrative, nominal, undiscounted.")
        print("   Full assumptions: python3 -B -m taxpaths record <id>")
    elif a.cmd == "record":
        hit = [m for m in paths if engine.strategy_id(m) == a.id]
        if not hit:
            sys.exit(f"no path {a.id}")
        print(json.dumps(engine.record(company, corpus, r, hit[0]), indent=2, ensure_ascii=False))
    elif a.cmd == "rejected":
        print(json.dumps(rejected, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
