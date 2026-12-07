import json
import unittest
from pathlib import Path

from .. import engine, horizon

COUNTRY = Path(__file__).resolve().parents[1]
ROOT = COUNTRY.parents[2]
CORPUS = engine.load_json(COUNTRY / "rules" / "no-2026.json")
COMPANY = engine.load_json(COUNTRY / "examples" / "fjellbakst.json")


class Arithmetic(unittest.TestCase):
    """Worked by hand from the 2026 table, not by the engine."""

    def setUp(self):
        self.r = engine.Rules(CORPUS)

    def test_salary_980k(self):
        t = engine.owner_tax(self.r, 980000, 0, 0)
        # trinnskatt: 92 200 * 1.7 % + 406 750 * 4.0 % + 254 950 * 13.7 %
        self.assertEqual(round(t["bracket"]), 52766)
        self.assertEqual(round(t["social_security"]), 74480)          # 7.6 %
        # 22 % of (980 000 - 95 700 minstefradrag - 114 540 personfradrag)
        self.assertEqual(round(t["ordinary"]), 169347)

    def test_dividend_marginal_rate_is_37_84_percent(self):
        a = sum(engine.owner_tax(self.r, 0, 500000, 0).values())
        b = sum(engine.owner_tax(self.r, 0, 600000, 0).values())
        self.assertAlmostEqual((b - a) / 100000, 0.22 * 1.72, places=6)

    def test_social_security_phases_in(self):
        self.assertEqual(engine.social_security(self.r, 99650), 0)
        self.assertAlmostEqual(engine.social_security(self.r, 110000), 0.25 * (110000 - 99650))


class Search(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r, cls.paths, cls.refused = engine.search(COMPANY, CORPUS)

    def test_rediscovers_the_fourth_bracket_break(self):
        best = next(m for m in self.paths if m["status"] == engine.SUPPORTED)
        self.assertEqual(best["salary"], 980100)     # the 2026 step-4 threshold, found as a kink

    def test_false_facts_never_reach_a_path(self):
        for m in self.paths:
            self.assertNotIn("boat=acquire_2026", m["choices"])
            self.assertNotIn("spouse=yes", m["choices"])
        self.assertEqual({x["choice"] for x in self.refused}, {"boat=acquire_2026", "spouse=yes"})

    def test_projected_fact_is_conditional(self):
        for m in self.paths:
            if "daughter=yes" in m["choices"]:
                self.assertIn(m["status"], (engine.CONDITIONAL, engine.INTERPRETIVE))

    def test_timing_is_deferral_not_saving(self):
        by = {(m["branch"], tuple(sorted(m["choices"]))): m for m in self.paths}
        for m in self.paths:
            if "oven=acquire_2026" in m["choices"]:
                other = by[(m["branch"], tuple(sorted(c.replace("acquire_2026", "acquire_2027") for c in m["choices"])))]
                self.assertLess(m["tax_paid_this_year"], other["tax_paid_this_year"])
                self.assertEqual(m["score"], other["score"])

    def test_an_unbought_asset_changes_nothing(self):
        picked = [engine.Choice(k, k, engine.SUPPORTED) for k in
                  ("oven=acquire_2026", "mixer=saldo", "laptop=expense", "boat=no", "daughter=no", "spouse=no")]
        without = [c for c in picked if c.key != "boat=no"]
        a = engine.evaluate(COMPANY, self.r, picked, 500000, 0)
        b = engine.evaluate(COMPANY, self.r, without, 500000, 0)
        self.assertEqual(a, b)

    def test_record_names_its_assumptions(self):
        best = next(m for m in self.paths if m["status"] == engine.SUPPORTED)
        rec = engine.record(COMPANY, CORPUS, self.r, best)
        self.assertIn("shielding_rate", {a["value"] for a in rec["assumed_values"]})
        self.assertIn("salary", rec["anti_avoidance_to_check"])


class SophiesCases(unittest.TestCase):
    """Each case is one Sophie broke in review, 2026-12-02."""

    def variant(self, **changes):
        c = json.loads(json.dumps(COMPANY))
        for path, value in changes.items():
            section, key = path.split("__")
            c[section][key] = value
        return c

    def test_owner_who_does_not_work_gets_no_salary(self):
        c = self.variant(facts__owner_works_in_company="false")
        _, paths, refused = engine.search(c, CORPUS)
        self.assertTrue(all(m["salary"] == 0 for m in paths))
        self.assertIn("salary>0", {x["choice"] for x in refused})

    def test_better_evidenced_zero_salary_path_survives(self):
        c = self.variant(facts__owner_works_in_company="unknown")
        _, paths, _ = engine.search(c, CORPUS)
        zero = [m for m in paths if m["branch"] == "no salary" and m["status"] == engine.SUPPORTED]
        self.assertTrue(zero)
        self.assertIn(zero[0]["certainty"], {m["certainty"] for m in engine.frontier(paths)})
        self.assertGreaterEqual(zero[0]["owner_cash"], c["economy"]["owner_cash_need"])

    def test_year_mismatch_is_refused(self):
        c = json.loads(json.dumps(COMPANY)); c["income_year"] = 2027
        with self.assertRaises(engine.OutOfModel):
            engine.search(c, CORPUS)

    def test_a_repeated_id_is_refused(self):
        """Choices are named by id: two assets called "oven" would charge one's cost for both."""
        c = json.loads(json.dumps(COMPANY)); c["assets"].append(dict(c["assets"][0]))
        with self.assertRaises(engine.OutOfModel):
            engine.search(c, CORPUS)

    def test_nothing_to_buy_or_hire_is_salary_and_dividend_alone(self):
        c = json.loads(json.dumps(COMPANY)); c["assets"], c["family_hires"] = [], []
        r, paths, _ = engine.search(c, CORPUS)
        self.assertTrue(paths)
        self.assertTrue(all(m["choices"] == [] for m in paths))

    def test_unknown_option_is_refused(self):
        c = json.loads(json.dumps(COMPANY)); c["assets"][0]["options"].append("lease")
        with self.assertRaises(engine.OutOfModel):
            engine.search(c, CORPUS)

    def test_minor_or_earning_hire_is_refused(self):
        for k, v in (("age", 12), ("other_earnings", 300000)):
            c = json.loads(json.dumps(COMPANY)); c["family_hires"][0][k] = v
            with self.assertRaises(engine.OutOfModel):
                engine.search(c, CORPUS)

    def test_missing_economy_field_is_refused(self):
        c = json.loads(json.dumps(COMPANY)); del c["economy"]["opening_unused_shielding"]
        with self.assertRaises(engine.OutOfModel):
            engine.search(c, CORPUS)

    def test_dividend_sample_includes_both_ends(self):
        r = engine.Rules(CORPUS)
        e = dict(COMPANY["economy"], distributable_equity=9000)
        self.assertEqual(engine.candidate_dividends(r, e, 10000), [0, 1080, 9000])

    def test_projected_owner_work_is_conditional(self):
        c = self.variant(facts__owner_works_in_company="projected")
        _, paths, _ = engine.search(c, CORPUS)
        self.assertNotIn(engine.SUPPORTED, {m["status"] for m in paths if m["salary"] > 0})

    def test_other_income_is_refused_not_ignored(self):
        with self.assertRaises(engine.OutOfModel):
            engine.search(self.variant(economy__owner_other_income=500000), CORPUS)

    def test_direct_expense_needs_strictly_less_than_the_limit(self):
        c = json.loads(json.dumps(COMPANY))
        c["assets"][2]["cost"] = 30000
        laptop = engine.asset_choices(c, engine.Rules(CORPUS))[2]
        self.assertEqual(laptop[0].status, engine.REJECTED)

    def test_family_members_are_taxed_separately(self):
        r = engine.Rules(CORPUS)
        self.assertEqual(engine.family_tax(r, 60000), 0)
        self.assertGreater(engine.family_tax(r, 120000), 0)
        c = json.loads(json.dumps(COMPANY))
        c["family_hires"][1].update(salary=60000, hours=240)
        both = [engine.Choice(k, k, engine.SUPPORTED) for k in
                ("oven=acquire_2027", "mixer=saldo", "laptop=expense", "boat=no", "daughter=yes", "spouse=yes")]
        self.assertEqual(engine.evaluate(c, r, both, 500000, 0)["family_net"], 120000)

    def test_dividend_uses_the_shielding_kink(self):
        _, paths, _ = engine.search(COMPANY, CORPUS)
        best = next(m for m in paths if m["status"] == engine.SUPPORTED)
        self.assertEqual(best["dividend"], round(30000 * 0.036))


class Holding(unittest.TestCase):
    def run_(self, g, n, setup=0, annual=0, group="projected"):
        c = json.loads(json.dumps(COMPANY))
        c["facts"]["holding_owns_more_than_nine_tenths_at_year_end"] = group
        return horizon.compare(c, CORPUS, 400000, g, n, setup, annual)

    def test_without_costs_bakery_and_holding_tie_at_every_return(self):
        for g in (0.0, 0.03, 0.06):
            self.assertEqual(self.run_(g, 20)["holding_vs_inside"], 0)

    def test_holding_advantage_over_owner_is_tax_on_owner_gain(self):
        x = self.run_(0.06, 20)
        owner_gain = 400000 * (1 - 0.3784) * (1.06 ** 20 - 1)
        self.assertAlmostEqual(x["holding_vs_personal"], 0.3784 * owner_gain, delta=1)

    def test_costs_paid_as_they_fall_due(self):
        # Sophie's figures, worked from cash flows: 6 %, 20 years, 10 000 up front, 15 000 a year.
        x = self.run_(0.06, 20, 10000, 15000)
        self.assertEqual(x["holding"], 434498)
        self.assertEqual(x["holding_vs_personal"], -155265)
        self.assertEqual(x["break_even_annual_cost"], 8210)

    def test_break_even_cost_is_where_holding_meets_owner(self):
        x = self.run_(0.06, 20, 10000, 0)
        y = self.run_(0.06, 20, 10000, x["break_even_annual_cost"])
        self.assertLessEqual(abs(y["holding_vs_personal"]), 20)

    def test_three_percent_rule_applies_outside_the_group(self):
        inside = self.run_(0.0, 1, group="projected")["holding"]
        outside = self.run_(0.0, 1, group="false")["holding"]
        self.assertAlmostEqual(inside - outside, 0.03 * 400000 * 0.22 * (1 - 0.3784), delta=1)

    def test_group_condition_must_be_stated(self):
        with self.assertRaises(engine.OutOfModel):
            self.run_(0.0, 1, group="unknown")


class CountryScope(unittest.TestCase):
    def test_corpus_for_another_country_is_refused(self):
        corpus = dict(CORPUS, jurisdiction="SE")
        with self.assertRaisesRegex(engine.OutOfModel, "jurisdiction NO"):
            engine.check_inputs(COMPANY, corpus)

    def test_holding_refuses_another_country_and_a_different_year(self):
        foreign = dict(CORPUS, jurisdiction="SE")
        with self.assertRaisesRegex(engine.OutOfModel, "jurisdiction NO"):
            horizon.compare(COMPANY, foreign, 400000, 0, 1, 0, 0)
        next_year = dict(COMPANY, income_year=2027)
        with self.assertRaisesRegex(engine.OutOfModel, "2026 only"):
            horizon.table(next_year, CORPUS)


class DemoIsBound(unittest.TestCase):
    def test_demo_refuses_other_files(self):
        import subprocess, sys, tempfile
        c = json.loads(json.dumps(COMPANY)); c["facts"]["owner_works_in_company"] = "false"
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(c, f)
        out = subprocess.run([sys.executable, "-B", "-m", "taxpaths", "--company", f.name, "demo"],
                             cwd=ROOT, capture_output=True, text=True)
        self.assertNotEqual(out.returncode, 0)
        self.assertNotIn("4th bracket", out.stdout)
        ok = subprocess.run([sys.executable, "-B", "-m", "taxpaths", "--company", f.name, "strategies"],
                            cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(ok.returncode, 0)


if __name__ == "__main__":
    unittest.main()
