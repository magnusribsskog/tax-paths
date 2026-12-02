import json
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
            self.assertNotIn("boat=acquire_2026", m["choices"])
            self.assertNotIn("spouse=yes", m["choices"])
        self.assertEqual({x["choice"] for x in self.refused}, {"boat=acquire_2026", "spouse=yes"})

    def test_projected_fact_is_conditional(self):
        for m in self.paths:
            if "son=yes" in m["choices"]:
                self.assertIn(m["status"], (engine.CONDITIONAL, engine.INTERPRETIVE))

    def test_timing_is_deferral_not_saving(self):
        by = {tuple(sorted(m["choices"])): m for m in self.paths}
        for m in self.paths:
            if "oven=acquire_2026" in m["choices"]:
                other = by[tuple(sorted(c.replace("acquire_2026", "acquire_2027") for c in m["choices"]))]
                self.assertLess(m["tax_paid_this_year"], other["tax_paid_this_year"])
                self.assertEqual(m["score"], other["score"])

    def test_an_unbought_asset_changes_nothing(self):
        picked = [engine.Choice(k, k, engine.SUPPORTED) for k in
                  ("oven=acquire_2026", "mixer=saldo", "laptop=expense", "boat=no", "son=no", "spouse=no")]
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
        c["family_hires"][1]["salary"] = 60000
        both = [engine.Choice(k, k, engine.SUPPORTED) for k in
                ("oven=acquire_2027", "mixer=saldo", "laptop=expense", "boat=no", "son=yes", "spouse=yes")]
        self.assertEqual(engine.evaluate(c, r, both, 500000, 0)["family_net"], 120000)

    def test_dividend_uses_the_shielding_kink(self):
        _, paths, _ = engine.search(COMPANY, CORPUS)
        best = next(m for m in paths if m["status"] == engine.SUPPORTED)
        self.assertEqual(best["dividend"], round(30000 * 0.036))


if __name__ == "__main__":
    unittest.main()
