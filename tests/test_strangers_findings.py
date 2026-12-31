"""What a stranger met who followed the README and tried a company of their own, 30 December 2026."""
import copy
import json
import random
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from taxpaths.countries.no import engine

ROOT = Path(__file__).resolve().parents[1]
COUNTRY = ROOT / "taxpaths" / "countries" / "no"
CORPUS = engine.load_json(COUNTRY / "rules" / "no-2026.json")
COMPANY = engine.load_json(COUNTRY / "examples" / "fjellbakst.json")


def company(**economy):
    """The bakery with nothing to buy and no one to hire, and these figures."""
    c = copy.deepcopy(COMPANY)
    c["assets"], c["family_hires"] = [], []
    c["economy"].update(economy)
    return c


def cli(c, *args):
    """Run the program on this company (a dict, or the raw text of a file)."""
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "mine.json"
        f.write_text(c if isinstance(c, str) else json.dumps(c), encoding="utf-8")
        return subprocess.run([sys.executable, "-B", "-m", "taxpaths", "--company", str(f), *(args or ("strategies",))],
                              cwd=ROOT, capture_output=True, text=True)


class CompanyTaxIsPaidTheYearAfter(unittest.TestCase):
    """Skattebetalingsloven § 10-20: an AS pays in two parts, 15 February and 15 April of the year after."""

    def setUp(self):
        self.r = engine.Rules(CORPUS)

    def test_two_cash_figures_and_the_tax_between_them(self):
        m = engine.evaluate(company(), self.r, [], 600000, 0)
        # 1 650 000 - 600 000 * 1.141 = 965 400 in profit; 22 % of it is 212 388
        self.assertEqual(m["corporate_tax"], 212388)
        self.assertEqual(m["company_cash_end"], 1100000 + 965400)
        self.assertEqual(m["company_cash_after_tax"], 1100000 + 965400 - 212388)

    def test_the_december_oven_costs_its_whole_price_in_cash_at_year_end(self):
        pick = lambda oven: [engine.Choice(k, k, engine.SUPPORTED) for k in
                             (f"oven={oven}", "mixer=saldo", "laptop=expense", "boat=no", "daughter=no", "spouse=no")]
        dec = engine.evaluate(COMPANY, self.r, pick("acquire_2026"), 980100, 1080)
        jan = engine.evaluate(COMPANY, self.r, pick("acquire_2027"), 980100, 1080)
        self.assertEqual(jan["company_cash_end"] - dec["company_cash_end"], 240000)
        self.assertEqual(jan["company_cash_after_tax"] - dec["company_cash_after_tax"], 229440)

    def test_the_buffer_is_kept_after_the_tax_is_paid(self):
        _, paths, _ = engine.search(company(cash_buffer=1250000), CORPUS)
        self.assertTrue(paths)
        self.assertTrue(all(m["company_cash_after_tax"] >= 1250000 for m in paths))


class WhoAndWhere(unittest.TestCase):
    def test_a_hire_over_69_is_refused(self):
        for age, ok in ((69, True), (70, False), (75, False)):
            c = copy.deepcopy(COMPANY)
            c["family_hires"][0]["age"] = age
            with self.subTest(age):
                if ok:
                    engine.check_inputs(c, CORPUS)
                else:
                    with self.assertRaisesRegex(engine.OutOfModel, "daughter.*69"):
                        engine.check_inputs(c, CORPUS)

    def test_the_owner_says_an_age_and_it_is_checked(self):
        c = company()
        del c["economy"]["owner_age"]
        with self.assertRaisesRegex(engine.OutOfModel, "owner_age"):
            engine.check_inputs(c, CORPUS)
        for age in (17, 70):
            with self.assertRaisesRegex(engine.OutOfModel, "owner_age"):
                engine.check_inputs(company(owner_age=age), CORPUS)

    def test_only_zone_one_and_it_has_to_be_said(self):
        c = company()
        del c["economy"]["employer_contribution_zone"]
        with self.assertRaisesRegex(engine.OutOfModel, "employer_contribution_zone"):
            engine.check_inputs(c, CORPUS)
        for zone in ("V", "Ia", 1):
            with self.assertRaisesRegex(engine.OutOfModel, "14.1"):
                engine.check_inputs(company(employer_contribution_zone=zone), CORPUS)

    def test_a_field_the_model_does_not_know_is_refused_by_name(self):
        def top(c): c["region"] = "Tromso"
        def economy(c): c["economy"]["vat"] = 1
        def asset(c): c["assets"][0]["used"] = True
        def hire(c): c["family_hires"][0]["pension"] = 1
        def fact(c): c["facts"]["owner_worsk_in_company"] = "established"
        for change, name in ((top, "region"), (economy, "vat"), (asset, "used"), (hire, "pension"),
                             (fact, "owner_worsk_in_company")):
            c = copy.deepcopy(COMPANY)
            change(c)
            with self.subTest(name), self.assertRaisesRegex(engine.OutOfModel, name):
                engine.check_inputs(c, CORPUS)


class AnAnswerOrAReason(unittest.TestCase):
    def test_a_salary_above_1_6_million_is_found_when_the_owner_needs_it(self):
        _, paths, _ = engine.search(company(profit_before_owner_costs=5000000, opening_cash=5000000,
                                            distributable_equity=0, owner_cash_need=1200000), CORPUS)
        self.assertTrue(paths)
        self.assertGreater(paths[0]["salary"], 1600000)
        self.assertGreaterEqual(paths[0]["owner_cash"], 1200000)

    def test_a_large_company_does_not_take_forever(self):
        r = engine.Rules(CORPUS)
        big = company(profit_before_owner_costs=500_000_000)
        self.assertLess(len(engine.candidate_wages(r, 10000, engine.most_salary(big, r))), 400)

    def test_no_path_says_why(self):
        cases = (({"profit_before_owner_costs": -500000, "opening_cash": 100000}, "cash_buffer"),
                 ({"distributable_equity": 0, "profit_before_owner_costs": 300000, "opening_cash": 300000}, "520 000"))
        for economy, word in cases:
            with self.subTest(economy):
                out = cli(company(**economy))
                self.assertNotEqual(out.returncode, 0)
                self.assertIn("No path", out.stderr)
                self.assertIn(word, out.stderr)

    def test_a_needed_asset_with_no_allowed_option_says_why(self):
        c = copy.deepcopy(COMPANY)
        next(a for a in c["assets"] if a["id"] == "laptop")["cost"] = 45000      # only "expense" is offered
        out = cli(c)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("direct-expense limit", out.stderr)

    def test_a_salary_that_makes_a_loss_is_not_supported(self):
        c = company(profit_before_owner_costs=0, opening_cash=1100000)
        _, paths, _ = engine.search(c, CORPUS)
        losing = [m for m in paths if m["loss_this_year"] > 0]
        self.assertTrue(losing)
        for m in losing:
            self.assertEqual(m["status"], engine.CONDITIONAL)
            self.assertIn("loss", " ".join(m["reasons"]))

    def test_a_path_without_a_loss_is_kept_beside_a_better_paid_one_with(self):
        c = company(profit_before_owner_costs=600000, opening_cash=3000000, owner_cash_need=300000)
        _, paths, _ = engine.search(c, CORPUS)
        salaried = [m for m in paths if m["branch"] == "salary"]
        self.assertTrue(any(m["loss_this_year"] == 0 and m["status"] == engine.SUPPORTED for m in salaried))


class BadInputIsASentence(unittest.TestCase):
    def test_no_traceback(self):
        def put(path, value):
            def change(c):
                *way, last = path
                for k in way:
                    c = c[k]
                if value is KeyError:
                    del c[last]
                else:
                    c[last] = value
            return change
        cases = {
            "profit as text": put(("economy", "profit_before_owner_costs"), "a lot"),
            "profit null": put(("economy", "profit_before_owner_costs"), None),
            "profit NaN": put(("economy", "profit_before_owner_costs"), float("nan")),
            "profit true": put(("economy", "profit_before_owner_costs"), True),
            "no facts": put(("facts",), KeyError),
            "facts a list": put(("facts",), []),
            "no economy": put(("economy",), KeyError),
            "no assets": put(("assets",), KeyError),
            "no family_hires": put(("family_hires",), KeyError),
            "asset a string": put(("assets", 0), "oven"),
            "asset without cost": put(("assets", 0, "cost"), KeyError),
            "asset without label": put(("assets", 0, "label"), KeyError),
            "asset with no options": put(("assets", 0, "options"), []),
            "options a word": put(("assets", 0, "options"), "saldo"),
            "group a list": put(("assets", 0, "group"), ["d"]),
            "id with =": put(("assets", 0, "id"), "oven=1"),
            "id a number": put(("assets", 0, "id"), 7),
            "negative buffer": put(("economy", "cash_buffer"), -1),
            "negative hire": lambda c: c["family_hires"][0].update(salary=-60000, hours=-300),
            "age as text": put(("family_hires", 0, "age"), "22"),
            "no name": put(("name",), KeyError),
        }
        for what, change in cases.items():
            c = copy.deepcopy(COMPANY)
            change(c)
            with self.subTest(what), self.assertRaises(engine.OutOfModel):
                engine.check_inputs(c, CORPUS)

    def test_a_file_that_cannot_be_read_is_a_sentence(self):
        for text in ("{ not json", "[]", "\x00"):
            with self.subTest(text):
                out = cli(text)
                self.assertNotEqual(out.returncode, 0)
                self.assertNotIn("Traceback", out.stderr)
                self.assertIn("mine.json", out.stderr)
        out = subprocess.run([sys.executable, "-B", "-m", "taxpaths", "--company", "nowhere.json", "strategies"],
                             cwd=ROOT, capture_output=True, text=True)
        self.assertNotEqual(out.returncode, 0)
        self.assertNotIn("Traceback", out.stderr)
        self.assertIn("nowhere.json", out.stderr)


class ToTheOre(unittest.TestCase):
    """Sophie's three, 31 December 2026: a path, a reason and a wage lost to how a computer stores decimals."""

    def test_a_path_that_only_just_works_is_found(self):
        c = company(profit_before_owner_costs=0, opening_cash=16384.76, cash_buffer=0, owner_cash_need=14360,
                    distributable_equity=0)
        _, paths, _ = engine.search(c, CORPUS)
        self.assertEqual([m["salary"] for m in paths], [14360])
        self.assertEqual(paths[0]["company_cash_after_tax"], 0)

    def test_one_krone_less_in_the_bank_and_there_is_none(self):
        c = company(profit_before_owner_costs=0, opening_cash=16383.76, cash_buffer=0, owner_cash_need=14360,
                    distributable_equity=0)
        self.assertEqual(engine.search(c, CORPUS)[1], [])

    def test_the_highest_salary_a_large_company_can_pay_is_still_tried(self):
        r = engine.Rules(CORPUS)
        c = company(profit_before_owner_costs=5000000, opening_cash=0, cash_buffer=0)
        # whether the last whole krone fits or not, both sides of the limit are in the sample
        top = engine.most_salary(c, r)
        exact = 5000000 / 1.141
        wages = engine.candidate_wages(r, 10000, top)
        self.assertIn(int(exact), wages)
        self.assertGreaterEqual(top, exact)

    def test_a_buffer_missed_by_ore_is_what_gets_the_blame(self):
        c = company(profit_before_owner_costs=10001, opening_cash=0, cash_buffer=7801, owner_cash_need=0,
                    distributable_equity=0)
        self.assertEqual(engine.search(c, CORPUS)[1], [])
        why = engine.why_no_path(c, CORPUS)
        self.assertIn("cannot keep its cash_buffer", why)
        self.assertIn("7 800.78", why)
        self.assertNotIn("owner needs", why)

    def test_half_an_ore_short_is_short_whatever_the_buffer(self):
        # payroll for a salary of 10 005 is exactly 11 415.705
        for opening, fits in ((11415.70, False), (11415.71, True)):
            for buffer in (0, 100000, 1234567.89):
                c = company(profit_before_owner_costs=0, opening_cash=round(opening + buffer, 2), cash_buffer=buffer,
                            owner_cash_need=10005, distributable_equity=0)
                with self.subTest(opening=opening, buffer=buffer):
                    self.assertEqual([m["salary"] for m in engine.search(c, CORPUS)[1]], [10005] if fits else [])

    def test_the_owners_need_met_to_the_ore_is_met(self):
        # tax on 226 160 is 1.02 + 17 188.16 + 3 502.40, which leaves exactly 205 468.42
        c = company(profit_before_owner_costs=0, opening_cash=258048.56, cash_buffer=0, owner_cash_need=205468.42,
                    distributable_equity=0)
        self.assertEqual([m["salary"] for m in engine.search(c, CORPUS)[1]], [226160])
        c["economy"]["owner_cash_need"] = 205468.43
        self.assertEqual(engine.search(c, CORPUS)[1], [])
        self.assertIn("205 468.43", engine.why_no_path(c, CORPUS))

    def test_a_salary_that_fits_exactly_always_fits(self):
        # On whole hundreds every tax is a whole number of øre, so need and cash can be stated exactly.
        r, dice = engine.Rules(CORPUS), random.Random(20261231)
        for _ in range(500):
            wage, buffer = 100 * dice.randint(1, 30000), dice.randint(0, 10 ** 9) / 100
            need = round(wage - sum(engine.owner_tax(r, wage, 0, 0).values()), 2)
            c = company(profit_before_owner_costs=0, opening_cash=round(wage * 1.141 + buffer, 2), cash_buffer=buffer,
                        owner_cash_need=need, distributable_equity=0)
            m = engine.evaluate(c, r, [], wage, 0)
            with self.subTest(wage=wage, buffer=buffer):
                self.assertTrue(m["passes_modeled_constraints"] and m["meets_owner_need"])
                self.assertEqual(engine.salary_for_the_need(c, r), wage)
                self.assertGreaterEqual(engine.most_salary(c, r), wage)

    def test_a_wage_with_ore_in_it_is_accepted_and_a_wrong_one_is_not(self):
        c = company()
        c["family_hires"] = [dict(COMPANY["family_hires"][0], age=25, other_earnings=0, hours=7.2, hourly_rate=275.40,
                                  salary=1982.88)]
        engine.check_inputs(c, CORPUS)
        c["family_hires"][0]["salary"] = 1982.89
        with self.assertRaisesRegex(engine.OutOfModel, "hourly_rate"):
            engine.check_inputs(c, CORPUS)

    def test_a_fact_about_a_thing_names_the_thing(self):
        for fact in ("asset_commercially_needed", "asset_commercially_needed:", "asset_commercially_needed: ",
                     "family_member_performs_work", "owner_works_in_company:me"):
            c = company()
            c["facts"][fact] = "established"
            with self.subTest(fact), self.assertRaisesRegex(engine.OutOfModel, "facts: unknown"):
                engine.check_inputs(c, CORPUS)


if __name__ == "__main__":
    unittest.main()
