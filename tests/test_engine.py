import unittest
from pathlib import Path

from taxpaths import engine

ROOT = Path(__file__).resolve().parent.parent
CORPUS = engine.load_json(ROOT / "rules" / "no-2026.json")
COMPANY = engine.load_json(ROOT / "examples" / "fjellbakst.json")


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
            self.assertNotIn("boat=buy_2026", m["choices"])
            self.assertNotIn("spouse=yes", m["choices"])
        self.assertEqual({x["choice"] for x in self.refused}, {"boat=buy_2026", "spouse=yes"})

    def test_projected_fact_is_conditional(self):
        for m in self.paths:
            if "son=yes" in m["choices"]:
                self.assertIn(m["status"], (engine.CONDITIONAL, engine.INTERPRETIVE))

    def test_timing_is_deferral_not_saving(self):
        by = {tuple(sorted(m["choices"])): m for m in self.paths}
        for m in self.paths:
            if "oven=buy_2026" in m["choices"]:
                other = by[tuple(sorted(c.replace("buy_2026", "buy_2027") for c in m["choices"]))]
                self.assertLess(m["tax_paid_this_year"], other["tax_paid_this_year"])
                self.assertEqual(m["all_in_value"], other["all_in_value"])

    def test_an_unbought_asset_changes_nothing(self):
        picked = [engine.Choice(k, k, engine.SUPPORTED) for k in
                  ("oven=buy_2026", "mixer=saldo", "laptop=expense", "boat=no", "son=no", "spouse=no")]
        without = [c for c in picked if c.key != "boat=no"]
        a = engine.evaluate(COMPANY, self.r, picked, 500000, 0)
        b = engine.evaluate(COMPANY, self.r, without, 500000, 0)
        self.assertEqual(a, b)

    def test_record_names_its_assumptions(self):
        best = next(m for m in self.paths if m["status"] == engine.SUPPORTED)
        rec = engine.record(COMPANY, CORPUS, self.r, best)
        self.assertIn("shielding_rate", {a["value"] for a in rec["assumed_values"]})
        self.assertIn("salary", rec["anti_avoidance_to_check"])


if __name__ == "__main__":
    unittest.main()
